from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.db import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    title = Column(String)
    company = Column(String)
    email = Column(String, unique=True, index=True)
    website = Column(String)
    bio = Column(Text)
    avatar_url = Column(String)
    instagram = Column(String, nullable=True)
    facebook = Column(String, nullable=True)
    twitter = Column(String, nullable=True)
    linkedin = Column(String, nullable=True)
    show_instagram = Column(Boolean, default=True)
    show_facebook = Column(Boolean, default=True)
    show_twitter = Column(Boolean, default=True)
    show_linkedin = Column(Boolean, default=True)

    # Auth (simple for now)
    password_hash = Column(String)

    # Visibility controls
    show_email = Column(Boolean, default=False)
    show_phone = Column(Boolean, default=False)
    show_website = Column(Boolean, default=False)
    show_bio = Column(Boolean, default=True)

    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())