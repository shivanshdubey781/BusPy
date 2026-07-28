"""=========================================================
Module  : Road Model
File    : road.py
Version : 0.0.24
========================================================="""

from pydantic import BaseModel


class Road(BaseModel):
    road_id: str
    code: str
    name: str
    width_m: float
    length_m: float
    offset_x: float
    offset_y: float
    length: float
    width: float
    surface: str
