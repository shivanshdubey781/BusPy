import logging
from typing import Any

from fastapi import APIRouter, Depends, Request

from app.schemas.dashboard import AirResponse, CAPEXResponse, ElectricalResponse, LifecycleResponse, SpaceResponse, WaterResponse
from app.services.utility_service import UtilityService, get_utility_service


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/electrical", response_model=ElectricalResponse)
def get_electrical(request: Request, service: UtilityService = Depends(get_utility_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_electrical()


@router.get("/air", response_model=AirResponse)
def get_air(request: Request, service: UtilityService = Depends(get_utility_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_air()


@router.get("/water", response_model=WaterResponse)
def get_water(request: Request, service: UtilityService = Depends(get_utility_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_water()


@router.get("/space", response_model=SpaceResponse)
def get_space(request: Request, service: UtilityService = Depends(get_utility_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_space()


@router.get("/capex", response_model=CAPEXResponse)
def get_capex(request: Request, service: UtilityService = Depends(get_utility_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_capex()


@router.get("/lifecycle", response_model=LifecycleResponse)
def get_lifecycle(request: Request, service: UtilityService = Depends(get_utility_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_lifecycle()
