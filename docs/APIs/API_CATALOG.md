# WhatsCRM Target API Catalog

This document lists the target APIs needed for the documented WhatsCRM scope.
It is based on the module specs, architecture, database design, API standards,
and current MVP status.

The current backend has non-versioned MVP routes such as `/api/auth`,
`/api/user`, `/api/admin`, and `/api/whatsapp`. The target design below uses
the documented standard prefix `/api/v1`.

## Common Response Format

All REST APIs should return a consistent envelope.

### Success

```json
{
  "success": true,
  "data": {},
  "message": "Optional human readable message",
  "meta": {
    "request_id": "req_123",
    "timestamp": "2026-07-16T10:00:00Z"
  }
}
```

### Paginated List

```json
{
  "success": true,
  "data": [],
  "pagination": {
    "cursor": "eyJpZCI6MTIzfQ",
    "next_cursor": "eyJpZCI6MTI0fQ",
    "has_more": true,
    "limit": 25,
    "total": 120
  },
  "meta": {
    "request_id": "req_123",
    "timestamp": "2026-07-16T10:00:00Z"
  }
}
```

### Error

```json
{
  "success": false,
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid request payload",
    "details": [
      {
        "field": "email",
        "message": "Invalid email address"
      }
    ]
  },
  "meta": {
    "request_id": "req_123",
    "timestamp": "2026-07-16T10:00:00Z"
  }
}
```

### Async Job

Used for imports, exports, broadcasts, campaigns, report generation, webhook
redelivery, and long-running flow execution.

```json
{
  "success": true,
  "data": {
    "job_id": "job_123",
    "type": "contacts_import",
    "status": "queued",
    "progress": 0,
    "queued_at": "2026-07-16T10:00:00Z"
  }
}
```

## Shared Query Parameters

| Parameter | Type | Description |
|---|---|---|
| `cursor` | string | Cursor for pagination |
| `limit` | integer | Page size, default 25, max 100 |
| `sort` | string | Sort field, prefix `-` for descending |
| `q` | string | Search query |
| `status` | string | Status filter |
| `channel` | string | Channel filter |
| `tenant_id` | string | Super-admin scoped tenant filter |
| `from` | date-time | Date range start |
| `to` | date-time | Date range end |

## Core Response Objects

These are reusable response structures referenced by the endpoint catalog.

### `AuthTokens`

```json
{
  "access_token": "jwt_access_token",
  "refresh_token": "jwt_refresh_token",
  "token_type": "bearer",
  "expires_in": 900,
  "refresh_expires_in": 2592000,
  "user": "User"
}
```

### `User`

```json
{
  "id": "usr_123",
  "tenant_id": "ten_123",
  "name": "Jane Agent",
  "email": "jane@example.com",
  "phone": "+919999999999",
  "avatar_url": "https://cdn.example.com/avatar.png",
  "status": "active",
  "is_verified": true,
  "roles": ["support_agent"],
  "permissions": ["contacts.read", "messages.send"],
  "team_id": "team_123",
  "department_id": "dep_123",
  "last_seen_at": "2026-07-16T10:00:00Z",
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Tenant`

```json
{
  "id": "ten_123",
  "partner_id": "par_123",
  "name": "Acme Pvt Ltd",
  "slug": "acme",
  "status": "active",
  "plan_id": "plan_123",
  "owner_user_id": "usr_123",
  "branding": "TenantBranding",
  "domains": ["crm.acme.com"],
  "usage": "UsageSummary",
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Contact`

```json
{
  "id": "con_123",
  "tenant_id": "ten_123",
  "name": "Rahul Sharma",
  "email": "rahul@example.com",
  "phone": "+919999999999",
  "channels": {
    "whatsapp": "+919999999999",
    "telegram": "rahul_tg",
    "instagram": "rahul_ig"
  },
  "tags": ["lead", "vip"],
  "lists": ["summer_campaign"],
  "custom_fields": {
    "city": "Kolkata"
  },
  "is_blocked": false,
  "last_contacted_at": "2026-07-16T10:00:00Z",
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Conversation`

```json
{
  "id": "conv_123",
  "tenant_id": "ten_123",
  "contact": "Contact",
  "channel": "whatsapp",
  "channel_account_id": "cha_123",
  "status": "open",
  "priority": "normal",
  "assigned_user_id": "usr_123",
  "assigned_team_id": "team_123",
  "last_message": "Message",
  "unread_count": 3,
  "labels": ["support"],
  "sla": {
    "first_response_due_at": "2026-07-16T10:15:00Z",
    "resolution_due_at": "2026-07-16T18:00:00Z",
    "breached": false
  },
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Message`

```json
{
  "id": "msg_123",
  "conversation_id": "conv_123",
  "channel": "whatsapp",
  "direction": "inbound",
  "sender_type": "contact",
  "sender_id": "con_123",
  "message_type": "text",
  "content": "Hello",
  "attachments": ["Attachment"],
  "provider_message_id": "wamid.xxx",
  "status": "delivered",
  "status_history": [
    {
      "status": "sent",
      "at": "2026-07-16T10:00:00Z"
    }
  ],
  "metadata": {},
  "created_at": "2026-07-16T10:00:00Z"
}
```

### `Template`

```json
{
  "id": "tpl_123",
  "tenant_id": "ten_123",
  "name": "order_update",
  "category": "utility",
  "language": "en",
  "header": {
    "type": "text",
    "text": "Order update"
  },
  "body": "Hi {{1}}, your order {{2}} is ready.",
  "footer": "Thank you",
  "buttons": [],
  "variables": ["customer_name", "order_id"],
  "channel": "whatsapp",
  "provider_template_id": "123456",
  "approval_status": "approved",
  "is_active": true,
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Campaign`

```json
{
  "id": "cmp_123",
  "tenant_id": "ten_123",
  "name": "July Sale",
  "channel": "whatsapp",
  "status": "scheduled",
  "audience": {
    "segment_id": "seg_123",
    "estimated_recipients": 1500
  },
  "template_id": "tpl_123",
  "scheduled_at": "2026-07-17T10:00:00Z",
  "stats": {
    "queued": 0,
    "sent": 0,
    "delivered": 0,
    "read": 0,
    "clicked": 0,
    "failed": 0
  },
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Flow`

```json
{
  "id": "flow_123",
  "tenant_id": "ten_123",
  "name": "Lead Qualification",
  "trigger": {
    "type": "keyword",
    "value": "start"
  },
  "status": "active",
  "version": 3,
  "nodes": [],
  "edges": [],
  "variables": [],
  "created_at": "2026-07-16T10:00:00Z",
  "updated_at": "2026-07-16T10:00:00Z"
}
```

