                           Internet
                               │
                         Caddy Reverse Proxy
                               │
            ┌──────────────────┴──────────────────┐
            │                                     │
       Next.js Frontend                    FastAPI Backend
       (Admin / Partner /                      │
        Business / Developer                Service Layer
         Portals)                              │
            │                     ┌─────────────┼─────────────┐
            └──── REST + WS ─────┘             │             │
                                        ┌──────┴──────┐
                                        │  Event Bus  │
                                        │  (Redis Pub/Sub)
                                        └──────┬──────┘
                                               │
                    ┌──────────────────────────┼──────────────────────────┐
                    │                          │                          │
             Core Services           Channel Adapters            Platform Services
                    │                          │                          │
   ┌───────────────┼───────────────┐  ┌────────┼────────┐  ┌────────────┼────────────┐
   │               │               │  │        │        │  │            │            │
PostgreSQL      Redis          Celery   WhatsApp  Telegram  RCS     Billing     Analytics
   │               │               │  │  Adapter   Adapter  Adapter   │            │
   │               │               │  │        │        │  │            │            │
   └───────────────┴───────────────┘  └────────┼────────┘  └────────────┴────────────┘
                                               │
                                    Meta / Telegram / Instagram APIs
                                               │
                                     Provider Webhooks (ingress)

                ┌─────────────────────────────────────────────────────┐
                │                  File Storage (S3/MinIO)            │
                └─────────────────────────────────────────────────────┘

                ┌─────────────────────────────────────────────────────┐
                │             WebSocket Server (real-time)            │
                └─────────────────────────────────────────────────────┘
