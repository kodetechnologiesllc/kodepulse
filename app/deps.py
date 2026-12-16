from fastapi import Depends, Request
from sqlalchemy.orm import Session
from app.db import get_db
from app.models.profile import Profile


def get_current_profile(request: Request, db: Session = Depends(get_db)) -> Profile | None:
    profile_id = request.session.get("profile_id")
    if not profile_id:
        return None
    return db.query(Profile).filter(Profile.id == profile_id).first()
