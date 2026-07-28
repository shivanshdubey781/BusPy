"""Named page regions used by the sheet layout engine."""

from dataclasses import dataclass


DRAWING = "DRAWING"
LEGEND = "LEGEND"
TITLEBLOCK = "TITLEBLOCK"
SCALEBAR = "SCALEBAR"
NORTH_ARROW = "NORTH_ARROW"
NORTH = NORTH_ARROW
NOTES = "NOTES"
REVISION = "REVISION"
LOGO = "LOGO"
FACTORY_INTELLIGENCE = "FACTORY_INTELLIGENCE"

STANDARD_REGION_NAMES = (
    DRAWING,
    LEGEND,
    TITLEBLOCK,
    SCALEBAR,
    NORTH_ARROW,
    NOTES,
    REVISION,
    LOGO,
    FACTORY_INTELLIGENCE,
)


@dataclass(frozen=True)
class PageRegion:
    name: str
    x: float
    y: float
    width: float
    height: float

    @property
    def left(self) -> float:
        return self.x

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def top(self) -> float:
        return self.y

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2.0

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2.0

    def contains(self, x: float, y: float) -> bool:
        return self.left <= x <= self.right and self.top <= y <= self.bottom

    def inset(self, padding: float, name: str | None = None) -> "PageRegion":
        amount = max(0.0, float(padding))
        return PageRegion(
            name=name or self.name,
            x=self.x + amount,
            y=self.y + amount,
            width=max(0.0, self.width - amount * 2.0),
            height=max(0.0, self.height - amount * 2.0),
        )

    def move(self, dx: float, dy: float, name: str | None = None) -> "PageRegion":
        return PageRegion(
            name=name or self.name,
            x=self.x + float(dx),
            y=self.y + float(dy),
            width=self.width,
            height=self.height,
        )
