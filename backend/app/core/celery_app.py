from celery import Celery
from app.core.config import settings

celery_app = Celery(
    "whatscrm",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,
    task_soft_time_limit=240,
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    beat_schedule={
        "retry-failed-broadcasts": {
            "task": "app.workers.broadcast.retry_failed_broadcasts",
            "schedule": 300.0,
        },
        "process-scheduled-campaigns": {
            "task": "app.workers.campaign.process_scheduled_campaigns",
            "schedule": 60.0,
        },
    },
)

celery_app.autodiscover_tasks(["app.workers"])
