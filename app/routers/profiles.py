import json
import secrets
from fastapi import APIRouter, Depends, HTTPException, Request
from fastapi.responses import HTMLResponse
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import Optional

from app.db import get_db
from app.models.profile import Profile
from app.models.temp_contact import TempContact

router = APIRouter()
templates = None  # will be set by main.py

def set_templates(t):
    global templates
    templates = t

# ---------- Profile models & routes ----------
class ProfileCreate(BaseModel):
    name: str
    title: Optional[str] = None
    company: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    website: Optional[str] = None
    linkedin: Optional[str] = None
    twitter: Optional[str] = None
    instagram: Optional[str] = None
    bio: Optional[str] = None
    photo_url: Optional[str] = None

@router.post("/", response_model=dict)
def create_profile(profile: ProfileCreate, db: Session = Depends(get_db)):
    db_profile = Profile(**profile.dict())
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return {"id": db_profile.id, "message": "Profile created"}

@router.get("/{profile_id}")
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile

# ---------- Public HTML pages (keeps your current black UI working) ----------
@router.get("/card/{profile_id}", response_class=HTMLResponse)
async def public_card(request: Request, profile_id: int, db: Session = Depends(get_db)):
    profile = db.query(Profile).filter(Profile.id == profile_id).first()
    if not profile:
        raise HTTPException(status_code=404, detail="Profile not found")
    return templates.TemplateResponse("card.html", {"request": request, "profile": profile})

@router.get("/create", response_class=HTMLResponse)
async def create_page(request: Request):
    return templates.TemplateResponse("create.html", {"request": request})

# ---------- Temporary contact hold ----------
@router.post("/save-temp")
def save_temp_contact(profile: dict, db: Session = Depends(get_db)):
    token = secrets.token_urlsafe(8)
    temp = TempContact(
        token=token,
        profile_data=json.dumps(profile),
        claimed=0
    )
    db.add(temp)
    db.commit()
    db.refresh(temp)
    return {
        "token": token,
        "message": "Contact held. Install KODE Pulse to claim it."
    }

@router.get("/claim-temp/{token}")
def claim_temp_contact(token: str, db: Session = Depends(get_db)):
    temp = db.query(TempContact).filter(TempContact.token == token, TempContact.claimed == 0).first()
    if not temp:
        raise HTTPException(status_code=404, detail="Token not found or already claimed")
    
    temp.claimed = 1
    db.commit()
    
    return {
        "profile": json.loads(temp.profile_data),
        "message": "Contact claimed successfully"
    }