from dataclasses import dataclass, field
from .step_travel import StepTravel

@dataclass(slots=True)
class TravelResult:

    total_travel_time: float = 0.0

    total_travel_cost: float = 0.0

    step_travels: list[StepTravel] = field(default_factory=list)

    calculated: bool = False

    calculation_time: float = 0.0
