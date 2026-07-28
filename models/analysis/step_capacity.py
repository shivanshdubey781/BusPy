from dataclasses import dataclass


@dataclass(slots=True)
class StepCapacity:

    step_number: int

    step_name: str

    machine: str

    cycle_time: float      # min/job

    hourly_capacity: float

    daily_capacity: float

    monthly_capacity: float