### `Invoice`

```json
{
  "id": "inv_123",
  "tenant_id": "ten_123",
  "number": "INV-2026-0001",
  "status": "paid",
  "currency": "INR",
  "subtotal": 1000,
  "tax": 180,
  "total": 1180,
  "items": ["InvoiceItem"],
  "pdf_url": "https://cdn.example.com/invoices/inv_123.pdf",
  "issued_at": "2026-07-16T10:00:00Z",
  "due_at": "2026-07-23T10:00:00Z"
}
```

## API Endpoint Catalog

Response type notation:

- `ApiResponse<T>` means the common success envelope with `data` as `T`.
- `Paginated<T>` means the paginated list envelope.
- `JobResponse` means an async job response.
- `EmptyResponse` means success with `data: null`.

## System And Public

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/health` | Service health check | `ApiResponse<HealthStatus>` |
| GET | `/api/v1/status` | API status and version | `ApiResponse<ApiStatus>` |
| GET | `/api/v1/public/landing-page` | Public landing page content | `ApiResponse<LandingPageContent>` |
| POST | `/api/v1/public/contact` | Submit public contact form | `ApiResponse<ContactMessage>` |
| GET | `/api/v1/public/flow-templates` | Public/demo flow templates | `Paginated<FlowTemplate>` |

## Authentication

| Method | Path | Purpose | Response |
|---|---|---|---|
| POST | `/api/v1/auth/register` | Register tenant owner or user | `ApiResponse<AuthTokens>` |
| POST | `/api/v1/auth/login` | Login with email and password | `ApiResponse<AuthTokens>` |
| POST | `/api/v1/auth/logout` | Revoke current session | `EmptyResponse` |
| POST | `/api/v1/auth/refresh` | Refresh access token | `ApiResponse<AuthTokens>` |
| GET | `/api/v1/auth/me` | Current user profile | `ApiResponse<User>` |
| PATCH | `/api/v1/auth/me` | Update own profile | `ApiResponse<User>` |
| POST | `/api/v1/auth/password/forgot` | Request password reset OTP/link | `ApiResponse<OtpChallenge>` |
| POST | `/api/v1/auth/password/reset` | Reset password | `EmptyResponse` |
| POST | `/api/v1/auth/email/verify/request` | Request email verification | `ApiResponse<OtpChallenge>` |
| POST | `/api/v1/auth/email/verify` | Verify email OTP/token | `ApiResponse<User>` |
| POST | `/api/v1/auth/otp/request` | Request OTP for sensitive action | `ApiResponse<OtpChallenge>` |
| POST | `/api/v1/auth/otp/verify` | Verify OTP | `ApiResponse<OtpVerification>` |
| GET | `/api/v1/auth/2fa` | Get 2FA status | `ApiResponse<TwoFactorStatus>` |
| POST | `/api/v1/auth/2fa/setup` | Start 2FA setup | `ApiResponse<TwoFactorSetup>` |
| POST | `/api/v1/auth/2fa/verify` | Confirm 2FA setup or login | `ApiResponse<TwoFactorStatus>` |
| DELETE | `/api/v1/auth/2fa` | Disable 2FA | `ApiResponse<TwoFactorStatus>` |
| GET | `/api/v1/auth/sessions` | List active sessions | `Paginated<UserSession>` |
| DELETE | `/api/v1/auth/sessions/{session_id}` | Revoke a session | `EmptyResponse` |
| GET | `/api/v1/auth/invites/{token}` | Inspect invite token | `ApiResponse<InvitePreview>` |
| POST | `/api/v1/auth/invites/{token}/accept` | Accept invite and create password | `ApiResponse<AuthTokens>` |

## Tenants, Partners, And Platform Admin

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/admin/dashboard` | Platform admin dashboard | `ApiResponse<AdminDashboard>` |
| GET | `/api/v1/admin/tenants` | List tenants | `Paginated<Tenant>` |
| POST | `/api/v1/admin/tenants` | Create/provision tenant | `ApiResponse<Tenant>` |
| GET | `/api/v1/admin/tenants/{tenant_id}` | Tenant details | `ApiResponse<Tenant>` |
| PATCH | `/api/v1/admin/tenants/{tenant_id}` | Update tenant | `ApiResponse<Tenant>` |
| DELETE | `/api/v1/admin/tenants/{tenant_id}` | Deactivate tenant | `EmptyResponse` |
| POST | `/api/v1/admin/tenants/{tenant_id}/suspend` | Suspend tenant | `ApiResponse<Tenant>` |
| POST | `/api/v1/admin/tenants/{tenant_id}/activate` | Activate tenant | `ApiResponse<Tenant>` |
| GET | `/api/v1/admin/tenants/{tenant_id}/usage` | Tenant usage and quotas | `ApiResponse<UsageSummary>` |
| GET | `/api/v1/admin/tenants/{tenant_id}/logs` | Tenant activity logs | `Paginated<ActivityLog>` |
| GET | `/api/v1/admin/partners` | List partners/resellers | `Paginated<Partner>` |
| POST | `/api/v1/admin/partners` | Create partner | `ApiResponse<Partner>` |
| GET | `/api/v1/admin/partners/{partner_id}` | Partner details | `ApiResponse<Partner>` |
| PATCH | `/api/v1/admin/partners/{partner_id}` | Update partner | `ApiResponse<Partner>` |
| DELETE | `/api/v1/admin/partners/{partner_id}` | Deactivate partner | `EmptyResponse` |
| GET | `/api/v1/admin/feature-flags` | List feature flags | `Paginated<FeatureFlag>` |
| POST | `/api/v1/admin/feature-flags` | Create feature flag | `ApiResponse<FeatureFlag>` |
| PATCH | `/api/v1/admin/feature-flags/{flag_id}` | Update feature flag | `ApiResponse<FeatureFlag>` |
| GET | `/api/v1/admin/system-health` | System health overview | `ApiResponse<SystemHealth>` |
| GET | `/api/v1/admin/queues` | Queue summary | `ApiResponse<QueueSummary>` |
| GET | `/api/v1/admin/workers` | Worker status | `Paginated<WorkerStatus>` |
| GET | `/api/v1/admin/support-tickets` | List support tickets | `Paginated<SupportTicket>` |
| POST | `/api/v1/admin/announcements` | Create announcement | `ApiResponse<Announcement>` |
| GET | `/api/v1/admin/audit-logs` | Platform audit logs | `Paginated<AuditLog>` |

