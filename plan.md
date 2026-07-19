# Master Plan — Omnichannel CPaaS Platform

## Working Title

**Omnichannel Customer Communication Platform (CPaaS + CRM + Automation)**

## Vision

Build a **multi-tenant, white-label Customer Communication Platform (CPaaS)** that enables businesses, agencies, and resellers to communicate with customers across multiple messaging channels from a single platform.

The long-term objective is to become a platform comparable to **Gupshup, Twilio Conversations, MessageBird, Sinch, Infobip, and Respond.io**, while remaining modular enough to support future communication channels and enterprise integrations.

---

## Core Philosophy

Everything revolves around three concepts:

```
Customer → Conversation → Channel
```

NOT:

```
WhatsApp → Customer
```

This single decision makes the platform future-proof.

---

## Primary Products

### Product 1 — Platform Administration
Manage the entire ecosystem.

Features: Global settings, platform configuration, reseller management, partner management, billing & subscription plans, global analytics, audit logs, queue/worker monitoring, feature flags, license management, domain management.

### Product 2 — Partner Portal
Allow agencies or resellers to create and manage their own customers.

Features: White-label branding, customer onboarding, pricing plans, revenue/usage reports, custom domain, SMTP, logo/theme, tenant provisioning.

### Product 3 — Business Portal
Daily communication platform for end users.

Features: CRM, Inbox, Automation, Campaigns, Contacts, Reports, Templates, Teams, Roles.

### Product 4 — Developer Portal
Allow developers to integrate programmatically.

Features: API Keys, OAuth, SDKs, Webhooks, API Playground, Documentation, Usage Metrics, Rate Limits.

### Product 5 — Communication Engine
Central messaging platform.

Handles: Sending, receiving, queueing, retries, delivery status, webhook ingress/egress.

---

## Supported Channels

**Initial:** WhatsApp Cloud API, Telegram, Instagram Direct, Facebook Messenger, RCS

**Future:** SMS, Email, Voice, Viber, LINE, Slack, Microsoft Teams

---

## Documentation Structure

```
docs/
├── Core/
│   ├── 01_Project_Overview.md
│   ├── 02_System_Architecture.md
│   ├── 03_Tech_Stack.md
│   ├── 04_RBAC.md
│   ├── 05_Database_Design.md
│   ├── 06_API_Standards.md
│   ├── 07_UI_UX_Guidelines.md
│   ├── 08_Docker_Architecture.md
│   ├── 09_Development_Workflow.md
│   ├── 10_Coding_Standards.md
│   └── 11_Deployment.md
├── Architecture/
├── Modules/
├── APIs/
├── Database/
├── DevOps/
├── Research/
├── Product/
└── Planning/
```

### Core Documents

| Doc | Contents | Est. Pages |
|-----|----------|-----------|
| 01_Project_Overview.md | Vision, problem statement, goals, business model, multi-tenancy, white-label, competitor analysis, scope | 40 |
| 02_System_Architecture.md | Modular monolith, request lifecycle, queue, WebSocket, Redis, deployment, monitoring, scaling, security, channel adapter pattern | 60 |
| 03_Tech_Stack.md | Every dependency with rationale (Next.js, Zustand, React Query, FastAPI, SQLAlchemy, Celery, Redis, PostgreSQL) | 20 |
| 04_RBAC.md | 300–500 permissions across 12+ roles (Platform Owner → Viewer), permission groups, inheritance | 30 |
| 05_Database_Design.md | 80–120 tables, ER diagrams, indexes, constraints, soft deletes, audit, partitioning | 50 |
| 06_API_Standards.md | REST standards, auth, pagination, filtering, sorting, errors, rate limiting, versioning, webhooks, SDKs | 30 |
| 07_UI_UX_Guidelines.md | 200+ screens inventory every page, modal, drawer, wizard | 40 |
| 08_Docker_Architecture.md | Every container (dev/prod), Kubernetes, scaling, volumes, secrets, networking | 20 |
| 09_Development_Workflow.md | Roadmap, sprints, branching, Git flow, code reviews, testing, deployment, releases | 20 |
| 10_Coding_Standards.md | Naming, modules, folders, API patterns, validation, repositories, services, DTOs, logging, events, exceptions, testing | 30 |
| 11_Deployment.md | Environments, CI/CD, rollback, blue-green, backup/restore | 20 |

