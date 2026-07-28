"""Sheet layout engine for region-based page composition."""

from __future__ import annotations

from dataclasses import dataclass

from .drawing_standard import DrawingStandard, get_standard
from .page_region import DRAWING, FACTORY_INTELLIGENCE, LEGEND, NORTH_ARROW, NOTES, SCALEBAR, TITLEBLOCK, PageRegion
from .paper_size import PaperSize, get_paper_size


class SheetLayoutError(ValueError):
    """Raised when the sheet cannot be composed without overlap or overflow."""


@dataclass(frozen=True)
class SheetLayout:
    paper: PaperSize
    standard: DrawingStandard
    drawing_region: PageRegion
    legend_region: PageRegion
    titleblock_region: PageRegion
    scalebar_region: PageRegion
    north_arrow_region: PageRegion
    notes_region: PageRegion
    factory_intelligence_region: PageRegion | None = None

    @property
    def drawing_area(self) -> PageRegion:
        return self.drawing_region

    @property
    def legend_area(self) -> PageRegion:
        return self.legend_region

    @property
    def factory_intelligence_area(self) -> PageRegion:
        return self.factory_intelligence_region

    @property
    def titleblock_area(self) -> PageRegion:
        return self.titleblock_region

    @property
    def scalebar_area(self) -> PageRegion:
        return self.scalebar_region

    @property
    def north_area(self) -> PageRegion:
        return self.north_arrow_region

    @property
    def notes_area(self) -> PageRegion:
        return self.notes_region

    @property
    def border_area(self) -> PageRegion:
        margin = max(0.0, float(self.standard.outer_margin))
        width = max(0.0, self.paper.width - (margin * 2.0))
        height = max(0.0, self.paper.height - (margin * 2.0))
        return PageRegion("BORDER", margin, margin, width, height)

    @property
    def frame_area(self) -> PageRegion:
        margin = max(0.0, float(self.standard.inner_margin))
        width = max(0.0, self.paper.width - (margin * 2.0))
        height = max(0.0, self.paper.height - (margin * 2.0))
        return PageRegion("FRAME", margin, margin, width, height)


