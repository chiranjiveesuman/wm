# Server Architecture — Production Deployment (500 CCU)

## 1. Design Philosophy

This document defines the server architecture for **WhatsCRM** targeting **500 concurrent users** initial production, with a **5–10 year architecture runway** to support growth to 50,000+ concurrent users without a rewrite.

**Architectural Decision Records (ADRs)** for each locked-in choice live in `docs/adr/`. Each ADR documents the context, decision, alternatives considered, and consequences. When a future engineer asks "Why PostgreSQL and not MySQL?" or "Why not RabbitMQ?", the ADR provides the answer without disturbing the team.

### Locked-In Decisions

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Architecture | **Modular Monolith** | Do not move to microservices until scale demands it (see Stage 4). Clear module boundaries with strict interfaces. |
| Backend Framework | **FastAPI** | Async-first, auto OpenAPI, Pydantic validation, Python ecosystem. |
| Frontend | **Next.js 15** | SSR, App Router, TypeScript, React Server Components. |
| ORM | **SQLAlchemy 2** (async) | Mature, well-understood, Alembic migrations. |
| Database | **PostgreSQL 17** | Rich indexing (GIN, GiST, FTS), JSONB, CTEs, MVCC, superior to MySQL for this workload. |
| Cache & Session | **Redis 7** | Cache, sessions, presence, rate limits, pub/sub. |
| Event Queue | **Redis Streams via EventBus abstraction** | Reliable event queue with consumer groups, ack semantics, and replays. Business code depends on `EventBus` interface only — never Redis directly. `RedisBus` implements it today; `NatsBus` can replace it later without touching application code. |
| Background Jobs | **Dramatiq** (or Arq) | Lighter than Celery, Redis-native, built-in retries, middleware hooks. No dependency on RabbitMQ. |
| Scheduler | **APScheduler** (in-process) | Runs inside FastAPI for campaign schedules, retry jobs, cleanup, analytics aggregation. No separate scheduler container needed at this scale. Dramatiq Scheduler is not used. |
| Real-Time | **FastAPI WebSockets + Redis Pub/Sub** | Fan-out via Redis. Lightweight at this scale. |
| File Storage | **MinIO via StorageService abstraction** | Business code depends on `StorageService` interface only. `MinIOStorage` implements it today; `S3Storage`, `AzureBlobStorage` can be swapped in without touching application code. |
| Reverse Proxy | **Caddy** | Automatic TLS (Let's Encrypt), HTTP/3, rate limiting, API Gateway routing. |
| Containerization | **Docker Compose** | No Kubernetes initially. Single `docker-compose.yml` with health checks. |
| Deployment | **Single VPS** | Vertical scale first. Horizontal split only when 2,000 CCU is exceeded. |
| Search | **PostgreSQL Full-Text Search** | Sufficient for 10K+ users. Migrate to OpenSearch only if search becomes a bottleneck. |
| Event Bus | **Redis Pub/Sub via EventBus abstraction** | Real-time fan-out abstracted behind `EventBus` interface. Today: `RedisBus`. Future: `NatsBus`. Business code never knows which transport is in use. |
| Channel Adapters | **Pluggable framework** | Every channel (WhatsApp, Telegram, Instagram, RCS, Email, SMS, Voice) implements `BaseChannelAdapter`. New channels are pip-installable modules. |

## 2. Infrastructure Topology

```
                                        Internet
                                            │
                                  Cloudflare (Optional)
                                   DDoS + CDN + WAF + SSL
                                            │
                                            ▼
                              ┌────────────────────────┐
                              │        Caddy           │
                              │  Reverse Proxy/Gateway  │
                              │  ─ rate limiting       │
                              │  ─ TLS termination     │
                              │  ─ API routing         │
                              │  ─ static cache        │
                              └──────────┬────────────┘
                                         │
                 ┌───────────────────────┼────────────────────────┐
                 │                       │                        │
                 ▼                       ▼                        ▼
          Next.js Frontend        FastAPI Backend          Webhook Gateway
         (SSR + Admin UI)        (Business APIs + WS)    (Provider Ingress)
         :3000                    :8000                   :8001
                 │                       │                        │
                 └───────────────────────┼────────────────────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │    Service Layer     │
                               │  (Domain Boundaries) │
                               │                      │
                               │  Platform            │
                               │   ├─ Auth & MFA      │
                               │   ├─ RBAC            │
                               │   ├─ Tenant Engine   │
                               │   └─ Audit           │
                               │                      │
                               │  Messaging           │
                               │   ├─ Conversation    │
                               │   ├─ Messaging Eng.  │
                               │   ├─ Template Eng.   │
                               │   ├─ Channel Adapters│
                               │   └─ Provider SDK    │
                               │                      │
                               │  CRM                 │
                               │   ├─ Contacts        │
                               │   ├─ Deals           │
                               │   └─ Companies       │
                               │                      │
                               │  Automation          │
                               │   ├─ Flow Builder    │
                               │   ├─ Chatbot Engine  │
                               │   ├─ Campaign Eng.   │
                               │   ├─ Broadcast Eng.  │
                               │   └─ AI Service      │
                               │                      │
                               │  Developer           │
                               │   ├─ Developer APIs  │
                               │   ├─ Webhooks        │
                               │   └─ White-Label     │
                               │                      │
                               │  Analytics           │
                               │   ├─ Reporting       │
                               │   └─ Search          │
                               │                      │
                               │  Billing             │
                               │                      │
                               │  Infrastructure      │
                               │   ├─ Notification    │
                               │   │  Dispatcher      │
                               │   │  ├─ Email        │
                               │   │  ├─ Push         │
                               │   │  ├─ SMS          │
                               │   │  ├─ In-App       │
                               │   │  └─ Webhook      │
                               │   ├─ EventBus        │
                               │   └─ StorageService  │
                              └──────────────────────┘
                                         │
                ┌────────────────────────┼────────────────────────┐
                │                        │                        │
                ▼                        ▼                        ▼
          PostgreSQL 17             Redis 7                Background Workers
          (Primary DB)         (Cache / Streams /        (Dramatiq / Arq)
                                PubSub / Sessions        ─ broadcast
                                / Rate Limits)           ─ campaign
                                                         ─ webhook egress
                                                         ─ report gen
                                                         ─ analytics agg)
                │                        │
                └────────────────────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                              │ Channel Adapter      │
                              │ Framework            │
                              │                      │
                              │  WhatsApp │ Telegram │
                              │  Instagram │ Messenger│
                              │  RCS │ Email │ SMS   │
                              │  Voice (future)      │
                              └──────────────────────┘
                                         │
                                         ▼
                              ┌──────────────────────┐
                               │  Provider Integration │
                               │  Layer               │
                              │                      │
                              │  Meta Cloud API      │
                              │  Telegram Bot API    │
                              │  Google RCS          │
                              │  Twilio              │
                              │  MessageBird         │
                              │  Gupshup             │
                              │  Sinch               │
                              │  Infobip             │
                              └──────────────────────┘
```

## 3. Storage Layer

```
                    PostgreSQL 17
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
  Users              Conversations        Contacts
  Tenants            Messages             CRM
  Roles              Attachments          Leads / Deals
  Permissions        Templates            Pipelines
  Subscriptions      Campaigns            Tasks
  Billing            Broadcasts           Notes
  Audit Logs         Automation           Activities
  Feature Flags      Flow Definitions     Companies
  API Keys           Webhook Config       Settings

────────────────────────────────────────────────────

                    Redis 7
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
  Cache              Sessions             Rate Limits
  (5m–1h TTL)        (JWT blacklist)      (per-IP, per-tenant)

    │                    │                    │
  Presence            Streams              Pub/Sub
  (heartbeat TTL)     (event queue)        (real-time fan-out)

────────────────────────────────────────────────────

                    MinIO
                         │
    ┌────────────────────┼────────────────────┐
    │                    │                    │
  Attachments         Media               Reports
  Images              Voice Notes         Exports
  Documents           Uploads             CSVs

────────────────────────────────────────────────────

                    Future — OpenSearch
                         │
    ┌────────────────────┴────────────────────┐
    │                                         │
  Full-Text Message Search                  Logs
  Contact Search                            (if Loki retention is insufficient)
```

## 4. Server Sizing — Single Node (Stage 1)

### 4.1 Recommended Spec

| Component | Specification | Rationale |
|-----------|--------------|-----------|
| CPU | **8 vCPU** (modern x86_64) | 4 for backend API + WS, 2 for Dramatiq workers, 2 for DB + system |
| RAM | **32 GB** | See budget below |
| SSD | **300 GB NVMe** | OS (~20 GB) + PostgreSQL (~80 GB) + container images + headroom |
| Object Storage | **500 GB MinIO volume** | Attachments, media, exports, backups |
| Network | **1 Gbps** | Sufficient for 500 CCU + webhook ingress/egress |
| OS | **Ubuntu 24.04 LTS** | Long-term support, Docker-native kernel |

### 4.2 Memory Budget

| Service | Allocation | Notes |
|---------|-----------|-------|
| PostgreSQL 17 (shared_buffers) | 8 GB | 25% of total RAM; effective_cache_size = 16 GB |
| Redis 7 | 2 GB | Cache + Streams + Pub/Sub + Sessions + Rate Limits |
| FastAPI (4 uvicorn workers) | 4 GB | ~1 GB per worker |
| Dramatiq Workers (4 processes) | 4 GB | ~1 GB per process |
| Webhook Gateway (2 workers) | 1 GB | Separate from API traffic |
| Next.js (standalone) | 512 MB | SSR output |
| MinIO | 1 GB | Memory-mapped file I/O |
| Caddy | 128 MB | Reverse proxy + TLS + Gateway routing |
| OS + Docker overhead | 2 GB | Kernel, Docker daemon, logging, monitoring agents |
| Headroom | 9 GB | Burst handling, cache growth, backup snapshots, connection spikes |
| **Total** | **~32 GB** | |

## 5. Container Topology — 15 Services

```
caddy          — Reverse proxy, API gateway, TLS termination
frontend       — Next.js SSR (standalone output)
backend-api    — FastAPI (business APIs + WebSocket, includes APScheduler)
webhook-api    — FastAPI (provider webhook ingress only, separate scaling)
postgres       — PostgreSQL 17
redis          — Redis 7 (cache + streams + pub/sub + sessions + rate limits)
worker         — Dramatiq worker (broadcast, campaign, webhook egress)
minio          — S3-compatible object storage
prometheus     — Metrics collection (includes Dramatiq metrics via prometheus middleware)
grafana        — Dashboards (replaces Flower for worker monitoring)
loki           — Log aggregation
promtail       — Log shipping
mailpit        — Email capture (development only; remove in production)
```

No Kubernetes. No RabbitMQ. No Kafka. No ElasticSearch. No NATS initially.

### 5.1 Service Startup Order

```
1. postgres     (must accept connections first)
2. redis        (needed by backend + Dramatiq + cache)
3. minio        (needed for file operations)
4. backend-api  (runs Alembic migrations + starts APScheduler on startup)
5. webhook-api  (starts after backend migrations complete)
6. worker       (starts after backend is healthy)
7. frontend     (starts after backend health check passes)
8. caddy        (starts last — once FE + BE + WH are healthy)
9. monitoring   (independent — can start anytime)
```

## 6. Service Configuration

### 6.1 Caddy — API Gateway

Every request passes through this pipeline at the gateway:

```
Authentication  →  Rate Limit  →  Tenant Resolution  →  Request ID  →  Backend
```

The `X-Request-ID` header is injected for distributed tracing — every log line, error report, and downstream call carries this ID.

```
whatscrm.example.com {
    tls admin@example.com

    # ── Global Rate Limiting ──
    rate_limit {
        zone dynamic {
            key {remote_host}
            events 100
            window 1m
        }
    }

    # ── Request ID — injected on every request ──
    request_id {
        length 16
    }

    # ── API Routing ──
    handle_path /api/v1/* {
        rate_limit {
            zone api_tenant {
                key {http.request.header.X-Tenant-ID}
                events 1000
                window 1m
            }
        }
        reverse_proxy backend-api:8000 {
            header_up X-Request-ID {http.request.header.X-Request-ID}
        }
    }

    handle_path /api/auth/* {
        reverse_proxy backend-api:8000 {
            header_up X-Request-ID {http.request.header.X-Request-ID}
        }
    }

    # ── Health endpoints ──
    handle_path /health {
        reverse_proxy backend-api:8000
    }
    handle_path /ready {
        reverse_proxy backend-api:8000
    }
    handle_path /live {
        respond 200 { "status": "alive" }
    }

    # ── Webhook Ingress (separate backend, no rate limit) ──
    handle_path /webhooks/* {
        reverse_proxy webhook-api:8001 {
            header_up X-Request-ID {http.request.header.X-Request-ID}
        }
    }

    # ── WebSocket ──
    handle_path /ws/* {
        reverse_proxy backend-api:8000
    }

    # ── Frontend Static + SSR ──
    handle_path /_next/* {
        reverse_proxy frontend:3000
    }

    handle_path /static/* {
        root * /var/www/static
        file_server
    }

    # ── Monitoring (internal subdomain) ──
    handle_path /monitor/* {
        basicauth {
            admin $2a$...
        }
        reverse_proxy grafana:3001
    }

    # ── Default: SPA fallback ──
    handle {
        reverse_proxy frontend:3000
    }

    header {
        X-Content-Type-Options "nosniff"
        X-Frame-Options "DENY"
        Referrer-Policy "strict-origin-when-cross-origin"
        Permissions-Policy "camera=(), microphone=(), geolocation=()"
    }
}
```

### 6.2 FastAPI Backend — Business APIs + WebSocket

```
gunicorn app.main:app \
    --worker-class uvicorn.workers.UvicornWorker \
    --workers 4 \
    --bind 0.0.0.0:8000 \
    --timeout 120 \
    --keep-alive 30 \
    --max-requests 10000 \
    --max-requests-jitter 2000 \
    --worker-connections 1000
```

**SQLAlchemy Connection Pool:**
- Pool size: 20 (5 per worker × 4 workers)
- Max overflow: 10
- Pool timeout: 30s
- Pool recycle: 300s

### 6.3 Webhook Gateway — Separate Service

A dedicated FastAPI instance running on `:8001` that only handles provider webhook ingress. This isolation ensures:

- Webhook storms never starve the business API of resources
- Webhook gateway can scale independently (different worker count, different timeouts)
- Webhook auth logic (HMAC verification, IP allowlisting) is isolated
- If a provider webhook causes a crash, business APIs are unaffected

Every webhook passes through a normalization pipeline before reaching business logic:

```
Webhook Gateway
    │
    ▼
Authenticate (verify HMAC signature, check IP allowlist)
    │
    ▼
Normalize (transform provider payload to internal event types)
    │
    ├── NormalizedMessageEvent
    ├── NormalizedStatusEvent
    └── NormalizedMediaEvent
    │
    ▼
EventBus (enqueue to stream:webhooks)
    │
    ▼
Dramatiq Worker (process, dispatch to conversation service)
```

```python
# webhook/normalizer.py
class WebhookNormalizer:
    """Every provider payload is transformed to a normalized internal event."""

    NORMALIZERS: dict[str, type[Normalizer]] = {
        "whatsapp": WhatsAppNormalizer,
        "telegram": TelegramNormalizer,
        "instagram": InstagramNormalizer,
    }

    async def normalize(self, channel: str, provider: str, payload: dict) -> NormalizedEvent:
        normalizer = self.NORMALIZERS[channel](provider)
        return await normalizer.normalize(payload)

# webhook/normalizers/whatsapp.py
class WhatsAppNormalizer(Normalizer):
    async def normalize(self, payload: dict) -> NormalizedMessageEvent:
        entry = payload["entry"][0]["changes"][0]["value"]
        return NormalizedMessageEvent(
            provider_message_id=entry["messages"][0]["id"],
            channel="whatsapp",
            from_number=entry["messages"][0]["from"],
            content=entry["messages"][0]["text"]["body"],
            timestamp=entry["messages"][0]["timestamp"],
        )
```

```
gunicorn webhook.main:app \
    --worker-class uvicorn.workers.UvicornWorker \
    --workers 2 \
    --bind 0.0.0.0:8001 \
    --timeout 30 \
    --keep-alive 10 \
    --max-requests 50000
```

### 6.4 PostgreSQL 17

```ini
# postgresql.conf — 8 vCPU / 32 GB RAM
shared_buffers = 8GB
effective_cache_size = 24GB
work_mem = 64MB
maintenance_work_mem = 1GB

# Write-Ahead Log
wal_level = replica
max_wal_size = 4GB
min_wal_size = 1GB
wal_buffers = 64MB

# Connections
max_connections = 150
superuser_reserved_connections = 5

# Query Optimizer
random_page_cost = 1.1
effective_io_concurrency = 200

# Autovacuum
autovacuum_max_workers = 4
autovacuum_naptime = 30s
autovacuum_vacuum_scale_factor = 0.01
autovacuum_analyze_scale_factor = 0.005

# Full-Text Search
default_text_search_config = 'pg_catalog.english'
```

**Future — PgBouncer:** When the backend scales beyond 8 workers (Stage 2+), add PgBouncer as a connection pool proxy in front of PostgreSQL. This prevents connection churn from many FastAPI workers against the database.

```yaml
services:
  pgbouncer:
    image: edoburu/pgbouncer:latest
    environment:
      DATABASE_URL: postgres://${POSTGRES_USER}:${POSTGRES_PASSWORD}@postgres:5432/${POSTGRES_DB}
      POOL_MODE: transaction
      DEFAULT_POOL_SIZE: 50
      MAX_CLIENT_CONN: 200
```

**Key Indexes** (targeting inbox + search):

```sql
-- Inbox queries (most frequent)
CREATE INDEX CONCURRENTLY idx_conversations_tenant_assignee_status
    ON conversations (tenant_id, assignee_id, status, updated_at DESC);

-- Message history (cursor pagination)
CREATE INDEX CONCURRENTLY idx_messages_conversation_created
    ON messages (conversation_id, created_at DESC);

-- Contact search (FTS + phone)
CREATE INDEX CONCURRENTLY idx_contacts_tenant_name_phone
    ON contacts (tenant_id, name, phone);

CREATE INDEX CONCURRENTLY idx_contacts_fts
    ON contacts USING GIN (to_tsvector('english', name || ' ' || COALESCE(email, '')));
```

**Backup Strategy:**

| Type | Schedule | Retention | Method |
|------|----------|-----------|--------|
| Full | Daily (02:00 UTC) | 30 days | `pg_dump --format=custom --compress=9` to MinIO |
| WAL | Continuous | 7 days | `pg_receivewal` to MinIO (streaming) |
| Point-in-time | On demand | WAL retained 7 days | `pg_restore --recovery-target-time` |

### 6.5 Redis 7

Redis uses **a single database with namespaced key prefixes**. Logical DBs (db0–db5) are avoided — they are incompatible with Redis Cluster, complicate managed Redis migrations, and provide no benefit over structured key names.

```ini
maxmemory 2gb
maxmemory-policy allkeys-lru
save 900 1
save 300 10
save 60 10000
```

**Key namespaces:**

| Prefix | Purpose | Memory | TTL | Data Structure |
|--------|---------|--------|-----|----------------|
| `cache:` | Dashboard, templates, contacts, settings | 800 MB | 5m–1h | String GET/SET |
| `stream:` | Dramatiq event queues (consumer groups) | 400 MB | Ephemeral | Redis Streams |
| `session:` | JWT blacklist, refresh token index | 200 MB | 24h | String SET |
| `ratelimit:` | Per-IP, per-tenant, per-API-key counters | 100 MB | 1m–1h | String INCR + EXPIRE |
| `presence:` | WebSocket presence heartbeats | 100 MB | 5m | Hash (userId → timestamp) |
| `pubsub:` | Real-time fan-out (inbox, notifications) | 100 MB | Ephemeral | Pub/Sub channels |

```python
# redis/client.py
redis_client = redis.Redis(host=settings.REDIS_HOST, db=0)
```

Key naming convention: `{namespace}:{tenant_id}:{resource}:{id}` — e.g. `cache:42:dashboard:summary`.

This approach works identically with single-node Redis, managed Redis (Upstash, ElastiCache), and Redis Cluster — no migration needed when scaling.

### 6.6 Dramatiq Workers

Dramatiq is chosen over Celery for the current team size and simplicity needs:

- Built-in Redis Streams support (no broker config needed)
- Lighter memory footprint
- Built-in middleware for retries, rate limits, and pipeline
- No dependency on RabbitMQ

**Note on Celery vs Dramatiq:** Both are valid. Dramatiq offers a cleaner developer experience and lower overhead — ideal for a small team. Celery offers a larger ecosystem, more industry operational knowledge, and broader support for complex workflows — valuable as the engineering organization grows. If the team later prefers Celery, swapping requires changing only the broker initialization and task decorators (both use Redis Streams). No architectural coupling prevents this migration.

**Scheduling is handled by APScheduler** (not Dramatiq Scheduler). APScheduler runs in-process inside the FastAPI backend process. At 500 CCU, the number of scheduled jobs is small (campaign launches, retry windows, cleanup, analytics aggregation) and does not warrant a separate scheduler container or a Celery Beat equivalent.

```python
# apscheduler_setup.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger

scheduler = AsyncIOScheduler()

# Campaign launch check — every 30 seconds
scheduler.add_job(check_pending_campaigns, "interval", seconds=30)

# Daily cleanup — 03:00 UTC
scheduler.add_job(cleanup_expired_sessions, CronTrigger(hour=3, timezone="UTC"))

# Analytics aggregation — every 5 minutes
scheduler.add_job(aggregate_analytics, "interval", minutes=5)

# Start on app startup
scheduler.start()
```

```python
# dramatiq_broker.py
import dramatiq
from dramatiq.brokers.redis import RedisBroker

redis_broker = RedisBroker(url="redis://redis:6379/0")  # single Redis DB
dramatiq.set_broker(redis_broker)
```

**Metrics:** Dramatiq exposes Prometheus metrics via `dramatiq-prometheus` middleware. Worker queue depth, message age, and processing times are visible in Grafana — no Flower container needed.

```python
from dramatiq.middleware.prometheus import PrometheusMiddleware

dramatiq.set_middleware(
    PrometheusMiddleware(registry=prometheus_registry)
)
```

```bash
# Worker container (single, no separate scheduler)
docker run whatscrm/backend dramatiq app.workers \
    --processes 4 \
    --threads 8 \
    --queues default,broadcast,campaign,webhooks
```

**Task Routing:**

| Queue | Purpose | Workers | Priority |
|-------|---------|---------|----------|
| `default` | General async tasks | 4 | Normal |
| `broadcast` | Bulk message sending (batch size 500) | 2 | Low |
| `campaign` | Campaign processing | 2 | Low |
| `webhooks` | Customer webhook egress (retry with backoff) | 2 | High |

**Task Retry Policy:**

| Task Type | Max Retries | Backoff | Deadline |
|-----------|-------------|---------|----------|
| Message send (provider) | 3 | Exponential (10s, 30s, 90s) | 60s |
| Webhook dispatch | 5 | Exponential (5s, 15s, 45s, 2m, 5m) | 30s |
| Report generation | 2 | Linear (60s, 120s) | 5m |
| Analytics aggregation | 0 (next APScheduler cycle) | — | 10m |

### 6.7 Next.js Frontend

```bash
node server.js
```

- **Mode:** Standalone output (zero `node_modules` at runtime)
- **Heap:** 512 MB
- **Compression:** Caddy handles gzip/brotli at proxy layer
- **Static cache:** `Cache-Control: public, max-age=31536000, immutable` for `/_next/static/*`
- **API routes:** Only for SSR middleware (auth check, redirects); all data APIs go through FastAPI

### 6.8 Channel Adapter Framework

Every channel implements a common interface, making adapters pluggable:

```python
class BaseChannelAdapter(ABC):
    @abstractmethod
    async def send_message(self, message: Message) -> SendResult: ...
    @abstractmethod
    async def receive_webhook(self, payload: dict) -> NormalizedEvent: ...
    @abstractmethod
    async def get_delivery_status(self, message_id: str) -> DeliveryStatus: ...
    @abstractmethod
    async def verify_webhook(self, request: Request) -> bool: ...
    @property
    @abstractmethod
    def channel_type(self) -> str: ...
    @property
    @abstractmethod
    def provider(self) -> str: ...
```

New channels are registered at startup:

```python
# channels/registry.py
CHANNEL_REGISTRY: dict[str, type[BaseChannelAdapter]] = {}

def register_channel(adapter_class: type[BaseChannelAdapter]):
    instance = adapter_class()
    CHANNEL_REGISTRY[instance.channel_type] = adapter_class

# On app startup:
register_channel(WhatsAppAdapter)
register_channel(TelegramAdapter)
register_channel(InstagramAdapter)
# ... new channels are pip-installable packages that call register_channel()
```

At 500 CCU, all channel adapters run in-process. For high-throughput channels (WhatsApp), adapters can be moved to separate worker processes via Dramatiq without changing code — the adapter interface remains identical.

### 6.9 Provider Integration Layer

Each adapter is further decomposed to isolate HTTP concerns:

```
WhatsAppAdapter                (business logic: normalize inbound, format outbound)
    ↓
MetaClient                    (provider-specific auth, retry, rate limiting)
    ↓
HTTP Client (httpx / aiohttp) (generic: connection pool, timeouts, TLS)
    ↓
Meta Cloud API                (provider endpoint)
```

The adapter knows about conversations and messages. The client knows about authentication and retry. The HTTP layer knows about sockets and TLS.

```python
# channels/base.py
class BaseChannelAdapter(ABC):
    @abstractmethod
    async def send_message(self, message: Message) -> SendResult: ...

# channels/whatsapp/adapter.py
class WhatsAppAdapter(BaseChannelAdapter):
    def __init__(self):
        self.client = MetaClient(api_version="v18.0")

    async def send_message(self, message: Message) -> SendResult:
        resp = await self.client.send_text(
            to=message.contact.phone,
            body=message.content,
        )
        return SendResult(provider_message_id=resp["messages"][0]["id"])

# channels/whatsapp/client.py
class MetaClient:
    def __init__(self, api_version: str):
        self.http = httpx.AsyncClient(base_url=f"https://graph.facebook.com/{api_version}")

    async def send_text(self, to: str, body: str) -> dict:
        return await self.http.post(...)
```

### 6.10 Request Context

Every request carries contextual metadata that follows it through the entire call chain. Instead of passing `tenant_id`, `user_id`, `roles`, `trace_id`, `locale`, and `timezone` as separate parameters everywhere, a `RequestContext` object is available via FastAPI dependency injection.

```python
# core/context.py
@dataclass
class RequestContext:
    tenant_id: str
    user_id: str
    roles: list[str]
    trace_id: str
    locale: str = "en"
    timezone: str = "UTC"
    ip_address: str = ""
    user_agent: str = ""

    def is_admin(self) -> bool:
        return "admin" in self.roles

# middleware/context.py
from fastapi import Request, Depends

async def resolve_context(request: Request) -> RequestContext:
    return RequestContext(
        tenant_id=request.headers.get("X-Tenant-ID", ""),
        user_id=request.state.user_id,
        roles=request.state.roles,
        trace_id=request.headers.get("X-Request-ID", str(uuid4())),
        locale=request.headers.get("Accept-Language", "en")[:2],
        timezone=request.headers.get("X-Timezone", "UTC"),
        ip_address=request.client.host,
        user_agent=request.headers.get("User-Agent", ""),
    )

# Usage in any endpoint:
@router.get("/conversations")
async def list_conversations(ctx: RequestContext = Depends(resolve_context)):
    return await conversation_service.list_by_tenant(ctx.tenant_id, ctx.user_id)
```

All services receive `RequestContext` as their first parameter — no manual threading of tenant/user/trace through the call chain.

### 6.11 EventBus Abstraction

Business code never calls Redis directly. It depends on an `EventBus` interface:

```python
# infrastructure/event_bus/base.py
class EventBus(ABC):
    @abstractmethod
    async def publish(self, channel: str, event: Event) -> None: ...
    @abstractmethod
    async def subscribe(self, channel: str, handler: Callable) -> None: ...
    @abstractmethod
    async def enqueue(self, stream: str, event: Event) -> None: ...
    @abstractmethod
    async def dequeue(self, stream: str, group: str, consumer: str, timeout: int) -> list[Event]: ...

# infrastructure/event_bus/redis_bus.py
class RedisBus(EventBus):
    def __init__(self, redis_client: Redis):
        self.redis = redis_client

    async def publish(self, channel: str, event: Event) -> None:
        await self.redis.publish(channel, event.json())

    async def enqueue(self, stream: str, event: Event) -> None:
        await self.redis.xadd(stream, event.to_dict())

# infrastructure/event_bus/nats_bus.py (future)
class NatsBus(EventBus):
    async def publish(self, channel: str, event: Event) -> None:
        await self.nc.publish(channel, event.json())
```

**Migration path to NATS (Stage 3+):** Replace `RedisBus` with `NatsBus` in the dependency injection container. Zero application code changes.

### 6.12 StorageService Abstraction

Same pattern for file storage:

```python
# infrastructure/storage/base.py
class StorageService(ABC):
    @abstractmethod
    async def upload(self, path: str, data: bytes, content_type: str) -> str: ...
    @abstractmethod
    async def download(self, path: str) -> bytes: ...
    @abstractmethod
    async def delete(self, path: str) -> None: ...
    @abstractmethod
    async def presigned_url(self, path: str, expires_in: int) -> str: ...

# infrastructure/storage/minio_storage.py
class MinioStorage(StorageService):
    def __init__(self, client: Minio, bucket: str):
        self.client = client
        self.bucket = bucket

    async def upload(self, path: str, data: bytes, content_type: str) -> str:
        await self.client.put_object(self.bucket, path, data, len(data), content_type)
        return f"/{self.bucket}/{path}"

# infrastructure/storage/s3_storage.py (future)
class S3Storage(StorageService):
    async def upload(self, path: str, data: bytes, content_type: str) -> str:
        await self.s3.upload_fileobj(Bucket=self.bucket, Key=path, ...)
```

### 6.13 AI Service — Isolated Module

AI features (chatbot responses, smart replies, sentiment analysis) are isolated in their own module with no direct dependency on the messaging engine. Communication happens exclusively via the EventBus:

```
Conversation (new message)
    │
    ▼
EventBus (publish: ai.request)
    │
    ▼
AI Service (subscribes to ai.request)
    ├── OpenAI
    ├── Gemini
    ├── Claude
    ├── DeepSeek
    └── Ollama (self-hosted)
    │
    ▼
EventBus (publish: ai.response)
    │
    ▼
Conversation (inject response as bot message)
```

```python
# ai/service.py
class AIService:
    def __init__(self, event_bus: EventBus):
        self.providers = {
            "openai": OpenAIProvider(),
            "gemini": GeminiProvider(),
            "claude": ClaudeProvider(),
            "deepseek": DeepSeekProvider(),
            "ollama": OllamaProvider(),
        }
        event_bus.subscribe("ai.request", self.handle_request)

    async def handle_request(self, event: AIRequestEvent):
        provider = self.providers[event.provider]
        response = await provider.generate(event.messages, event.context)
        await self.event_bus.publish("ai.response", AIResponseEvent(
            tenant_id=event.tenant_id,
            conversation_id=event.conversation_id,
            content=response,
        ))
```

This module is independently deployable and does not import anything from the messaging or conversation modules, following the principle that AI should be completely swappable.

## 7. Architecture Principles

### 7.1 Shared Kernel

All business domains depend only on `shared/` — never on each other directly.

```
backend/
  shared/                  ← Everyone depends on this. It depends on nothing.
    config/                ← Settings, env vars, constants
    events/                ← Event types (MessageSent, CampaignStarted, ...)
    exceptions/            ← Domain exceptions (TenantNotFound, ChatNotFound, ...)
    contracts/             ← Public interface definitions
    types/                 ← Common types (UUID, PhoneNumber, Email, ...)
    utils/                 ← Pure utility functions (date formatting, validation, ...)
    interfaces/            ← SPI definitions (EventBus, StorageService, ...)

  platform/                ← Auth, RBAC, Tenant Engine, Audit
  messaging/               ← Conversation, Messaging Engine, Templates, Channel Adapters
  crm/                     ← Contacts, Deals, Companies
  automation/              ← Flow Builder, Chatbot, Campaign, Broadcast, AI
  developer/               ← Developer APIs, Webhooks, White-Label
  analytics/               ← Reporting, Search
  billing/                 ← Plans, Subscriptions, Invoices
  infrastructure/          ← Notification Dispatcher, EventBus impl, StorageService impl
```

### 7.2 Internal Dependency Rules

These rules are the architectural constitution of the modular monolith. Violations are caught in code review and by automated import linters (e.g., `import-lint` or custom `pyright` rules):

```
1.  Business modules never import infrastructure directly.
    └── OK: messaging → shared/interfaces/event_bus.py
    └── NOT OK: messaging → infrastructure/event_bus/redis_bus.py

2.  Infrastructure never knows about business modules.
    └── OK: infrastructure/notification → shared/events/notification_events.py
    └── NOT OK: infrastructure/notification → messaging/services/send_service.py

3.  Every async communication goes through EventBus.
    └── OK: Messaging publishes message.sent → CRM subscribes
    └── NOT OK: Messaging imports CRM repository to update contact timeline

4.  Every external provider sits behind an adapter.
    └── OK: WhatsAppAdapter implements BaseChannelAdapter
    └── NOT OK: send_message() calls graph.facebook.com directly

5.  Every storage backend sits behind StorageService.
    └── OK: attachment_service → StorageService.upload()
    └── NOT OK: attachment_service → boto3.client("s3")

6.  Every outbound HTTP call goes through a Provider Client.
    └── OK: MetaAdapter → MetaClient → httpx
    └── NOT OK: MetaAdapter constructs HTTP requests inline

7.  No circular imports between domains.
    └── If Messaging needs data from CRM, it goes through EventBus or a shared interface.
    └── If CRM needs data from Messaging, it goes through EventBus or a shared interface.

8.  A database table has exactly one owning module. A module may own multiple related tables.
    └── Conversations, messages, participants → owned by messaging module
    └── Contacts, companies → owned by crm module

9.  No module imports another module's repositories.
    └── Querying conversations from CRM → EventBus query event or shared read-model

10. Only public interfaces cross module boundaries.
    └── OK: messaging/public/ → crm imports from here
    └── NOT OK: messaging/repositories/ → crm imports from here
```

### 7.3 API Versioning

All APIs are versioned via URL prefix. Version logic never leaks into service code.

```
/api/v1/*            → routes_v1.py → services (current)
/api/v2/*            → routes_v2.py → services (future)
```

Service methods receive versioned request schemas. No `if version == 2` branching inside services:

```python
# routes/v1/contacts.py
@router.post("/api/v1/contacts")
async def create_contact(
    payload: schemas.v1.CreateContactRequest,
    service: ContactService = Depends(),
    ctx: RequestContext = Depends(resolve_context),
):
    return await service.create(ctx, payload.to_domain())

# routes/v2/contacts.py (future — different payload shape)
@router.post("/api/v2/contacts")
async def create_contact(
    payload: schemas.v2.CreateContactRequest,
    service: ContactService = Depends(),
    ctx: RequestContext = Depends(resolve_context),
):
    return await service.create(ctx, payload.to_domain())  # same service, new schema
```

### 7.4 Plugin Architecture

Channel adapters are pluggable packages, not hardcoded modules. This enables third-party developers to add providers without forking the core.

```
plugins/
  whatsapp/              ← Built-in
    __init__.py
    adapter.py
    client.py
    normalizer.py

  telegram/              ← Built-in
    __init__.py
    adapter.py
    client.py
    normalizer.py

  sms/                   ← Built-in or third-party package
    __init__.py
    adapter.py
    provider_client.py

  voice/                 ← Future — pip-installable
    __init__.py
    adapter.py
    ...
```

Registration via entry points (setuptools):

```python
# pyproject.toml (in third-party plugin package)
[project.entry-points."whatscrm.channels"]
my_channel = "my_channel.adapter:MyChannelAdapter"

# core/plugin_loader.py
import importlib.metadata

def load_channel_plugins():
    for ep in importlib.metadata.entry_points(group="whatscrm.channels"):
        adapter_class = ep.load()
        register_channel(adapter_class)
```

### 7.5 Module Documentation Template

Every module document follows this exact structure:

```
# Module: {Name}

## Purpose
One paragraph describing the business problem this module solves.

## Responsibilities
Bullet list of what this module owns.

## Public API
- `GET /api/v1/{resource}` — List
- `POST /api/v1/{resource}` — Create
- ...

## Events Published
| Event | When | Payload |
|-------|------|---------|
| `{resource}.created` | After successful creation | `{resource}_id`, `tenant_id` |

## Events Consumed
| Event | Action | Source Module |
|-------|--------|---------------|
| `{other}.updated` | Update local cache | {Other Module} |

## Database Tables
| Table | Columns | Indexes |
|-------|---------|---------|
| `{resource}` | ... | ... |

## Dependencies
- `shared/` (always)
- `{Other Module}` (via EventBus only, never direct import)

## Services
| Service | Responsibility |
|---------|----------------|
| `{Resource}Service` | CRUD + business rules |

## Repositories
| Repository | Table | Methods |
|------------|-------|---------|
| `{Resource}Repo` | `{resource}` | `get_by_id`, `list_by_tenant`, `create`, `update` |

## Workers
| Worker | Queue | Trigger |
|--------|-------|---------|
| `{task}_worker` | `{queue}` | EventBus `{event}` |

## Permissions
| Permission | Resource | Action |
|------------|----------|--------|
| `{resource}.create` | {Resource} | Create |
| `{resource}.read` | {Resource} | Read |

## Tests
- Unit tests: {count}
- Integration tests: {count}
- Acceptance criteria: {list}
```

## 8. C4 Model Overview

The architecture is documented at four C4 levels. This document covers C1–C2 in detail. C3 and C4 are defined per module.

```
Level C1 — System Context               docs/architecture/c4/system-context.md
  ┌──────────┐     ┌──────────┐     ┌──────────┐
  │  Admin   │     │ Business │     │ Customer │
  │  Portal  │     │  Portal  │     │(WhatsApp)│
  └────┬─────┘     └────┬─────┘     └────┬─────┘
       │                │                │
       └────────────────┼────────────────┘
                        │
                  ┌─────┴──────┐
                  │  WhatsCRM  │
                  │   System   │
                  └─────┬──────┘
                        │
                  ┌─────┴──────┐
                  │ Provider   │
                  │ APIs (Meta│
                  │ Telegram)  │
                  └────────────┘

Level C2 — Containers                   This document (§2, §5, §6)
  Caddy → Frontend → Backend → PostgreSQL → Redis → MinIO → Workers

Level C3 — Components                   Per-module docs in docs/modules/
  Module internals: services, repositories, routers, event handlers

Level C4 — Code                          Inline code documentation + ADRs
  Classes, functions, interfaces, database tables
```

C1 and C2 are frozen at this document. C3 is defined per module specification (see `docs/modules/`). C4 evolves with the codebase.

## 9. Concurrency Model

### 9.1 Request Lifecycle

```
Client Request
    │
    ▼
Cloudflare (optional — DDoS, WAF, CDN, SSL offload)
    │
    ▼
Caddy (rate limit per IP → route)
    │
    ├──► /api/*  ──► backend-api:8000 ──► FastAPI Worker
    │                  │
    │                  ├──► READ: Redis cache check → PostgreSQL query → response
    │                  │
    │                  └──► WRITE: Validation → DB write → Redis Streams event
    │                                                │
    │                                                ▼
    │                                          Dramatiq Worker
    │                                                │
    │                                          ┌─────┼─────┐
    │                                          │     │     │
    │                                      broadcast campaign webhooks
    │
    ├──► /webhooks/* ──► webhook-api:8001 ──► FastAPI Worker
    │                      │
    │                      ├──► Verify HMAC / IP
    │                      ├──► Normalize event
    │                      └──► Publish to Redis Streams → workflow handler
    │
    ├──► /ws/* ──► backend-api:8000 ──► WebSocket Manager
    │                │
    │                └──► Redis Pub/Sub (fan-out by tenant)
    │
    └──► /* ──► frontend:3000 ──► Next.js SSR
```

### 9.2 Async vs Sync Decision Table

| Operation | Mode | Mechanism |
|-----------|------|-----------|
| Login, register | Sync | Request-response |
| Send message | Sync (local DB ack) + Async (provider send) | User gets 201 immediately; Dramatiq delivers to provider |
| Broadcast 5K contacts | Async (Dramatiq) | Batch size 500; progress tracked in Redis |
| Campaign analytics aggregation | Async (scheduler) | Dramatiq periodic task every 5 min |
| Webhook dispatch to customer | Async (Dramatiq) | Exponential backoff, dead-letter after 24h |
| Dashboard load | Sync (with Redis cache) | Cache hit → < 50ms; cache miss → < 200ms |
| Chat history scroll | Sync | Cursor pagination on PostgreSQL |
| File upload | Sync (stream to MinIO) | Bytes → MinIO → URL returned synchronously |
| Flow execution | Sync (within timeout) + Async (long-running) | < 5s runs inline; > 5s offloaded to Dramatiq |
| AI chatbot response | Async (Dramatiq) | Provider latency can be 2–10s; user sees typing indicator |

### 9.3 Event Flow (Redis Streams)

```
Producer (backend-api / webhook-api)
    │
    │  XADD events:campaigns * type campaign.started payload {...}
    │  XADD events:broadcast * type broadcast.send payload {...}
    │  XADD events:webhooks * type webhook.dispatch payload {...}
    │
    ▼
Redis Streams (Consumer Groups)
    │
    ├──► Dramatiq Worker (campaign queue)
    │      XREADGROUP GROUP campaign_workers consumer1
    │      → Process → XACK
    │
    ├──► Dramatiq Worker (broadcast queue)
    │      XREADGROUP GROUP broadcast_workers consumer1
    │      → Process → XACK
    │
    └──► Dramatiq Worker (webhook queue)
           XREADGROUP GROUP webhook_workers consumer1
           → Process → XACK
```

Redis Streams provide:
- **Reliable delivery** — messages are not lost if a worker crashes (XACK is required)
- **Consumer groups** — multiple workers can process the same stream without duplicates
- **Replays** — dead-letter can be replayed from the stream
- **Backpressure** — stream length monitoring alerts on consumer lag

### 9.4 WebSocket Architecture

```
Client (Browser)
    │
    │  wss://whatscrm.com/ws?token=<JWT>
    │
    ▼
Caddy (TLS termination, WebSocket upgrade)
    │
    ▼
backend-api (FastAPI ASGI)
    │
    ├──► WebSocket Manager
    │      ├──► Authenticate (verify JWT, extract tenant_id + user_id)
    │      ├──► Subscribe to tenant channel
    │      │      SUBSCRIBE tenant:{tenant_id}:events
    │      │      SUBSCRIBE tenant:{tenant_id}:inbox:{user_id}
    │      │      SUBSCRIBE tenant:{tenant_id}:presence
    │      │
    │      └──► Heartbeat loop (ping/pong every 30s)
    │
    ▼
Redis Pub/Sub (fan-out bus)
    │
    ├──► Publish from any service (backend, webhook-api, worker)
    │      PUBLISH tenant:42:inbox:101 {type: "new_message", payload: {...}}
    │
    └──► WebSocket Manager receives → forwards to connected client
```

At 500 CCU with ~300–500 concurrent WebSocket connections, Redis Pub/Sub capacity is not a concern. The Pub/Sub abstraction allows swapping to NATS in Stage 3+ by changing only the transport layer, not the application logic.

## 10. Monitoring & Observability

### 10.1 Health Endpoints

Every service exposes three standard health endpoints:

| Endpoint | Semantics | Checks | Used By |
|----------|-----------|--------|---------|
| `GET /health` | **Alive** | Process is running. No dependencies checked. Returns `{"status": "ok"}` instantly. | Load balancer, Caddy |
| `GET /ready` | **Ready** | All dependencies are reachable (DB, Redis, MinIO). Returns 200 or 503. | Startup probe, rolling deploy |
| `GET /live` | **Live** | Process is alive and accepting traffic. Returns 200. | Kubernetes readiness (future) |

```python
# health.py
from fastapi import APIRouter
from app.core.db import SessionLocal
from app.infrastructure.storage import storage_service

router = APIRouter()

@router.get("/health")
async def health():
    return {"status": "ok"}  # No deps checked — fast, always responds

@router.get("/ready")
async def ready():
    try:
        db = SessionLocal()
        db.execute("SELECT 1")
        await storage_service.health_check()
        return {"status": "ok", "db": True, "storage": True}
    except Exception as e:
        return {"status": "degraded", "error": str(e)}

@router.get("/live")
async def live():
    return {"status": "alive"}
```

**Service-level checks:**

| Service | Endpoints | Interval |
|---------|-----------|----------|
| Caddy | TCP :443 | 30s |
| backend-api | `/health`, `/ready` | 15s |
| webhook-api | `/health`, `/ready` | 15s |
| PostgreSQL | `pg_isready` + `GET /ready` via backend | 15s |
| Redis | `PING` + `GET /ready` via backend | 15s |
| Dramatiq | `/ready` (via backend) | 30s |
| Next.js | HTTP :3000 | 30s |
| MinIO | `/minio/health/ready` | 30s |

### 10.2 Alerting Thresholds (500 CCU)

| Metric | Warning | Critical | Action |
|--------|---------|----------|--------|
| CPU | > 70% for 5 min | > 90% for 2 min | Add vCPU or split webhook to separate node |
| RAM | > 80% | > 90% | Increase RAM or reduce cache TTL |
| PostgreSQL connections | > 100 | > 130 | Check pool leak; increase `max_connections` |
| DB query p99 | > 500ms | > 2s | Add index; run `EXPLAIN ANALYZE` on slow queries |
| API p99 latency | > 1s | > 3s | Check for upstream provider latency |
| Error rate (5xx) | > 1% | > 5% | Rollback recent deploy |
| Dramatiq queue depth | > 1,000 | > 10,000 | Add worker processes |
| Redis Stream consumer lag | > 1,000 | > 10,000 | Worker stuck; restart worker |
| Disk (data) | > 75% | > 90% | Archive, vacuum, or expand volume |

### 10.3 Tool Stack

| Concern | Tool | Config |
|---------|------|--------|
| Metrics | Prometheus + node_exporter + Dramatiq Prometheus middleware | Scrape every 15s, retain 30 days |
| Dashboards | Grafana | 10 dashboards (overview, DB, Redis, API, Dramatiq workers, infra, business, webhooks, errors, costs) |
| Logs | Loki + Promtail | Retain 30 days, structured JSON format |
| Error tracking | Sentry | All `ERROR` level logs; frontend error boundaries |
| Uptime | Uptime Kuma | External health check every 60s from 2 regions |
| Database | pg_stat_statements + pgBadger | Weekly query analysis |

## 11. Security Posture

| Layer | Measure |
|-------|---------|
| Transport | TLS 1.3 via Caddy (auto Let's Encrypt) + Cloudflare optional |
| API Auth | JWT access tokens (15m expiry) + refresh tokens (7d rotation) |
| Machine Auth | API Keys (SHA-256 hashed at rest, prefix only in logs) |
| Rate Limiting | Per-IP at Caddy (100 req/min) + per-tenant at FastAPI (variable by plan) |
| Webhook Ingress | IP allowlist + HMAC-SHA256 signature verification per channel |
| Webhook Egress | HMAC-SHA256 signed payloads with idempotency keys |
| Database | Least-privilege PostgreSQL user; `NOBYPASSRLS` for Row-Level Security |
| Secrets | **Development:** `.env` file (git-ignored template at `.env.example`). **Production:** Docker Secrets (`/run/secrets/*`) mounted by Compose. **Enterprise:** HashiCorp Vault with dynamic secrets and auto-rotation. Clear migration path: `env` → Docker Secrets → Vault. |
| Network | All ports except 80/443 closed to public; container-to-container on internal bridge |
| Backups | Encrypted at rest (AES-256-GCM), encrypted in transit (TLS) |
| Audit | Every mutation logged to `audit_logs` table via middleware |
| SQL Injection | Parameterized queries via SQLAlchemy; no raw SQL in application code |
| CORS | Restricted to known origins; no wildcard in production |

## 12. Stateless Design Verification

Every service must be horizontally scalable without sticky sessions. Verified:

| State | Location | Stateless? | Mechanism |
|-------|----------|------------|-----------|
| User session | Redis | ✅ | JWT contains user_id; session data in Redis |
| Cache | Redis | ✅ | Externalized; any instance reads the same data |
| Event queue | Redis Streams | ✅ | Consumer groups balance across workers |
| Pub/Sub fan-out | Redis Pub/Sub | ✅ | All instances subscribe to same channels |
| File storage | MinIO / S3 | ✅ | Pre-signed URLs for direct client upload |
| Rate limit counters | Redis | ✅ | Atomic INCR/EXPIRE; no local state |
| WebSocket presence | Redis | ✅ | Hash per tenant; heartbeat-driven |
| Task results | Redis | ✅ | Dramatiq result backend |
| DB migrations | Alembic | ✅ | Run once at deploy; no migration state per instance |

**No sticky sessions required at any scale.**

## 13. Scaling Path

### Stage 1 — MVP (500 CCU)
```
1 VPS (8 vCPU / 32 GB / 300 GB NVMe + 500 GB MinIO)
Docker Compose — 15 containers
No Kubernetes. No clustering. No load balancer.
```

### Stage 2 — Growth (2,000 CCU)
```
1 Large VPS (16 vCPU / 64 GB)
  └── Scale: 8 backend workers, 8 Dramatiq workers, larger PostgreSQL

2nd VPS (4 vCPU / 16 GB)
  └── Dedicated webhook gateway + monitoring stack

Redis: Enable persistence (AOF) + replication to replica
PostgreSQL: Tune shared_buffers to 16 GB; add read replica for reporting
```

### Stage 3 — Scale (10,000 CCU)
```
Load Balancer (Caddy in cluster mode or HAProxy)
  │
  ├── Frontend Tier: 3× Next.js nodes (behind Caddy)
  ├── API Tier: 3× FastAPI nodes
  ├── Webhook Tier: 1× dedicated webhook gateway node
  └── Worker Tier: 1× dedicated Dramatiq worker node
        │
        ▼
PostgreSQL: Primary + 2 read replicas (streaming replication)
Redis: Redis Cluster or Sentinel (3 nodes) 
NATS: Replace Redis Pub/Sub for cross-node fan-out
MinIO: Distributed mode (4 nodes, erasure coding)
```

### Stage 4 — Enterprise (50,000+ CCU)
Only at this stage does the **Modular Monolith** split into microservices:

```
                    API Gateway (Kong / Envoy)
                           │
        ┌──────────────────┼──────────────────┐
        │                  │                  │
   Messaging Svc      Conv Svc           CRM Svc
   (FastAPI × N)     (FastAPI × N)      (FastAPI × N)
        │                  │                  │
   Campaign Svc      Billing Svc       Analytics Svc
   (FastAPI × N)     (FastAPI × N)      (FastAPI × N)
        │                  │                  │
   Automation Svc    Developer API      Notification Svc
   (FastAPI × N)     (FastAPI × N)      (FastAPI × N)
        │                  │                  │
        └──────────────────┼──────────────────┘
                           │
                    NATS JetStream
                    (Event backbone)
                           │
              ┌────────────┴────────────┐
              │                         │
      PostgreSQL Cluster           Redis Cluster
      (Primary + 3 Replicas)      (6 nodes, Cluster mode)
              │                         │
         MinIO / S3                OpenSearch
         (Distributed)             (Search Cluster)
```

Before splitting, **prove the monolith is the bottleneck** with profiling. Do not decompose prematurely.

## 14. Non-Functional Requirements

| Category | Target | Notes |
|----------|--------|-------|
| Availability | **99.9%** monthly | ~43 min downtime/month. Achieved via Docker Compose health checks + auto-restart + offsite failover capability. |
| Recovery Time Objective | **30 minutes** | Warm standby VPS with PostgreSQL replication + DNS failover script tested quarterly. |
| Recovery Point Objective | **5 minutes** | Continuous WAL archiving to MinIO. At most 5 minutes of data loss on primary failure. |
| Scalability (users) | **50,000 CCU** | Vertical to 2,000 CCU then horizontal to 50,000 CCU per §13 scaling path. Availability, RTO, and RPO targets assume single-region deployment. Multi-region active-active requires re-evaluation at Stage 3+. |
| API SLA (p99 latency) | **< 500 ms** | Internal API endpoints. Measured via Prometheus histograms per endpoint group. |
| Security baseline | **OWASP ASVS Level 2** | All controls for L2 verified: authentication, session management, access control, input validation, cryptography. |
| Log retention | **30 days** | Loki + Promtail. Structured JSON. Archived to MinIO at day 30, retained 1 year. |
| Backup retention | **30 days** | Daily `pg_dump` to MinIO. Point-in-time recovery via WAL archive (7 days). |
| Audit log retention | **7 years** | `audit_logs` table. Immutable append-only. Archived to MinIO after 90 days, retained for regulatory compliance. |
| Message throughput | **50,000–80,000 / day** | At 500 CCU. Scales linearly with worker count. |
| Concurrent WebSocket | **500 connections** | ~5 KB per connection. Total overhead ~2.5 MB — negligible. |

## 15. Cost Estimate (Monthly)

| Item | Low | High | Notes |
|------|-----|------|-------|
| VPS (8 vCPU, 32 GB, 300 GB NVMe) | $80 | $150 | Hetzner AX102 / Hetzner dedicated |
| MinIO volume (500 GB) | $10 | $25 | Block storage attached to VPS |
| Offsite backup (S3-compatible, 200 GB) | $4 | $10 | Backblaze B2 or Hetzner Storage Box |
| Domain + TLS | $0 | $0 | Let's Encrypt (auto via Caddy) |
| Monitoring (Grafana + Loki) | $0 | $30 | Self-hosted on same VPS (free) or Grafana Cloud |
| Email service (SendGrid / Mailgun) | $15 | $50 | 10K–50K transactional emails/month |
| Cloudflare (optional) | $0 | $25 | Free tier sufficient; Pro for WAF rules |
| Sentry (error tracking) | $0 | $29 | Free tier (5K events/month) or Team plan |
| WhatsApp Business API | $0 | $500+ | Meta conversation-based billing (variable) |
| **Total (excl. WhatsApp)** | **$109** | **$319** | |
| **Total (incl. WhatsApp estimate)** | **$109** | **$819** | |

## 16. Performance Targets (500 CCU)

| Metric | Target | Measurement |
|--------|--------|-------------|
| API p50 latency | < 100 ms | `request_duration_seconds` histogram |
| API p99 latency | < 500 ms | `request_duration_seconds` histogram |
| Inbox page load | < 800 ms | Browser DevTools (LCP) |
| Message send (local ack) | < 200 ms | POST → 201 response time |
| Message send (provider ack) | < 5 s | Delivery status callback |
| WebSocket event latency | < 100 ms | Publish → client receive |
| Campaign: 5K messages | < 10 min | Dramatiq task duration |
| Dashboard load | < 1 s | With Redis cache hit |
| DB query p99 | < 200 ms | `pg_stat_statements` |
| Concurrent WebSocket | 500 | Simultaneous open connections |
| Uptime (monthly) | 99.9% | External health check |
| Error rate (5xx) | < 0.1% | Log count / request count |

## 17. Risk Register

| Risk | Likelihood | Impact | Mitigation |
|------|-----------|--------|------------|
| PostgreSQL connection pool exhausted under burst | Medium | High | Pool sizing with headroom; `max_connections=150`; **PgBouncer** (future) for connection pooling at the database proxy layer when worker count exceeds 8 |
| Redis OOM from unbounded Streams | Low | High | `maxmemory-policy allkeys-lru`; stream trimming (`XTRIM ~ 100000`); monitor consumer lag |
| Dramatiq worker OOM from large broadcast batches | Medium | Medium | Batch sends in chunks of 500; per-worker `--memory-limit` |
| Disk space full (uploads + WAL + logs) | Medium | Medium | Daily log rotation (7d); WAL archiving to MinIO; upload size limits; disk alert at 75% |
| Single VPS = single point of failure | Medium | High | Automated offsite backups (daily + WAL); warm standby VPS with PostgreSQL replication; DNS failover target < 30 min RTO |
| Provider API latency spike (WhatsApp, Telegram) | Low | Medium | Queue-based send with retry; per-adapter HTTP timeout; circuit breaker pattern |
| Webhook egress retry storm | Low | Medium | Exponential backoff (5 retries max); max concurrency per endpoint; dead-letter after 24h |
| Rate-limit bypass via distributed attack | Low | Medium | Caddy per-IP + FastAPI per-tenant + Cloudflare WAF (optional) |
| Alembic migration lock | Low | Medium | `lock_timeout=30s` in migration; run during maintenance window; test on staging |
| Missing index at scale | Medium | Medium | `pg_stat_statements` + slow query log always on; p99 query latency alert; quarterly index review |
| Abstraction leak (NATS replacement) | Low | Medium | Event bus interface with adapter; all event code depends on interface, not Redis client directly |
| Dramatiq vs Celery migration regret | Low | Low | Both use Redis Streams; swapping requires changing only the broker initialization and task decorators |

---

*Document version 4.0 — Architecture v1.0 freeze: ADR convention, C4 Model overview, consolidated NFRs (availability, RTO/RPO, SLA, security baseline, retention), refined table-ownership rule. 17 sections, 1500+ lines. Reviewed against project STATUS.md audit findings (Jul 2026).*