## Users, Teams, And RBAC

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/users` | List users | `Paginated<User>` |
| POST | `/api/v1/users` | Create user | `ApiResponse<User>` |
| GET | `/api/v1/users/{user_id}` | User details | `ApiResponse<User>` |
| PATCH | `/api/v1/users/{user_id}` | Update user | `ApiResponse<User>` |
| DELETE | `/api/v1/users/{user_id}` | Deactivate user | `EmptyResponse` |
| POST | `/api/v1/users/{user_id}/activate` | Activate user | `ApiResponse<User>` |
| POST | `/api/v1/users/{user_id}/reset-password` | Admin-triggered password reset | `ApiResponse<OtpChallenge>` |
| GET | `/api/v1/users/online` | Online users | `Paginated<UserPresence>` |
| POST | `/api/v1/users/invites` | Invite user | `ApiResponse<UserInvite>` |
| GET | `/api/v1/users/invites` | List invites | `Paginated<UserInvite>` |
| DELETE | `/api/v1/users/invites/{invite_id}` | Revoke invite | `EmptyResponse` |
| GET | `/api/v1/teams` | List teams | `Paginated<Team>` |
| POST | `/api/v1/teams` | Create team | `ApiResponse<Team>` |
| GET | `/api/v1/teams/{team_id}` | Team details | `ApiResponse<Team>` |
| PATCH | `/api/v1/teams/{team_id}` | Update team | `ApiResponse<Team>` |
| DELETE | `/api/v1/teams/{team_id}` | Delete team | `EmptyResponse` |
| GET | `/api/v1/departments` | List departments | `Paginated<Department>` |
| POST | `/api/v1/departments` | Create department | `ApiResponse<Department>` |
| PATCH | `/api/v1/departments/{department_id}` | Update department | `ApiResponse<Department>` |
| DELETE | `/api/v1/departments/{department_id}` | Delete department | `EmptyResponse` |
| GET | `/api/v1/roles` | List roles | `Paginated<Role>` |
| POST | `/api/v1/roles` | Create role | `ApiResponse<Role>` |
| GET | `/api/v1/roles/{role_id}` | Role details | `ApiResponse<Role>` |
| PATCH | `/api/v1/roles/{role_id}` | Update role | `ApiResponse<Role>` |
| DELETE | `/api/v1/roles/{role_id}` | Delete role | `EmptyResponse` |
| GET | `/api/v1/permissions` | List permissions | `Paginated<Permission>` |
| PUT | `/api/v1/roles/{role_id}/permissions` | Replace role permissions | `ApiResponse<Role>` |
| POST | `/api/v1/users/{user_id}/roles` | Assign role to user | `ApiResponse<User>` |
| DELETE | `/api/v1/users/{user_id}/roles/{role_id}` | Remove role from user | `ApiResponse<User>` |

## Contacts And Segmentation

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/contacts` | List contacts | `Paginated<Contact>` |
| POST | `/api/v1/contacts` | Create contact | `ApiResponse<Contact>` |
| GET | `/api/v1/contacts/{contact_id}` | Contact details | `ApiResponse<Contact>` |
| PATCH | `/api/v1/contacts/{contact_id}` | Update contact | `ApiResponse<Contact>` |
| DELETE | `/api/v1/contacts/{contact_id}` | Delete contact | `EmptyResponse` |
| POST | `/api/v1/contacts/import` | Import contacts from CSV | `JobResponse` |
| POST | `/api/v1/contacts/export` | Export contacts | `JobResponse` |
| GET | `/api/v1/contacts/imports/{job_id}` | Import job status | `ApiResponse<ImportJob>` |
| POST | `/api/v1/contacts/{contact_id}/merge` | Merge duplicate contacts | `ApiResponse<Contact>` |
| GET | `/api/v1/contacts/duplicates` | Duplicate contact candidates | `Paginated<DuplicateContactGroup>` |
| GET | `/api/v1/contacts/{contact_id}/timeline` | Contact activity timeline | `Paginated<Activity>` |
| GET | `/api/v1/contacts/{contact_id}/conversations` | Contact conversations | `Paginated<Conversation>` |
| GET | `/api/v1/tags` | List tags | `Paginated<Tag>` |
| POST | `/api/v1/tags` | Create tag | `ApiResponse<Tag>` |
| PATCH | `/api/v1/tags/{tag_id}` | Update tag | `ApiResponse<Tag>` |
| DELETE | `/api/v1/tags/{tag_id}` | Delete tag | `EmptyResponse` |
| GET | `/api/v1/contact-lists` | List contact lists | `Paginated<ContactList>` |
| POST | `/api/v1/contact-lists` | Create contact list | `ApiResponse<ContactList>` |
| PATCH | `/api/v1/contact-lists/{list_id}` | Update contact list | `ApiResponse<ContactList>` |
| DELETE | `/api/v1/contact-lists/{list_id}` | Delete contact list | `EmptyResponse` |
| GET | `/api/v1/contact-custom-fields` | List custom fields | `Paginated<CustomField>` |
| POST | `/api/v1/contact-custom-fields` | Create custom field | `ApiResponse<CustomField>` |
| PATCH | `/api/v1/contact-custom-fields/{field_id}` | Update custom field | `ApiResponse<CustomField>` |
| DELETE | `/api/v1/contact-custom-fields/{field_id}` | Delete custom field | `EmptyResponse` |