### Architecture Folder

| Doc | Purpose |
|-----|---------|
| Request_Lifecycle.md | End-to-end request flow from edge to persistence |
| Messaging_Architecture.md | Event-driven message pipeline, delivery guarantees |
| Real_Time.md | WebSocket architecture, presence, typing indicators |
| Queue_System.md | Celery topology, task routing, retry strategies |
| Caching.md | Redis caching strategy, invalidation, TTL policies |
| Channel_Architecture.md | Adapter pattern, channel registration, provider abstraction |
| Automation_Engine.md | Rule evaluation, trigger matching, action execution |
| Flow_Runtime.md | Flow execution engine, node lifecycle, state management |
| Billing.md | Metering, usage aggregation, invoicing pipeline |
| Security.md | Auth, encryption, audit, rate limiting, CORS, secrets management |
| White_Label.md | Multi-tenant branding, domain mapping, theme isolation |
| Plugin_System.md | Extension points, hook system, third-party integration model |

### Modules Folder

One document per module, each 30–70 pages covering: business purpose, scope, screens, user stories, functional requirements, RBAC, database entities, API endpoints, frontend components, backend services, validation rules, background jobs, edge cases, acceptance criteria.

```
Authentication   Organizations   Tenants   Partners   Users   RBAC
Contacts         Companies       CRM       Inbox      Conversations   Messages
Attachments      Broadcast       Campaigns  Templates  Flow_Builder    Automation
Chatbot          Analytics       Reports   Billing    Subscriptions   Wallet
Payments         Notifications   API_Keys  Developer_Portal   Settings
Audit            Feature_Flags   Marketplace   Support
```

---

## MVP Milestones

### Phase 1 — Platform Foundation (Weeks 1–2)
Authentication, multi-tenancy, RBAC, organization management, user management, Dockerized infrastructure

### Phase 2 — Messaging Core (Weeks 3–5)
Channel abstraction layer, WhatsApp integration, Inbox, Conversations, Contacts

### Phase 3 — CRM (Weeks 5–7)
Leads, Companies, Deals, Tasks, Notes, Pipelines

### Phase 4 — Automation (Weeks 8–10)
Flow Builder, Chatbots, Broadcasts, Campaigns

### Phase 5 — Platform Services (Weeks 11–14)
Analytics, Billing, Developer APIs, Webhooks, White-label configuration, Partner Portal

---

## Non-Functional Requirements

- Modular architecture (channel adapter pattern)
- Multi-tenant by design (row-level isolation)
- Horizontal scalability
- High availability
- Event-driven messaging (Redis Pub/Sub)
- Real-time updates via WebSockets
- REST-first API architecture
- Secure authentication and RBAC
- Full auditability
- Observability (logs, metrics, traces)
- Containerized deployment (Docker Compose → Kubernetes)
- White-label support (per-tenant branding, domains)
- Extensible channel adapter architecture

---

## Out of Scope (Initial Release)

- AI copilots or RAG
- Voice calling / video conferencing
- Native mobile applications
- No-code website builders
- Marketplace for third-party apps
- Social media publishing
- Payment gateway aggregation beyond core billing
- Custom scripting language for automations

---

## Documentation Size Estimate

| Section | Approx. Pages |
|---------|--------------|
| Core | 250–350 |
| Architecture | 200–300 |
| Modules | 800–1,200 |
| APIs | 300–500 |
| Database | 200–300 |
| DevOps | 150–250 |
| Product | 100–150 |
| Research | 200–300 |
| Planning | 100–150 |
| **Total** | **2,300–3,500** |

## Phased Documentation Strategy

