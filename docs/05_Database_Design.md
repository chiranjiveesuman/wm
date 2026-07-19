# Database Design

**PostgreSQL 17**

Reasons: stable, ACID, excellent indexing, JSON support, full text search, mature ecosystem.

## Expected Tables (80–120)

### Core Platform
```
users
roles
permissions
role_permissions
user_roles
teams
departments
```

### Multi-Tenancy
```
tenants
tenant_settings
tenant_branding
tenant_domains
plans
plan_features
subscriptions
subscription_usage
```

### Channels (Adapter Pattern)
```
channels
channel_providers
channel_accounts
channel_webhooks
channel_credentials
phone_numbers
```

### CRM
```
contacts
contact_tags
tags
contact_custom_fields
contact_merge_logs
companies
deals
deal_pipelines
deal_stages
notes
activities
tasks
calendars
```

### Conversations & Messaging
```
conversations
conversation_participants
messages
message_status
attachments
message_templates
template_categories
template_variables
template_localizations
```

### Campaigns & Broadcasts
```
campaigns
campaign_audiences
campaign_logs
campaign_schedules
broadcasts
broadcast_recipients
broadcast_logs
```

### Automation
```
automation_rules
automation_triggers
automation_actions
automation_executions
flow_definitions
flow_nodes
flow_edges
flow_executions
flow_debug_logs
chatbots
chatbot_sessions
```

### Billing
```
wallets
wallet_transactions
payment_methods
payments
invoices
invoice_items
coupons
tax_rates
```

### Developer Platform
```
api_keys
api_key_permissions
api_logs
oauth_clients
oauth_tokens
webhook_endpoints
webhook_deliveries
```

### Platform Administration
```
activity_logs
audit_logs
feature_flags
settings
notifications
notification_templates
support_tickets
```

Additional tables expected for reporting, analytics, and marketplace features.
