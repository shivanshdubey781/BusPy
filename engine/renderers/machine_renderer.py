"""
=========================================================
Module  : Machine Renderer (Engine)
File    : machine_renderer.py
Version : 0.7.0
Status  : EP-13 Package-3

This renderer keeps the legacy machine drawing path intact
while also supporting Smart Drawing annotations.
=========================================================
"""

from __future__ import annotations

from core.config import Config
from engine.layout.page_region import PageRegion
from engine.renderers.line_style import PLOT
from .base_renderer import BaseRenderer
from .smart_renderable import SmartRenderable
from engine.renderers.symbol_library import symbol_library
from engine.renderers.theme import theme


class MachineRenderer(BaseRenderer, SmartRenderable):
    def __init__(self, svg=None, geometry=None, project=None):
        if svg is not None and geometry is not None:
            super().__init__(svg, geometry)
        else:
            self.svg = svg
            self.geometry = geometry
        self.project = project
        self.config = Config().load()
        self.sheet_layout = None
        self.smart_result = None
        self.factory_intelligence_result = None

    def render(self, svg=None, sheet_layout=None, smart_result=None, factory_intelligence_result=None):
        if svg is not None and not hasattr(svg, "add"):
            if smart_result is None and sheet_layout is not None:
                smart_result = sheet_layout
            sheet_layout = svg
            svg = None

        if svg is not None:
            self.svg = svg
        if sheet_layout is not None:
            self.sheet_layout = sheet_layout
        if smart_result is not None:
            self.smart_result = smart_result
        if factory_intelligence_result is not None:
            self.factory_intelligence_result = factory_intelligence_result

        if self.project is None:
            return

        return self._render_project(self.project, self.smart_result, self.factory_intelligence_result)

    def draw(self, project=None, smart_result=None, factory_intelligence_result=None):
        if project is not None:
            self.project = project
        if smart_result is not None:
            self.smart_result = smart_result
        if factory_intelligence_result is not None:
            self.factory_intelligence_result = factory_intelligence_result

        if self.project is None:
            return

        return self._render_project(self.project, self.smart_result, self.factory_intelligence_result)

    def _render_project(self, project, smart_result=None, factory_intelligence_result=None):
        machines = getattr(project, "machines", None) or []
        self._render_factory_intelligence_panel(factory_intelligence_result)
        if not machines:
            return

        if not self._smart_enabled() or smart_result is None:
            print("\nRendering Machines...\n")
            self.svg.add("\n<!-- Machines -->\n")
            for machine in machines:
                if getattr(machine, "visible", True):
                    print(f"  {machine.code} ({machine.machine_type})")
                    self.draw_machine(machine)
            print("\nMachine Rendering Completed.")
            return

        print("\nMachine Renderer")
        print("Smart Drawing")
        if self._log_execution():
            print("Configuration Loaded")
        self.svg.add("\n<!-- Machines -->\n")

        smart_applied = False
        for machine in machines:
            if not getattr(machine, "visible", True):
                continue

            print(f"  {machine.code} ({machine.machine_type})")

            if not smart_applied and self._smart_result_is_usable(smart_result):
                self.draw_machine(machine, smart_result=smart_result)
                smart_applied = True
                continue

            self.draw_machine(machine)

        if self._smart_label_enabled():
            if self._log_execution():
                print("Rendering Smart Labels")
            print("Label ........ OK")
        if self._smart_leader_enabled():
            if self._log_execution():
                print("Rendering Leaders")
            print("Leader ....... OK")
        print("Rendering Complete")

    def _render_factory_intelligence_panel(self, factory_intelligence_result=None):
        factory_intelligence_result = factory_intelligence_result or self._resolve_factory_intelligence_result()
        if factory_intelligence_result is None:
            return

        region = self._factory_intelligence_region()
        if region is None:
            return

        recommendations = self._factory_recommendations(factory_intelligence_result)[:3]

        print("\nDrawing Renderer")
        print("Factory Intelligence")
        print("Summary Panel Added")
        print("Recommendations")
        print(f"{len(recommendations)}")

        border_style = PLOT
        padding = 3.0
        line_gap = 4.2
        body_size = 3.2
        title_size = 4.0
        x = float(region.x)
        y = float(region.y)
        width = float(region.width)
        height = float(region.height)

        self.svg.add(
            f'<rect x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" fill="white" stroke="{border_style.color}" stroke-width="{border_style.width}"/>'
        )
        self.text(
            x + padding,
            y + padding + 2.0,
            "FACTORY INTELLIGENCE",
            size=title_size,
            anchor="start",
            weight="bold",
            family="Arial",
        )

        current_y = y + padding + 2.0 + line_gap
        rows = [
            ("Factory Score", self._format_factory_value("Factory Score", self._factory_value(factory_intelligence_result, "factory_score"))),
            ("Factory Readiness", self._format_factory_value("Factory Readiness", self._factory_value(factory_intelligence_result, "factory_readiness"))),
            (
                "Primary Bottleneck",
                self._factory_text(
                    self._factory_value(self._factory_value(factory_intelligence_result, "bottleneck_analysis"), "primary"),
                    "department",
                ),
            ),
            ("Best Layout", self._best_layout_name(factory_intelligence_result)),
            ("Best Scenario", self._best_scenario_name(factory_intelligence_result)),
        ]

        for label, value in rows:
            self.text(x + padding, current_y, label, size=body_size, anchor="start", weight="bold", family="Arial")
            self.text(x + width * 0.52, current_y, str(value or ""), size=body_size, anchor="start", family="Arial")
            current_y += line_gap

        if recommendations:
            self.svg.add(
                f'<line x1="{x + padding:.3f}" y1="{current_y - 2.0:.3f}" x2="{x + width - padding:.3f}" y2="{current_y - 2.0:.3f}" stroke="{border_style.color}" stroke-width="{border_style.width}"/>'
            )
            self.text(x + padding, current_y + 1.5, "Recommendations", size=body_size, anchor="start", weight="bold", family="Arial")
            current_y += line_gap
            for item in recommendations:
                self.text(x + padding, current_y, self._factory_text(item, "id"), size=body_size, anchor="start", weight="bold", family="Arial")
                self.text(x + padding + 18.0, current_y, self._factory_text(item, "title"), size=body_size, anchor="start", family="Arial")
                self.text(x + width - padding, current_y, self._factory_text(item, "severity"), size=body_size, anchor="end", family="Arial")
                current_y += line_gap

        print("Drawing Updated")
        print()

    def _resolve_factory_intelligence_result(self):
        if self.factory_intelligence_result is not None:
            return self.factory_intelligence_result
        if self.project is not None:
            return getattr(self.project, "factory_intelligence_result", None)
        return None

    def _factory_value(self, source, name):
        if source is None:
            return None
        if hasattr(source, name):
            return getattr(source, name)
        if isinstance(source, dict):
            return source.get(name)
        return None

    def _factory_text(self, source, name):
        value = self._factory_value(source, name)
        return "" if value in (None, "") else str(value)

    def _format_factory_value(self, label, value):
        if label == "Factory Score":
            try:
                return f"{float(value or 0):.0f}"
            except (TypeError, ValueError):
                return "0"
        return str(value or "")

    def _factory_recommendations(self, factory_intelligence_result):
        recommendations = self._factory_value(factory_intelligence_result, "recommendations")
        if recommendations is None:
            return []
        if hasattr(recommendations, "recommendations"):
            recommendations = getattr(recommendations, "recommendations")
        elif isinstance(recommendations, dict):
            recommendations = recommendations.get("recommendations", [])
        return list(recommendations or [])

    def _best_layout_name(self, factory_intelligence_result):
        layout_comparison = self._factory_value(factory_intelligence_result, "layout_comparison")
        rankings = self._factory_value(layout_comparison, "rankings") or []
        if not rankings:
            return ""
        return self._factory_text(rankings[0], "layout_name")

    def _best_scenario_name(self, factory_intelligence_result):
        scenario_comparison = self._factory_value(factory_intelligence_result, "scenario_comparison")
        best_scenario = self._factory_value(scenario_comparison, "best_scenario")
        if best_scenario:
            return str(best_scenario)
        results = self._factory_value(scenario_comparison, "results") or []
        if not results:
            return ""
        return self._factory_text(results[0], "scenario_name")

    def _factory_intelligence_region(self):
        sheet_layout = self.sheet_layout
        if sheet_layout is None:
            return None

        region = getattr(sheet_layout, "factory_intelligence_area", None)
        if region is not None and getattr(region, "width", 0) > 0 and getattr(region, "height", 0) > 0:
            return region

        legend = getattr(sheet_layout, "legend_area", None)
        titleblock = getattr(sheet_layout, "titleblock_area", None)
        if legend is None or titleblock is None:
            return None

        width = min(155.0, getattr(legend, "width", 155.0))
        height = 56.0
        gap = 5.0
        x = getattr(legend, "x", 0.0)

        candidate_y = getattr(titleblock, "top", 0.0) - gap - height
        if candidate_y >= getattr(legend, "bottom", 0.0) + gap:
            return PageRegion("FACTORY_INTELLIGENCE", x, candidate_y, width, height)

        candidate_y = getattr(legend, "top", 0.0) - gap - height
        if candidate_y >= getattr(legend, "bottom", 0.0) + gap:
            return PageRegion("FACTORY_INTELLIGENCE", x, candidate_y, width, height)

        return PageRegion("FACTORY_INTELLIGENCE", x, getattr(legend, "bottom", 0.0) + gap, width, height)

    def _smart_result_is_usable(self, smart_result):
        if smart_result is None:
            return False
        label = getattr(smart_result, "label", None)
        if label is None:
            return False
        return self._point_value(label, "x") is not None and self._point_value(label, "y") is not None

    def _format_label(self, machine_type, width):
        raw = str(machine_type or "").strip()
        normalized = raw.replace("-", "_").replace(" ", "_")
        parts = [part for part in normalized.split("_") if part]
        lowered = {part.lower() for part in parts}

        if {"press", "brake"}.issubset(lowered):
            return "PB"

        if len(parts) > 1:
            if width < 14:
                return "\n".join(part.upper() for part in parts)
            return " ".join(part.title() for part in parts)

        if raw.isupper() and len(raw) <= 5:
            return raw

        return raw.replace("_", " ").title()

    def draw_machine(self, machine, smart_result=None):
        x = self.scale(machine.page_x)
        y = self.scale(machine.page_y)
        w = self.scale(machine.length)
        h = self.scale(machine.width)

        print(f"    SVG x={x:.3f}  y={y:.3f}  w={w:.3f}  h={h:.3f}")

        symbol = symbol_library.machine_for(machine)
        symbol_library.register(self.svg, symbol)

        self.svg.add(f"\n<!-- {machine.code} : {machine.name} -->\n")
        label = self._format_label(machine.machine_type, w)

        if self._smart_result_is_usable(smart_result):
            use_smart_label = self._smart_label_enabled()
            symbol.draw(self.svg, x, y, w, h, None if use_smart_label else label)
            if use_smart_label:
                self._render_smart_label(label, smart_result)
            if self._smart_leader_enabled():
                self._render_smart_leader(smart_result)
            return

        symbol.draw(self.svg, x, y, w, h, label)

    def _render_smart_label(self, label, smart_result):
        label_point = getattr(smart_result, "label", None)
        if label_point is None:
            return

        x = self._point_value(label_point, "x")
        y = self._point_value(label_point, "y")
        if x is None or y is None:
            return

        style = theme.text("machine")
        self.text(
            x,
            y,
            label,
            size=style.font_size,
            anchor=style.anchor,
            weight=style.font_weight,
            family=style.font_family,
            fill=style.fill,
        )

    def _render_smart_leader(self, smart_result):
        leader = getattr(smart_result, "leader", None)
        if leader is None or not getattr(leader, "leader_required", False):
            return

        points = getattr(leader, "points", None) or []
        point_pairs = []
        for point in points:
            x = self._point_value(point, "x")
            y = self._point_value(point, "y")
            if x is None or y is None:
                continue
            point_pairs.append(f"{x:.3f},{y:.3f}")

        if len(point_pairs) < 2:
            return

        line_style = theme.line("machine")
        attrs = [
            f'points="{" ".join(point_pairs)}"',
            f'fill="none"',
            f'stroke="{line_style.color}"',
            f'stroke-width="{line_style.width}"',
            f'stroke-linecap="{line_style.linecap}"',
            f'stroke-linejoin="{line_style.linejoin}"',
        ]
        self.svg.add(f"<polyline {' '.join(attrs)}/>")

    def _smart_config(self):
        return getattr(self.config, "smart_drawing", None)

    def _smart_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "enabled", True)) if smart_config is not None else True

    def _smart_label_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "render_labels", True)) if smart_config is not None else True

    def _smart_leader_enabled(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "render_leaders", True)) if smart_config is not None else True

    def _log_execution(self):
        smart_config = self._smart_config()
        return bool(getattr(smart_config, "log_execution", True)) if smart_config is not None else True

    def _point_value(self, value, name):
        if hasattr(value, name):
            raw = getattr(value, name)
            if raw not in (None, ""):
                return float(raw)
        if isinstance(value, dict) and name in value and value[name] not in (None, ""):
            return float(value[name])
        if isinstance(value, (tuple, list)):
            index = 0 if name == "x" else 1
            if len(value) > index and value[index] not in (None, ""):
                return float(value[index])
        return None
