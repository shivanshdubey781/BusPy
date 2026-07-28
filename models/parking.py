"""=========================================================
Module  : Parking Model
File    : parking.py
Version : 0.0.24
========================================================="""

from pydantic import BaseModel


class Parking(BaseModel):
    parking_id: str
    code: str
    name: str
    vehicle_type: str
    capacity: int
    offset_x: float
    offset_y: float
    length: float
    width: float
