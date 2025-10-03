"""
Celery application configuration
"""
from celery import Celery
from config.settings import settings

# Create Celery instance
celery_app = Celery(
    "aureliahr",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=['app.workflows.tasks']
)

# Celery configuration
celery_app.conf.update(
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    task_track_started=True,
    task_time_limit=30 * 60,  # 30 minutes
    task_soft_time_limit=25 * 60,  # 25 minutes
    worker_prefetch_multiplier=1,
    worker_max_tasks_per_child=1000,
    beat_schedule={
        'check-pending-leaves': {
            'task': 'app.workflows.tasks.check_pending_leaves',
            'schedule': 3600.0,  # Run every hour
        },
        'escalate-grievances': {
            'task': 'app.workflows.tasks.escalate_grievances',
            'schedule': 86400.0,  # Run daily
        },
        'generate-monthly-payroll': {
            'task': 'app.workflows.tasks.generate_monthly_payroll',
            'schedule': 2592000.0,  # Run monthly
        },
    },
)

if __name__ == '__main__':
    celery_app.start()


