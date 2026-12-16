"""JSON API for the Kode Pulse mobile app (/api/v1).

Auth is a signed bearer token (no cookies), so the app works the same on iPhone, Android and web.
Public card data only ever includes fields the owner switched on with their Show toggles.
"""
from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Header, HTTPException, Query
from itsdangerous import BadSignature, SignatureExpired, URLSafeTimedSerializer
from pydantic import BaseModel, Field
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.config import settings
from app.db import get_db
from app.models.profile import Contact, Profile
from app.security import clean_social, clean_web_url, hash_password, verify_password

router = APIRouter()

TOKEN_MAX_AGE = 60 * 60 * 24 * 90  # 90 days


def _serializer() -> URLSafeTimedSerializer:
    return URLSafeTimedSerializer(settings.SECRET_KEY, salt="kode-api-v1")


def make_token(profile_id: int) -> str:
    return _serializer().dumps({"pid": profile_id})


def _profile_from_header(authorization: str | None, db: Session) -> Profile | None:
    if not authorization or not authorization.lower().startswith("bearer "):
        return None
    try:
        data = _serializer().loads(authorization[7:].strip(), max_age=TOKEN_MAX_AGE)
    except (BadSignature, SignatureExpired):
        return None
    return db.query(Profile).filter(Profile.id == data.get("pid")).first()


def optional_user(authorization: str | None = Header(None), db: Session = Depends(get_db)) -> Profile | None:
    return _profile_from_header(authorization, db)


def require_user(authorization: str | None = Header(None), db: Session = Depends(get_db)) -> Profile:
    user = _profile_from_header(authorization, db)
    if not user:
        raise HTTPException(status_code=401, detail="Please log in again.")
    return user


def share_url(profile_id: int) -> str:
    base = settings.PUBLIC_BASE_URL.rstrip("/") or "https://www.usekodepulse.com"
    return f"{base}/p/{profile_id}"


SHOW_FIELDS = ("email", "phone", "website", "instagram", "facebook", "twitter", "linkedin", "bio")


def owner_view(p: Profile) -> dict:
    """Everything the owner can see and edit."""
    out = {
        "id": p.id, "name": p.name, "title": p.title, "company": p.company, "email": p.email,
        "phone": p.phone, "website": p.website, "bio": p.bio, "avatar_url": p.avatar_url,
        "instagram": p.instagram, "facebook": p.facebook, "twitter": p.twitter, "linkedin": p.linkedin,
        "share_url": share_url(p.id),
    }
    for f in SHOW_FIELDS:
        out[f"show_{f}"] = bool(getattr(p, f"show_{f}"))
    return out


def public_view(p: Profile) -> dict:
    """What anyone may see: name, title and company, plus only the fields switched on."""
    out = {"id": p.id, "name": p.name, "title": p.title, "company": p.company,
           "avatar_url": p.avatar_url, "share_url": share_url(p.id)}
    for f in SHOW_FIELDS:
        out[f] = getattr(p, f) if getattr(p, f"show_{f}") else None
    return out


def summary(p: Profile) -> dict:
    return {"id": p.id, "name": p.name, "title": p.title, "company": p.company, "avatar_url": p.avatar_url}


# ---------------- auth ----------------
class RegisterIn(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    phone: str = Field(min_length=3, max_length=40)
    email: str = Field(min_length=3, max_length=200)
    password: str = Field(min_length=8, max_length=200)


class LoginIn(BaseModel):
    email: str
    password: str


@router.post("/auth/register")
def register(body: RegisterIn, db: Session = Depends(get_db)):
    name, phone, email = body.name.strip(), body.phone.strip(), body.email.strip().lower()
    if "@" not in email:
        raise HTTPException(status_code=422, detail="Enter a valid email address.")
    if db.query(Profile).filter((Profile.email == email) | (Profile.phone == phone)).first():
        raise HTTPException(status_code=409, detail="An account with that email or phone already exists.")
    user = Profile(name=name, phone=phone, email=email, password_hash=hash_password(body.password))
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="An account with that email or phone already exists.")
    return {"token": make_token(user.id), "profile": owner_view(user)}


@router.post("/auth/login")
def login(body: LoginIn, db: Session = Depends(get_db)):
    user = db.query(Profile).filter(Profile.email == body.email.strip().lower()).first()
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="That email or password is incorrect.")
    return {"token": make_token(user.id), "profile": owner_view(user)}


