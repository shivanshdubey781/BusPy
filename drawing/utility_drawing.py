from drawing.base_drawing import BaseDrawing


class UtilityDrawing(BaseDrawing):
    name = "Utility Drawing"

    def __init__(self, project, utility_renderer=None):
        super().__init__(project)
        self.utility_renderer = utility_renderer

    def render(self):
        print("Rendering Utility Drawing...")
        if self.utility_renderer:
            self.utility_renderer.render()

