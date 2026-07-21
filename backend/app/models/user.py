from sqlalchemy import Column, Integer, String, Boolean, DateTime, Float, Text, ForeignKey, JSON
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=False)
    email = Column(String(255), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    role = Column(String(20), default="user")  # admin, user, agent
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    avatar = Column(String(500), nullable=True)
    phone = Column(String(50), nullable=True)
    plan_id = Column(Integer, ForeignKey("plans.id"), nullable=True)
    plan_expiry = Column(DateTime, nullable=True)
    api_key = Column(String(255), nullable=True, unique=True)
    department_id = Column(Integer, ForeignKey("departments.id"), nullable=True, index=True)
    whatsapp_business_id = Column(String(255), nullable=True)
    whatsapp_phone_number_id = Column(String(255), nullable=True)
    whatsapp_access_token = Column(String(500), nullable=True)
    whatsapp_waba_id = Column(String(255), nullable=True)
    settings = Column(JSON, nullable=True, default=dict)
    # Multi-tenancy
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=True, index=True)
    # 2FA (TOTP)
    totp_secret = Column(String(64), nullable=True)
    is_2fa_enabled = Column(Boolean, default=False, nullable=False)
    # Invite acceptance
    invite_token = Column(String(255), nullable=True, index=True)
    invite_accepted_at = Column(DateTime(timezone=True), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    plan = relationship("Plan", back_populates="users", lazy="joined")
    tenant = relationship("Tenant", back_populates="users", lazy="joined")
    department = relationship("Department", lazy="joined")
    contacts = relationship("Contact", back_populates="user", cascade="all, delete-orphan")
    chats = relationship("Chat", back_populates="user", cascade="all, delete-orphan", foreign_keys="Chat.user_id")
    assigned_chats = relationship("Chat", back_populates="agent", cascade="all, delete-orphan", foreign_keys="Chat.agent_id")
    flows = relationship("Flow", back_populates="user", cascade="all, delete-orphan")
    campaigns = relationship("Campaign", back_populates="user", cascade="all, delete-orphan")
    orders = relationship("Order", back_populates="user", cascade="all, delete-orphan")
    webhooks = relationship("Webhook", back_populates="user", cascade="all, delete-orphan")
    broadcasts = relationship("Broadcast", back_populates="user", cascade="all, delete-orphan")
