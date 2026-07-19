# Campaigns Module

## Business Purpose
Create and manage marketing campaigns with scheduling, audience targeting, and performance analytics.

## Architecture
```
Scheduling
↓
Queue (Celery)
↓
Workers
↓
Channel Adapter
↓
Provider API
```

## Screens
- Campaign Dashboard
- Campaign Details
- Audience
- Scheduling
- Analytics
- Delivery Report
- Click Report

## Key Features
- Campaign CRUD
- Audience segmentation
- Scheduling and automation
- Delivery tracking
- Click and engagement analytics
- Performance reports

## Background Jobs
- Campaign Processing (Celery Beat)
- Send messages in campaign
