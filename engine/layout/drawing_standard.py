"""Centralized drawing standard for CEP presentation rules."""

from dataclasses import dataclass


@dataclass(frozen=True)
class DrawingStandard:
    # Paper rules
    paper_name: str = "A3"
    orientation: str = "landscape"
    margin_left: float = 15.0
    margin_right: float = 15.0
    margin_top: float = 15.0
    margin_bottom: float = 15.0

    # Region sizes
    title_block_width: float = 140.0
    title_block_height: float = 60.0
    legend_width: float = 155.0
    legend_height: float = 60.0
    factory_intelligence_width: float = 155.0
    factory_intelligence_height: float = 56.0
    scale_bar_width: float = 120.0
    scale_bar_height: float = 11.0
    north_arrow_size: float = 40.0
    notes_width: float = 155.0
    notes_height: float = 25.0

    # Typography
    drawing_title_size: int = 15
    drawing_title_weight: str = "bold"
    building_id_size: int = 14
    building_name_size: int = 10
    building_dimension_size: int = 9
    legend_title_size: int = 13
    legend_item_size: int = 8
    dimension_text_size: int = 8
    title_label_size: int = 8
    title_value_size: int = 8

    # Line weights
    plot_line: float = 0.60
    building_line: float = 0.35
    road_line: float = 0.30
    machine_line: float = 0.25
    dimension_line: float = 0.18
    center_line: float = 0.13
    hidden_line: float = 0.13
    flow_line: float = 1.80

    # Colors
    background: str = "#FFFFFF"
    building: str = "#F5F5F5"
    road: str = "#EAEAEA"
    machine: str = "#D9ECF8"
    dimension: str = "#000000"
    flow: str = "#0066CC"
    legend: str = "#FFFFFF"
    title_block: str = "#FFFFFF"

    # Reserved placeholders for future packages
    logo_region: tuple[float, float, float, float] | None = None
    revision_region: tuple[float, float, float, float] | None = None
    approval_region: tuple[float, float, float, float] | None = None
    notes_region: tuple[float, float, float, float] | None = None

    # Compatibility values used by the current layout engine
    outer_margin: float = 5.0
    inner_margin: float = 15.0
    drawing_x: float = 35.0
    drawing_y: float = 35.0
    drawing_width: float = 250.0
    drawing_height: float = 200.0
    gap: float = 5.0

    @property
    def titleblock_width(self) -> float:
        return self.title_block_width

    @property
    def titleblock_height(self) -> float:
        return self.title_block_height

    @property
    def scalebar_width(self) -> float:
        return self.scale_bar_width

    @property
    def scalebar_height(self) -> float:
        return self.scale_bar_height

    @property
    def north_width(self) -> float:
        return self.north_arrow_size

    @property
    def north_height(self) -> float:
        return self.north_arrow_size


CRESTVIEW_STANDARD = DrawingStandard()


def get_standard(name: str = "CRESTVIEW_STANDARD") -> DrawingStandard:
    """Return the requested drawing standard."""
    key = str(name).strip().upper()
    if key in {"CRESTVIEW_STANDARD", "DEFAULT", ""}:
        return CRESTVIEW_STANDARD
    return CRESTVIEW_STANDARD


drawing_standard = CRESTVIEW_STANDARD
