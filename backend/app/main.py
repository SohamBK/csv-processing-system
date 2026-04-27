from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from app.api.v1.router import api_router
from app.core.logging import setup_logging
from app.middleware.logging import LoggingMiddleware
from app.core.exceptions import global_exception_handler, http_exception_handler
from fastapi import HTTPException
from app.middleware.cors import add_cors_middleware

setup_logging()

app = FastAPI(
    title="CSV Processor API",
    description="Upload CSV, process asynchronously, track job progress",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

#middleware
app.add_middleware(LoggingMiddleware)

#cors
add_cors_middleware(app)

# routes
app.include_router(api_router, prefix="/api/v1")

#exception handlers
app.add_exception_handler(Exception, global_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)