class SheetLayoutEngine:
    """Allocates paper regions for the drawing sheet."""

    def __init__(
        self,
        paper: PaperSize | str,
        standard: DrawingStandard | None = None,
    ) -> None:
        self.paper = paper if isinstance(paper, PaperSize) else get_paper_size(str(paper))
        self.standard = standard or get_standard()

    def build(self) -> SheetLayout:
        printable_width = self.paper.printable_width
        printable_height = self.paper.printable_height

        if printable_width <= 0.0 or printable_height <= 0.0:
            raise SheetLayoutError(
                "Paper printable area is not usable: "
                f"{printable_width} x {printable_height} {self.paper.units}"
            )

        gap = max(0.0, float(self.standard.gap))
        north_size = max(0.0, float(self.standard.north_arrow_size))
        legend_width = max(0.0, float(self.standard.legend_width))
        legend_height = max(0.0, float(self.standard.legend_height))
        factory_intelligence_width = max(0.0, float(self.standard.factory_intelligence_width))
        factory_intelligence_height = max(0.0, float(self.standard.factory_intelligence_height))
        title_width = max(0.0, float(self.standard.title_block_width))
        title_height = max(0.0, float(self.standard.title_block_height))
        scalebar_width = max(0.0, float(self.standard.scale_bar_width))
        scalebar_height = max(0.0, float(self.standard.scale_bar_height))
        notes_width = max(0.0, float(self.standard.notes_width))
        notes_height = max(0.0, float(self.standard.notes_height))

        right_column_width = max(legend_width, north_size, notes_width)
        left_column_width = printable_width - right_column_width - gap
        if left_column_width <= 0.0:
            raise SheetLayoutError(
                "Printable area is too narrow for the configured sheet regions: "
                f"left column would be {left_column_width} {self.paper.units}"
            )

        right_column_height = north_size + gap + legend_height + gap + notes_height
        if right_column_height > printable_height:
            raise SheetLayoutError(
                "Printable area is too short for the configured right-side regions: "
                f"required {right_column_height} {self.paper.units}, "
                f"available {printable_height} {self.paper.units}"
            )

        title_y = self.paper.height - self.paper.margin_bottom - title_height
        scalebar_y = title_y - gap - scalebar_height
        drawing_height = scalebar_y - gap - self.paper.margin_top
        if drawing_height <= 0.0:
            raise SheetLayoutError(
                "Printable area is too short for the configured drawing region: "
                f"calculated height {drawing_height} {self.paper.units}"
            )

        left_x = self.paper.margin_left
        top_y = self.paper.margin_top
        right_x = left_x + left_column_width + gap

        drawing_region = self._region(
            DRAWING,
            left_x,
            top_y,
            left_column_width,
            drawing_height,
        )

        north_arrow_x = right_x + max(0.0, (right_column_width - north_size) / 2.0)
        north_arrow_region = self._region(
            NORTH_ARROW,
            north_arrow_x,
            top_y,
            north_size,
            north_size,
        )

        legend_y = north_arrow_region.bottom + gap
        legend_region = self._region(
            LEGEND,
            right_x,
            legend_y,
            legend_width,
            legend_height,
        )

        notes_y = legend_region.bottom + gap
        notes_region = self._region(
            NOTES,
            right_x,
            notes_y,
            notes_width,
            notes_height,
        )

        scalebar_region = self._region(
            SCALEBAR,
            left_x,
            scalebar_y,
            scalebar_width,
            scalebar_height,
        )

        titleblock_region = self._region(
            TITLEBLOCK,
            left_x,
            title_y,
            title_width,
            title_height,
        )

        factory_intelligence_region = self._factory_intelligence_region(
            right_x,
            right_column_width,
            gap,
            factory_intelligence_width,
            factory_intelligence_height,
            north_arrow_region,
            legend_region,
            notes_region,
            titleblock_region,
        )

        regions = (
            drawing_region,
            north_arrow_region,
            legend_region,
            factory_intelligence_region,
            notes_region,
            scalebar_region,
            titleblock_region,
        )
        self._ensure_inside_printable(regions)
        self._ensure_non_overlapping(regions)

        return SheetLayout(
            paper=self.paper,
            standard=self.standard,
            drawing_region=drawing_region,
            legend_region=legend_region,
            titleblock_region=titleblock_region,
            scalebar_region=scalebar_region,
            north_arrow_region=north_arrow_region,
            notes_region=notes_region,
            factory_intelligence_region=factory_intelligence_region,
        )

    def create_sheet(self) -> SheetLayout:
        """Backward-compatible alias for older code paths."""
        return self.build()

    def _region(self, name: str, x: float, y: float, width: float, height: float) -> PageRegion:
        if width < 0.0 or height < 0.0:
            raise SheetLayoutError(
                f"Region {name} cannot have negative size: {width} x {height}"
            )
        return PageRegion(name=name, x=float(x), y=float(y), width=float(width), height=float(height))

    def _factory_intelligence_region(
        self,
        right_x: float,
        right_column_width: float,
        gap: float,
        width: float,
        height: float,
        north_arrow_region: PageRegion,
        legend_region: PageRegion,
        notes_region: PageRegion,
        titleblock_region: PageRegion | None,
    ) -> PageRegion:
        width = min(width, right_column_width)
        if width <= 0.0 or height <= 0.0:
            return self._region(FACTORY_INTELLIGENCE, right_x, notes_region.bottom + gap, max(0.0, width), max(0.0, height))

        bottom_anchor = None
        if titleblock_region is not None:
            bottom_anchor = titleblock_region.top - gap

        if bottom_anchor is not None:
            candidate_y = bottom_anchor - height
            if candidate_y >= notes_region.bottom + gap:
                return self._region(FACTORY_INTELLIGENCE, right_x, candidate_y, width, height)

        top_anchor = legend_region.top - gap
        candidate_y = top_anchor - height
        if candidate_y >= north_arrow_region.bottom + gap:
            return self._region(FACTORY_INTELLIGENCE, right_x, candidate_y, width, height)

        fallback_y = max(notes_region.bottom + gap, north_arrow_region.bottom + gap)
        fallback_height = min(height, max(0.0, (titleblock_region.top - gap - fallback_y) if titleblock_region is not None else height))
        if fallback_height <= 0.0:
            fallback_height = height
        return self._region(FACTORY_INTELLIGENCE, right_x, fallback_y, width, fallback_height)

    def _ensure_inside_printable(self, regions: tuple[PageRegion, ...]) -> None:
        left = self.paper.margin_left
        top = self.paper.margin_top
        right = self.paper.width - self.paper.margin_right
        bottom = self.paper.height - self.paper.margin_bottom

        for region in regions:
            if (
                region.left < left
                or region.top < top
                or region.right > right
                or region.bottom > bottom
            ):
                raise SheetLayoutError(
                    f"Region {region.name} exceeds the printable area: "
                    f"({region.left}, {region.top}) - ({region.right}, {region.bottom})"
                )

    def _ensure_non_overlapping(self, regions: tuple[PageRegion, ...]) -> None:
        for index, first in enumerate(regions):
            for second in regions[index + 1 :]:
                if self._overlaps(first, second):
                    raise SheetLayoutError(
                        f"Regions {first.name} and {second.name} overlap: "
                        f"({first.left}, {first.top}) - ({first.right}, {first.bottom})"
                        f" vs ({second.left}, {second.top}) - ({second.right}, {second.bottom})"
                    )

    @staticmethod
    def _overlaps(first: PageRegion, second: PageRegion) -> bool:
        horizontal_overlap = first.left < second.right and first.right > second.left
        vertical_overlap = first.top < second.bottom and first.bottom > second.top
        return horizontal_overlap and vertical_overlap
