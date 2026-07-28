"""=========================================================
Module  : Building Model
File    : building.py
Version : 0.2.0
========================================================="""

from pydantic import BaseModel


class Building(BaseModel):
    building_id: str
    name: str
    length_m: float
    width_m: float
    height_m: float
    purpose: str

    # Set by the layout engine — not in the repository JSON
    page_x: float = 0.0
    page_y: float = 0.0

    model_config = {"arbitrary_types_allowed": True}

    def local_to_page(self, offset_x: float, offset_y: float) -> tuple[float, float]:
        """
        Convert a machine's local offset (metres, SVG-scaled) to
        an absolute SVG page position.

        Args:
            offset_x: Machine offset from building origin (SVG mm)
            offset_y: Machine offset from building origin (SVG mm)

        Returns:
            (page_x, page_y) absolute SVG coordinates in mm
        """
        return self.page_x + offset_x, self.page_y + offset_y
