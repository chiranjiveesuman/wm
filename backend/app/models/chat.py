from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON, ForeignKey
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class Chat(Base):
    __tablename__ = "chats"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=True, index=True)
    contact_id = Column(Integer, ForeignKey("contacts.id"), nullable=False, index=True)
    agent_id = Column(Integer, ForeignKey("users.id"), nullable=True, index=True)
    status = Column(String(50), default="active")  # active, resolved, pending
    tags = Column(JSON, nullable=True, default=list)
    is_unread = Column(Boolean, default=True)
    channel = Column(String(50), default="whatsapp")  # whatsapp, messenger, telegram, instagram
    meta_chat_id = Column(String(255), nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="chats", foreign_keys=[user_id])
    agent = relationship("User", back_populates="assigned_chats", foreign_keys=[agent_id])
    contact = relationship("Contact", back_populates="chats")
    messages = relationship("Message", back_populates="chat", cascade="all, delete-orphan", order_by="Message.created_at")

class Message(Base):
    __tablename__ = "messages"

    id = Column(Integer, primary_key=True, index=True)
    chat_id = Column(Integer, ForeignKey("chats.id"), nullable=False, index=True)
    tenant_id = Column(Integer, ForeignKey("tenants.id"), nullable=True, index=True)
    sender_type = Column(String(50), default="contact")  # contact, user, agent, system
    sender_id = Column(Integer, nullable=True)
    content = Column(Text, nullable=True)
    message_type = Column(String(50), default="text")  # text, image, audio, video, document, location, button, template
    media_url = Column(String(500), nullable=True)
    message_metadata = Column("msg_metadata", JSON, nullable=True)
    meta_message_id = Column(String(255), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    chat = relationship("Chat", back_populates="messages")
