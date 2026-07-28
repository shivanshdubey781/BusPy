import logging
from typing import Any

from fastapi import APIRouter, Depends, Request

from app.schemas.dashboard import BuildingResponse, DepartmentResponse, EquipmentResponse
from app.services.engineering_service import EngineeringService, get_engineering_service


logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/buildings", response_model=BuildingResponse)
def get_buildings(request: Request, service: EngineeringService = Depends(get_engineering_service)) -> list[dict[str, Any]]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_buildings()


@router.get("/departments", response_model=DepartmentResponse)
def get_departments(request: Request, service: EngineeringService = Depends(get_engineering_service)) -> list[dict[str, Any]]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_departments()


@router.get("/equipment", response_model=EquipmentResponse)
def get_equipment(request: Request, service: EngineeringService = Depends(get_engineering_service)) -> dict[str, Any]:
    logger.info("API Request: %s %s", request.method, request.url.path)
    return service.get_equipment()
