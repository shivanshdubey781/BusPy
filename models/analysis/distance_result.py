from dataclasses import dataclass, field

from .step_distance import StepDistance


@dataclass(slots=True)
class DistanceResult:

    total_material_travel: float = 0.0

    step_distances: list[StepDistance] = field(default_factory=list)

    calculated: bool = False

    calculation_time: float = 0.0
