from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.deps import get_db
from app.models.passport import Passport
from app.models.passport_event import PassportEvent
from app.schemas.passport import PassportCreate
from app.schemas.passport_event import PassportEventCreate
from app.services.hashing import sha256_hash
from app.services.iota_adapter import notarize_event_on_iota
from app.services.passport_id import generate_luxpass_id

router = APIRouter()


@router.post("/passports")
def create_passport(passport: PassportCreate, db: Session = Depends(get_db)):
    existing_passport = db.query(Passport).filter(
        Passport.serial_number == passport.serial_number
    ).first()

    if existing_passport:
        raise HTTPException(status_code=400, detail="Serial number already exists")

    # prima creiamo il passport senza luxpass_id definitivo
    new_passport = Passport(
        luxpass_id="TEMP",
        brand=passport.brand,
        model=passport.model,
        serial_number=passport.serial_number,
        year=passport.year
    )

    db.add(new_passport)
    db.commit()
    db.refresh(new_passport)

    # ora che abbiamo l'id DB, generiamo il luxpass_id pubblico
    new_passport.luxpass_id = generate_luxpass_id(new_passport.id, new_passport.year)
    db.commit()
    db.refresh(new_passport)

    return {
        "message": "Passport created successfully",
        "passport": {
            "id": new_passport.id,
            "luxpass_id": new_passport.luxpass_id,
            "brand": new_passport.brand,
            "model": new_passport.model,
            "serial_number": new_passport.serial_number,
            "year": new_passport.year
        }
    }


@router.get("/passports")
def get_passports(db: Session = Depends(get_db)):
    passports = db.query(Passport).all()

    return {
        "passports": [
            {
                "id": passport.id,
                "luxpass_id": passport.luxpass_id,
                "brand": passport.brand,
                "model": passport.model,
                "serial_number": passport.serial_number,
                "year": passport.year
            }
            for passport in passports
        ]
    }


@router.get("/passports/{passport_id}")
def get_passport(passport_id: int, db: Session = Depends(get_db)):
    passport = db.query(Passport).filter(Passport.id == passport_id).first()

    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    return {
        "passport": {
            "id": passport.id,
            "luxpass_id": passport.luxpass_id,
            "brand": passport.brand,
            "model": passport.model,
            "serial_number": passport.serial_number,
            "year": passport.year
        }
    }


@router.get("/passports/by-luxpass-id/{luxpass_id}")
def get_passport_by_luxpass_id(luxpass_id: str, db: Session = Depends(get_db)):
    passport = db.query(Passport).filter(Passport.luxpass_id == luxpass_id).first()

    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    return {
        "passport": {
            "id": passport.id,
            "luxpass_id": passport.luxpass_id,
            "brand": passport.brand,
            "model": passport.model,
            "serial_number": passport.serial_number,
            "year": passport.year
        }
    }


@router.post("/passports/{passport_id}/events")
def create_passport_event(
    passport_id: int,
    event: PassportEventCreate,
    db: Session = Depends(get_db)
):
    passport = db.query(Passport).filter(Passport.id == passport_id).first()

    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    event_payload = {
        "passport_id": passport_id,
        "luxpass_id": passport.luxpass_id,
        "event_type": event.event_type,
        "description": event.description
    }

    event_hash = sha256_hash(event_payload)

    notarization_ref = None
    notarization_status = "PENDING"
    notarization_network = None
    notarized_at = None

    try:
        adapter_response = notarize_event_on_iota(
            passport_id=passport_id,
            event_hash=event_hash,
            event_type=event.event_type
        )

        notarization_ref = adapter_response.get("notarization_ref")
        notarization_network = adapter_response.get("network")
        notarized_at = adapter_response.get("notarized_at") or datetime.utcnow().isoformat()
        notarization_status = "NOTARIZED"

    except Exception:
        notarization_status = "FAILED"

    new_event = PassportEvent(
        passport_id=passport_id,
        event_type=event.event_type,
        description=event.description,
        event_hash=event_hash,
        notarization_ref=notarization_ref,
        notarization_status=notarization_status,
        notarization_network=notarization_network,
        notarized_at=notarized_at
    )

    db.add(new_event)
    db.commit()
    db.refresh(new_event)

    return {
        "message": "Passport event created successfully",
        "event": {
            "id": new_event.id,
            "passport_id": new_event.passport_id,
            "event_type": new_event.event_type,
            "description": new_event.description,
            "event_hash": new_event.event_hash,
            "notarization_ref": new_event.notarization_ref,
            "notarization_status": new_event.notarization_status,
            "notarization_network": new_event.notarization_network,
            "notarized_at": new_event.notarized_at
        }
    }


@router.get("/passports/{passport_id}/events")
def get_passport_events(passport_id: int, db: Session = Depends(get_db)):
    passport = db.query(Passport).filter(Passport.id == passport_id).first()

    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    events = db.query(PassportEvent).filter(
        PassportEvent.passport_id == passport_id
    ).all()

    return {
        "passport_id": passport_id,
        "luxpass_id": passport.luxpass_id,
        "events": [
            {
                "id": event.id,
                "passport_id": event.passport_id,
                "event_type": event.event_type,
                "description": event.description,
                "event_hash": event.event_hash,
                "notarization_ref": event.notarization_ref,
                "notarization_status": event.notarization_status,
                "notarization_network": event.notarization_network,
                "notarized_at": event.notarized_at
            }
            for event in events
        ]
    }


@router.get("/passports/{passport_id}/verify")
def verify_passport_events(passport_id: int, db: Session = Depends(get_db)):
    passport = db.query(Passport).filter(Passport.id == passport_id).first()

    if not passport:
        raise HTTPException(status_code=404, detail="Passport not found")

    events = db.query(PassportEvent).filter(
        PassportEvent.passport_id == passport_id
    ).all()

    verification_results = []
    all_valid = True

    for event in events:
        payload = {
            "passport_id": event.passport_id,
            "luxpass_id": passport.luxpass_id,
            "event_type": event.event_type,
            "description": event.description
        }

        recalculated_hash = sha256_hash(payload)
        is_valid = recalculated_hash == event.event_hash

        if not is_valid:
            all_valid = False

        verification_results.append({
            "event_id": event.id,
            "event_type": event.event_type,
            "description": event.description,
            "stored_hash": event.event_hash,
            "recalculated_hash": recalculated_hash,
            "notarization_ref": event.notarization_ref,
            "notarization_status": event.notarization_status,
            "notarization_network": event.notarization_network,
            "notarized_at": event.notarized_at,
            "is_valid": is_valid
        })

    return {
        "passport_id": passport.id,
        "luxpass_id": passport.luxpass_id,
        "brand": passport.brand,
        "model": passport.model,
        "serial_number": passport.serial_number,
        "year": passport.year,
        "verified": all_valid,
        "results": verification_results
    }