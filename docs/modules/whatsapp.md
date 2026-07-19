# WhatsApp Channel Adapter

## Business Purpose
WhatsApp Cloud API connection management, phone number configuration, and message handling via the Channel Adapter interface.

## Implements
`BaseChannelAdapter` — send, receive, webhook ingress, media handling, delivery status mapping.

## Screens
- Connect WhatsApp Business Account
- Phone Numbers
- Connection Health
- Template Approval
- Media Library
- Webhook Logs
- Message Logs

## Key Features
- WhatsApp Business Account OAuth flow
- Phone number registration and management
- Connection health monitoring
- Webhook verification (challenge/response)
- Message send/receive (text, media, interactive, templates)
- Media upload/download
- Delivery status mapping (sent → delivered → read → failed)
- Template submission and approval tracking
- API request/response logging for debugging
