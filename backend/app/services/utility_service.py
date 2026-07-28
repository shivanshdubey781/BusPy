from typing import Any, Callable

from fastapi import Depends, HTTPException

from app.repositories.base import InvalidJSONError, MissingJSONError
from app.repositories.utility_repository import UtilityRepository


def get_utility_repository() -> UtilityRepository:
    return UtilityRepository()


class UtilityService:
    def __init__(self, repository: UtilityRepository) -> None:
        self.repository = repository

    def get_electrical(self) -> dict[str, Any]:
        return self._read(self.repository.get_electrical_summary)

    def get_air(self) -> dict[str, Any]:
        return self._read(self.repository.get_air_summary)

    def get_water(self) -> dict[str, Any]:
        return self._read(self.repository.get_water_summary)

    def get_space(self) -> dict[str, Any]:
        return self._read(self.repository.get_space_summary)

    def get_capex(self) -> dict[str, Any]:
        return self._read(self.repository.get_capex_summary)

    def get_lifecycle(self) -> dict[str, Any]:
        return self._read(self.repository.get_lifecycle_summary)

    def _read(self, reader: Callable[[], dict[str, Any]]) -> dict[str, Any]:
        try:
            payload = reader()
        except MissingJSONError as exc:
            raise HTTPException(status_code=404, detail=f"Missing JSON: {exc.path.name}") from exc
        except InvalidJSONError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not isinstance(payload, dict):
            raise HTTPException(status_code=400, detail="JSON root must be an object")
        return payload


def get_utility_service(repository: UtilityRepository = Depends(get_utility_repository)) -> UtilityService:
    return UtilityService(repository)
