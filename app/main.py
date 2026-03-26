from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.passports import router as passports_router
from app.db.database import engine, Base
from app.models.passport import Passport
from app.models.passport_event import PassportEvent

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="LuxPass API",
    description="Backend for LuxPass digital product passport",
    version="0.1.0"
)

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(passports_router)


@app.get("/")
def root():
    return {"message": "LuxPass backend running"}