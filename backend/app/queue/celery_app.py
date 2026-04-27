from celery import Celery
import os

# redis for queue
redis_url = os.getenv("REDIS_URL", "redis://redis:6379/0")

celery = Celery(
    "csv_processor",
    broker=redis_url,
    backend=redis_url,
    include=["app.workers.job_worker"]
)

celery.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="UTC",
    enable_utc=True,
)

if __name__ == "__main__":
    celery.start()