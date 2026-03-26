from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from app.db.database import Base


class PassportEvent(Base):
    __tablename__ = "passport_events"

    id = Column(Integer, primary_key=True, index=True)
    passport_id = Column(Integer, ForeignKey("passports.id"), nullable=False)
    event_type = Column(String, nullable=False)
    description = Column(String, nullable=False)
    event_hash = Column(String, nullable=False)
    notarization_ref = Column(String, nullable=True)
    notarization_status = Column(String, nullable=False, default="PENDING")
    notarization_network = Column(String, nullable=True)
    notarized_at = Column(String, nullable=True)

    passport = relationship("Passport", backref="events")