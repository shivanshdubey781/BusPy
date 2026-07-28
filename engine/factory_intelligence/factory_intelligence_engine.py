"""
Factory Intelligence orchestration.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Mapping

from .bottleneck_analyzer import BottleneckAnalysis, BottleneckAnalyzer
from .capacity_planner import CapacityPlan, CapacityPlanner
from .digital_factory_model import DigitalFactoryModel
from .layout_comparator import LayoutComparison, LayoutComparator
from .recommendation_engine import RecommendationEngine, RecommendationReport
from .scenario_simulator import ScenarioComparison, ScenarioSimulator


FACTORY_SCORE_WEIGHTS = {
    "capacity_readiness": 30.0,
    "bottleneck_severity": 25.0,
    "layout_score": 25.0,
    "scenario_readiness": 20.0,
}

FACTORY_SCORE_TOTAL = sum(FACTORY_SCORE_WEIGHTS.values())

SEVERITY_SCORES = {
    "CRITICAL": 0.0,
    "HIGH": 33.3,
    "MEDIUM": 66.7,
    "LOW": 100.0,
}


@dataclass
class FactoryIntelligenceContext:
    project: Any
    digital_factory_model: DigitalFactoryModel | None = None
    bottleneck_analysis: BottleneckAnalysis | None = None
    capacity_plan: CapacityPlan | None = None
    layout_comparison: LayoutComparison | None = None
    scenario_comparison: ScenarioComparison | None = None
    recommendations: RecommendationReport | None = None


@dataclass(frozen=True)
class FactoryIntelligenceResult:
    digital_factory_model: DigitalFactoryModel | None
    bottleneck_analysis: BottleneckAnalysis | None
    capacity_plan: CapacityPlan | None
    layout_comparison: LayoutComparison | None
    scenario_comparison: ScenarioComparison | None
    recommendations: RecommendationReport | None
    factory_score: float
    factory_readiness: str


class FactoryIntelligenceEngine:
    def analyze(self, project, capacities=None, utilizations=None, layouts=None, scenarios=None, digital_factory_model=None):
        context = FactoryIntelligenceContext(project=project)
        context.digital_factory_model = digital_factory_model or getattr(project, "digital_factory_model", None)

        capacities, utilizations, layouts, scenarios = self._resolve_inputs(
            project,
            capacities,
            utilizations,
            layouts,
            scenarios,
            context.digital_factory_model,
        )

        self._print_header()

        print("Step 1")
        print("Bottleneck Analyzer")
        context.bottleneck_analysis = BottleneckAnalyzer().analyze(capacities, utilizations)
        print("OK")
        print()

        print("Step 2")
        print("Capacity Planner")
        context.capacity_plan = CapacityPlanner().plan(
            self._target_production(project),
            capacities,
            utilizations,
        )
        print("OK")
        print()

        print("Step 3")
        print("Layout Comparator")
        context.layout_comparison = LayoutComparator().compare(layouts)
        print("OK")
        print()

        print("Step 4")
        print("Scenario Simulator")
        context.scenario_comparison = ScenarioSimulator().simulate(
            scenarios,
            self._current_factory_snapshot(project),
        )
        print("OK")
        print()

        print("Step 5")
        print("Recommendation Engine")
        context.recommendations = RecommendationEngine().generate(
            context.bottleneck_analysis,
            context.capacity_plan,
            context.layout_comparison,
            context.scenario_comparison,
        )
        print("OK")
        print()

        factory_score = self._factory_score(context)
        factory_readiness = self._factory_readiness(factory_score)

        print("Factory Score")
        print(f"{factory_score:.0f}")
        print()
        print("Factory Readiness")
        print(factory_readiness)
        print()
        print("Factory Intelligence Complete")

        return FactoryIntelligenceResult(
            digital_factory_model=context.digital_factory_model,
            bottleneck_analysis=context.bottleneck_analysis,
            capacity_plan=context.capacity_plan,
            layout_comparison=context.layout_comparison,
            scenario_comparison=context.scenario_comparison,
            recommendations=context.recommendations,
            factory_score=factory_score,
            factory_readiness=factory_readiness,
        )

    def _print_header(self):
        print()
        print("Factory Intelligence")
        print()

    def _factory_score(self, context):
        capacity_readiness = self._capacity_readiness_score(context.capacity_plan)
        bottleneck_severity = self._bottleneck_severity_score(context.bottleneck_analysis)
        layout_score = self._layout_score(context.layout_comparison)
        scenario_readiness = self._scenario_readiness_score(context.scenario_comparison)

        weighted = (
            capacity_readiness * FACTORY_SCORE_WEIGHTS["capacity_readiness"]
            + bottleneck_severity * FACTORY_SCORE_WEIGHTS["bottleneck_severity"]
            + layout_score * FACTORY_SCORE_WEIGHTS["layout_score"]
            + scenario_readiness * FACTORY_SCORE_WEIGHTS["scenario_readiness"]
        )
        return round(weighted / FACTORY_SCORE_TOTAL, 1)

    def _factory_readiness(self, score):
        score = float(score or 0.0)
        if score >= 90.0:
            return "READY"
        if score >= 75.0:
            return "GOOD"
        if score >= 60.0:
            return "IMPROVEMENT REQUIRED"
        return "NOT READY"

    def _capacity_readiness_score(self, capacity_plan):
        if capacity_plan is None:
            return 0.0
        if getattr(capacity_plan, "achievable", False):
            return 100.0

        target = float(getattr(capacity_plan, "target_production", 0.0) or 0.0)
        gap = max(0.0, float(getattr(capacity_plan, "capacity_gap", 0.0) or 0.0))
        if target <= 0.0:
            return 0.0

        penalty = min(100.0, (gap / target) * 100.0)
        return max(0.0, 100.0 - penalty)

    def _bottleneck_severity_score(self, bottleneck_analysis):
        if bottleneck_analysis is None:
            return 100.0
        primary = getattr(bottleneck_analysis, "primary", None)
        if primary is None:
            return 100.0
        severity = str(getattr(primary, "severity", "") or "").upper()
        return SEVERITY_SCORES.get(severity, 0.0)

    def _layout_score(self, layout_comparison):
        if layout_comparison is None:
            return 0.0
        rankings = getattr(layout_comparison, "rankings", ()) or ()
        if not rankings:
            return 0.0
        return self._clamp(float(getattr(rankings[0], "overall_score", 0.0) or 0.0))

    def _scenario_readiness_score(self, scenario_comparison):
        if scenario_comparison is None:
            return 0.0
        results = getattr(scenario_comparison, "results", ()) or ()
        if not results:
            return 0.0
        best = results[0]
        return 100.0 if bool(getattr(best, "factory_ready", False)) else 0.0

    def _current_factory_snapshot(self, project):
        analysis = self._analysis(project)
        distance = self._value(analysis, "distance")
        capacity = self._value(analysis, "capacity")
        cost = self._value(analysis, "cost")
        utilization = self._value(analysis, "utilization")

        return {
            "capacity": self._value(capacity, "monthly_capacity", "factory_capacity"),
            "material_travel": self._value(distance, "total_material_travel"),
            "operating_cost": self._value(cost, "monthly_operating_cost", "monthly_cost"),
            "target_production": self._value(utilization, "target_production"),
            "bottleneck": self._value(capacity, "bottleneck_step", "bottleneck"),
        }

    def _resolve_inputs(self, project, capacities, utilizations, layouts, scenarios, digital_factory_model):
        if digital_factory_model is None:
            return capacities, utilizations, layouts, scenarios

        analysis_inputs = getattr(digital_factory_model, "analysis_inputs", None)
        if capacities in (None, (), []):
            capacities = tuple(getattr(analysis_inputs, "capacities", ()) or ())
        if utilizations in (None, (), []):
            utilizations = tuple(getattr(analysis_inputs, "utilizations", ()) or ())
        if layouts in (None, (), []):
            layouts = tuple(getattr(analysis_inputs, "layouts", ()) or ())
            if not layouts and hasattr(digital_factory_model, "to_layout_metrics"):
                layouts = (digital_factory_model.to_layout_metrics(),)
        if scenarios in (None, (), []):
            scenarios = tuple(getattr(analysis_inputs, "scenarios", ()) or ())
            if not scenarios and hasattr(digital_factory_model, "to_scenario_record"):
                scenarios = (digital_factory_model.to_scenario_record(),)

        return capacities, utilizations, layouts, scenarios

    def _target_production(self, project):
        analysis = self._analysis(project)
        utilization = self._value(analysis, "utilization")
        cost = self._value(analysis, "cost")
        target = self._value(utilization, "target_production")
        if target is None:
            target = self._value(cost, "target_production")
        return float(target or 0.0)

    def _analysis(self, project):
        analysis = getattr(project, "analysis", None)
        if analysis is None and isinstance(project, Mapping):
            analysis = project.get("analysis")
        return analysis

    def _value(self, source, *names):
        if source is None:
            return None
        for name in names:
            if hasattr(source, name):
                value = getattr(source, name)
                if value is not None and value != "":
                    return value
            if isinstance(source, Mapping) and name in source:
                value = source[name]
                if value is not None and value != "":
                    return value
        return None

    def _clamp(self, value, low=0.0, high=100.0):
        return max(low, min(high, value))
