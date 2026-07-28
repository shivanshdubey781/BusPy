from fastapi import APIRouter, Depends

from app.config.settings import Settings, get_settings
from app.schemas.version import VersionResponse

router = APIRouter()


@router.get("/version", response_model=VersionResponse)
def version(settings: Settings = Depends(get_settings)) -> VersionResponse:
    return VersionResponse(
        portal_version=settings.portal_version,
        architecture_version=settings.architecture_version,
        architecture_status=settings.architecture_status,
    )
