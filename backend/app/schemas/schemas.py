from __future__ import annotations
from pydantic import BaseModel, EmailStr
from typing import Optional, Any
from datetime import datetime

class LoginRequest(BaseModel):
    email: EmailStr
    password: str

class RegisterRequest(BaseModel):
    name: str
    email: EmailStr
    password: str
    phone: Optional[str] = None

class UserResponse(BaseModel):
    id: int
    name: str
    email: str
    role: str
    is_active: bool
    is_verified: bool
    avatar: Optional[str] = None
    phone: Optional[str] = None
    plan_id: Optional[int] = None
    plan_expiry: Optional[datetime] = None
    settings: Optional[dict] = None
    tenant_id: Optional[int] = None
    department_id: Optional[int] = None
    is_2fa_enabled: bool = False
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: Optional[UserResponse] = None
    requires_2fa: bool = False
    temp_token: Optional[str] = None

class UserUpdate(BaseModel):
    name: Optional[str] = None
    phone: Optional[str] = None
    avatar: Optional[str] = None
    settings: Optional[dict] = None
    role: Optional[str] = None
    department_id: Optional[int] = None
    is_active: Optional[bool] = None

class PlanCreate(BaseModel):
    name: str
    description: Optional[str] = None
    price: float = 0
    duration_days: int = 30
    max_contacts: int = 100
    max_chats: int = 50
    max_flows: int = 5
    max_campaigns: int = 5
    max_agents: int = 0
    max_templates: int = 10
    max_broadcast_per_month: int = 100
    features: Optional[list] = None
    addons: Optional[dict] = None

class PlanResponse(PlanCreate):
    id: int
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class ContactCreate(BaseModel):
    name: Optional[str] = None
    phone: str
    email: Optional[str] = None
    notes: Optional[str] = None
    tags: Optional[list] = None
    custom_fields: Optional[dict] = None

class ContactResponse(ContactCreate):
    id: int
    user_id: int
    is_blocked: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class FlowCreate(BaseModel):
    name: str
    description: Optional[str] = None
    trigger: str = "message"
    trigger_keyword: Optional[str] = None
    nodes: Optional[list] = None
    edges: Optional[list] = None

class FlowResponse(FlowCreate):
    id: int
    user_id: int
    is_active: bool
    is_template: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class TemplateCreate(BaseModel):
    name: str
    category: str = "marketing"
    language: str = "en"
    header_type: Optional[str] = None
    header_content: Optional[str] = None
    body_content: str
    footer_content: Optional[str] = None
    buttons: Optional[list] = None

class TemplateResponse(TemplateCreate):
    id: int
    user_id: int
    meta_template_id: Optional[str] = None
    status: str
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class CampaignCreate(BaseModel):
    name: str
    template_id: Optional[int] = None
    contact_list_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    variables: Optional[dict] = None

class CampaignResponse(CampaignCreate):
    id: int
    user_id: int
    status: str
    total_contacts: int
    sent_count: int
    failed_count: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class WebhookCreate(BaseModel):
    name: str
    url: str
    events: Optional[list] = None
    secret: Optional[str] = None

class WebhookResponse(WebhookCreate):
    id: int
    user_id: int
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class MessageResponse(BaseModel):
    id: int
    chat_id: int
    sender_type: str
    sender_id: Optional[int] = None
    content: Optional[str] = None
    message_type: str
    media_url: Optional[str] = None
    is_read: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class MessageSend(BaseModel):
    chat_id: int
    content: Optional[str] = None
    message_type: str = "text"
    media_url: Optional[str] = None

class ChatResponse(BaseModel):
    id: int
    user_id: int
    contact_id: int
    agent_id: Optional[int] = None
    status: str
    tags: Optional[list] = None
    is_unread: bool
    channel: str
    contact: Optional[ContactResponse] = None
    last_message: Optional[MessageResponse] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class BroadcastCreate(BaseModel):
    name: str
    message_content: Optional[str] = None
    template_id: Optional[int] = None
    channel: str = "whatsapp"
    recipient_type: str = "all"
    recipient_list: Optional[list] = None
    contact_list_id: Optional[int] = None
    scheduled_at: Optional[datetime] = None
    variables: Optional[dict] = None

class BroadcastResponse(BroadcastCreate):
    id: int
    user_id: int
    status: str
    is_active: bool
    sent_count: int
    failed_count: int
    delivered_count: int
    read_count: int
    total_recipients: int
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    limit: int

class ErrorDetail(BaseModel):
    detail: str
    code: Optional[str] = None
    field: Optional[str] = None

class TenantCreate(BaseModel):
    name: str
    slug: str
    domain: Optional[str] = None
    plan_id: Optional[int] = None
    settings: Optional[dict] = None
    branding: Optional[dict] = None

class TenantResponse(TenantCreate):
    id: int
    is_active: bool
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DepartmentCreate(BaseModel):
    name: str
    description: Optional[str] = None

class DepartmentResponse(DepartmentCreate):
    id: int
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PermissionGroupCreate(BaseModel):
    name: str
    description: Optional[str] = None
    parent_id: Optional[int] = None
    sort_order: int = 0

class PermissionGroupResponse(PermissionGroupCreate):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class PermissionCreate(BaseModel):
    codename: str
    name: str
    description: Optional[str] = None
    group_id: Optional[int] = None

class PermissionResponse(PermissionCreate):
    id: int
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class RolePermissionCreate(BaseModel):
    role: str
    permission_codename: str

class PartnerCreate(BaseModel):
    name: str
    company: Optional[str] = None
    email: str
    phone: Optional[str] = None
    commission_rate: float = 0.0

class PartnerResponse(PartnerCreate):
    id: int
    api_key: Optional[str] = None
    is_active: bool
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class UserSessionResponse(BaseModel):
    id: int
    user_id: int
    device_name: Optional[str] = None
    device_type: Optional[str] = None
    ip_address: Optional[str] = None
    is_active: bool
    last_activity_at: Optional[datetime] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class LoginHistoryResponse(BaseModel):
    id: int
    user_id: int
    ip_address: Optional[str] = None
    user_agent: Optional[str] = None
    device_name: Optional[str] = None
    success: bool
    failure_reason: Optional[str] = None
    created_at: Optional[datetime] = None

    class Config:
        from_attributes = True

class DashboardStats(BaseModel):
    total_chats: int
    active_chats: int
    resolved_chats: int
    total_contacts: int
    total_campaigns: int
    total_templates: int
    total_flows: int
    messages_sent_today: int
