import sys
from pathlib import Path

import pytest
from fastapi import HTTPException

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "backend"))

from app.services.dashboard_service import DashboardService
from app.services.engineering_service import EngineeringService


class DashboardRepositoryStub:
    def get_dashboard_dataset(self):
        return {
            "composite_kpis": {"factory_health_score": 84.96},
            "top_risks": [{"risk": "Installation year data unavailable", "severity": "Low"}],
            "top_opportunities": [{"opportunity": "Expansion candidate"}],
        }

    def get_engineering_kpi(self):
        return {"metadata": {"engine_id": "KPI-001"}}


class EngineeringRepositoryStub:
    def get_dashboard_dataset(self):
        return {
            "building_scorecard": [{"building": "Phase-1 Front Shed (B)"}],
            "department_scorecard": [{"department": "Body Assembly"}],
        }

    def get_equipment_master(self):
        return {"equipment": []}


def test_dashboard_service_returns_existing_health_values() -> None:
    service = DashboardService(DashboardRepositoryStub())

    assert service.get_health() == {"factory_health": 84.96, "factory_status": "Healthy"}


def test_dashboard_service_validates_risks_shape() -> None:
    class InvalidDashboardRepository(DashboardRepositoryStub):
        def get_dashboard_dataset(self):
            return {"composite_kpis": {}, "top_risks": "invalid", "top_opportunities": []}

    service = DashboardService(InvalidDashboardRepository())

    with pytest.raises(HTTPException) as exc:
        service.get_risks()
    assert exc.value.status_code == 400


def test_engineering_service_returns_scorecards() -> None:
    service = EngineeringService(EngineeringRepositoryStub())

    assert service.get_buildings()[0]["building"] == "Phase-1 Front Shed (B)"
    assert service.get_departments()[0]["department"] == "Body Assembly"
