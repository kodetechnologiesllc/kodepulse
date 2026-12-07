from sqlalchemy import Column, String, Text, DateTime
from sqlalchemy.sql import func
from app.db import Base
import uuid

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String, nullable=False)
    bio = Column(Text)
    phone = Column(String, unique=True, index=True)
    email = Column(String)
    linkedin = Column(String)
    company = Column(String)
    title = Column(String)
    created_at = Column(DateTime(timezone=True), server_default=func.now())