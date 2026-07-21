from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from app.core.database import Base
from sqlalchemy.sql import func

class Broadcast(Base):
    __tablename__ = "broadcasts"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=True, index=True)
    name = Column(String(255), nullable=False)
    message_content = Column(Text, nullable=True)
    template_id = Column(Integer, ForeignKey("templates.id"), nullable=True, index=True)
    channel = Column(String(50), default="whatsapp")
    recipient_type = Column(String(50), default="all")
    recipient_list = Column(JSON, nullable=True)
    contact_list_id = Column(Integer, nullable=True)
    scheduled_at = Column(DateTime, nullable=True)
    status = Column(String(50), default="draft")
    is_active = Column(Boolean, default=True)
    sent_count = Column(Integer, default=0)
    failed_count = Column(Integer, default=0)
    delivered_count = Column(Integer, default=0)
    read_count = Column(Integer, default=0)
    total_recipients = Column(Integer, default=0)
    variables = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    user = relationship("User", back_populates="broadcasts")
    template = relationship("Template")
