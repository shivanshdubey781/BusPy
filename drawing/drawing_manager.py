"""Orchestrates drawing execution for CEP sheets."""

from __future__ import annotations

from core.config import Config
from engine.layout import DrawingStandard, PaperSize, SheetLayout, SheetLayoutEngine, get_paper, get_standard

try:
    from engine.smart_drawing import SmartDrawingEngine
except Exception:  # pragma: no cover - fallback for environments without Smart Drawing
    SmartDrawingEngine = None


class DrawingManager:
    def __init__(self, project, sheet_layout=None, paper=None, standard=None):
        self.project = project
        self.drawings = []
        self.config = Config().load()
        self.sheet_layout = self._build_sheet_layout(sheet_layout, paper, standard)
        self.smart_engine = self._build_smart_engine()
        self.smart_context = None
        self.smart_result = None
        self.factory_intelligence_result = getattr(self.project, "factory_intelligence_result", None)

    def add(self, drawing):
        self.drawings.append(drawing)

    def render(self):
        print()
        print("Drawing Manager")
        print("-------------------------------")

        self._initialize_smart_drawing()

        for drawing in self.drawings:
            print(f"> {drawing.name}")
            self._attach_render_context(drawing)
            render_attempts = []
            if self.sheet_layout is not None:
                render_attempts.extend([
                    (self.sheet_layout, self.smart_result, self.factory_intelligence_result),
                    (self.sheet_layout, self.smart_result),
                    (self.smart_result,),
                ])
            render_attempts.append(())

            for args in render_attempts:
                try:
                    drawing.render(*args)
                    break
                except TypeError:
                    continue

        print("-------------------------------")
        print("All Drawings Generated.")

    def _build_sheet_layout(self, sheet_layout, paper, standard):
        resolved_paper, resolved_standard = self._resolve_sheet_inputs(sheet_layout, paper, standard)
        layout = SheetLayoutEngine(resolved_paper, resolved_standard).build()
        self._log_sheet_layout(layout)
        return layout

    def _resolve_sheet_inputs(self, sheet_layout, paper, standard):
        if isinstance(sheet_layout, SheetLayout):
            resolved_paper = sheet_layout.paper
            resolved_standard = sheet_layout.standard
        else:
            drawing = getattr(self.project, "drawing", {}) if self.project is not None else {}
            if not isinstance(drawing, dict):
                drawing = {}

            sheet_name = drawing.get("sheet", "A3")
            orientation = drawing.get("orientation", "landscape")
            resolved_paper = get_paper(sheet_name, orientation)
            resolved_standard = get_standard()

        if isinstance(paper, PaperSize):
            resolved_paper = paper

        if isinstance(standard, DrawingStandard):
            resolved_standard = standard

        return resolved_paper, resolved_standard

    def _build_smart_engine(self):
        if SmartDrawingEngine is None:
            return None
        return SmartDrawingEngine()

    def _initialize_smart_drawing(self):
        smart_config = getattr(self.config, "smart_drawing", None)
        smart_enabled = bool(getattr(smart_config, "enabled", True)) if smart_config is not None else True
        log_execution = bool(getattr(smart_config, "log_execution", True)) if smart_config is not None else True

        if not smart_enabled:
            self.smart_result = None
            self.smart_context = None
            if log_execution:
                print("Smart Drawing Disabled")
                print("Using Legacy Drawing Pipeline")
            return

        print("Smart Drawing")
        if log_execution:
            print("Smart Drawing Enabled")
        print("Initializing...")
        if log_execution:
            print("Configuration Loaded")

        if self.smart_engine is None:
            print("Smart Drawing Unavailable")
            print("Proceeding to Rendering...")
            return

        try:
            object_bbox = self._resolve_object_bbox()
            drawing_region = self._resolve_drawing_region()
            start_point, end_point = self._resolve_dimension_points(object_bbox)
            self.smart_result = self.smart_engine.process(
                object_bbox,
                drawing_region,
                start_point,
                end_point,
            )
            self.smart_context = getattr(self.smart_engine, "context", None)
            print("Smart Drawing Ready")
            print("Drawing Quality")
            print(self._format_quality(self.smart_result.quality.overall_score))
            print("Proceeding to Rendering...")
        except Exception:
            self.smart_result = None
            self.smart_context = None
            print("Smart Drawing Unavailable")
            print("Proceeding to Rendering...")

    def _attach_render_context(self, drawing):
        try:
            drawing.smart_result = self.smart_result
            drawing.smart_context = self.smart_context
            drawing.sheet_layout = self.sheet_layout
            drawing.factory_intelligence_result = self.factory_intelligence_result
        except Exception:
            pass

    def _resolve_drawing_region(self):
        if self.sheet_layout is None:
            return None
        return getattr(self.sheet_layout, "drawing_region", getattr(self.sheet_layout, "drawing_area", None))

    def _resolve_object_bbox(self):
        candidate = self._find_first_geometry_object()
        if candidate is not None:
            return candidate

        region = self._resolve_drawing_region()
        if region is not None:
            left = getattr(region, "x", 0.0) + 10.0
            top = getattr(region, "y", 0.0) + 10.0
            return (left, top, 40.0, 20.0)

        return (10.0, 10.0, 40.0, 20.0)

    def _resolve_dimension_points(self, object_bbox):
        x, y, width, height = self._bbox_to_tuple(object_bbox)
        start_point = (x, y + height)
        end_point = (x + width, y + height)
        return start_point, end_point

    def _find_first_geometry_object(self):
        if self.project is None:
            return None

        for attr_name, width_attr, height_attr in (
            ("buildings", "length_m", "width_m"),
            ("machines", "length", "width"),
            ("roads", "length_m", "width_m"),
            ("utilities", "length_m", "width_m"),
            ("parking", "length_m", "width_m"),
            ("logistics", "length_m", "width_m"),
        ):
            items = getattr(self.project, attr_name, None)
            if not items:
                continue
            item = items[0]
            bbox = self._item_to_bbox(item, width_attr, height_attr)
            if bbox is not None:
                return bbox
        return None

    def _item_to_bbox(self, item, width_attr, height_attr):
        x = self._first_number(item, ("page_x", "x", "offset_x", "left"))
        y = self._first_number(item, ("page_y", "y", "offset_y", "top"))
        width = self._first_number(item, (width_attr, "page_width", "width", "w"))
        height = self._first_number(item, (height_attr, "page_height", "height", "h"))

        if width is None or height is None:
            return None

        return (
            float(x or 0.0),
            float(y or 0.0),
            float(width),
            float(height),
        )

    def _bbox_to_tuple(self, bbox):
        if isinstance(bbox, tuple) and len(bbox) == 4:
            x, y, width, height = bbox
            return float(x), float(y), float(width), float(height)
        x = self._first_number(bbox, ("x", "page_x", "left"))
        y = self._first_number(bbox, ("y", "page_y", "top"))
        width = self._first_number(bbox, ("width", "w", "page_width"))
        height = self._first_number(bbox, ("height", "h", "page_height"))
        return float(x or 0.0), float(y or 0.0), float(width or 0.0), float(height or 0.0)

    def _first_number(self, value, names):
        for name in names:
            if hasattr(value, name):
                raw = getattr(value, name)
                if raw not in (None, ""):
                    return float(raw)
            if isinstance(value, dict) and name in value and value[name] not in (None, ""):
                return float(value[name])
        return None

    def _format_quality(self, value):
        rounded = round(float(value), 3)
        if rounded.is_integer():
            return str(int(rounded))
        return str(rounded)

    def _log_sheet_layout(self, layout):
        print("Sheet Layout Engine")
        print(f"Paper : {layout.paper.name} {layout.paper.orientation.title()}")
        print("Layout : Crestview Standard")
        print("Regions")
        print("Drawing")
        print("Legend")
        print("Title Block")
        print("Scale Bar")
        print("North Arrow")
        print("Layout Ready")
