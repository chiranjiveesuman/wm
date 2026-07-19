from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Plan(Base):
    __tablename__ = "plans"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    price = Column(Float, default=0)
    duration_days = Column(Integer, default=30)
    is_active = Column(Boolean, default=True)

    max_contacts = Column(Integer, default=100)
    max_chats = Column(Integer, default=50)
    max_flows = Column(Integer, default=5)
    max_campaigns = Column(Integer, default=5)
    max_agents = Column(Integer, default=0)
    max_templates = Column(Integer, default=10)
    max_broadcast_per_month = Column(Integer, default=100)

    features = Column(JSON, nullable=True, default=list)
    addons = Column(JSON, nullable=True, default=dict)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    users = relationship("User", back_populates="plan")
