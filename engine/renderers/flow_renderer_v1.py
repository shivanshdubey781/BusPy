"""
=========================================================
Legacy Flow Renderer
=========================================================
"""

from .base_renderer import BaseRenderer
from engine.renderers.flow_style import MATERIAL


class FlowRenderer(BaseRenderer):

    def draw(self, project):

        if not hasattr(project, "flow_steps"):
            return

        print()
        print("Rendering Production Flow...")
        print()

        self.svg.add("\n<!-- Production Flow -->\n")

        for step in project.flow_steps:

            if not step.from_building:
                continue

            if not step.to_building:
                continue

            b1 = step.from_building
            b2 = step.to_building

            x1 = self.scale(b1.page_x) + self.scale(b1.length_m) / 2
            y1 = self.scale(b1.page_y) + self.scale(b1.width_m) / 2

            x2 = self.scale(b2.page_x) + self.scale(b2.length_m) / 2
            y2 = self.scale(b2.page_y) + self.scale(b2.width_m) / 2

            self.svg.add(f"""
<line
    x1="{x1:.3f}"
    y1="{y1:.3f}"
    x2="{x2:.3f}"
    y2="{y2:.3f}"
    stroke="{MATERIAL.color}"
    stroke-width="{MATERIAL.width}"/>
""")

            print(
                f"{step.name}"
                f" : "
                f"{b1.code}"
                f" -> "
                f"{b2.code}"
            )

        print()
        print("Production Flow Rendered.")
