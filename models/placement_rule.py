"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Placement Rule Model
-------------------------------------------------------
"""

from dataclasses import dataclass

from enums.placement_strategy import PlacementStrategy


@dataclass(slots=True)
class PlacementRule:

    machine_group: str

    building: str

    strategy: PlacementStrategy

    start_x: float
    start_y: float

    spacing_x: float = 0.0
    spacing_y: float = 0.0

    rows: int = 1
    columns: int = 1
