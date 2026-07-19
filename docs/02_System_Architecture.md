# System Architecture

## High-Level Architecture

```
                           Internet
                               │
                         Caddy Reverse Proxy
                               │
            ┌──────────────────┴──────────────────┐
            │                                     │
       Next.js Frontend                    FastAPI Backend
       (Admin / Partner /                      │
        Business / Developer                Service Layer
         Portals)                              │
            │                     ┌─────────────┼─────────────┐
            └──── REST + WS ─────┘             │             │
                                        ┌──────┴──────┐
                                        │  Event Bus  │
                                        │  (Redis Pub/Sub)
                                        └──────┬──────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          │                          │
             Core Services           Channel Adapters            Platform Services
                    │                          │                          │
   ┌───────────────┼───────────────┐  ┌────────┼────────┐  ┌────────────┼────────────┐
   │               │               │  │        │        │  │            │            │
PostgreSQL      Redis          Celery   WhatsApp  Telegram  RCS     Billing     Analytics
   │               │               │  │  Adapter   Adapter  Adapter   │            │
   │               │               │  │        │        │  │            │            │
   └───────────────┴───────────────┘  └────────┼────────┘  └────────────┴────────────┘
                                               │
                                    Meta / Telegram / Instagram APIs
                                               │
                                     Provider Webhooks (ingress)
```

## Architecture Style

**Modular Monolith** — organized as distinct modules within a single deployment, with clear boundaries and interfaces. Future migration to microservices is possible if scale demands it.

## Key Architectural Decisions

### 1. Channel Adapter Pattern

Instead of hardcoding per-channel logic, all channels implement a common interface:

```
Channel Adapter
├── WhatsApp Adapter (Cloud API)
├── Telegram Adapter (Bot API)
├── Instagram Adapter (Graph API)
├── Facebook Messenger Adapter (Graph API)
└── RCS Adapter (RBM API)
```

Each adapter handles:
- Authentication/provisioning
- Message send/receive
- Webhook ingress normalization
- Media handling
- Delivery status mapping

### 2. Event-Driven Messaging

All internal communication between modules flows through **Redis Pub/Sub** (the Event Bus):

- Message sent → `message.sent` event
- Message delivered → `message.delivered` event
- Campaign completed → `campaign.completed` event
- Webhook received → `webhook.received` event

This decouples producers from consumers and makes the system extensible.

### 3. Real-Time (WebSockets)

FastAPI native WebSocket support (via Redis Pub/Sub fan-out):

- Live chat/inbox
- Typing indicators
- Online/offline presence
- In-app notifications
- Campaign/broadcast progress
- Agent assignment events

### 4. Queue System (Celery + Redis)

- Async message sending with retries
- Broadcast/campaign processing
- Webhook delivery to customer endpoints
- Scheduled tasks
- Email notifications
- Report generation

### 5. Multi-Tenancy

Row-level tenant isolation (tenant_id on every table):
- Partner → multiple Tenants
- Tenant → multiple Users
- Complete data isolation
- Per-tenant branding/themes
- Per-tenant storage limits and usage tracking

## Data Layer

| Component | Purpose |
|-----------|---------|
| PostgreSQL | Primary database — all relational data |
| Redis | Caching, session store, event bus, Celery broker, rate limiting |
| Celery | Async task queue |
| MinIO / S3 | File/attachment storage |
| PostgreSQL FTS | Full-text search (no ElasticSearch) |

## API Layer

- **REST API** — `/api/v1/*` with auto-generated Swagger/Redoc
- **WebSocket** — `/ws/*` for real-time features
- **Webhook Ingress** — `/webhooks/{channel}/*` for provider callbacks
- **Webhook Egress** — Customer-configured webhooks for events

## Security

- JWT-based authentication (access + refresh tokens)
- OAuth 2.0 for Developer Portal
- API Key authentication for programmatic access
- Rate limiting (per tenant, per API key)
- CORS configuration
- Input validation via Pydantic
- Audit logging for all mutations

## Monitoring & Observability

| Tool | Purpose |
|------|---------|
| Prometheus | Metrics collection |
| Grafana | Dashboards and visualization |
| Sentry | Error tracking |
| Loguru | Centralized logging |
| Celery Flower | Task queue monitoring |

## Deployment

- **Development:** Docker Compose
- **Production:** Docker Compose or Kubernetes
- **Reverse Proxy:** Caddy (automatic HTTPS, SSL termination, static files, compression)
- **CI/CD:** GitHub Actions (lint, test, build, deploy)
