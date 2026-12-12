from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from app.db import engine, Base
from app.routers import profiles, webhook

Base.metadata.create_all(bind=engine)

app = FastAPI(title="KØDE Pulse")

templates = Jinja2Templates(directory="app/templates")

# Inject templates into the profiles router
profiles.set_templates(templates)

# HTML pages stay at the root (keeps your current black UI working)
app.include_router(profiles.router)

# API routes (including the new temp contact ones) live under /api/profiles
app.include_router(profiles.router, prefix="/api/profiles")

app.include_router(webhook.router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "KODE Pulse is running"}