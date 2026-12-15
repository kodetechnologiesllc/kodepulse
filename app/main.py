from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from app.db import Base, engine
from app.routers import auth, profiles, webhook, pages

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)

app = FastAPI(title="KODE Pulse")

# Include routers
app.include_router(auth.router, prefix="/auth", tags=["auth"])
app.include_router(profiles.router, prefix="/api/profiles", tags=["profiles"])
app.include_router(webhook.router, prefix="/api", tags=["webhook"])
app.include_router(pages.router, tags=["pages"])

# Optional: serve static files if you have them
# app.mount("/static", StaticFiles(directory="static"), name="static")

@app.get("/")
def root():
    return {"status": "KODE Pulse is running"}