import base64
import io

import qrcode
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.deps import get_current_profile
from app.models.profile import Profile
from app.security import clean_social, clean_web_url
from app.templating import templates

router = APIRouter()


@router.get("/", response_class=HTMLResponse)
def landing(request: Request):
    return templates.TemplateResponse(request, "landing.html", {})


@router.get("/health")
def health():
    return {"status": "KODE Pulse is running"}


def _qr_base64(url: str) -> str:
    qr = qrcode.QRCode(version=1, box_size=10, border=2)
    qr.add_data(url)
    qr.make(fit=True)
    buf = io.BytesIO()
    qr.make_image(fill_color="black", back_color="white").save(buf, format="PNG")
    return base64.b64encode(buf.getvalue()).decode()


@router.get("/p/{profile_id}", response_class=HTMLResponse)
def public_profile(request: Request, profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    base = settings.PUBLIC_BASE_URL.rstrip("/") or str(request.base_url).rstrip("/")
    return templates.TemplateResponse(
        request, "profile.html", {"profile": profile, "qr": _qr_base64(f"{base}/p/{profile.id}")}
    )


@router.get("/my-card", response_class=HTMLResponse)
def my_card(request: Request, profile: Profile | None = Depends(get_current_profile)):
    if not profile:
        return RedirectResponse("/auth/login", status_code=303)
    return templates.TemplateResponse(request, "my_card.html", {"profile": profile})


@router.post("/my-card")
async def update_my_card(
    request: Request,
    db: Session = Depends(get_db),
    profile: Profile | None = Depends(get_current_profile),
):
    if not profile:
        return RedirectResponse("/auth/login", status_code=303)

    form = await request.form()
    text = lambda key: (form.get(key) or "").strip() or None

    profile.name = text("name") or profile.name
    profile.title = text("title")
    profile.company = text("company")
    profile.email = (text("email") or "").lower() or None
    profile.phone = text("phone") or profile.phone
    profile.website = clean_web_url(form.get("website"))
    profile.instagram = clean_social(form.get("instagram"), "https://instagram.com/")
    profile.facebook = clean_social(form.get("facebook"), "https://facebook.com/")
    profile.twitter = clean_social(form.get("twitter"), "https://x.com/")
    profile.linkedin = clean_social(form.get("linkedin"), "https://linkedin.com/in/")
    profile.bio = text("bio")

    for flag in ("email", "phone", "website", "instagram", "facebook", "twitter", "linkedin", "bio"):
        setattr(profile, f"show_{flag}", form.get(f"show_{flag}") == "on")

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        return RedirectResponse("/my-card?error=taken", status_code=303)
    return RedirectResponse("/my-card?saved=1", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse("/auth/login", status_code=303)
