from dataclasses import dataclass, field
from .step_capacity import StepCapacity


@dataclass(slots=True)
class CapacityResult:

    step_capacities: list[StepCapacity] = field(default_factory=list)

    hourly_capacity: float = 0.0

    daily_capacity: float = 0.0

    monthly_capacity: float = 0.0

    bottleneck_step: str = ""

    bottleneck_machine: str = ""

    calculated: bool = False

    calculation_time: float = 0.0
