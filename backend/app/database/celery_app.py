import os
from dotenv import load_dotenv
from celery import Celery

load_dotenv()

REDIS_URL = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery = Celery(
    "redis",
    broker="redis://redis:6379/0",
    backend="redis://redis:6379/0",
    include=[
        "app.tasks.profiling",
    ]
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=False,
)

celery.autodiscover_tasks(["app.tasks"])