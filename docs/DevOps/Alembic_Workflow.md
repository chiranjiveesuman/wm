# Alembic Workflow Hardening

**Status:** Complete (Week 1)  
**Owner:** DevOps / Backend  
**Last updated:** 2026-07-21

## Goals

1. Schema changes only via Alembic — never `create_all()` in production.
2. Every PR that touches models ships a migration (or explicitly justifies why not).
3. Upgrade / downgrade are reversible and documented.
4. Local, CI, and prod use the same revision chain.

## Layout

```
backend/
├── alembic.ini
├── alembic/
│   ├── env.py              # wires settings.DATABASE_URL + Base.metadata
│   ├── script.py.mako
│   └── versions/
│       ├── 20e4eb603978_initial_schema.py
│       ├── 2a1b5c6d7e8f_add_broadcasts_table.py
│       └── 3c4d5e6f7a8b_tenant_2fa_invite_fields.py
└── scripts/
    └── check_migrations.sh
```

## Daily developer workflow

```bash
cd backend
source venv_new/bin/activate   # or: ./venv_new/bin/...

# 1. Edit models under app/models/
# 2. Generate migration
alembic revision --autogenerate -m "short description"

# 3. Manually review the file under alembic/versions/
#    - No accidental drop_table / drop_column
#    - Reserved renames (metadata) preserved
#    - Indexes / FKs present for new columns

# 4. Apply locally
alembic upgrade head

# 5. Smoke-test downgrade once
alembic downgrade -1
alembic upgrade head
```

## Commands cheat-sheet

| Command | Purpose |
|---------|---------|
| `alembic current` | Show DB revision |
| `alembic history` | Full chain |
| `alembic heads` | Detect multiple heads (merge needed) |
| `alembic upgrade head` | Apply pending migrations |
| `alembic upgrade +1` | Apply one step |
| `alembic downgrade -1` | Roll back one step |
| `alembic stamp head` | Mark DB as current without running SQL (bootstrap only) |
| `alembic check` | Fail if models ≠ migrations (Alembic ≥ 1.9) |

## Hardening rules

1. **Never edit a migration that has already been applied in shared environments.** Create a new revision instead.
2. **One logical change per revision** (e.g. "add tenants + user.tenant_id" is OK; mixing unrelated tables is not).
3. **Autogenerate is a draft.** Always open the file and verify.
4. **`create_all()` is test/seed only.** Production boots with `alembic upgrade head` in the container entrypoint.
5. **Multiple heads:** if two branches each added a revision, run:
   ```bash
   alembic merge -m "merge heads" heads
   ```
6. **Data migrations** go in the same revision after `op.add_column`, using `op.get_bind()` + raw SQL / ORM. Keep them idempotent.
7. **Secrets:** `DATABASE_URL` comes from env / `.env`. Never hardcode credentials in `alembic.ini`.

## CI checklist

```bash
# backend job
./scripts/check_migrations.sh
pytest -q
```

`check_migrations.sh` fails the build when:

- There is more than one Alembic head
- `alembic check` reports model/migration drift (when DB is available)

## Rollback runbook

1. Identify bad revision: `alembic history`
2. Confirm app can run on previous schema (feature flags / deploy previous image if needed)
3. `alembic downgrade <previous_revision>`
4. Redeploy previous app image
5. Open incident note with revision IDs

## Bootstrap existing DB

If the database was created with the old `create_all()` path and already matches `head`:

```bash
alembic stamp head
```

Do **not** run `upgrade head` on a DB that already has the tables — it will fail on `CREATE TABLE`.

## Environment variables

| Variable | Example |
|----------|---------|
| `DATABASE_URL` | `mysql+pymysql://user:pass@localhost/whatscrm` |
| `SECRET_KEY` | required by app; not used by Alembic |

## Related

- Multi-tenant column rollout: [Multi_Tenant_Migration_Plan.md](./Multi_Tenant_Migration_Plan.md)
- Baseline design: `docs/superpowers/plans/2026-07-14-alembic-migrations-test-harness.md`
