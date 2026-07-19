# Design: Alembic Migrations + Backend Test Harness

**Date:** 2026-07-14
**Status:** Approved by user, pending implementation plan
**Scope:** First sub-project from STATUS.md §11 "Blocking/high-risk" gaps. Backend only.

## Problem

1. DB schema is created via `Base.metadata.create_all()` on app startup (`backend/app/main.py:73`). No migration history exists — no Alembic. Any future schema change has no rollback path and no way to track what changed when.
2. Zero automated tests exist anywhere in the repo (backend or frontend). Any refactor or feature addition is unverified beyond manual smoke-testing.

Both are prerequisites for building the rest of STATUS.md §11 safely (multi-tenancy, RBAC, CRM, billing, etc. all mean schema changes and new business logic that need a safety net).

## Out of scope this round

- Frontend tests (Vitest/RTL/Playwright) — TS + build + lint remain the frontend safety net for now.
- CI pipeline wiring — no CI exists yet in this repo; tests run locally for now.
- Full route coverage — first pass targets highest-risk areas only (see below), not all 64 endpoints.
- Any other STATUS.md §11 item (Celery, multi-tenancy, RBAC, payment gateways, etc.) — separate sub-projects.

## 1. Alembic

**Setup:**
- `backend/alembic/` directory + `backend/alembic.ini`
- `alembic/env.py` imports `DATABASE_URL` from `app.core.config` (single source of truth, no duplicated connection string) and sets `target_metadata = Base.metadata` — picks up all 13 models via `app/models/__init__.py`

**Bootstrapping the baseline (chosen approach: autogenerate + stamp):**
1. `alembic revision --autogenerate -m "initial schema"` against current models
2. Manually review the generated migration file before accepting it. Specific things to check:
   - `Chat.message_metadata` and `Order.order_metadata` map to DB column name `"metadata"` (renamed in code because `metadata` is reserved on SQLAlchemy's `Base` — confirm the migration's `sa.Column(...)` uses `name="metadata"` correctly)
   - JSON columns (`nodes`, `edges`, `settings`, `variables`, etc.) generate with the right type for MySQL
   - No unexpected DROP/ALTER on columns that already exist
3. Existing dev DB already matches this schema (it was built via `create_all`), so no data migration is needed — run `alembic stamp head` to mark it as up to date without replaying the migration
4. Remove `Base.metadata.create_all(bind=engine)` from `main.py:73`
5. Update README: schema bootstrap is now `alembic upgrade head` (fresh installs) instead of relying on app-startup `create_all`

**Going forward:** any model change → `alembic revision --autogenerate` → manual review → commit migration file alongside the model change in the same unit of work.

## 2. Backend test harness

**Framework:** pytest + pytest-asyncio (FastAPI has async routes) + httpx (already a dependency) as the test client.

**Test database:** SQLite in-memory, one engine per test session, schema created via `Base.metadata.create_all()` directly against the SQLite engine — **not** via Alembic. Rationale: the test DB is fully ephemeral and recreated every run; migration history is meaningless there. This is intentionally decoupled from the Alembic setup in part 1, which governs the real dev/prod database only.

Known tradeoff accepted: SQLite has minor dialect differences from MySQL (JSON handling, some constraint behaviors). Acceptable for this phase given speed/simplicity win; can revisit with Testcontainers-MySQL later if a real dialect-specific bug slips through.

**Structure:**
```
backend/tests/
├── conftest.py          # SQLite engine fixture, get_db dependency override, FastAPI TestClient fixture
├── test_auth.py         # login, JWT issuance/validation, register
├── test_rbac.py         # require_role gate — allowed/denied cases per role
├── test_flow_engine.py  # node execution: condition, set_tag, input (only implemented node types — see addendum)
├── test_whatsapp.py     # webhook ingestion, auto-flow trigger
└── test_orders.py       # orders CRUD/list
```

**conftest.py mechanics:**
- `engine = create_engine("sqlite:///:memory:", connect_args={"check_same_thread": False}, poolclass=StaticPool)`
- Fixture creates schema before each test module, drops after
- FastAPI `app.dependency_overrides[get_db] = override_get_db`
- Each test function runs inside a transaction that's rolled back at teardown (test isolation)

**requirements.txt additions:** `pytest`, `pytest-asyncio`. (`httpx` already present.)

**First-pass coverage priority** (highest risk/value per audit findings, not exhaustive):
1. Auth — login, JWT issuance, invalid credentials
2. RBAC — `require_role` allows/denies correctly per role
3. Flow engine — node execution correctness (this is the most complex piece of business logic in the codebase)
4. WhatsApp webhook — payload parsing, auto-flow trigger firing
5. Orders — CRUD/list correctness

## Error handling / edge cases

- Alembic autogenerate output is never trusted blindly — manual diff review is a required step before the migration is committed, specifically for the two reserved-word column renames.
- Test failures must be isolated: a failing test must not leave the in-memory DB in a state that breaks the next test (transaction-per-test rollback handles this).

## Addendum (2026-07-14, found during plan-writing)

`app/services/flow_engine.py`'s `NODE_TYPES` dict lists 10 node types, but `execute_flow()` only has an `elif node_type == ...` branch for 6: `send_message`, `condition`, `request_api`, `ai_response`, `set_tag`, `input`. `save_variable`, `google_sheet`, `phonebook`, `reset_flow` have no execution logic — dead entries. STATUS.md corrected accordingly (was wrongly marked all-10-complete).

Test scope adjusted: `test_flow_engine.py` covers `condition`, `set_tag`, `input` (no outbound HTTP). `send_message`, `ai_response`, `request_api` call out to `graph.facebook.com` / AI providers / arbitrary URLs via `httpx` — covering those needs `httpx` mocking, deferred out of this first pass to keep scope tight (YAGNI); can be added in a follow-up once this harness exists.

## Testing this sub-project itself

- After Alembic setup: run `alembic upgrade head` against a throwaway DB and confirm schema matches what `create_all` currently produces (manual diff or `alembic check`)
- After test harness setup: write the 5 test files above, run `pytest`, confirm green, confirm a deliberately-broken assertion actually fails (sanity check the harness itself isn't a no-op)
