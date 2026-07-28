"""
==========================================================
Crestview Engineering Platform
Base Drawing
==========================================================
"""

import svgwrite


class BaseDrawing:

    PAGE_WIDTH = 420
    PAGE_HEIGHT = 297

    def __init__(self, project):

        self.project = project
        self.svg = None

    # ----------------------------------------------------------

    def create_canvas(self, filename):

        self.svg = svgwrite.Drawing(
            filename,
            size=("420mm", "297mm"),
            profile="tiny"
        )

    # ----------------------------------------------------------

    def save(self):

        self.svg.save()

    # ----------------------------------------------------------

    def project_value(self, *names, default=""):

        """
        Returns first matching project attribute.

        Example

        project_value("name","project_name")
        """

        if self.project is None:
            return default

        for name in names:

            if hasattr(self.project, name):
                value = getattr(self.project, name)

                if value not in (None, ""):
                    return value

            if isinstance(self.project, dict):

                if name in self.project:
                    value = self.project[name]

                    if value not in (None, ""):
                        return value

        return default

    # ----------------------------------------------------------

    def border(self):

        self.svg.add(

            self.svg.rect(

                insert=(5, 5),

                size=(410, 287),

                fill="white",

                stroke="black",

                stroke_width=1

            )

        )

    # ----------------------------------------------------------

    def title(self, text):

        self.svg.add(

            self.svg.text(

                text,

                insert=(15, 18),

                font_family="Arial",

                font_size=8,

                font_weight="bold"

            )

        )

        self.svg.add(

            self.svg.line(

                start=(10, 22),

                end=(410, 22),

                stroke="black",

                stroke_width=0.5

            )

        )

    # ----------------------------------------------------------

    def footer(self):

        self.svg.add(

            self.svg.line(

                start=(10, 250),

                end=(410, 250),

                stroke="black",

                stroke_width=0.5

            )

        )

    # ----------------------------------------------------------

    def draw_box(
            self,
            x,
            y,
            w,
            h,
            title=None):

        self.svg.add(

            self.svg.rect(

                insert=(x, y),

                size=(w, h),

                fill="white",

                stroke="black",

                stroke_width=0.4

            )

        )

        if title:

            self.svg.add(

                self.svg.text(

                    title,

                    insert=(x + 2, y + 4),

                    font_size=3,

                    font_family="Arial",

                    font_weight="bold"

                )

            )

    # ----------------------------------------------------------

    def draw_center_text(
            self,
            x,
            y,
            w,
            h,
            text,
            size=3):

        self.svg.add(

            self.svg.text(

                text,

                insert=(x + w / 2, y + h / 2),

                text_anchor="middle",

                dominant_baseline="middle",

                font_size=size,

                font_family="Arial"

            )

        )

    # ----------------------------------------------------------

    def draw_label(
            self,
            x,
            y,
            text,
            size=3):

        self.svg.add(

            self.svg.text(

                text,

                insert=(x, y),

                font_family="Arial",

                font_size=size

            )

        )
