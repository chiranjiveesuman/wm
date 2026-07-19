# Conversations Module

## Business Purpose
Manage message threads between agents and customers, including routing, status, and history.

## Key Features
- Multi-channel conversation threading (WhatsApp, Telegram, Instagram, RCS, etc.)
- Webhook ingestion and normalization via Channel Adapter
- Message status tracking (sent, delivered, read, failed) per channel
- Conversation history with channel metadata
- Media attachment handling (per channel constraints)
- Conversation assignment and transfer between agents
- Template message sending (channel-specific templates)
- SLA tracking, escalation, and priority management
- Merge/close/reopen conversations

## Real-Time
WebSockets for live chat updates, typing indicators, and online status.

## Background Jobs
- Send Message (Celery)
- Broadcast messages (Celery)
