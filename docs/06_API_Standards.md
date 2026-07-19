# API Standards

## Versioning

All APIs under `/api/v1`

## Documentation

Auto-generated via FastAPI:
- Swagger UI
- Redoc

## Design Rules

1. Every endpoint enforces RBAC permissions
2. All APIs are documented through OpenAPI
3. Controllers only validate requests and call services — no business logic in endpoints
4. RESTful conventions
5. Channel-agnostic — no channel-specific endpoint naming

## API Categories

### Internal REST API (`/api/v1/*`)
Standard CRUD + business logic endpoints authenticated via JWT.

### Public REST API (`/api/v1/public/*`)
For Developer Portal — authenticated via API Keys.

### Webhook Ingress (`/webhooks/{channel}/*`)
Provider callbacks from WhatsApp, Telegram, Instagram, etc. Normalized into internal events.

### Webhook Egress (`/webhooks/customer/*`)
Outgoing webhooks to customer-configured endpoints for message status, incoming messages, etc.

### WebSocket (`/ws/*`)
Real-time features: inbox, typing indicators, presence, notifications.

## API Standards

| Concern | Standard |
|---|---|
| Authentication | JWT (access + refresh) or API Key |
| Pagination | Cursor-based (`cursor`, `limit`) |
| Filtering | Query params (`?status=active&channel=whatsapp`) |
| Sorting | `?sort=-created_at` (prefix `-` for desc) |
| Errors | Consistent `{error, code, detail}` format |
| Rate Limiting | Per tenant + per API key |
| Versioning | URL prefix `/api/v1/` |

## Webhook Standards

- Retry with exponential backoff (3 attempts)
- Signature verification (HMAC-SHA256)
- Idempotency keys
- Delivery logs with status history
- Configurable endpoints per tenant

## Estimated API Count (~600 total)

| Module | Endpoints |
|---|---|
| Authentication | 15 |
| Organizations/Tenants | 20 |
| Users & Teams | 25 |
| RBAC | 20 |
| Channels | 30 |
| Contacts | 30 |
| CRM | 40 |
| Conversations | 25 |
| Messaging | 60 |
| Templates | 20 |
| Broadcast | 30 |
| Campaigns | 40 |
| Automation | 25 |
| Flow Builder | 50 |
| Chatbots | 35 |
| Analytics | 30 |
| Reports | 25 |
| Billing | 35 |
| Developer Portal | 30 |
| Webhooks | 15 |
| Settings | 30 |
| Admin | 40 |
| **Total** | **~600** |
