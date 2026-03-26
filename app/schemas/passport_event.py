from pydantic import BaseModel


class PassportEventCreate(BaseModel):
    event_type: str
    description: str


class PassportEventResponse(BaseModel):
    id: int
    passport_id: int
    event_type: str
    description: str

    class Config:
        from_attributes = True