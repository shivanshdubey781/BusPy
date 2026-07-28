from drawing.base_drawing import BaseDrawing


class MachineDrawing(BaseDrawing):
    name = "Machine Layout"

    def __init__(self, project, machine_renderer=None):
        super().__init__(project)
        self.machine_renderer = machine_renderer

    def render(self, sheet_layout=None, smart_result=None, factory_intelligence_result=None):
        print("Rendering Machine Layout...")
        if self.machine_renderer:
            try:
                self.machine_renderer.render(sheet_layout, smart_result, factory_intelligence_result)
            except TypeError:
                try:
                    self.machine_renderer.render(sheet_layout, smart_result)
                except TypeError:
                    self.machine_renderer.render()
