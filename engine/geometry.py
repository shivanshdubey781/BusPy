"""=========================================================
Module  : Geometry Engine
File    : geometry.py
Version : 0.0.24
Status  : Development
========================================================="""


from core.base_engine import BaseEngine

class GeometryEngine(BaseEngine):
    name = "GeometryEngine"
    def __init__(self):
        self.plot_origin_x = 35
        self.plot_origin_y = 35
        self.scale = 0.60

    def execute(self):
        print("Initializing Geometry Engine...\n")
        print("Geometry Engine Ready.")
        return True
