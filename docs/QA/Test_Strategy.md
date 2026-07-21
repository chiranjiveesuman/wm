# Test Strategy — Omnichannel CPaaS

**Status:** Complete (Week 1)  
**Owner:** QA  
**Last updated:** 2026-07-21  
**Scope:** Phase 1 foundation through Phase 5 platform services

---

## 1. Objectives

1. Prevent regressions in auth, RBAC, tenancy, messaging, and billing.
2. Keep feedback loops fast: unit/API tests in minutes; E2E nightly.
3. Make “done” measurable via acceptance criteria templates (see sibling doc).
4. Prefer deterministic tests (no live Meta/Stripe/SMTP in CI).

---

## 2. Test pyramid

```
        /\
       /E2E\          Playwright (critical paths) — nightly / pre-release
      /------\
     / API /  \       pytest + httpx/TestClient — every PR
    /  Contract \
   /--------------\
  / Unit / Service \  pure Python / pure TS — every PR
 /------------------\
```

| Layer | Tools | Where | Gate |
|-------|-------|-------|------|
| Unit | pytest, vitest (FE future) | `backend/tests/`, `frontend` (TBD) | PR |
| API / integration | pytest + SQLite TestClient | `backend/tests/` | PR |
| Contract | OpenAPI snapshot (future) | CI | PR (soft) |
| E2E | Playwright | `e2e/` (future) | Nightly |
| Manual exploratory | Checklist | Release candidate | Release |
| Non-functional | k6 / locust, security smoke | `docs/QA/` scripts | Pre-prod |

---

## 3. Environments

| Env | Data | Purpose |
|-----|------|---------|
| Local | Docker Compose + seed users | Dev + unit/API |
| CI | SQLite in-memory (BE), build-only (FE) | PR gate |
| Staging | Anonymized / synthetic | E2E, partner demos |
| Production | Real | Smoke only (health, login) |

Seed accounts (local/staging):

| Role | Email | Password |
|------|-------|----------|
| Admin | admin@admin.com | Password@123 |
| User | user@user.com | password |
| Agent | john@agent.com | password |

---

## 4. Coverage priorities (risk-based)

### P0 — must not break (block release)

- Login / logout / JWT expiry
- 2FA challenge path
- Email verification + password reset token validity
- RBAC: admin/user/agent cannot cross roles
- Tenant isolation (once Phase 2 filters land)
- WhatsApp webhook signature/verify + inbound message persistence
- Order/payment webhook idempotency

### P1 — high

- Contact CRUD, inbox list/send
- Flow engine condition/input nodes
- Broadcast/campaign enqueue
- Invite accept flow

### P2 — medium

- Analytics aggregations
- Settings / branding
- Template CRUD

### P3 — low / cosmetic

- Landing page content
- Chart rendering

---

## 5. Backend test conventions

**Location:** `backend/tests/`  
**Runner:** `cd backend && SECRET_KEY=test ./venv_new/bin/pytest -q`  
**DB:** SQLite `:memory:` via `conftest.py` dependency override — never hits MySQL in unit/API tests.

Patterns:

```python
def test_login_success(client, db_session):
    # arrange user → act POST /api/auth/login → assert 200 + token
```

Rules:

1. One behavior per test function.
2. No network: mock OpenAI, Meta Graph, Stripe, SMTP/Celery (`.delay` no-ops when broker down).
3. Use factories (prefer fixtures) over copy-pasted User rows as suites grow.
4. Name: `test_<action>_<condition>_<expected>`.
5. Assert status code **and** payload shape for public contracts.

Current suites:

| File | Focus |
|------|-------|
| `test_auth.py` | Login, register, 2FA, verify, invite |
| `test_rbac.py` | Role gates |
| `test_flow_engine.py` | Node execution |
| `test_whatsapp.py` | Webhook + auto-flow |
| `test_orders.py` | Admin orders access |
| `test_smoke.py` | Health / import |
| `test_events.py` | Event envelope contracts |
| `test_tenant.py` | Tenant context middleware |

---

## 6. Frontend test conventions

**Current:** TypeScript compile + ESLint + production build (0 errors).  
**Near-term:** Vitest for stores/hooks; Playwright for auth + inbox.

Manual smoke per PR touching UI:

1. Login as each role → lands on correct home
2. 2FA setup/enable/disable on `/user/settings`
3. Accept-invite page with invalid token shows error
4. Session-expired and 403 pages render
5. 404 custom page

---

## 7. CI gates (target)

```yaml
# conceptual — wire in GitHub Actions when CI workstream starts
backend:
  - pip install -r requirements.txt
  - ./scripts/check_migrations.sh
  - SECRET_KEY=ci pytest -q
frontend:
  - npm ci
  - npm run lint
  - npm run build
```

PR cannot merge if any P0 suite fails.

---

## 8. Defect severity

| Sev | Definition | SLA (staging) |
|-----|------------|---------------|
| S1 | Data leak / auth bypass / data loss | Fix before any deploy |
| S2 | Core flow broken (login, send message) | 24h |
| S3 | Feature degraded, workaround exists | Next sprint |
| S4 | Cosmetic / copy | Backlog |

---

## 9. Test data policy

- Never use real customer PII in fixtures.
- Phone numbers: `+1555000xxxx` range.
- Payment tests: Stripe test keys only; assert webhook signature validation with fixtures.
- Reset DB between API tests (already via create/drop metadata).

---

## 10. Definition of done (test angle)

A task is not Done unless:

1. Acceptance criteria from the template are checked.
2. Automated tests exist for P0/P1 behaviors introduced.
3. Manual exploratory notes attached for UI-heavy work.
4. No new flaky tests (rerun 3× green).

---

## 11. Roadmap

| Milestone | Tests to add |
|-----------|--------------|
| Week 1 ✅ | Auth 2FA/OTP/invite, events, tenant context, this strategy |
| Week 2 | Users/teams, invite matrix, settings |
| Week 3–5 | Inbox, WhatsApp adapter depth, WebSocket |
| Week 8–10 | Flow versioning, broadcast retry |
| Week 11–14 | Billing lifecycle, rate limits, multi-tenant isolation suite |

---

## Related documents

- [Acceptance Criteria Templates](./Acceptance_Criteria_Templates.md)
- [Alembic Workflow](../DevOps/Alembic_Workflow.md)
- Module specs under `docs/modules/`
