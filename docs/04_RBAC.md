# RBAC (Role-Based Access Control)

Implementation: Custom RBAC — do not use a third-party package. Build it yourself for full control.

```
Role
↓
Permissions
↓
Middleware
↓
Decorator
```

Example: `@permission_required("contacts.create")`

Use RBAC middleware to enforce permissions on every endpoint.

## Roles

```
Super Admin
Platform Admin
Tenant Owner
Business Admin
Sales Manager
Support Manager
Sales Agent
Support Agent
Marketing
Campaign Manager
Bot Builder
Finance
Developer
Viewer
Auditor
Guest
```

## Permissions

```
Dashboard
Contacts
Contacts Create
Contacts Delete
Contacts Import
Contacts Export
Messages Send
Messages Delete
Templates Manage
Campaign Create
Campaign Delete
Broadcast
Flow Builder
Chatbot
Analytics
Billing
Users
Roles
Permissions
Audit Logs
Settings
API Keys
Developer Access
Webhook
Storage
Reports
Export
Import
Queue
Workers
Tenant
Subscription
Payments
Invoices
```

Expect around **250–350 permissions** across the full system.
