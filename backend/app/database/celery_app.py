from celery import Celery

# Configure Celery with Redis as the message broker and result backend.
celery = Celery(
    "redis",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0",
    include=[
        "app.tasks.profiling",
        "app.tasks.run_training"
    ]
)

# Configure task serialization and timezone settings.
celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=False,
)

# Automatically discover tasks from the app.tasks package.
celery.autodiscover_tasks(["app.tasks",])