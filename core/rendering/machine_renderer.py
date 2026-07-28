"""=========================================================
Module  : Machine Renderer (Engine)
File    : machine_renderer.py
Version : 0.2.1
Status  : EP-01 Step-4 & Step-5

All coordinates are pre-calculated by MachineLayoutEngine.
This renderer only draws - zero arithmetic, zero lookups.
Colours sourced from StyleManager.
========================================================="""

from engine.renderers.base_renderer import BaseRenderer
from engine.renderers.symbol_library import symbol_library
from engine.renderers.line_style import PLOT


class MachineRenderer(BaseRenderer):

    def __init__(self, svg, geometry, project):
        super().__init__(svg, geometry)
        self.project = project
        self.sheet_layout = None
        self.factory_intelligence_result = None

    def render(self, sheet_layout=None, smart_result=None, factory_intelligence_result=None):
        if sheet_layout is not None:
            self.sheet_layout = sheet_layout
        if factory_intelligence_result is not None:
            self.factory_intelligence_result = factory_intelligence_result

        if not self.project.machines:
            self._render_factory_intelligence_panel()
            return

        print("\nRendering Machines...\n")

        self.svg.add("\n<!-- Machines -->\n")

        for machine in self.project.machines:
            if machine.visible:
                print(f"  {machine.code} ({machine.machine_type})")
                self.draw_machine(machine)

        self._render_factory_intelligence_panel()

        print("\nMachine Rendering Completed.")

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

    def draw_machine(self, machine):
        x = self.scale(machine.page_x)
        y = self.scale(machine.page_y)
        w = self.scale(machine.length)
        h = self.scale(machine.width)

        print(f"    SVG x={x:.3f}  y={y:.3f}  w={w:.3f}  h={h:.3f}")

        symbol = symbol_library.machine_for(machine)
        symbol_library.register(self.svg, symbol)
        self.svg.add(f"\n<!-- {machine.code} : {machine.name} -->\n")
        label = self._format_label(machine.machine_type, w)
        symbol.draw(self.svg, x, y, w, h, label)

    def _render_factory_intelligence_panel(self):
        factory_intelligence_result = self._resolve_factory_intelligence_result()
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
        title_style_size = 4.0
        body_size = 3.2
        line_gap = 4.2
        padding = 3.0
        inner_gap = 2.0
        x = float(region.x)
        y = float(region.y)
        width = float(region.width)
        height = float(region.height)

        self.svg.add(f"""
<rect x="{x:.3f}" y="{y:.3f}" width="{width:.3f}" height="{height:.3f}" fill="white" stroke="{border_style.color}" stroke-width="{border_style.width}"/>
""")

        title_y = y + padding + 2.0
        self.text(
            x + padding,
            title_y,
            "FACTORY INTELLIGENCE",
            size=title_style_size,
            anchor="start",
            weight="bold",
            family="Arial",
        )

        current_y = title_y + line_gap
        summary_rows = [
            ("Factory Score", self._factory_value(factory_intelligence_result, "factory_score")),
            ("Factory Readiness", self._factory_value(factory_intelligence_result, "factory_readiness")),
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

        for label, value in summary_rows:
            self.text(x + padding, current_y, label, size=body_size, anchor="start", weight="bold", family="Arial")
            self.text(x + width * 0.52, current_y, self._format_factory_value(label, value), size=body_size, anchor="start", family="Arial")
            current_y += line_gap

        if recommendations:
            self.svg.add(
                f'<line x1="{x + padding:.3f}" y1="{current_y - inner_gap:.3f}" x2="{x + width - padding:.3f}" y2="{current_y - inner_gap:.3f}" stroke="{border_style.color}" stroke-width="{border_style.width}"/>'
            )
            self.text(x + padding, current_y + 1.5, "Recommendations", size=body_size, anchor="start", weight="bold", family="Arial")
            current_y += line_gap
            for item in recommendations:
                self.text(
                    x + padding,
                    current_y,
                    self._factory_text(item, "id"),
                    size=body_size,
                    anchor="start",
                    weight="bold",
                    family="Arial",
                )
                self.text(
                    x + padding + 18.0,
                    current_y,
                    self._factory_text(item, "title"),
                    size=body_size,
                    anchor="start",
                    family="Arial",
                )
                self.text(
                    x + width - padding,
                    current_y,
                    self._factory_text(item, "severity"),
                    size=body_size,
                    anchor="end",
                    family="Arial",
                )
                current_y += line_gap

        print("Drawing Updated")
        print()

    def _resolve_factory_intelligence_result(self):
        if self.factory_intelligence_result is not None:
            return self.factory_intelligence_result
        return getattr(self.project, "factory_intelligence_result", None)

    def _factory_intelligence_value(self, source, name):
        if source is None:
            return None
        if hasattr(source, name):
            return getattr(source, name)
        if isinstance(source, dict):
            return source.get(name)
        return None

    def _factory_text(self, source, *names):
        if source is None:
            return ""
        for name in names:
            value = self._factory_intelligence_value(source, name)
            if value not in (None, ""):
                return str(value)
        return ""

    def _format_factory_value(self, label, value):
        if label == "Factory Score":
            try:
                return f"{float(value or 0):.0f}"
            except (TypeError, ValueError):
                return "0"
        return str(value or "")

    def _factory_recommendations(self, factory_intelligence_result):
        recommendations = self._factory_intelligence_value(factory_intelligence_result, "recommendations")
        if recommendations is None:
            return []
        if hasattr(recommendations, "recommendations"):
            recommendations = getattr(recommendations, "recommendations")
        elif isinstance(recommendations, dict):
            recommendations = recommendations.get("recommendations", [])
        return list(recommendations or [])

    def _best_layout_name(self, factory_intelligence_result):
        layout_comparison = self._factory_intelligence_value(factory_intelligence_result, "layout_comparison")
        rankings = self._factory_intelligence_value(layout_comparison, "rankings") or []
        if not rankings:
            return ""
        return self._factory_text(rankings[0], "layout_name")

    def _best_scenario_name(self, factory_intelligence_result):
        scenario_comparison = self._factory_intelligence_value(factory_intelligence_result, "scenario_comparison")
        best_scenario = self._factory_intelligence_value(scenario_comparison, "best_scenario")
        if best_scenario:
            return str(best_scenario)
        results = self._factory_intelligence_value(scenario_comparison, "results") or []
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
        x = getattr(legend, "x", 0.0)
        gap = 5.0
        height = 56.0
        candidate_y = getattr(titleblock, "top", 0.0) - gap - height
        if candidate_y >= getattr(legend, "bottom", 0.0) + gap:
            return type(legend)("FACTORY_INTELLIGENCE", x, candidate_y, width, height)

        candidate_y = getattr(legend, "top", 0.0) - gap - height
        if candidate_y >= getattr(legend, "bottom", 0.0) + gap:
            return type(legend)("FACTORY_INTELLIGENCE", x, candidate_y, width, height)

        return type(legend)("FACTORY_INTELLIGENCE", x, getattr(legend, "bottom", 0.0) + gap, width, height)
