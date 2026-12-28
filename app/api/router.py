from fastapi import APIRouter

from app.api.health import health_router
from app.api.v1.router import api_router as v1_router

central_router = APIRouter()

# System Routers
central_router.include_router(health_router)

# /v1
central_router.include_router(v1_router, prefix="/api/v1")
