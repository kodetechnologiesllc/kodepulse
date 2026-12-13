from fastapi import FastAPI, Request, Depends, HTTPException
from fastapi.templating import Jinja2Templates
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from app.db import engine, Base, get_db
from app.routers import webhook, profiles
import qrcode
import io
import base64

# Create tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="KODE Pulse")

# Include routers
app.include_router(webhook.router, prefix="/api")
app.include_router(profiles.router, prefix="/api/profiles")

templates = Jinja2Templates(directory="templates")

@app.get("/")
def health():
    return {"status": "KODE Pulse is running"}

@app.get("/p/{profile_id}", response_class=HTMLResponse)
def public_profile(request: Request, profile_id: int, db: Session = Depends(get_db)):
    from app.models.profile import Profile
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Generate QR code for this profile URL
    profile_url = f"http://127.0.0.1:8000/p/{profile_id}"
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(profile_url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="black", back_color="white")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_b64 = base64.b64encode(buf.getvalue()).decode()

    return templates.TemplateResponse("profile.html", {
        "request": request,
        "profile": profile,
        "qr": qr_b64
    })