from dataclasses import dataclass

@dataclass(slots=True)
class StepTravel:

    step_number: int

    step_name: str

    transport_mode: str

    distance: float

    speed: float

    travel_time: float
