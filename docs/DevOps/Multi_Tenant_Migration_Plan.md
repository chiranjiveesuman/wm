# Multi-Tenant Migration Plan

**Status:** Complete as plan + Phase 0 scaffold (Week 1)  
**Owner:** Backend / DevOps  
**Last updated:** 2026-07-21

## Current state

| Layer | Status |
|-------|--------|
| `tenants` table | ✅ Added (rev `3c4d5e6f7a8b`) |
| `users.tenant_id` FK | ✅ Added (nullable — platform admins stay null) |
| Tenant context middleware | ✅ JWT / `X-Tenant-ID` / subdomain |
| Event envelopes carry `tenant_id` | ✅ |
| `tenant_id` on contacts, chats, messages, campaigns, … | ❌ Not yet (Phase 1–2) |
| Row-level RLS / DB policies | ❌ Out of scope for MySQL MVP |

## Target model

```
Tenant (org / workspace)
  └── Users (tenant_id)
  └── Contacts, Chats, Messages, Flows, Templates, Campaigns, Broadcasts, Orders, Webhooks
        all carry tenant_id for isolation + secondary indexes
```

Isolation strategy for MVP: **application-level row filters** via `get_current_tenant_id()` + `apply_tenant_filter()`. Not PostgreSQL RLS.

Platform admins (`role=admin`, `tenant_id=NULL`) may operate cross-tenant.

## Phases

### Phase 0 — Scaffold (done, Week 1)

- [x] `Tenant` model + Alembic migration
- [x] `User.tenant_id`, 2FA, invite columns
- [x] Request middleware + contextvars
- [x] JWT includes `tenant_id` when present
- [x] Seed default tenant (`slug=default`)
- [x] Event bus envelopes include `tenant_id`

### Phase 1 — Backfill user ownership (Week 2–3)

1. Migration: add nullable `tenant_id` to domain tables:
   - `contacts`, `chats`, `messages`, `flows`, `templates`, `campaigns`,
     `broadcasts`, `orders`, `webhooks`
2. Data backfill (run as Alembic data step or one-shot script):
   ```sql
   UPDATE contacts c
   JOIN users u ON u.id = c.user_id
   SET c.tenant_id = u.tenant_id
   WHERE c.tenant_id IS NULL;
   -- repeat pattern per table
   ```
3. Assign orphan users without tenant to `default` tenant (except platform admins).
4. Add composite indexes: `(tenant_id, id)`, `(tenant_id, created_at)` on hot paths (inbox, contacts).

**Downtime:** none if columns are nullable and app still filters by `user_id`.

### Phase 2 — Enforce filters (Week 3–4)

1. Repository/service layer: every list/get scoped with `apply_tenant_filter`.
2. WebSocket fan-out: publish on `tenant:{id}:chat` channels only.
3. Celery tasks: accept `tenant_id` in payload; refuse cross-tenant IDs.
4. Admin APIs: explicit `tenant_id` query param for platform operators.
5. After monitoring for leaks: make `tenant_id` **NOT NULL** on domain tables (new migration).

### Phase 3 — Provisioning & white-label (Week 5+)

1. `POST /api/admin/tenants` provision (create tenant + owner user + default settings).
2. Custom domain → tenant resolution (already stubbed via `Tenant.domain` + middleware).
3. Per-tenant branding JSON (`Tenant.branding`).
4. Feature flags JSON (`Tenant.settings.features`).
5. Usage meters keyed by `tenant_id`.

### Phase 4 — Partners / resellers (later)

1. `partner_id` on tenants.
2. Partner portal scoped to child tenants.
3. Revenue share reports.

## Migration safety checklist

| Step | Gate |
|------|------|
| Add nullable column | Online DDL OK on MySQL 8 (`ALGORITHM=INPLACE` where possible) |
| Backfill in batches | `WHERE id BETWEEN ? AND ?` loops of 5k rows |
| Dual-write period | App writes both `user_id` ownership and `tenant_id` |
| NOT NULL constraint | Only after 0 nulls remaining |
| Drop legacy paths | After 1 full release cycle |

## Rollback strategy

- Phase 0–1: columns are additive → `alembic downgrade` drops them.
- Phase 2 filters: feature-flag `TENANT_ENFORCEMENT=false` to temporarily skip filters if a production incident occurs (implement when Phase 2 lands).
- Never delete `tenants` rows that still have users.

## Testing requirements

| Test | Phase |
|------|-------|
| User in tenant A cannot read tenant B contacts | Phase 2 |
| Platform admin can list all tenants | Phase 2 |
| Middleware resolves `X-Tenant-ID` and JWT claim | Phase 0 ✅ |
| Invite inherits inviter `tenant_id` | Phase 0 ✅ |
| Event envelope includes `tenant_id` | Phase 0 ✅ |

## Seed / local defaults

```
Tenant: Default (slug=default)
  - user@user.com (role=user, tenant_id=1)
  - john@agent.com (role=agent, tenant_id=1)
Admin: admin@admin.com (tenant_id=NULL — platform)
```

## Decision log

| Decision | Choice | Rationale |
|----------|--------|-----------|
| Isolation | App-level filters | Works on MySQL; no RLS |
| Admin tenancy | NULL tenant_id | Superuser escape hatch |
| Shared tables | Single DB, `tenant_id` column | Simpler ops than DB-per-tenant for MVP |
| Channel naming | `tenant:{id}:domain` | Aligns with event bus contracts |

## Exit criteria for “multi-tenant MVP”

- [ ] All domain tables have non-null `tenant_id`
- [ ] Automated isolation tests green
- [ ] Provisioning API creates usable tenant in <5s
- [ ] No cross-tenant data in support audits
