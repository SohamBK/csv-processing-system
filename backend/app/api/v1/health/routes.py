from app.core.response import success_response
from fastapi import APIRouter
from sqlalchemy import text
from fastapi import Depends
from app.db.dependencies import get_db
from app.workers.job_worker import simulate_long_task

router = APIRouter()

@router.get("/")
async def health_check():
    return success_response(
        data={"status": "ok"},
        message="Health check passed"
    )

@router.get("/db-health")
async def db_health_check(db = Depends(get_db)):
    db.execute(text("SELECT 1"))
    return {"status": "ok", "db": "connected"}

@router.get("/celery-test")
async def celery_test():
    """
    Test Celery by triggering a background task.
    Returns the task ID for monitoring.
    """
    # to test celery setup
    task = simulate_long_task.delay(3)

    return success_response(
        data={"taskId": task.id},
        message="Celery task triggered"
    )