## Companies

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/companies` | List companies | `Paginated<Company>` |
| POST | `/api/v1/companies` | Create company | `ApiResponse<Company>` |
| GET | `/api/v1/companies/{company_id}` | Company profile | `ApiResponse<Company>` |
| PATCH | `/api/v1/companies/{company_id}` | Update company | `ApiResponse<Company>` |
| DELETE | `/api/v1/companies/{company_id}` | Delete company | `EmptyResponse` |
| GET | `/api/v1/companies/{company_id}/contacts` | Associated contacts | `Paginated<Contact>` |
| POST | `/api/v1/companies/{company_id}/contacts` | Associate contact | `ApiResponse<CompanyContact>` |
| DELETE | `/api/v1/companies/{company_id}/contacts/{contact_id}` | Remove association | `EmptyResponse` |
| GET | `/api/v1/companies/{company_id}/deals` | Company deals | `Paginated<Deal>` |
| GET | `/api/v1/companies/{company_id}/documents` | Company documents | `Paginated<Document>` |
| POST | `/api/v1/companies/{company_id}/documents` | Upload company document | `ApiResponse<Document>` |

## Deals, CRM, And Tasks

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/pipelines` | List pipelines | `Paginated<Pipeline>` |
| POST | `/api/v1/pipelines` | Create pipeline | `ApiResponse<Pipeline>` |
| GET | `/api/v1/pipelines/{pipeline_id}` | Pipeline details with stages | `ApiResponse<Pipeline>` |
| PATCH | `/api/v1/pipelines/{pipeline_id}` | Update pipeline | `ApiResponse<Pipeline>` |
| DELETE | `/api/v1/pipelines/{pipeline_id}` | Delete pipeline | `EmptyResponse` |
| POST | `/api/v1/pipelines/{pipeline_id}/stages` | Create stage | `ApiResponse<DealStage>` |
| PATCH | `/api/v1/pipelines/{pipeline_id}/stages/{stage_id}` | Update stage | `ApiResponse<DealStage>` |
| DELETE | `/api/v1/pipelines/{pipeline_id}/stages/{stage_id}` | Delete stage | `EmptyResponse` |
| POST | `/api/v1/pipelines/{pipeline_id}/stages/reorder` | Reorder stages | `ApiResponse<Pipeline>` |
| GET | `/api/v1/deals` | List deals | `Paginated<Deal>` |
| POST | `/api/v1/deals` | Create deal | `ApiResponse<Deal>` |
| GET | `/api/v1/deals/{deal_id}` | Deal details | `ApiResponse<Deal>` |
| PATCH | `/api/v1/deals/{deal_id}` | Update deal | `ApiResponse<Deal>` |
| DELETE | `/api/v1/deals/{deal_id}` | Delete deal | `EmptyResponse` |
| POST | `/api/v1/deals/{deal_id}/move` | Move deal to stage | `ApiResponse<Deal>` |
| GET | `/api/v1/deals/{deal_id}/timeline` | Deal timeline | `Paginated<Activity>` |
| GET | `/api/v1/deals/{deal_id}/documents` | Deal documents | `Paginated<Document>` |
| POST | `/api/v1/deals/{deal_id}/documents` | Upload deal document | `ApiResponse<Document>` |
| GET | `/api/v1/deals/forecast` | Sales forecast | `ApiResponse<SalesForecast>` |
| GET | `/api/v1/tasks` | List tasks | `Paginated<Task>` |
| POST | `/api/v1/tasks` | Create task | `ApiResponse<Task>` |
| GET | `/api/v1/tasks/{task_id}` | Task details | `ApiResponse<Task>` |
| PATCH | `/api/v1/tasks/{task_id}` | Update task | `ApiResponse<Task>` |
| DELETE | `/api/v1/tasks/{task_id}` | Delete task | `EmptyResponse` |
| POST | `/api/v1/tasks/{task_id}/complete` | Mark complete | `ApiResponse<Task>` |
| GET | `/api/v1/tasks/calendar` | Calendar task feed | `Paginated<CalendarEvent>` |

## Channels And WhatsApp

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/channels` | List connected channels | `Paginated<ChannelAccount>` |
| POST | `/api/v1/channels` | Create channel account | `ApiResponse<ChannelAccount>` |
| GET | `/api/v1/channels/{channel_id}` | Channel account details | `ApiResponse<ChannelAccount>` |
| PATCH | `/api/v1/channels/{channel_id}` | Update channel account | `ApiResponse<ChannelAccount>` |
| DELETE | `/api/v1/channels/{channel_id}` | Disconnect channel account | `EmptyResponse` |
| GET | `/api/v1/channels/{channel_id}/health` | Connection health | `ApiResponse<ChannelHealth>` |
| GET | `/api/v1/channels/{channel_id}/logs` | Channel API logs | `Paginated<ApiLog>` |
| GET | `/api/v1/channels/{channel_id}/webhook-logs` | Provider webhook logs | `Paginated<WebhookLog>` |
| POST | `/api/v1/channels/{channel_id}/test` | Send test message | `ApiResponse<Message>` |
| GET | `/api/v1/whatsapp/oauth/start` | Start WhatsApp OAuth | `ApiResponse<OAuthStart>` |
| GET | `/api/v1/whatsapp/oauth/callback` | WhatsApp OAuth callback | `ApiResponse<ChannelAccount>` |
| GET | `/api/v1/whatsapp/phone-numbers` | List WABA phone numbers | `Paginated<PhoneNumber>` |
| POST | `/api/v1/whatsapp/phone-numbers/{phone_number_id}/register` | Register phone number | `ApiResponse<PhoneNumber>` |
| GET | `/api/v1/whatsapp/media` | List media library | `Paginated<MediaAsset>` |
| POST | `/api/v1/whatsapp/media` | Upload media | `ApiResponse<MediaAsset>` |
| GET | `/api/v1/whatsapp/templates/sync` | Sync templates from Meta | `JobResponse` |
| GET | `/webhooks/whatsapp` | WhatsApp webhook challenge | Plain text challenge |
| POST | `/webhooks/whatsapp` | WhatsApp inbound webhook | `ApiResponse<WebhookAck>` |

## Conversations And Inbox

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/conversations` | List conversations | `Paginated<Conversation>` |
| POST | `/api/v1/conversations` | Start conversation | `ApiResponse<Conversation>` |
| GET | `/api/v1/conversations/{conversation_id}` | Conversation details | `ApiResponse<Conversation>` |
| PATCH | `/api/v1/conversations/{conversation_id}` | Update labels, priority, metadata | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/assign` | Assign to user/team | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/transfer` | Transfer conversation | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/close` | Close conversation | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/reopen` | Reopen conversation | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/merge` | Merge conversations | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/archive` | Archive conversation | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/pin` | Pin conversation | `ApiResponse<Conversation>` |
| DELETE | `/api/v1/conversations/{conversation_id}/pin` | Unpin conversation | `ApiResponse<Conversation>` |
| POST | `/api/v1/conversations/{conversation_id}/star` | Star conversation | `ApiResponse<Conversation>` |
| DELETE | `/api/v1/conversations/{conversation_id}/star` | Unstar conversation | `ApiResponse<Conversation>` |
| GET | `/api/v1/conversations/{conversation_id}/messages` | Message history | `Paginated<Message>` |
| POST | `/api/v1/conversations/{conversation_id}/messages` | Send message | `ApiResponse<Message>` |
| POST | `/api/v1/conversations/{conversation_id}/messages/{message_id}/read` | Mark message read | `ApiResponse<Message>` |
| DELETE | `/api/v1/conversations/{conversation_id}/messages/{message_id}` | Delete message | `EmptyResponse` |
| POST | `/api/v1/conversations/{conversation_id}/notes` | Add internal note | `ApiResponse<ConversationNote>` |
| GET | `/api/v1/conversations/{conversation_id}/notes` | List internal notes | `Paginated<ConversationNote>` |
| POST | `/api/v1/conversations/{conversation_id}/typing` | Broadcast typing status | `EmptyResponse` |
| GET | `/api/v1/conversations/search` | Full-text conversation search | `Paginated<ConversationSearchResult>` |
| GET | `/api/v1/inbox/summary` | Inbox counts by status/label | `ApiResponse<InboxSummary>` |
| GET | `/api/v1/inbox/quick-replies` | Quick replies | `Paginated<QuickReply>` |
| POST | `/api/v1/inbox/quick-replies` | Create quick reply | `ApiResponse<QuickReply>` |

## Templates

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/templates` | List templates | `Paginated<Template>` |
| POST | `/api/v1/templates` | Create template | `ApiResponse<Template>` |
| GET | `/api/v1/templates/{template_id}` | Template details | `ApiResponse<Template>` |
| PATCH | `/api/v1/templates/{template_id}` | Update template | `ApiResponse<Template>` |
| DELETE | `/api/v1/templates/{template_id}` | Delete template | `EmptyResponse` |
| POST | `/api/v1/templates/{template_id}/submit` | Submit for provider approval | `JobResponse` |
| GET | `/api/v1/templates/{template_id}/approval-status` | Approval status | `ApiResponse<TemplateApprovalStatus>` |
| POST | `/api/v1/templates/{template_id}/preview` | Render template preview | `ApiResponse<TemplatePreview>` |
| GET | `/api/v1/template-categories` | List template categories | `Paginated<TemplateCategory>` |

