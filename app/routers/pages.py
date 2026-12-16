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
from app.models.profile import Contact, Profile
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
def public_profile(
    request: Request,
    profile_id: int,
    db: Session = Depends(get_db),
    viewer: Profile | None = Depends(get_current_profile),
):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    saved = bool(
        viewer
        and db.query(Contact)
        .filter(Contact.owner_id == viewer.id, Contact.saved_profile_id == profile.id)
        .first()
    )
    base = settings.PUBLIC_BASE_URL.rstrip("/") or str(request.base_url).rstrip("/")
    return templates.TemplateResponse(
        request,
        "profile.html",
        {
            "profile": profile,
            "qr": _qr_base64(f"{base}/p/{profile.id}"),
            "viewer": viewer,
            "is_own": bool(viewer and viewer.id == profile.id),
            "saved": saved,
        },
    )


# ------------------- PULSE WALLET -------------------
@router.post("/wallet/save/{profile_id}")
def wallet_save(
    request: Request,
    profile_id: int,
    db: Session = Depends(get_db),
    viewer: Profile | None = Depends(get_current_profile),
):
    if not viewer:
        # Remember where they were, send them to log in, then bring them back to save it.
        request.session["next"] = f"/p/{profile_id}"
        return RedirectResponse("/auth/login", status_code=303)
    if viewer.id == profile_id or not db.query(Profile).filter(Profile.id == profile_id).first():
        return RedirectResponse(f"/p/{profile_id}", status_code=303)

    exists = (
        db.query(Contact)
        .filter(Contact.owner_id == viewer.id, Contact.saved_profile_id == profile_id)
        .first()
    )
    if not exists:
        db.add(Contact(owner_id=viewer.id, saved_profile_id=profile_id))
        db.commit()
    return RedirectResponse(f"/p/{profile_id}?saved=1", status_code=303)


@router.post("/wallet/remove/{profile_id}")
def wallet_remove(
    profile_id: int,
    db: Session = Depends(get_db),
    viewer: Profile | None = Depends(get_current_profile),
):
    if not viewer:
        return RedirectResponse("/auth/login", status_code=303)
    db.query(Contact).filter(
        Contact.owner_id == viewer.id, Contact.saved_profile_id == profile_id
    ).delete()
    db.commit()
    return RedirectResponse("/wallet", status_code=303)


@router.get("/wallet", response_class=HTMLResponse)
def wallet(
    request: Request,
    q: str = "",
    db: Session = Depends(get_db),
    viewer: Profile | None = Depends(get_current_profile),
):
    if not viewer:
        request.session["next"] = "/wallet"
        return RedirectResponse("/auth/login", status_code=303)

    query = (
        db.query(Profile, Contact)
        .join(Contact, Contact.saved_profile_id == Profile.id)
        .filter(Contact.owner_id == viewer.id)
    )
    term = q.strip()
    if term:
        like = f"%{term}%"
        query = query.filter(
            Profile.name.ilike(like) | Profile.company.ilike(like) | Profile.title.ilike(like)
        )
    rows = query.order_by(Contact.created_at.desc()).all()
    return templates.TemplateResponse(
        request, "wallet.html", {"viewer": viewer, "rows": rows, "q": term}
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
