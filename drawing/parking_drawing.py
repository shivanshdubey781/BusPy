from drawing.base_drawing import BaseDrawing


class ParkingDrawing(BaseDrawing):
    name = "Parking Drawing"

    def __init__(self, project, parking_renderer=None):
        super().__init__(project)
        self.parking_renderer = parking_renderer

    def render(self):
        print("Rendering Parking Drawing...")
        if self.parking_renderer:
            self.parking_renderer.render()