## Broadcasts

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/broadcasts` | List broadcasts | `Paginated<Broadcast>` |
| POST | `/api/v1/broadcasts` | Create broadcast | `ApiResponse<Broadcast>` |
| GET | `/api/v1/broadcasts/{broadcast_id}` | Broadcast details | `ApiResponse<Broadcast>` |
| PATCH | `/api/v1/broadcasts/{broadcast_id}` | Update draft broadcast | `ApiResponse<Broadcast>` |
| DELETE | `/api/v1/broadcasts/{broadcast_id}` | Delete broadcast | `EmptyResponse` |
| POST | `/api/v1/broadcasts/{broadcast_id}/schedule` | Schedule broadcast | `ApiResponse<Broadcast>` |
| POST | `/api/v1/broadcasts/{broadcast_id}/send` | Start broadcast now | `JobResponse` |
| POST | `/api/v1/broadcasts/{broadcast_id}/pause` | Pause broadcast | `ApiResponse<Broadcast>` |
| POST | `/api/v1/broadcasts/{broadcast_id}/resume` | Resume broadcast | `JobResponse` |
| POST | `/api/v1/broadcasts/{broadcast_id}/cancel` | Cancel broadcast | `ApiResponse<Broadcast>` |
| GET | `/api/v1/broadcasts/{broadcast_id}/recipients` | Broadcast recipients | `Paginated<BroadcastRecipient>` |
| GET | `/api/v1/broadcasts/{broadcast_id}/stats` | Delivery statistics | `ApiResponse<BroadcastStats>` |
| GET | `/api/v1/broadcasts/{broadcast_id}/failed` | Failed messages | `Paginated<BroadcastRecipient>` |
| POST | `/api/v1/broadcasts/{broadcast_id}/retry-failed` | Retry failed messages | `JobResponse` |

## Campaigns

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/campaigns` | List campaigns | `Paginated<Campaign>` |
| POST | `/api/v1/campaigns` | Create campaign | `ApiResponse<Campaign>` |
| GET | `/api/v1/campaigns/{campaign_id}` | Campaign details | `ApiResponse<Campaign>` |
| PATCH | `/api/v1/campaigns/{campaign_id}` | Update campaign | `ApiResponse<Campaign>` |
| DELETE | `/api/v1/campaigns/{campaign_id}` | Delete campaign | `EmptyResponse` |
| POST | `/api/v1/campaigns/{campaign_id}/schedule` | Schedule campaign | `ApiResponse<Campaign>` |
| POST | `/api/v1/campaigns/{campaign_id}/start` | Start campaign | `JobResponse` |
| POST | `/api/v1/campaigns/{campaign_id}/pause` | Pause campaign | `ApiResponse<Campaign>` |
| POST | `/api/v1/campaigns/{campaign_id}/resume` | Resume campaign | `JobResponse` |
| POST | `/api/v1/campaigns/{campaign_id}/cancel` | Cancel campaign | `ApiResponse<Campaign>` |
| GET | `/api/v1/campaigns/{campaign_id}/audience` | Campaign audience | `Paginated<Contact>` |
| POST | `/api/v1/campaigns/{campaign_id}/audience/estimate` | Estimate audience size | `ApiResponse<AudienceEstimate>` |
| GET | `/api/v1/campaigns/{campaign_id}/analytics` | Campaign analytics | `ApiResponse<CampaignAnalytics>` |
| GET | `/api/v1/campaigns/{campaign_id}/delivery-report` | Delivery report | `Paginated<CampaignDelivery>` |
| GET | `/api/v1/campaigns/{campaign_id}/click-report` | Click report | `Paginated<CampaignClick>` |

