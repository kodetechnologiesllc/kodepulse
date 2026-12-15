from sqlalchemy import Column, Integer, String, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from app.db import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    phone = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    title = Column(String, nullable=True)
    company = Column(String, nullable=True)
    email = Column(String, unique=True, nullable=True)
    website = Column(String, nullable=True)
    bio = Column(String, nullable=True)
    avatar_url = Column(String, nullable=True)
    show_email = Column(Boolean, default=False)
    show_phone = Column(Boolean, default=False)
    show_website = Column(Boolean, default=False)
    show_bio = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    contacts_saved = relationship("Contact", foreign_keys="Contact.owner_id", back_populates="owner")
    saved_by = relationship("Contact", foreign_keys="Contact.saved_profile_id", back_populates="saved_profile")


class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    saved_profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("Profile", foreign_keys=[owner_id], back_populates="contacts_saved")
    saved_profile = relationship("Profile", foreign_keys=[saved_profile_id], back_populates="saved_by")