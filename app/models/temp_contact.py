from sqlalchemy import Column, Integer, String, DateTime, Text
from sqlalchemy.sql import func
from app.db import Base

class TempContact(Base):
    __tablename__ = "temp_contacts"

    id = Column(Integer, primary_key=True, index=True)
    token = Column(String, unique=True, index=True)  # short random token we put in the App Store link
    profile_data = Column(Text)  # JSON string of the contact (name, phone, email, etc.)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    claimed = Column(Integer, default=0)  # 0 = waiting, 1 = claimed by a user