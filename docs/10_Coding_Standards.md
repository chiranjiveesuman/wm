# Coding Standards

## Development Principles

1. Every feature is its own module.
2. Every module owns its models, schemas, services, and API routes.
3. No business logic inside API endpoints.
4. Controllers should only validate requests and call services.
5. Database access goes through a repository layer.
6. Services contain the business logic.
7. Long-running work (broadcasts, imports, exports) always runs in Celery.
8. Every endpoint enforces RBAC permissions.
9. Every database mutation writes an audit log.
10. All APIs are documented through OpenAPI.

## Backend Folder Structure

```
backend/
  app/
    api/
    core/
    db/
    models/
    schemas/
    repositories/
    services/
    permissions/
    middleware/
    workers/
    websocket/
    utils/
    events/
    dependencies/
    exceptions/
    integrations/
    channels/
      base.py            # BaseChannelAdapter interface
      whatsapp/
      telegram/
      instagram/
      facebook/
      rcs/
    modules/
      auth/
      users/
      tenants/
      partners/
      contacts/
      conversations/
      campaigns/
      chatbot/
      broadcast/
      analytics/
      billing/
      templates/
      flow_builder/
      automation/
      developer/
      webhooks/
      settings/
      notifications/
      audit/
      feature_flags/
      marketplace/
      support/
  main.py
  requirements.txt
  alembic/
```

## Frontend Folder Structure

```
frontend/
  app/
  components/
  features/
  hooks/
  lib/
  services/
  stores/
  types/
  utils/
  providers/
  public/
  styles/
  middleware.ts
```

## Module Template

Each module document should include:
- Business purpose
- Scope (in/out)
- Navigation
- Screen inventory
- User stories
- Functional requirements
- RBAC and permissions
- Database entities
- API endpoints
- Frontend components
- Backend services
- Validation rules
- Background jobs
- Edge cases
- Acceptance criteria
- Testing checklist
- Future enhancements
