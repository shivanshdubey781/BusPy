"""
=========================================================
Module  : Plot Model
File    : plot.py
Version : 0.0.6
=========================================================
"""

from pydantic import BaseModel


class Plot(BaseModel):

    plot_number: str

    length_m: float

    width_m: float

    area_sqm: float

    location: str

    orientation: str
