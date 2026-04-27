from fastapi import APIRouter
from app.api.v1.health.routes import router as health_router
from app.api.v1.jobs.routes import router as jobs_router

api_router = APIRouter()

api_router.include_router(health_router, prefix="/health", tags=["Health"])
api_router.include_router(jobs_router, prefix="/jobs", tags=["Jobs"])