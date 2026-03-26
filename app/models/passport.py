from sqlalchemy import Column, Integer, String
from app.db.database import Base


class Passport(Base):
    __tablename__ = "passports"

    id = Column(Integer, primary_key=True, index=True)
    luxpass_id = Column(String, unique=True, nullable=False, index=True)
    brand = Column(String, nullable=False)
    model = Column(String, nullable=False)
    serial_number = Column(String, nullable=False, unique=True)
    year = Column(Integer, nullable=False)