## Flow Builder And Automation

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/flows` | List flows | `Paginated<Flow>` |
| POST | `/api/v1/flows` | Create flow | `ApiResponse<Flow>` |
| GET | `/api/v1/flows/{flow_id}` | Flow details | `ApiResponse<Flow>` |
| PATCH | `/api/v1/flows/{flow_id}` | Update flow metadata | `ApiResponse<Flow>` |
| DELETE | `/api/v1/flows/{flow_id}` | Delete flow | `EmptyResponse` |
| PUT | `/api/v1/flows/{flow_id}/definition` | Save nodes and edges | `ApiResponse<Flow>` |
| POST | `/api/v1/flows/{flow_id}/publish` | Publish draft | `ApiResponse<Flow>` |
| POST | `/api/v1/flows/{flow_id}/activate` | Activate flow | `ApiResponse<Flow>` |
| POST | `/api/v1/flows/{flow_id}/deactivate` | Deactivate flow | `ApiResponse<Flow>` |
| POST | `/api/v1/flows/{flow_id}/duplicate` | Duplicate flow | `ApiResponse<Flow>` |
| GET | `/api/v1/flows/{flow_id}/versions` | Flow versions | `Paginated<FlowVersion>` |
| POST | `/api/v1/flows/{flow_id}/versions/{version_id}/restore` | Restore version | `ApiResponse<Flow>` |
| POST | `/api/v1/flows/{flow_id}/validate` | Validate flow graph | `ApiResponse<FlowValidationResult>` |
| POST | `/api/v1/flows/{flow_id}/test` | Test flow execution | `ApiResponse<FlowExecution>` |
| GET | `/api/v1/flows/{flow_id}/executions` | Execution history | `Paginated<FlowExecution>` |
| GET | `/api/v1/flows/{flow_id}/executions/{execution_id}` | Execution details | `ApiResponse<FlowExecution>` |
| GET | `/api/v1/flows/{flow_id}/logs` | Flow logs | `Paginated<FlowLog>` |
| GET | `/api/v1/flows/{flow_id}/analytics` | Flow analytics | `ApiResponse<FlowAnalytics>` |
| GET | `/api/v1/flow-templates` | Flow template library | `Paginated<FlowTemplate>` |
| POST | `/api/v1/flow-templates/{template_id}/use` | Create flow from template | `ApiResponse<Flow>` |
| GET | `/api/v1/automation/rules` | List automation rules | `Paginated<AutomationRule>` |
| POST | `/api/v1/automation/rules` | Create automation rule | `ApiResponse<AutomationRule>` |
| PATCH | `/api/v1/automation/rules/{rule_id}` | Update automation rule | `ApiResponse<AutomationRule>` |
| DELETE | `/api/v1/automation/rules/{rule_id}` | Delete automation rule | `EmptyResponse` |

## Chatbots

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/chatbots` | List bots | `Paginated<Chatbot>` |
| POST | `/api/v1/chatbots` | Create bot | `ApiResponse<Chatbot>` |
| GET | `/api/v1/chatbots/{bot_id}` | Bot details | `ApiResponse<Chatbot>` |
| PATCH | `/api/v1/chatbots/{bot_id}` | Update bot | `ApiResponse<Chatbot>` |
| DELETE | `/api/v1/chatbots/{bot_id}` | Delete bot | `EmptyResponse` |
| POST | `/api/v1/chatbots/{bot_id}/activate` | Activate bot | `ApiResponse<Chatbot>` |
| POST | `/api/v1/chatbots/{bot_id}/deactivate` | Deactivate bot | `ApiResponse<Chatbot>` |
| GET | `/api/v1/chatbots/{bot_id}/triggers` | List triggers | `Paginated<BotTrigger>` |
| POST | `/api/v1/chatbots/{bot_id}/triggers` | Create trigger | `ApiResponse<BotTrigger>` |
| PATCH | `/api/v1/chatbots/{bot_id}/triggers/{trigger_id}` | Update trigger | `ApiResponse<BotTrigger>` |
| DELETE | `/api/v1/chatbots/{bot_id}/triggers/{trigger_id}` | Delete trigger | `EmptyResponse` |
| GET | `/api/v1/chatbots/{bot_id}/knowledge` | Knowledge base entries | `Paginated<KnowledgeEntry>` |
| POST | `/api/v1/chatbots/{bot_id}/knowledge` | Create knowledge entry | `ApiResponse<KnowledgeEntry>` |
| GET | `/api/v1/chatbots/{bot_id}/sessions` | Bot conversation sessions | `Paginated<ChatbotSession>` |
| GET | `/api/v1/chatbots/{bot_id}/history` | Bot response history | `Paginated<ChatbotHistoryItem>` |
| POST | `/api/v1/chatbots/{bot_id}/test` | Test bot response | `ApiResponse<ChatbotTestResult>` |

## Reports And Analytics

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/reports/overview` | Overview dashboard metrics | `ApiResponse<OverviewReport>` |
| GET | `/api/v1/reports/agents` | Agent performance | `Paginated<AgentPerformanceReport>` |
| GET | `/api/v1/reports/response-times` | Response time analytics | `ApiResponse<ResponseTimeReport>` |
| GET | `/api/v1/reports/campaigns` | Campaign report | `Paginated<CampaignReportRow>` |
| GET | `/api/v1/reports/revenue` | Revenue report | `ApiResponse<RevenueReport>` |
| GET | `/api/v1/reports/contacts-growth` | Contact growth report | `ApiResponse<ContactGrowthReport>` |
| GET | `/api/v1/reports/messages` | Message volume report | `ApiResponse<MessageVolumeReport>` |
| POST | `/api/v1/reports/export` | Export report as CSV/PDF/Excel | `JobResponse` |
| GET | `/api/v1/reports/exports/{job_id}` | Export status and download URL | `ApiResponse<ExportJob>` |
| GET | `/api/v1/reports/schedules` | Scheduled reports | `Paginated<ScheduledReport>` |
| POST | `/api/v1/reports/schedules` | Create scheduled report | `ApiResponse<ScheduledReport>` |
| PATCH | `/api/v1/reports/schedules/{schedule_id}` | Update scheduled report | `ApiResponse<ScheduledReport>` |
| DELETE | `/api/v1/reports/schedules/{schedule_id}` | Delete scheduled report | `EmptyResponse` |
| GET | `/api/v1/analytics/events` | Analytics event stream | `Paginated<AnalyticsEvent>` |

## Billing

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/billing/plans` | List public/tenant plans | `Paginated<Plan>` |
| POST | `/api/v1/billing/plans` | Create plan | `ApiResponse<Plan>` |
| GET | `/api/v1/billing/plans/{plan_id}` | Plan details | `ApiResponse<Plan>` |
| PATCH | `/api/v1/billing/plans/{plan_id}` | Update plan | `ApiResponse<Plan>` |
| DELETE | `/api/v1/billing/plans/{plan_id}` | Deactivate plan | `EmptyResponse` |
| GET | `/api/v1/billing/subscription` | Current subscription | `ApiResponse<Subscription>` |
| POST | `/api/v1/billing/subscription` | Create subscription | `ApiResponse<Subscription>` |
| POST | `/api/v1/billing/subscription/upgrade` | Upgrade subscription | `ApiResponse<Subscription>` |
| POST | `/api/v1/billing/subscription/downgrade` | Downgrade subscription | `ApiResponse<Subscription>` |
| POST | `/api/v1/billing/subscription/cancel` | Cancel subscription | `ApiResponse<Subscription>` |
| GET | `/api/v1/billing/usage` | Usage and metering | `ApiResponse<UsageSummary>` |
| GET | `/api/v1/billing/invoices` | List invoices | `Paginated<Invoice>` |
| GET | `/api/v1/billing/invoices/{invoice_id}` | Invoice details | `ApiResponse<Invoice>` |
| GET | `/api/v1/billing/invoices/{invoice_id}/download` | Invoice PDF download URL | `ApiResponse<FileDownload>` |
| GET | `/api/v1/billing/transactions` | List transactions | `Paginated<Transaction>` |
| GET | `/api/v1/billing/payment-methods` | Payment methods | `Paginated<PaymentMethod>` |
| POST | `/api/v1/billing/payment-methods` | Add payment method | `ApiResponse<PaymentMethod>` |
| DELETE | `/api/v1/billing/payment-methods/{method_id}` | Remove payment method | `EmptyResponse` |
| POST | `/api/v1/billing/checkout` | Create Stripe/Razorpay checkout | `ApiResponse<CheckoutSession>` |
| POST | `/api/v1/billing/webhooks/stripe` | Stripe webhook | `ApiResponse<WebhookAck>` |
| POST | `/api/v1/billing/webhooks/razorpay` | Razorpay webhook | `ApiResponse<WebhookAck>` |
| GET | `/api/v1/billing/coupons` | List coupons | `Paginated<Coupon>` |
| POST | `/api/v1/billing/coupons` | Create coupon | `ApiResponse<Coupon>` |
| POST | `/api/v1/billing/coupons/validate` | Validate coupon | `ApiResponse<CouponValidation>` |

