# Coding Standards

## Golden Rules

1. **No mixing `async` and `sync` in Celery tasks.** A sync Celery task must NEVER call an `async def` function without wrapping it via `asyncio.run()` or Celery's native async support. Calling `await`-based functions from sync code silently returns a coroutine object, NOT the result.

2. **No secrets in code or seed data.** JWT `SECRET_KEY`, API keys, passwords, payment secrets must all come from environment variables via `config.py`. Hardcoded secrets in `seed.py` or `main.py` are forbidden. API keys must NEVER be included in any Pydantic response model unless it is a dedicated "key creation" response visible only once.

3. **All inputs MUST be validated by a Pydantic schema.** Never accept `data: dict` as a route parameter. Every endpoint must define a Pydantic `BaseModel` for its request body with proper type annotations and validation constraints.

4. **Every paginated endpoint MUST return `total`, `page`, `limit`** alongside the items array. Do not return bare arrays for list endpoints. The frontend needs to know if there are more pages.

5. **Every list endpoint that joins across a relationship MUST avoid N+1 queries.** Use `joinedload()`, `subqueryload()`, or a dedicated query with JOIN + LIMIT for last-message-type patterns. If you loop over results and fire a query inside the loop, you are doing it wrong.

6. **All `datetime` usage MUST be timezone-aware** (`datetime.now(timezone.utc)`). Never use `datetime.utcnow()` — it produces naive datetimes and is removed in Python 3.14+.

7. **No reserved SQL keywords as column names.** `metadata` is a reserved keyword in MySQL and must not be used as a column name. Map it via `Column("metadata", ...)` only with explicit backtick handling, or use a non-reserved name.

8. **All foreign key columns MUST have an explicit index.** Every `ForeignKey` column must also have `index=True` or be indexed via a migration. Unindexed FKs cause full table scans as data grows.

9. **Rate limiting is mandatory on all auth-adjacent endpoints.** `/login`, `/register`, `/forgot-password`, `/reset-password` must have rate limiting (e.g., 5 attempts per minute per IP) to prevent credential stuffing.

10. **Do not duplicate CRUD boilerplate.** The pattern:
    ```python
    for key, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, key, value)
    db.commit()
    db.refresh(obj)
    ```
    must be extracted into a shared `generic_update(db, model_cls, record_id, update_data, owner_filter=None)` utility. There are currently 15+ copies of this in the codebase.

## Architecture & Layering

| Layer | Responsibility | Rules |
|-------|---------------|-------|
| **Endpoint** (`api/endpoints/`) | HTTP concerns only | Parse request, call service, return response. No SQLAlchemy queries. |
| **Service** (`services/`) | Business logic | All queries, mutations, external API calls, validation orchestration. |
| **Worker** (`workers/`) | Async background jobs | Celery tasks only. Never import or call endpoint functions. |
| **Model** (`models/`) | ORM definitions | Column definitions, relationships, table metadata. No business logic. |
| **Schema** (`schemas/`) | Request/response shapes | Pydantic models only. Every endpoint gets at least one request schema and one response schema. |

## File & Code Organization

- **One schema file per domain**, not a monolithic `schemas.py`. Split into `schemas/auth.py`, `schemas/contacts.py`, `schemas/broadcast.py`, etc.
- **One model file per entity**, as currently done — keep that pattern.
- **One service file per domain** for non-trivial logic. Do not put logic in endpoint files.
- **All imports at module top.** Never `import` inside a function body unless it is inside a Celery task that cannot resolve circular imports at module level (in which case, restructure to avoid the cycle).
- **Dead code must be removed.** Unused variables, unreferenced helper functions, collections, and columns must be deleted. Dead code is a liability.

## Naming Conventions

| Thing | Convention | Example |
|-------|-----------|---------|
| Endpoint files | Short plural noun | `contacts.py`, `broadcasts.py` |
| Router variable | `router` | `router = APIRouter(...)` |
| Pydantic schemas | `{Entity}{Action}` | `ContactCreate`, `ContactResponse` |
| Service functions | `{verb}_{noun}` | `send_whatsapp_message`, `confirm_order_payment` |
| Celery tasks | `{verb}_{noun}` | `send_broadcast`, `process_scheduled_campaigns` |
| DB columns | `snake_case` | `meta_message_id`, `is_active` |

