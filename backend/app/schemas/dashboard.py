from typing import Any

from pydantic import BaseModel, RootModel


class FrozenPayload(RootModel[dict[str, Any]]):
    pass


class FrozenListPayload(RootModel[list[dict[str, Any]]]):
    pass


class DashboardResponse(FrozenPayload):
    pass


class KPIResponse(FrozenPayload):
    pass


class BuildingResponse(RootModel[list[dict[str, Any]]]):
    pass


class DepartmentResponse(RootModel[list[dict[str, Any]]]):
    pass


class EquipmentResponse(FrozenPayload):
    pass


class ElectricalResponse(FrozenPayload):
    pass


class AirResponse(FrozenPayload):
    pass


class WaterResponse(FrozenPayload):
    pass


class SpaceResponse(FrozenPayload):
    pass


class CAPEXResponse(FrozenPayload):
    pass


class LifecycleResponse(FrozenPayload):
    pass


class DashboardHealthResponse(BaseModel):
    factory_health: float | None
    factory_status: str


class RiskResponse(FrozenListPayload):
    pass


class OpportunityResponse(FrozenListPayload):
    pass
