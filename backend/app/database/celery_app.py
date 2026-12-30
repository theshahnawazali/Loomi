import os
from dotenv import load_dotenv
from celery import Celery

load_dotenv

REDIS_URL = os.getenv("REDIS_URL")

# Configure Celery with Redis as the message broker and result backend.
celery = Celery(
    "redis",
    broker=REDIS_URL,
    backend=REDIS_URL,
    include=[
        "app.tasks.profiling",
        "app.tasks.run_training",
        "app.tasks.save_config",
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