from fastapi import APIRouter

from app.api import dashboard as dashboard_api
from app.api import engineering, layout, utilities
from app.api.v1 import dashboard, health, reports, version

api_router = APIRouter()
api_router.include_router(health.router, tags=["system"])
api_router.include_router(version.router, tags=["system"])
api_router.include_router(dashboard_api.router, tags=["dashboard"])
api_router.include_router(engineering.router, tags=["engineering"])
api_router.include_router(layout.router, tags=["layout"])
api_router.include_router(utilities.router, tags=["utilities"])
api_router.include_router(dashboard.router, prefix="/dashboard", tags=["dashboard"])
api_router.include_router(reports.router, prefix="/reports", tags=["reports"])
