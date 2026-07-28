"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Flow Step Model
-------------------------------------------------------
"""

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class FlowStep:
    """Represents one production flow step."""

    sequence: int

    name: str

    from_department: str

    to_department: str

    # Filled by Flow Engine

    from_building: Any = field(default=None)

    to_building: Any = field(default=None)

    from_center: Any = field(default=None)

    to_center: Any = field(default=None)

    # Filled by Distance Engine

    distance: float = field(default=0.0)
