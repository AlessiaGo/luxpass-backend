import requests

IOTA_ADAPTER_URL = "http://127.0.0.1:9000"


def notarize_event_on_iota(passport_id: int, event_hash: str, event_type: str) -> dict:
    payload = {
        "passport_id": passport_id,
        "event_hash": event_hash,
        "event_type": event_type,
    }

    response = requests.post(
        f"{IOTA_ADAPTER_URL}/notarize",
        json=payload,
        timeout=15
    )
    response.raise_for_status()
    return response.json()