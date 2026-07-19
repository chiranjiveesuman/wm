# Docker Architecture

## Services

```
Frontend (Next.js)
Backend (FastAPI)
PostgreSQL
Redis
Celery Worker
Celery Beat
Flower
Caddy
MinIO
Mailpit (or Mailhog for dev)
PgAdmin (dev only)
Prometheus
Grafana
Loki
Promtail
Watchtower (optional)
```

Development compose includes convenience tools (Mailpit, PgAdmin). Production compose omits those and uses managed services where appropriate.

## Docker Compose Structure

```
cpaas-platform/
├── docker/
├── caddy/
├── frontend/
├── backend/
└── docker-compose.yml
```

All services have official Docker images.
