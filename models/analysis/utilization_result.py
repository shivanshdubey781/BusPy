from dataclasses import dataclass, field

from .step_utilization import StepUtilization

@dataclass(slots=True)
class UtilizationResult:

    step_utilizations: list[StepUtilization] = field(default_factory=list)

    target_production: float = 0.0

    peak_step: str = ""

    peak_utilization: float = 0.0

    peak_status: str = ""

    calculated: bool = False

    calculation_time: float = 0.0
