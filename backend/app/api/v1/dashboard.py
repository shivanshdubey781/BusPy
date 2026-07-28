from typing import Any

from fastapi import APIRouter, Depends, Request

from app.schemas.dashboard import DashboardResponse
from app.services.dashboard_service import DashboardService, get_dashboard_service


router = APIRouter()


@router.get("/summary", response_model=DashboardResponse)
def dashboard_summary(request: Request, service: DashboardService = Depends(get_dashboard_service)) -> dict[str, Any]:
    return service.get_dashboard()
