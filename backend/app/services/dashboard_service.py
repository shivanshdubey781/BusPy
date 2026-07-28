import logging
from typing import Any

from fastapi import Depends, HTTPException

from app.repositories.base import InvalidJSONError, MissingJSONError
from app.repositories.dashboard_repository import DashboardRepository


logger = logging.getLogger(__name__)


def get_dashboard_repository() -> DashboardRepository:
    return DashboardRepository()


class DashboardService:
    def __init__(self, repository: DashboardRepository) -> None:
        self.repository = repository

    def get_dashboard(self) -> dict[str, Any]:
        return self._read(self.repository.get_dashboard_dataset)

    def get_kpi(self) -> dict[str, Any]:
        return self._read(self.repository.get_engineering_kpi)

    def get_health(self) -> dict[str, Any]:
        dataset = self.get_dashboard()
        composite = self._require_object(dataset, "composite_kpis")
        factory_health = composite.get("factory_health_score")
        return {
            "factory_health": factory_health,
            "factory_status": self._factory_status(factory_health),
        }

    def get_risks(self) -> list[dict[str, Any]]:
        dataset = self.get_dashboard()
        risks = dataset.get("top_risks")
        if not isinstance(risks, list):
            self._validation_failure("top_risks must be a list")
        return risks

    def get_opportunities(self) -> list[dict[str, Any]]:
        dataset = self.get_dashboard()
        opportunities = dataset.get("top_opportunities")
        if not isinstance(opportunities, list):
            self._validation_failure("top_opportunities must be a list")
        return opportunities

    def _read(self, reader: Any) -> dict[str, Any]:
        try:
            payload = reader()
        except MissingJSONError as exc:
            raise HTTPException(status_code=404, detail=f"Missing JSON: {exc.path.name}") from exc
        except InvalidJSONError as exc:
            raise HTTPException(status_code=400, detail=str(exc)) from exc
        if not isinstance(payload, dict):
            self._validation_failure("JSON root must be an object")
        return payload

    def _require_object(self, payload: dict[str, Any], key: str) -> dict[str, Any]:
        value = payload.get(key)
        if not isinstance(value, dict):
            self._validation_failure(f"{key} must be an object")
        return value

    def _validation_failure(self, message: str) -> None:
        logger.warning("Validation Failure: %s", message)
        raise HTTPException(status_code=400, detail=message)

    def _factory_status(self, factory_health: Any) -> str:
        if not isinstance(factory_health, (int, float)):
            return "Unknown"
        if factory_health >= 80:
            return "Healthy"
        if factory_health >= 60:
            return "Watch"
        return "Critical"


def get_dashboard_service(repository: DashboardRepository = Depends(get_dashboard_repository)) -> DashboardService:
    return DashboardService(repository)
