import logging
from typing import Any

from fastapi import APIRouter, Depends, Request

from app.schemas.dashboard import DashboardHealthResponse, DashboardResponse, KPIResponse, OpportunityResponse, RiskResponse
from app.services.dashboard_service import DashboardService, get_dashboard_service


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/dashboard", response_model=DashboardResponse)
def get_dashboard(request: Request, service: DashboardService = Depends(get_dashboard_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_dashboard()


@router.get("/dashboard/health", response_model=DashboardHealthResponse)
def get_dashboard_health(request: Request, service: DashboardService = Depends(get_dashboard_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_health()


@router.get("/dashboard/risks", response_model=RiskResponse)
def get_dashboard_risks(request: Request, service: DashboardService = Depends(get_dashboard_service)) -> list[dict[str, Any]]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_risks()


@router.get("/dashboard/opportunities", response_model=OpportunityResponse)
def get_dashboard_opportunities(request: Request, service: DashboardService = Depends(get_dashboard_service)) -> list[dict[str, Any]]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_opportunities()


@router.get("/kpi", response_model=KPIResponse)
def get_kpi(request: Request, service: DashboardService = Depends(get_dashboard_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_kpi()
