from pydantic import BaseModel


class PassportCreate(BaseModel):
    brand: str
    model: str
    serial_number: str
    year: int


class PassportResponse(BaseModel):
    id: int
    brand: str
    model: str
    serial_number: str
    year: int

    class Config:
        from_attributes = True