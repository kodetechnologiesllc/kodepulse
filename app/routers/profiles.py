from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from app.db import get_db
from app.models.profile import Profile

router = APIRouter()

class ProfileCreate(BaseModel):
    name: str
    bio: str = None
    phone: str
    
@router.post("/")
def create_profile(profile: ProfileCreate, db: Session = Depends(get_db)):
    db_profile = Profile(name=profile.name, bio=profile.bio, phone=profile.phone)
    db.add(db_profile)
    db.commit()
    db.refresh(db_profile)
    return db_profile

@router.get("/")
def list_profiles(db: Session = Depends(get_db)):
    return db.query(Profile).all()