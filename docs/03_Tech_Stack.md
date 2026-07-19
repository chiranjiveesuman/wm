# Tech Stack

## Frontend

| Category | Choice | Purpose |
|---|---|---|
| Framework | Next.js 15 (App Router) | SSR, routing, auth, DX |
| Language | TypeScript | Type safety |
| Styling | TailwindCSS (+ forms & typography plugins) | Fast, consistent, small bundle |
| UI Components | shadcn/ui | Modern, accessible, customizable |
| Icons | Lucide React | Lightweight icon set |
| State Management | Zustand | Auth, sidebar, UI prefs, selected chat, notifications |
| Server State | TanStack Query | Contacts, conversations, dashboard, campaigns, cache, background refresh |
| Forms | React Hook Form + Zod | Form handling with validation |
| HTTP Client | Axios (JWT interceptor, refresh, retry, error handling) | API communication |
| Charts | Recharts | Dashboard analytics, campaign stats |
| File Upload | React Dropzone | File uploads |
| Date | dayjs | Date formatting/manipulation |
| Notifications | Sonner | Toast notifications |
| Drag & Drop | React Flow | Flow builder nodes/connections |
| Rich Text | Tiptap | Rich text editing |
| Kanban | dnd-kit | Deal pipeline kanban |
| Calendar | FullCalendar | Calendar views |
| Emoji | emoji-mart | Emoji picker |

## Backend

| Category | Choice | Purpose |
|---|---|---|
| Framework | FastAPI | Fast, async, auto Swagger/OpenAPI, type safety, Pydantic validation |
| Language | Python 3.13 | Modern Python |
| ASGI Server | Uvicorn (dev) / Gunicorn + Uvicorn workers (prod) | Production ASGI serving |
| Validation | Pydantic v2 | Request/response validation |
| ORM | SQLAlchemy 2 (AsyncSession) | Database interaction |
| Migrations | Alembic | Schema migrations |
| Auth | JWT (Access + Refresh tokens) with bcrypt | Authentication |
| Authz | Custom RBAC Middleware + permission decorators | Authorization |
| Queue | Celery + Redis broker | Background tasks |
| Cache | Redis | Sessions, OTP, rate limiting, dashboard cache |
| Scheduler | Celery Beat | Scheduled tasks |
| File Storage | Local (dev) / S3-compatible (prod: MinIO, AWS S3) | File storage |
| Image Processing | Pillow | Image handling |
| PDF | WeasyPrint | Reports, invoices, exports |
| Excel | OpenPyXL | Excel file handling |
| CSV | Python csv (Pandas only if necessary) | CSV handling |
| Logging | Loguru | Structured logging |
| Channel Adapters | Custom per-channel (WhatsApp, Telegram, Instagram, RCS) | Channel-agnostic messaging |
| Event Bus | Redis Pub/Sub | Internal event-driven communication |
| WebSocket | FastAPI native WebSocket + Redis Pub/Sub fan-out | Real-time messaging |
| Rate Limiting | Redis-based (slowapi or custom) | API rate limiting |

## Open Source Mapping

| Capability | Open Source Option | Recommendation |
|---|---|---|
| Frontend Framework | Next.js | ✅ |
| UI Components | shadcn/ui | ✅ |
| Styling | Tailwind CSS | ✅ |
| Icons | Lucide | ✅ |
| Forms | React Hook Form + Zod | ✅ |
| State | Zustand | ✅ |
| Data Fetching | TanStack Query | ✅ |
| Backend | FastAPI | ✅ |
| ORM | SQLAlchemy | ✅ |
| Database | PostgreSQL | ✅ |
| Cache | Redis | ✅ |
| Background Jobs | Celery | ✅ |
| Reverse Proxy | Caddy | ✅ |
| Storage | MinIO | ✅ |
| Monitoring | Prometheus + Grafana | ✅ |
| Logging | Loki | ✅ |
| Authentication | Custom JWT or Keycloak | ✅ Either |
| Containers | Docker | ✅ |
