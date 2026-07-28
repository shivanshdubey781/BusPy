from dataclasses import dataclass, field

from .step_cost import StepCost


@dataclass(slots=True)
class CostResult:

    step_costs: list[StepCost] = field(default_factory=list)

    labour_cost: float = 0.0

    machine_cost: float = 0.0

    power_cost: float = 0.0

    material_handling_cost: float = 0.0

    maintenance_cost: float = 0.0

    factory_overhead: float = 0.0

    monthly_operating_cost: float = 0.0

    production_cost: float = 0.0

    cost_per_bus: float = 0.0

    annual_factory_cost: float = 0.0

    annual_cost: float = 0.0

    most_expensive_stage: str = ""

    bottleneck: str = ""

    target_production: float = 0.0

    calculated: bool = False

    calculation_time: float = 0.0

    utility_cost: float = 0.0

    @property
    def stage_costs(self) -> list[StepCost]:
        return self.step_costs
