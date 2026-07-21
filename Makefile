# Omnichannel CPaaS — common developer commands
.PHONY: help backend-test backend-migrate backend-migrate-check frontend-build frontend-lint seed

help:
	@echo "Targets:"
	@echo "  make backend-test           Run pytest"
	@echo "  make backend-migrate        alembic upgrade head"
	@echo "  make backend-migrate-check  scripts/check_migrations.sh"
	@echo "  make frontend-build         next production build"
	@echo "  make frontend-lint          eslint"

backend-test:
	cd backend && SECRET_KEY=$${SECRET_KEY:-test-secret-key} ./venv_new/bin/pytest -q

backend-migrate:
	cd backend && ./venv_new/bin/alembic upgrade head

backend-migrate-check:
	cd backend && bash scripts/check_migrations.sh

frontend-build:
	cd frontend && npm run build

frontend-lint:
	cd frontend && npx eslint .
