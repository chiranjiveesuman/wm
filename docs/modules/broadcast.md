# Broadcast Module

## Business Purpose
Send one-to-many messages across any channel (WhatsApp, Telegram, RCS, etc.) to a targeted audience with scheduling and delivery tracking.

## Architecture
```
Celery
↓
Redis
↓
Channel Adapter
↓
Provider API
↓
Status Updates
```

## Screens
- Broadcast List
- Create Broadcast
- Schedule Broadcast
- History
- Statistics
- Failed Messages
- Recipients
- Templates

## Key Features
- Create and schedule multi-channel broadcasts
- Audience targeting by segment
- Per-channel delivery statistics
- Failed message retry with channel fallback
- Template support per channel
- Message status tracking across channels

## Background Jobs
- Broadcast sending (Celery)
- Retry failed messages
