from sqlalchemy import Column, Integer, String
from app.db import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    phone = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True)
    bio = Column(String, nullable=True)
    title = Column(String, nullable=True)          # new
    company = Column(String, nullable=True)        # new
    socials = Column(String, nullable=True)        # new (store as JSON string or comma-separated for now)
    hashed_password = Column(String, nullable=True)