1. **Foundation (Weeks 1–2):** Core architecture, tech stack, RBAC, coding standards, Docker, dev workflow
2. **MVP Modules (Weeks 3–5):** Auth, multi-tenancy, channels, inbox, contacts, conversations, messaging
3. **Business Features (Weeks 6–8):** Campaigns, broadcasts, automation, billing, developer APIs, analytics
4. **Advanced Platform (Ongoing):** White-labeling, partner portal, marketplace, plugin system, multi-channel expansion, enterprise capabilities

---

## Major Modules

### Authentication
Login, Logout, Refresh Token, Password Reset, OTP, Email Verification, Invite User, Session Management, Device Management, MFA (future)

### Organizations
Multi-tenant, Tenant Isolation, Tenant Branding, Domains, Plans, Usage, Billing, Storage Limits

### Users
CRUD, Invitations, Teams, Departments, Presence, Activity, Login History

### RBAC
Roles, Permissions, Permission Groups, Resource-level Access, API Permissions, UI Permissions, Inheritance, Custom Roles

### CRM
Contacts, Companies, Leads, Deals, Pipelines, Stages, Notes, Activities, Tasks, Calendar, Documents, Custom Fields, Tags, Merge, Duplicate Detection

### Inbox
Shared/Personal Inbox, Assignment, Transfer, Labels, Mentions, Internal Notes, Pinned, Archive, Search, Filters, Read Status, Typing, Reactions, Attachments, Voice Notes, Media Viewer, Contact Profile

### Conversations
Multi-channel, Customer Timeline, Merge, Reopen, Close, SLA, Escalation, Ownership, Priority, Custom Status

### Messaging
Text, Images, Video, Audio, Documents, Location, Contacts, Interactive Buttons, Lists, Templates, Bulk/Scheduled Send, Retry, Delivery Tracking

### Templates
Categories, Variables, Localization, Preview, Approval Status, Versioning, Usage Analytics

### Campaigns
Audience Segmentation, Campaign Builder, Scheduling, Frequency Rules, A/B Testing (future), Click Tracking, Conversion Tracking

### Broadcast
CSV Import, Dynamic Lists, Scheduled, Retry, Delivery Report, Failed Recipients, Pause, Resume, Cancel

### Automation
Triggers, Conditions, Actions, Delays, Variables, Loops, Switches, Events, Timers, Human Handoff

### Flow Builder
Drag & Drop Canvas, Node Library, Variables, Conditions, Loops, API Calls, Webhooks, Wait Nodes, AI Node (future), Channel Selection, Drafts, Templates, Versioning, Execution Logs, Debug Mode

### Chatbots
Keyword, Menu, FAQ, Live Agent Transfer, Multi-language, Context Variables, Session Management

### Notifications
Browser, Email, In-App, SMS (future), Webhooks, Mobile Push (future)

### Analytics
Dashboard, Agent Performance, Channel Usage, Message Volume, Campaign Reports, Revenue, SLA, Response Time, Conversion, Exports

### Billing
Plans, Wallet, Usage, Recharge, Coupons, Taxes, Invoices, Payments, Subscription, Overage Billing

### API Platform
REST APIs, Webhooks, API Keys, OAuth Clients, SDKs, API Logs, Rate Limiting, Playground

### White Label
Branding, Themes, Domains, SMTP, Support Links, Login Page, Email Templates, Logo, Favicon, CSS Overrides

### Marketplace (Future)
Plugins, Third-party Apps, Integrations, Templates, Extensions

### Admin Tools
Queue Monitor, Worker Status, Audit Logs, Feature Flags, Maintenance Mode, Background Jobs, Cache Management, Storage Management, Logs

---

## Architectural Recommendation

Define a generic **Channel Adapter** interface rather than building per-channel services:

```
Channel Adapter
├── WhatsApp Adapter (Cloud API)
├── Telegram Adapter (Bot API)
├── Instagram Adapter (Graph API)
├── Facebook Messenger Adapter (Graph API)
└── RCS Adapter (RBM API)
```

Use generic domain concepts: **Channel**, **Message**, **Conversation**, **Template**, **Campaign** — with channel-specific implementations behind adapter modules. This makes the platform significantly easier to extend as new communication channels emerge.
