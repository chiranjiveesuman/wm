# WhatsCRM — Omnichannel CPaaS Platform

A multi-tenant, white-label Customer Communication Platform (CPaaS + CRM + Automation) that enables businesses, agencies, and resellers to communicate with customers across multiple messaging channels from a single platform.

## Architecture

```
                     Internet
                         |
                   Caddy Reverse Proxy
                         |
            ┌────────────┴────────────┐
            |                         |
       Next.js Frontend         FastAPI Backend
       (Admin/Partner/               |
        Business/Developer        Service Layer
         Portals)                    |
            |              ┌─────────┼─────────┐
            └── REST ──────┘         |         |
                               ┌─────┴─────┐
                               │  Redis     │
                               │  Pub/Sub   │
                               └─────┬─────┘
                                     |
              ┌──────────────────────┼──────────────────────┐
              |                      |                      |
       Core Services         Channel Adapters        Platform Services
              |                      |                      |
    ┌─────────┼─────────┐   ┌────────┼────────┐   ┌────────┼────────┐
    |         |         |   |        |        |   |        |        |
  MySQL     Redis    Celery  WhatsApp Telegram  RCS   Billing  Analytics
```

## Features

- **Unified Inbox** — Multi-channel conversations in one place
- **Flow Builder** — Drag-and-drop automation workflows
- **AI Chatbot** — OpenAI, Gemini, DeepSeek integration
- **Broadcasting** — Bulk campaigns and template messages
- **CRM** — Contacts, companies, leads, deals, pipelines
- **Multi-Role Access** — Admin, User, and Agent panels
- **API Access** — RESTful APIs with API keys and webhooks
- **White-Label** — Per-tenant branding and domain mapping (in progress)

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Frontend | Next.js 16, React 19, Tailwind CSS 4, Zustand, TanStack React Query |
| Backend | Python 3.11+, FastAPI, SQLAlchemy 2.0 |
| Database | MySQL 8 |
| Cache/Queue | Redis 7 |
| Task Queue | Celery (planned) |
| Infrastructure | Docker Compose |

## Quick Start

### Prerequisites

- Docker and Docker Compose (recommended)
- Node.js 20+ and Python 3.11+ (for local development)

### Docker Setup (Recommended)

```bash
# Clone and start all services with automatic rebuild
docker compose up --build -d

# Access the application
# Frontend: http://localhost:3001
# Backend:  http://localhost:8001
# API Docs: http://localhost:8001/docs

# Seed demo data
docker compose exec backend python seed.py
```

### Local Development

**Backend:**

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# Edit .env with your database settings
# DATABASE_URL=mysql+pymysql://root:password@localhost/whatscrm

# Apply database migrations (replaces the old auto-create-on-startup behavior)
alembic upgrade head

uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

**Frontend:**

```bash
cd frontend
npm install
npm run dev
```

### Demo Credentials

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@admin.com | Password@123 |
| User | user@user.com | password |
| Agent | john@agent.com | password |

Run `python seed.py` in the backend to create these accounts.

## Project Structure

```
├── frontend/          # Next.js application
│   └── src/
│       ├── app/       # Pages (admin, user, agent portals)
│       ├── components/# Reusable UI components
│       ├── lib/       # API client and utilities
│       ├── store/     # Zustand state management
│       └── types/     # TypeScript definitions
├── backend/           # FastAPI application
│   └── app/
│       ├── api/       # REST API endpoints
│       ├── core/      # Configuration, database, security
│       ├── models/    # SQLAlchemy ORM models
│       ├── schemas/   # Pydantic request/response schemas
│       └── services/  # Business logic (flow engine, etc.)
├── docs/              # Project documentation
│   ├── modules/       # 19 module specification docs
│   ├── Architecture/  # System design documents
│   └── ...
├── docker/            # Docker configuration files
└── docker-compose.yml # Service orchestration
```

## API Documentation

When running, visit `http://localhost:8000/docs` for interactive Swagger documentation.

Key endpoints:

- `POST /api/auth/login` — Authentication
- `GET /api/user/dashboard` — User dashboard stats
- `GET /api/user/chats` — List conversations
- `POST /api/user/chats/{id}/send` — Send message
- `GET/POST /api/user/flows` — Flow builder CRUD
- `GET/POST /api/user/contacts` — Contact management
- `POST /api/whatsapp/webhook` — WhatsApp webhook ingress

## Roadmap

- **Phase 1** — Platform Foundation (Auth, multi-tenancy, RBAC, Docker)
- **Phase 2** — Messaging Core (Channel abstraction, WhatsApp, Inbox, Contacts)
- **Phase 3** — CRM (Leads, Companies, Deals, Pipelines)
- **Phase 4** — Automation (Flow Builder, Chatbots, Broadcasts, Campaigns)
- **Phase 5** — Platform Services (Analytics, Billing, Developer APIs, White-label)

## License

Proprietary — All rights reserved.
