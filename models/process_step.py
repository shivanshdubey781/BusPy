from dataclasses import dataclass


@dataclass
class ProcessStep:

    id: str
    name: str

    source_department: str
    destination_department: str

    machine_group: str

    sequence: int

    cycle_time: float = 0.0
