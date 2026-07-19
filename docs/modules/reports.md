# Reports Module

## Business Purpose
Analytics and reporting dashboards for monitoring performance, engagement, and business metrics.

## Screens
- Overview
- Agent Performance
- Response Time
- Campaign Report
- Revenue
- Contacts Growth
- Messages
- Exports
- Scheduled Reports

## Key Features
- Dashboard with Recharts visualizations
- Agent performance metrics
- Response time analytics
- Campaign performance reports
- Revenue tracking
- Contact growth over time
- Message volume analytics
- CSV/PDF exports
- Scheduled report delivery

## Background Jobs
- Daily Reports (Celery Beat)
- Export Reports (Celery)
- Report generation (WeasyPrint for PDF, OpenPyXL for Excel)
