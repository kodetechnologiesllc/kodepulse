from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional
from app.db import get_db
from app.models.profile import Profile

router = APIRouter()

class ProfileCreate(BaseModel):
    phone: str
    name: str
    title: Optional[str] = None
    company: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    bio: Optional[str] = None
    show_email: bool = False
    show_phone: bool = False
    show_website: bool = False
    show_bio: bool = True

class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    title: Optional[str] = None
    company: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    bio: Optional[str] = None
    show_email: Optional[bool] = None
    show_phone: Optional[bool] = None
    show_website: Optional[bool] = None
    show_bio: Optional[bool] = None

def profile_to_dict(p: Profile) -> dict:
    return {
        "id": p.id,
        "phone": p.phone,
        "name": p.name,
        "title": p.title,
        "company": p.company,
        "email": p.email,
        "website": p.website,
        "bio": p.bio,
        "avatar_url": p.avatar_url,
        "show_email": p.show_email,
        "show_phone": p.show_phone,
        "show_website": p.show_website,
        "show_bio": p.show_bio,
    }

@router.post("/")
def create_profile(profile: ProfileCreate, db: Session = Depends(get_db)):
    existing = db.query(Profile).filter(Profile.phone == profile.phone).first()
    if existing:
        raise HTTPException(status_code=400, detail="Profile with this phone already exists")

    if profile.email:
        existing_email = db.query(Profile).filter(Profile.email == profile.email).first()
        if existing_email:
            raise HTTPException(status_code=400, detail="Email already in use")

    db_profile = Profile(**profile.dict())
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return profile_to_dict(db_profile)

@router.get("/{profile_id}")
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile_to_dict(profile)

@router.put("/{profile_id}")
def update_profile(profile_id: int, updates: ProfileUpdate, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")

    update_data = updates.dict(exclude_unset=True)

    if "email" in update_data and update_data["email"] and update_data["email"] != profile.email:
        existing = db.query(Profile).filter(Profile.email == update_data["email"]).first()
        if existing:
            raise HTTPException(status_code=400, detail="Email already in use")

    if "phone" in update_data and update_data["phone"] and update_data["phone"] != profile.phone:
        existing = db.query(Profile).filter(Profile.phone == update_data["phone"]).first()
        if existing:
            raise HTTPException(status_code=400, detail="Phone already in use")

    for key, value in update_data.items():
        setattr(profile, key, value)

    db.commit()
    db.refresh(profile)
    return profile_to_dict(profile)

@router.get("/phone/{phone}")
def get_profile_by_phone(phone: str, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.phone == phone).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile_to_dict(profile)

@router.post("/save-contact/{profile_id}")
def save_contact(profile_id: int, db: Session = Depends(get_db)):
    # Temporary: uses first profile as owner until real auth is wired
    owner = db.query(Profile).first()
    if not owner:
        raise HTTPException(status_code=401, detail="Not logged in")

    target = db.query(Profile).filter(Profile.id == profile_id).first()
    if not target:
        raise HTTPException(status_code=404, detail="Profile not found")

    # Prevent saving yourself
    if owner.id == target.id:
        raise HTTPException(status_code=400, detail="Cannot save yourself")

    # Check if already saved (requires Contact model)
    try:
        from app.models.profile import Contact
        existing = db.query(Contact).filter(
            Contact.owner_id == owner.id,
            Contact.saved_profile_id == target.id
        ).first()
        if existing:
            return {"status": "already_saved"}

        contact = Contact(owner_id=owner.id, saved_profile_id=target.id)
        db.add(contact)
        db.commit()
        return {"status": "saved"}
    except ImportError:
        return {"status": "contact_model_missing"}