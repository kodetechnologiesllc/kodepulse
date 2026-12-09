from fastapi import FastAPI
from fastapi.templating import Jinja2Templates
from app.db import engine, Base
from app.routers import profiles, webhook

Base.metadata.create_all(bind=engine)

app = FastAPI(title="KØDE Pulse")

templates = Jinja2Templates(directory="app/templates")

# Inject templates into the profiles router
profiles.set_templates(templates)

app.include_router(profiles.router)
app.include_router(webhook.router, prefix="/api")

@app.get("/health")
def health():
    return {"status": "KODE Pulse is running"}