"""
==========================================================
General Arrangement Drawing
==========================================================
"""

from drawing.base_drawing import BaseDrawing


class GADrawing(BaseDrawing):

    name = "General Arrangement"

    def __init__(
            self,
            project,
            building_renderer=None,
            dimension_renderer=None,
            road_renderer=None,
            utility_renderer=None,
            parking_renderer=None):

        super().__init__(project)

        self.building_renderer = building_renderer
        self.dimension_renderer = dimension_renderer
        self.road_renderer = road_renderer
        self.utility_renderer = utility_renderer
        self.parking_renderer = parking_renderer

    # --------------------------------------------------

    def render(self):

        print("Rendering General Arrangement...")

        self.create_canvas("output/GA001.svg")

        self.border()

        self.title("GENERAL ARRANGEMENT DRAWING")

        self.draw_project_information()

        self.draw_plot_boundary()

        if self.road_renderer:
            print("Rendering Roads...")
            self.road_renderer.render()

        if self.building_renderer:
            print("Rendering Buildings...")
            self.building_renderer.render()

        if self.dimension_renderer:
            print("Rendering Dimensions...")
            self.dimension_renderer.draw(self.project.buildings)

        if self.utility_renderer:
            print("Rendering Utilities...")
            self.utility_renderer.render()

        if self.parking_renderer:
            print("Rendering Parking...")
            self.parking_renderer.render()

        self.legend()

        self.title_block()

        self.footer()

        self.save()

    # --------------------------------------------------

    def draw_plot_boundary(self):

        self.svg.add(

            self.svg.rect(

                insert=(25, 35),

                size=(360, 200),

                fill="none",

                stroke="black",

                stroke_width=1.5

            )

        )

    # --------------------------------------------------

    def draw_project_information(self):

        self.svg.add(

            self.svg.text(

                self.project_value("name", "project_name"),

                insert=(25, 30),

                font_size=4,

                font_family="Arial"

            )

        )

    # --------------------------------------------------

    def legend(self):

        x = 15
        y = 255

        self.svg.add(

            self.svg.text(

                "LEGEND",

                insert=(x, y),

                font_size=4,

                font_weight="bold"

            )

        )

        items = [

            "Building",

            "Road",

            "Machine",

            "Parking",

            "Utility",

            "Material Flow"

        ]

        yy = y + 5

        for item in items:

            self.svg.add(

                self.svg.rect(

                    insert=(x, yy - 3),

                    size=(4, 4),

                    fill="white",

                    stroke="black",

                    stroke_width=0.3

                )

            )

            self.svg.add(

                self.svg.text(

                    item,

                    insert=(x + 8, yy),

                    font_size=3

                )

            )

            yy += 5

    # --------------------------------------------------

    def title_block(self):

        x = 280
        y = 252

        self.svg.add(

            self.svg.rect(

                insert=(x, y),

                size=(120, 32),

                fill="white",

                stroke="black",

                stroke_width=0.5

            )

        )

        rows = [

            ("PROJECT", self.project_value("name", "project_name")),

            ("CLIENT", self.project_value("client")),

            ("LOCATION", self.project_value("location")),

            ("DRAWING", "GA001"),

            ("REV", self.project_value("revision", default="0"))

        ]

        yy = y + 5

        for k, v in rows:

            self.svg.add(

                self.svg.text(

                    f"{k}: {v}",

                    insert=(x + 3, yy),

                    font_size=3

                )

            )

            yy += 5
