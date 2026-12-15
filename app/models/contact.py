class Contact(Base):
    __tablename__ = "contacts"

    id = Column(Integer, primary_key=True, index=True)
    owner_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)  # who saved it
    saved_profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)  # who was saved
    created_at = Column(DateTime, default=datetime.utcnow)

    owner = relationship("Profile", foreign_keys=[owner_id])
    saved_profile = relationship("Profile", foreign_keys=[saved_profile_id])