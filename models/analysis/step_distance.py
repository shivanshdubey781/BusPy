from dataclasses import dataclass

@dataclass(slots=True)
class StepDistance:
    """
    Distance travelled during one production step.
    """

    step_number: int

    step_name: str

    source_department: str

    destination_department: str

    source_building: str

    destination_building: str

    source_machine: str = ""

    destination_machine: str = ""

    distance: float = 0.0

    remarks: str = ""
