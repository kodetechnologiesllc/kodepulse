from fastapi import FastAPI
from app.db import engine, Base
from app.routers import webhook, profiles

Base.metadata.create_all(bind=engine)

app = FastAPI(title="KØDE Pulse")

app.include_router(webhook.router, prefix="/api")
app.include_router(profiles.router, prefix="/api/profiles")

@app.get("/")
def health():
    return {"status": "KØDE Pulse is running"}