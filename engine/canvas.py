"""=========================================================
Module  : Canvas Engine
File    : canvas.py
Version : 0.0.16
Status  : Development
========================================================="""


class Canvas:
    def __init__(
        self,
        width=420,
        height=297,
        unit="mm"
    ):
        self.width = width
        self.height = height
        self.unit = unit

    def initialize(self):
        print("Initializing Drawing Canvas...\n")
        print(f"Canvas Size : {self.width} x {self.height} {self.unit}")
        print("Drawing Canvas Ready.")
        return True