# ---------------- my profile ----------------
class ProfileIn(BaseModel):
    name: str | None = None
    title: str | None = None
    company: str | None = None
    email: str | None = None
    phone: str | None = None
    website: str | None = None
    bio: str | None = None
    instagram: str | None = None
    facebook: str | None = None
    twitter: str | None = None
    linkedin: str | None = None
    show_email: bool | None = None
    show_phone: bool | None = None
    show_website: bool | None = None
    show_instagram: bool | None = None
    show_facebook: bool | None = None
    show_twitter: bool | None = None
    show_linkedin: bool | None = None
    show_bio: bool | None = None


@router.get("/me")
def get_me(user: Profile = Depends(require_user)):
    return owner_view(user)


@router.put("/me")
def update_me(body: ProfileIn, db: Session = Depends(get_db), user: Profile = Depends(require_user)):
    sent = body.model_fields_set
    blank = lambda v: (v or "").strip() or None

    if "name" in sent and blank(body.name):
        user.name = blank(body.name)
    if "phone" in sent and blank(body.phone):
        user.phone = blank(body.phone)
    if "email" in sent:
        user.email = (blank(body.email) or "").lower() or None
    if "title" in sent:
        user.title = blank(body.title)
    if "company" in sent:
        user.company = blank(body.company)
    if "bio" in sent:
        user.bio = blank(body.bio)
    if "website" in sent:
        user.website = clean_web_url(body.website)
    if "instagram" in sent:
        user.instagram = clean_social(body.instagram, "https://instagram.com/")
    if "facebook" in sent:
        user.facebook = clean_social(body.facebook, "https://facebook.com/")
    if "twitter" in sent:
        user.twitter = clean_social(body.twitter, "https://x.com/")
    if "linkedin" in sent:
        user.linkedin = clean_social(body.linkedin, "https://linkedin.com/in/")
    for f in SHOW_FIELDS:
        if f"show_{f}" in sent and getattr(body, f"show_{f}") is not None:
            setattr(user, f"show_{f}", bool(getattr(body, f"show_{f}")))

    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="That email or phone is already used by another account.")
    return owner_view(user)


# ---------------- cards, network, home ----------------
@router.get("/cards/{profile_id}")
def get_card(profile_id: int, db: Session = Depends(get_db), viewer: Profile | None = Depends(optional_user)):
    p = db.query(Profile).filter(Profile.id == profile_id).first()
    if not p:
        raise HTTPException(status_code=404, detail="Card not found.")
    saved = bool(viewer and db.query(Contact).filter(
        Contact.owner_id == viewer.id, Contact.saved_profile_id == p.id).first())
    return {**public_view(p), "saved": saved, "is_own": bool(viewer and viewer.id == p.id)}


@router.get("/network")
def network(q: str = Query("", max_length=80), db: Session = Depends(get_db), user: Profile = Depends(require_user)):
    query = (db.query(Profile, Contact).join(Contact, Contact.saved_profile_id == Profile.id)
             .filter(Contact.owner_id == user.id))
    term = q.strip()
    if term:
        like = f"%{term}%"
        query = query.filter(Profile.name.ilike(like) | Profile.company.ilike(like) | Profile.title.ilike(like))
    rows = query.order_by(Contact.created_at.desc()).all()
    return {"count": len(rows), "people": [summary(p) for p, _ in rows]}


@router.post("/network/{profile_id}")
def save_card(profile_id: int, db: Session = Depends(get_db), user: Profile = Depends(require_user)):
    if profile_id == user.id:
        raise HTTPException(status_code=400, detail="That's your own card.")
    if not db.query(Profile).filter(Profile.id == profile_id).first():
        raise HTTPException(status_code=404, detail="Card not found.")
    exists = db.query(Contact).filter(Contact.owner_id == user.id, Contact.saved_profile_id == profile_id).first()
    if not exists:
        db.add(Contact(owner_id=user.id, saved_profile_id=profile_id))
        db.commit()
    return {"saved": True}


@router.delete("/network/{profile_id}")
def remove_card(profile_id: int, db: Session = Depends(get_db), user: Profile = Depends(require_user)):
    db.query(Contact).filter(Contact.owner_id == user.id, Contact.saved_profile_id == profile_id).delete()
    db.commit()
    return {"saved": False}


@router.get("/home")
def home(db: Session = Depends(get_db), user: Profile = Depends(require_user)):
    base = db.query(Contact).filter(Contact.owner_id == user.id)
    week_ago = datetime.now(timezone.utc) - timedelta(days=7)
    recent = (db.query(Profile).join(Contact, Contact.saved_profile_id == Profile.id)
              .filter(Contact.owner_id == user.id).order_by(Contact.created_at.desc()).limit(5).all())
    return {
        "name": user.name,
        "connections": base.count(),
        "new_this_week": base.filter(Contact.created_at >= week_ago).count(),
        "recent": [summary(p) for p in recent],
    }
