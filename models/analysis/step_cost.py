from dataclasses import dataclass


@dataclass(slots=True)
class StepCost:

    step_number: int

    step_name: str

    department: str

    travel_cost: float

    labour_cost: float

    machine_cost: float

    power_cost: float

    total_cost: float

    utilization: float

    available_capacity: float