## Developer Platform And Webhooks

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/developer/api-keys` | List API keys | `Paginated<ApiKey>` |
| POST | `/api/v1/developer/api-keys` | Create API key | `ApiResponse<ApiKeyWithSecret>` |
| PATCH | `/api/v1/developer/api-keys/{key_id}` | Update API key | `ApiResponse<ApiKey>` |
| DELETE | `/api/v1/developer/api-keys/{key_id}` | Revoke API key | `EmptyResponse` |
| POST | `/api/v1/developer/api-keys/{key_id}/rotate` | Rotate API key secret | `ApiResponse<ApiKeyWithSecret>` |
| GET | `/api/v1/developer/api-logs` | API usage logs | `Paginated<ApiLog>` |
| GET | `/api/v1/developer/rate-limits` | Rate limit usage | `ApiResponse<RateLimitSummary>` |
| GET | `/api/v1/developer/webhooks` | List outgoing webhooks | `Paginated<WebhookEndpoint>` |
| POST | `/api/v1/developer/webhooks` | Create outgoing webhook | `ApiResponse<WebhookEndpoint>` |
| GET | `/api/v1/developer/webhooks/{webhook_id}` | Webhook details | `ApiResponse<WebhookEndpoint>` |
| PATCH | `/api/v1/developer/webhooks/{webhook_id}` | Update webhook | `ApiResponse<WebhookEndpoint>` |
| DELETE | `/api/v1/developer/webhooks/{webhook_id}` | Delete webhook | `EmptyResponse` |
| POST | `/api/v1/developer/webhooks/{webhook_id}/test` | Send test webhook | `ApiResponse<WebhookDelivery>` |
| GET | `/api/v1/developer/webhooks/{webhook_id}/deliveries` | Delivery logs | `Paginated<WebhookDelivery>` |
| POST | `/api/v1/developer/webhooks/{webhook_id}/deliveries/{delivery_id}/retry` | Retry delivery | `JobResponse` |
| GET | `/api/v1/developer/oauth-apps` | List OAuth apps | `Paginated<OAuthApp>` |
| POST | `/api/v1/developer/oauth-apps` | Create OAuth app | `ApiResponse<OAuthAppWithSecret>` |
| PATCH | `/api/v1/developer/oauth-apps/{app_id}` | Update OAuth app | `ApiResponse<OAuthApp>` |
| DELETE | `/api/v1/developer/oauth-apps/{app_id}` | Delete OAuth app | `EmptyResponse` |
| POST | `/api/v1/developer/oauth-apps/{app_id}/rotate-secret` | Rotate OAuth secret | `ApiResponse<OAuthAppWithSecret>` |
| GET | `/api/v1/developer/sdk` | SDK metadata and links | `ApiResponse<SdkCatalog>` |
| POST | `/api/v1/developer/playground/request` | Execute API playground request | `ApiResponse<PlaygroundResult>` |

## Public API For Customers

These APIs are authenticated by API key and intended for customer integrations.

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/public/contacts` | Public contact list | `Paginated<Contact>` |
| POST | `/api/v1/public/contacts` | Public create/update contact | `ApiResponse<Contact>` |
| GET | `/api/v1/public/conversations` | Public conversations | `Paginated<Conversation>` |
| POST | `/api/v1/public/messages` | Send message through API key | `ApiResponse<Message>` |
| GET | `/api/v1/public/messages/{message_id}` | Message status | `ApiResponse<Message>` |
| GET | `/api/v1/public/templates` | Approved templates | `Paginated<Template>` |
| POST | `/api/v1/public/webhooks/verify` | Verify webhook signature helper | `ApiResponse<WebhookVerification>` |

