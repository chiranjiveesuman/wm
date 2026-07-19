# Flow Builder Module

## Business Purpose
Visual drag-and-drop automation builder for creating chatbot flows, conditional logic, and automated messaging sequences.

## Screens
- Flow List
- Flow Editor
- Node Library
- Variables
- Executions
- Logs
- Drafts
- Templates
- Flow Analytics

## Implementation
Uses **React Flow** for the visual editor — handles nodes, connections, zoom, drag, pan, minimap, and selection.

You build the execution engine behind it.

## Key Features
- Visual node-based flow editor
- Condition nodes (if/else logic)
- Variable support
- Action nodes (send message, update contact, etc.)
- Flow execution engine
- Execution logs and history
- Draft and version management
- Flow analytics

## Background Jobs
- Flow execution (Celery)
