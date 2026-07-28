from drawing.base_drawing import BaseDrawing


class FlowDrawing(BaseDrawing):
    name = "Process Flow"

    def __init__(self, project, flow_renderer=None):
        super().__init__(project)
        self.flow_renderer = flow_renderer

    def render(self):
        print("Rendering Process Flow...")
        if self.flow_renderer:
            self.flow_renderer.render()