## Error Handling

- Every endpoint must return structured errors. Use FastAPI `HTTPException` with appropriate status codes (400 validation, 401 auth, 403 permission, 404 not found, 409 conflict).
- Worker tasks must catch exceptions and use `self.retry(exc=exc)` with `max_retries` and `default_retry_delay`.
- Webhook handlers must distinguish between "verification failed" (return 400) and "processing error" (return 200 + log + dead-letter).
- Do not return `{"error": str(e)}` from a function and then check `if not result` — a truthy dict with an error key passes the falsy check. Use explicit result types.

## Database

- Every FK column must have `index=True` in the model definition.
- Every relationship on a `has_many` side must cascade: `cascade="all, delete-orphan"`.
- Use `pool_pre_ping=True` and configure both `pool_size` and `max_overflow` on the engine.
- Migrations must be generated against the target database (MySQL), not SQLite, to ensure type fidelity.
- Do not define columns that are never read or written (e.g. `assignee_id` when `agent_id` already exists).

## Testing

| Category | Minimum Coverage |
|----------|-----------------|
| Auth flows | Login, register, wrong password, disabled account, duplicate email |
| RBAC | Every role-restricted route tested for both allowed and denied roles |
| CRUD endpoints | Create, read, update, delete, not-found, duplicate |
| Workers | At least one success and one error-path test per Celery task |
| Flow engine | Each node type executed at least once |
| Webhooks | Valid payload, unknown tenant, signature verification failure |

- Test database must use SQLite `:memory:` with `StaticPool` (already set up correctly in `conftest.py`).
- Each test function must be independent — no shared state between tests.
- Async endpoint tests must use `httpx.AsyncClient` with event loop management.
- Name test functions descriptively: `test_{feature}_{scenario}` (e.g. `test_broadcast_send_success`, `test_broadcast_send_missing_relationship`).

## Performance

- All list endpoints must be paginated with `page` + `limit` query params AND return `total` in the response.
- Use `selectinload()` for to-many relationships to avoid N+1.
- Cache hot data (site settings, plans) in Redis using `cache_get_or_set` with sensible TTLs.
- Worker tasks processing many items must yield progress events every N items (e.g. every 10).
- Never iterate over a DB result set and make N individual queries inside the loop.

## Security Checklist (must-verify before any PR)

- [ ] No hardcoded secrets, passwords, API keys, or tokens in code or config committed to git
- [ ] User-facing responses do not leak `api_key`, `password`, `access_token`, or internal IDs
- [ ] Every mutation endpoint verifies object ownership (e.g. `obj.user_id == current_user.id`)
- [ ] Auth endpoints have rate limiting
- [ ] CORS `allow_origins` is restricted in production
- [ ] Webhook signatures are verified before processing payload
- [ ] Pydantic schemas validate every input field (no bare `dict` or `**data`)
- [ ] Celery tasks correctly handle both success and exception paths with `retry`
- [ ] All `datetime` objects are timezone-aware
- [ ] All new migrations are tested against MySQL (not just SQLite)

## PR Review Trigger Words

When reviewing a PR, flag these patterns immediately:

| Pattern | Why |
|---------|-----|
| `send_whatsapp_message` called without `await` | Blocker (same bug found 3 times already) |
| `datetime.utcnow()` | Produces naive datetime |
| `data: dict` in route parameter | No validation |
| `for ... in ...: db.query(...)` inside loop | N+1 query |
| `ForeignKey(...)` without `index=True` | Performance regression |
| `Column("metadata", ...)` | Reserved keyword conflict |
| `import stripe` / `import openai` inside function body | Should be at module top |
| `**data.model_dump()` without `exclude_unset` consideration | May overwrite fields with `None` |
| Any list endpoint returning `List[Model]` without pagination metadata | Frontend can't paginate |
