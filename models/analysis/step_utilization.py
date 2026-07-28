from dataclasses import dataclass


@dataclass(slots=True)
class StepUtilization:

    step_number: int

    step_name: str

    capacity: float

    available_capacity: float

    utilization: float

    status: str
