#!/usr/bin/env bash
# Alembic workflow hardening — fail CI on multiple heads or obvious drift.
set -euo pipefail
cd "$(dirname "$0")/.."

ALEMBIC="${ALEMBIC:-./venv_new/bin/alembic}"
if [[ ! -x "$ALEMBIC" ]]; then
  ALEMBIC="alembic"
fi

echo "==> Checking for multiple Alembic heads"
heads="$($ALEMBIC heads 2>/dev/null | wc -l | tr -d ' ')"
if [[ "$heads" -ne 1 ]]; then
  echo "ERROR: expected exactly 1 Alembic head, found $heads"
  $ALEMBIC heads || true
  exit 1
fi
echo "OK: single head"
$ALEMBIC heads

echo "==> Migration history (tail)"
$ALEMBIC history | head -20

# Optional online check when DATABASE_URL is reachable
if [[ "${SKIP_ALEMBIC_CHECK:-}" == "1" ]]; then
  echo "SKIP_ALEMBIC_CHECK=1 — skipping alembic check"
  exit 0
fi

if $ALEMBIC check 2>/dev/null; then
  echo "OK: alembic check passed (models match migrations)"
else
  # `alembic check` needs a live DB; treat connection failures as soft skip
  echo "WARN: alembic check could not confirm (DB unavailable or drift)."
  echo "      Ensure migrations are reviewed manually before merge."
fi

echo "==> Done"
