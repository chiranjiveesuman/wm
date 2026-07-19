# UI/UX Guidelines

## Styling

- **TailwindCSS** with `tailwindcss/forms` and `tailwindcss/typography` plugins
- **shadcn/ui** for UI components (modern, accessible, customizable, no dependency lock)
- **Lucide React** for icons

## Total Screens: ~120–160

### Authentication
Login, Register, Forgot Password, Reset Password, Verify OTP, Email Verification, Two Factor Authentication, Accept Invite, Session Expired, Unauthorized, 403, 404

### Dashboard
Dashboard, Activity Feed, Notifications, Calendar Widget, Recent Conversations, Campaign Summary, Performance Summary, Connection Status, Quick Actions, Shortcuts

### Inbox
Conversation List, Conversation Details, Message Thread, Media Viewer, File Viewer, Contact Details, Notes, Mentions, Assign Agent, Transfer Conversation, Conversation History, Conversation Search, Archived Chats, Pinned Chats, Starred Chats, Deleted Chats, Unread Chats, Templates, Quick Replies, AI Suggestions (optional)

### Contacts
All Contacts, Create Contact, Edit Contact, Import CSV, Export CSV, Merge Contacts, Duplicate Contacts, Tags, Lists, Custom Fields, Activity Timeline, Communication History, Documents, Notes

### Companies (Optional CRM)
Company List, Company Profile, Employees, Associated Contacts, Deals, Documents

### Deals / CRM
Pipelines, Stages, Kanban, Deal Details, Create Deal, Tasks, Activities, Notes, Timeline, Documents, Forecast

### Tasks
My Tasks, Task Details, Calendar, Completed Tasks, Recurring Tasks

### Channels
Channel List, Connect Channel, WhatsApp Config, Telegram Config, Instagram Config, RCS Config, Connection Health, Webhook Logs, Media Library, Message Logs, API Logs

### Partner Portal
Dashboard, Reseller Overview, Tenant Management, White-Label Branding, Custom Domain, SMTP Config, Revenue Reports, Usage Reports, Pricing Plans, Commission Reports

### Developer Portal
API Keys, Webhooks, OAuth Apps, API Playground, SDK Docs, Usage Metrics, Rate Limits, API Logs, App Management

### Platform Admin (Super Admin)
Tenants, Subscriptions, Global Settings, System Health, Queue Monitor, Workers, Feature Flags, Audit Logs, Announcements, Support Tickets, License Management, Domain Management

### Broadcast
Broadcast List, Create Broadcast, Schedule Broadcast, History, Statistics, Failed Messages, Recipients, Templates

### Campaigns
Campaign Dashboard, Campaign Details, Audience, Scheduling, Analytics, Delivery Report, Click Report

### Flow Builder
Flow List, Flow Editor, Node Library, Variables, Executions, Logs, Drafts, Templates, Flow Analytics

### Chatbot
Bots, Triggers, Keywords, Responses, Fallback, Knowledge, Settings, History

### Team
Users, Invite User, Teams, Departments, Roles, Permissions, Online Users, Attendance

### Reports
Overview, Agent Performance, Response Time, Campaign Report, Revenue, Contacts Growth, Messages, Exports, Scheduled Reports

### Billing
Plans, Invoices, Transactions, Payment Methods, Usage, Subscription, Coupons

### Settings
General, Profile, Company, Branding, Email, SMTP, Storage, WhatsApp, API Keys, Webhooks, Audit Logs, Security, Appearance, Localization, Backups, Integrations

### Developer
API Keys, Webhooks, Swagger, Logs, Rate Limits, SDK, OAuth Apps



## Components Used

- **React Flow** — flow builder (nodes, connections, zoom, drag, pan, minimap, selection)
- **React Dropzone** — file uploads
- **React Hook Form + Zod** — forms and validation
- **Recharts** — charts and analytics
- **Sonner** — toast notifications
- **Tiptap** — rich text editor
- **FullCalendar** — calendar
- **dnd-kit** — kanban/deal pipeline drag-and-drop
- **emoji-mart** — emoji picker

## Admin Panel

Single Next.js frontend for all roles, controlled by RBAC:

```
Platform Owner → Platform Admin → Partner → Tenant Owner → Business Admin → Manager → Agents → Support → Marketing → Developer → Viewer
```
