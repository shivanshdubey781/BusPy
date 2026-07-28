"""Centralized paper size definitions for CEP sheet layout."""

from dataclasses import dataclass


ISO_216_SIZES = {
    "A4": (210.0, 297.0),
    "A3": (297.0, 420.0),
    "A2": (420.0, 594.0),
    "A1": (594.0, 841.0),
    "A0": (841.0, 1189.0),
}

DEFAULT_MARGIN = 15.0


@dataclass(frozen=True)
class PaperSize:
    name: str
    width: float
    height: float
    orientation: str
    margin_left: float = DEFAULT_MARGIN
    margin_right: float = DEFAULT_MARGIN
    margin_top: float = DEFAULT_MARGIN
    margin_bottom: float = DEFAULT_MARGIN
    units: str = "mm"

    @property
    def printable_width(self) -> float:
        return max(0.0, self.width - self.margin_left - self.margin_right)

    @property
    def printable_height(self) -> float:
        return max(0.0, self.height - self.margin_top - self.margin_bottom)

    @property
    def drawing_origin_x(self) -> float:
        return self.margin_left

    @property
    def drawing_origin_y(self) -> float:
        return self.margin_top

    @property
    def printable_area(self) -> tuple[float, float]:
        return self.printable_width, self.printable_height

    @property
    def scale_factor(self) -> float:
        """Backward-compatible scaling helper used by older layout code."""
        if max(self.width, self.height) <= 0:
            return 1.0
        return self.width / 420.0


def _normalize_orientation(orientation: str | None) -> str:
    value = "landscape" if orientation is None else str(orientation).strip().lower()
    if value not in {"portrait", "landscape"}:
        return "landscape"
    return value


def _resolve_dimensions(name: str, orientation: str) -> tuple[float, float]:
    key = str(name).strip().upper()
    if key not in ISO_216_SIZES:
        key = "A3"
    width, height = ISO_216_SIZES[key]
    if orientation == "portrait":
        return min(width, height), max(width, height)
    return max(width, height), min(width, height)


def get_paper(
    name: str = "A3",
    orientation: str = "landscape",
    margin_left: float = DEFAULT_MARGIN,
    margin_right: float = DEFAULT_MARGIN,
    margin_top: float = DEFAULT_MARGIN,
    margin_bottom: float = DEFAULT_MARGIN,
    units: str = "mm",
) -> PaperSize:
    orientation_value = _normalize_orientation(orientation)
    width, height = _resolve_dimensions(name, orientation_value)
    return PaperSize(
        name=str(name).strip().upper() if str(name).strip() else "A3",
        width=width,
        height=height,
        orientation=orientation_value,
        margin_left=float(margin_left),
        margin_right=float(margin_right),
        margin_top=float(margin_top),
        margin_bottom=float(margin_bottom),
        units=str(units),
    )


def get_paper_size(name: str = "A3", orientation: str = "landscape") -> PaperSize:
    """Backward-compatible alias for older code paths."""
    return get_paper(name=name, orientation=orientation)
