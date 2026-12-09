from fastapi import APIRouter, Depends, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile
import qrcode
import io
import base64
import secrets

router = APIRouter()

# templates will be injected from main
templates = None

def set_templates(t):
    global templates
    templates = t

@router.get("/", response_class=HTMLResponse)
async def home(request: Request, db: Session = Depends(get_db)):
    profiles = db.query(Profile).order_by(Profile.created_at.desc()).all()
    return templates.TemplateResponse("index.html", {"request": request, "profiles": profiles})

@router.post("/create")
async def create_profile(
    request: Request,
    name: str = Form(...),
    title: str = Form(""),
    company: str = Form(""),
    phone: str = Form(""),
    email: str = Form(""),
    website: str = Form(""),
    linkedin: str = Form(""),
    twitter: str = Form(""),
    instagram: str = Form(""),
    bio: str = Form(""),
    db: Session = Depends(get_db)
):
    slug = secrets.token_urlsafe(8)
    profile = Profile(
        slug=slug,
        name=name,
        title=title,
        company=company,
        phone=phone,
        email=email,
        website=website,
        linkedin=linkedin,
        twitter=twitter,
        instagram=instagram,
        bio=bio
    )
    db.add(profile)
    db.commit()
    return RedirectResponse(url="/", status_code=303)

@router.post("/delete/{slug}")
async def delete_profile(slug: str, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.slug == slug).first()
    if profile:
        db.delete(profile)
        db.commit()
    return RedirectResponse(url="/", status_code=303)

@router.get("/p/{slug}", response_class=HTMLResponse)
async def public_profile(slug: str, request: Request, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.slug == slug).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Card not found")

    # QR code
    url = str(request.base_url) + f"p/{slug}"
    qr = qrcode.QRCode(box_size=10, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color="white", back_color="black")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    qr_b64 = base64.b64encode(buf.getvalue()).decode()

    return templates.TemplateResponse("profile.html", {
        "request": request,
        "profile": profile,
        "qr": qr_b64
    })