# Contacts Module

## Business Purpose
Manage customer contact information, segmentation, and communication history.

## Screens
- All Contacts
- Create Contact
- Edit Contact
- Import CSV
- Export CSV
- Merge Contacts
- Duplicate Contacts
- Tags
- Lists
- Custom Fields
- Activity Timeline
- Communication History
- Documents
- Notes

## Key Features
- Full contact CRUD
- Multi-channel profile (WhatsApp number, Telegram ID, Instagram handle, etc.)
- CSV import/export (Celery for large imports)
- Contact merge and duplicate detection
- Tagging and list segmentation
- Custom fields support
- Activity timeline per contact
- Cross-channel communication history

## Background Jobs
- Import Contacts (Celery)
- Export CSV (Celery)
