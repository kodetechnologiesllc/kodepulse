from sqlalchemy import Column, Integer, String
from app.db import Base

class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=True)
    phone = Column(String, unique=True, index=True)
    email = Column(String, unique=True, index=True, nullable=True)
    bio = Column(String, nullable=True)
    hashed_password = Column(String, nullable=True)