## Settings

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/settings` | All settings grouped by section | `ApiResponse<SettingsBundle>` |
| GET | `/api/v1/settings/profile` | Profile settings | `ApiResponse<ProfileSettings>` |
| PATCH | `/api/v1/settings/profile` | Update profile settings | `ApiResponse<ProfileSettings>` |
| GET | `/api/v1/settings/company` | Company settings | `ApiResponse<CompanySettings>` |
| PATCH | `/api/v1/settings/company` | Update company settings | `ApiResponse<CompanySettings>` |
| GET | `/api/v1/settings/branding` | Branding settings | `ApiResponse<TenantBranding>` |
| PATCH | `/api/v1/settings/branding` | Update branding settings | `ApiResponse<TenantBranding>` |
| GET | `/api/v1/settings/email` | Email settings | `ApiResponse<EmailSettings>` |
| PATCH | `/api/v1/settings/email` | Update email settings | `ApiResponse<EmailSettings>` |
| POST | `/api/v1/settings/email/test` | Send test email | `ApiResponse<TestResult>` |
| GET | `/api/v1/settings/storage` | Storage settings | `ApiResponse<StorageSettings>` |
| PATCH | `/api/v1/settings/storage` | Update storage settings | `ApiResponse<StorageSettings>` |
| POST | `/api/v1/settings/storage/test` | Test storage connection | `ApiResponse<TestResult>` |
| GET | `/api/v1/settings/security` | Security settings | `ApiResponse<SecuritySettings>` |
| PATCH | `/api/v1/settings/security` | Update security settings | `ApiResponse<SecuritySettings>` |
| GET | `/api/v1/settings/appearance` | Appearance settings | `ApiResponse<AppearanceSettings>` |
| PATCH | `/api/v1/settings/appearance` | Update appearance settings | `ApiResponse<AppearanceSettings>` |
| GET | `/api/v1/settings/localization` | Localization settings | `ApiResponse<LocalizationSettings>` |
| PATCH | `/api/v1/settings/localization` | Update localization settings | `ApiResponse<LocalizationSettings>` |
| GET | `/api/v1/settings/backups` | Backup settings and history | `ApiResponse<BackupSettings>` |
| POST | `/api/v1/settings/backups/run` | Run backup now | `JobResponse` |
| GET | `/api/v1/settings/integrations` | Third-party integrations | `Paginated<Integration>` |
| PATCH | `/api/v1/settings/integrations/{integration_id}` | Update integration | `ApiResponse<Integration>` |

## Files And Documents

| Method | Path | Purpose | Response |
|---|---|---|---|
| POST | `/api/v1/files` | Upload file | `ApiResponse<FileAsset>` |
| GET | `/api/v1/files/{file_id}` | File metadata | `ApiResponse<FileAsset>` |
| GET | `/api/v1/files/{file_id}/download` | Signed download URL | `ApiResponse<FileDownload>` |
| DELETE | `/api/v1/files/{file_id}` | Delete file | `EmptyResponse` |

## Jobs

| Method | Path | Purpose | Response |
|---|---|---|---|
| GET | `/api/v1/jobs` | List async jobs | `Paginated<Job>` |
| GET | `/api/v1/jobs/{job_id}` | Job status | `ApiResponse<Job>` |
| POST | `/api/v1/jobs/{job_id}/cancel` | Cancel job | `ApiResponse<Job>` |
| GET | `/api/v1/jobs/{job_id}/result` | Job result/download | `ApiResponse<JobResult>` |

## WebSocket Channels

WebSocket messages should use the same `request_id`, `event`, and `data`
convention as REST responses.

| Path | Purpose | Server Events |
|---|---|---|
| `/ws/v1/inbox` | Live inbox updates | `conversation.created`, `conversation.updated`, `message.created`, `message.status_updated`, `typing.started`, `typing.stopped` |
| `/ws/v1/conversations/{conversation_id}` | Single conversation stream | `message.created`, `message.updated`, `message.deleted`, `note.created`, `assignment.changed`, `presence.updated` |
| `/ws/v1/notifications` | In-app notifications | `notification.created`, `announcement.created`, `job.completed`, `job.failed` |
| `/ws/v1/broadcasts/{broadcast_id}` | Broadcast progress | `broadcast.progress`, `broadcast.completed`, `broadcast.failed` |
| `/ws/v1/campaigns/{campaign_id}` | Campaign progress | `campaign.progress`, `campaign.completed`, `campaign.failed` |
| `/ws/v1/flows/{flow_id}/debug` | Flow execution debug stream | `flow.node_started`, `flow.node_completed`, `flow.error`, `flow.completed` |

Example WebSocket event:

```json
{
  "event": "message.created",
  "data": "Message",
  "meta": {
    "request_id": "req_123",
    "timestamp": "2026-07-16T10:00:00Z"
  }
}
```

## Additional Response Object Names

The endpoint catalog references these objects. They should become Pydantic
schemas during backend implementation:

`Activity`, `ActivityLog`, `AdminDashboard`, `AgentPerformanceReport`,
`AnalyticsEvent`, `Announcement`, `ApiKey`, `ApiKeyWithSecret`, `ApiLog`,
`ApiStatus`, `Attachment`, `AudienceEstimate`, `AuditLog`, `AutomationRule`,
`BackupSettings`, `Broadcast`, `BroadcastRecipient`, `BroadcastStats`,
`CalendarEvent`, `CampaignAnalytics`, `CampaignClick`, `CampaignDelivery`,
`CampaignReportRow`, `ChannelAccount`, `ChannelHealth`, `Chatbot`,
`ChatbotHistoryItem`, `ChatbotSession`, `ChatbotTestResult`, `CheckoutSession`,
`Company`, `CompanyContact`, `CompanySettings`, `ContactGrowthReport`,
`ContactList`, `ContactMessage`, `Coupon`, `CouponValidation`, `CustomField`,
`Deal`, `DealStage`, `Department`, `Document`, `DuplicateContactGroup`,
`EmailSettings`, `ExportJob`, `FeatureFlag`, `FileAsset`, `FileDownload`,
`FlowAnalytics`, `FlowExecution`, `FlowLog`, `FlowTemplate`, `FlowValidationResult`,
`FlowVersion`, `HealthStatus`, `ImportJob`, `InboxSummary`, `Integration`,
`InvitePreview`, `Job`, `JobResult`, `KnowledgeEntry`, `LandingPageContent`,
`LocalizationSettings`, `MediaAsset`, `MessageVolumeReport`, `OAuthApp`,
`OAuthAppWithSecret`, `OAuthStart`, `OtpChallenge`, `OtpVerification`,
`OverviewReport`, `Partner`, `PaymentMethod`, `Permission`, `PhoneNumber`,
`Pipeline`, `Plan`, `PlaygroundResult`, `ProfileSettings`, `QueueSummary`,
`QuickReply`, `RateLimitSummary`, `ResponseTimeReport`, `RevenueReport`, `Role`,
`SalesForecast`, `ScheduledReport`, `SdkCatalog`, `SecuritySettings`,
`SettingsBundle`, `StorageSettings`, `Subscription`, `SupportTicket`,
`SystemHealth`, `Tag`, `Task`, `Team`, `TemplateApprovalStatus`,
`TemplateCategory`, `TemplatePreview`, `TestResult`, `Transaction`,
`TwoFactorSetup`, `TwoFactorStatus`, `UsageSummary`, `UserInvite`,
`UserPresence`, `UserSession`, `WebhookAck`, `WebhookDelivery`,
`WebhookEndpoint`, `WebhookLog`, `WebhookVerification`, `WorkerStatus`.

