"""
Factory Intelligence

Scenario simulation only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


SHIFT_CAPACITY_FACTOR = 1.0

RECOMMENDATION_INCREASE_PRODUCTION = "Increase production"
RECOMMENDATION_ADD_SHIFT = "Add second shift"
RECOMMENDATION_OPTIMIZE_LOGISTICS = "Optimize logistics"
RECOMMENDATION_REDUCE_TRAVEL = "Reduce travel distance"
RECOMMENDATION_MONITOR_UTILIZATION = "Monitor utilization"
RECOMMENDATION_EXPAND_BOTTLENECK = "Expand {department}"


@dataclass(frozen=True, slots=True)
class Scenario:
    name: str
    target_production: float
    additional_shift: float
    capacity_multiplier: float
    travel_multiplier: float
    cost_multiplier: float
    notes: str


@dataclass(frozen=True, slots=True)
class ScenarioResult:
    scenario_name: str
    factory_capacity: float
    capacity_gap: float
    estimated_travel: float
    estimated_cost: float
    estimated_utilization: float
    factory_ready: bool
    recommendations: tuple[str, ...] = field(default_factory=tuple)


@dataclass(frozen=True, slots=True)
class ScenarioComparison:
    best_scenario: str
    results: tuple[ScenarioResult, ...] = field(default_factory=tuple)
    recommendations: tuple[str, ...] = field(default_factory=tuple)


class ScenarioSimulator:
    def simulate(self, scenarios, current_factory):
        base_factory = self._normalize_factory(current_factory)
        scenario_list = tuple(self._normalize_scenario(scenario) for scenario in scenarios or [])

        if not scenario_list:
            return ScenarioComparison(best_scenario="", results=(), recommendations=())

        results = tuple(
            self._simulate_scenario(scenario, base_factory)
            for scenario in scenario_list
        )
        ordered = tuple(
            sorted(
                results,
                key=self._ranking_key,
            )
        )
        best = ordered[0]
        recommendations = self._build_comparison_recommendations(best, base_factory, ordered)

        return ScenarioComparison(
            best_scenario=best.scenario_name,
            results=ordered,
            recommendations=recommendations,
        )

    def _normalize_factory(self, current_factory):
        return {
            "capacity": self._read_number(
                current_factory,
                "capacity",
                "factory_capacity",
                "monthly_capacity",
                "current_capacity",
            ),
            "travel": self._read_number(
                current_factory,
                "material_travel",
                "travel",
                "total_material_travel",
            ),
            "cost": self._read_number(
                current_factory,
                "operating_cost",
                "monthly_operating_cost",
                "monthly_cost",
                "cost",
            ),
            "target": self._read_number(
                current_factory,
                "target_production",
                "production_target",
                "target",
            ),
            "bottleneck": self._read_field(
                current_factory,
                "bottleneck_department",
                "bottleneck_step",
                "bottleneck",
                default="",
            ),
        }

    def _normalize_scenario(self, scenario):
        return Scenario(
            name=str(self._read_field(scenario, "name", default="Scenario")),
            target_production=self._read_number(scenario, "target_production", "target"),
            additional_shift=self._read_number(scenario, "additional_shift"),
            capacity_multiplier=self._read_number(scenario, "capacity_multiplier", default=1.0),
            travel_multiplier=self._read_number(scenario, "travel_multiplier", default=1.0),
            cost_multiplier=self._read_number(scenario, "cost_multiplier", default=1.0),
            notes=str(self._read_field(scenario, "notes", default="")),
        )

    def _simulate_scenario(self, scenario, base_factory):
        additional_shift = max(0.0, float(scenario.additional_shift or 0.0))
        effective_capacity_multiplier = float(scenario.capacity_multiplier or 0.0) * (
            1.0 + additional_shift * SHIFT_CAPACITY_FACTOR
        )
        if effective_capacity_multiplier <= 0.0:
            effective_capacity_multiplier = 0.0

        factory_capacity = round(base_factory["capacity"] * effective_capacity_multiplier, 1)
        estimated_travel = round(base_factory["travel"] * float(scenario.travel_multiplier or 0.0), 1)
        estimated_cost = round(base_factory["cost"] * float(scenario.cost_multiplier or 0.0), 1)

        target = float(scenario.target_production or base_factory["target"] or 0.0)
        capacity_gap = max(0.0, target - factory_capacity)
        estimated_utilization = 0.0 if factory_capacity <= 0.0 else round((target / factory_capacity) * 100.0, 1)
        factory_ready = factory_capacity >= target

        recommendations = self._build_scenario_recommendations(
            scenario,
            factory_capacity,
            capacity_gap,
            estimated_travel,
            estimated_utilization,
            factory_ready,
            base_factory,
        )

        return ScenarioResult(
            scenario_name=scenario.name,
            factory_capacity=factory_capacity,
            capacity_gap=capacity_gap,
            estimated_travel=estimated_travel,
            estimated_cost=estimated_cost,
            estimated_utilization=estimated_utilization,
            factory_ready=factory_ready,
            recommendations=recommendations,
        )

    def _build_scenario_recommendations(
        self,
        scenario,
        factory_capacity,
        capacity_gap,
        estimated_travel,
        estimated_utilization,
        factory_ready,
        base_factory,
    ):
        recommendations = []

        if factory_ready:
            self._append_unique(recommendations, RECOMMENDATION_MONITOR_UTILIZATION)
        else:
            self._append_unique(recommendations, RECOMMENDATION_INCREASE_PRODUCTION)
            if scenario.additional_shift > 0.0:
                self._append_unique(recommendations, RECOMMENDATION_ADD_SHIFT)

            bottleneck = self._resolve_bottleneck_name(base_factory)
            if bottleneck:
                self._append_unique(recommendations, RECOMMENDATION_EXPAND_BOTTLENECK.format(department=bottleneck))
            else:
                self._append_unique(recommendations, RECOMMENDATION_EXPAND_BOTTLENECK.format(department="capacity"))

        if scenario.travel_multiplier < 1.0:
            self._append_unique(recommendations, RECOMMENDATION_REDUCE_TRAVEL)
            self._append_unique(recommendations, RECOMMENDATION_OPTIMIZE_LOGISTICS)

        if estimated_utilization >= 90.0 and factory_ready:
            self._append_unique(recommendations, RECOMMENDATION_MONITOR_UTILIZATION)

        if scenario.notes:
            note_recommendation = self._notes_recommendation(scenario.notes)
            if note_recommendation:
                self._append_unique(recommendations, note_recommendation)

        if not recommendations:
            self._append_unique(recommendations, RECOMMENDATION_MONITOR_UTILIZATION)

        return tuple(recommendations)

    def _build_comparison_recommendations(self, best, base_factory, ordered):
        recommendations = []
        self._append_unique(recommendations, f"{best.scenario_name} is the recommended scenario.")

        if best.factory_ready:
            self._append_unique(recommendations, RECOMMENDATION_MONITOR_UTILIZATION)
        else:
            self._append_unique(recommendations, RECOMMENDATION_INCREASE_PRODUCTION)

        if best.capacity_gap > 0.0:
            bottleneck = self._resolve_bottleneck_name(base_factory)
            if bottleneck:
                self._append_unique(recommendations, RECOMMENDATION_EXPAND_BOTTLENECK.format(department=bottleneck))

        if best.estimated_travel < base_factory["travel"]:
            self._append_unique(recommendations, RECOMMENDATION_REDUCE_TRAVEL)
            self._append_unique(recommendations, RECOMMENDATION_OPTIMIZE_LOGISTICS)

        if any(result.factory_ready for result in ordered):
            ready_count = sum(1 for result in ordered if result.factory_ready)
            if ready_count > 1:
                self._append_unique(recommendations, f"{ready_count} scenarios are factory ready.")

        return tuple(recommendations)

    def _ranking_key(self, result):
        return (
            0 if result.factory_ready else 1,
            -float(result.factory_capacity),
            float(result.estimated_cost),
            float(result.estimated_travel),
            result.scenario_name.casefold(),
        )

    def _resolve_bottleneck_name(self, base_factory):
        bottleneck = str(base_factory.get("bottleneck") or "").strip()
        if not bottleneck:
            return ""
        return bottleneck

    def _notes_recommendation(self, notes):
        normalized = notes.casefold()
        if "travel" in normalized:
            return RECOMMENDATION_OPTIMIZE_LOGISTICS
        if "capacity" in normalized or "expand" in normalized:
            return RECOMMENDATION_INCREASE_PRODUCTION
        if "shift" in normalized:
            return RECOMMENDATION_ADD_SHIFT
        return ""

    def _append_unique(self, items, value):
        if value and value not in items:
            items.append(value)

    def _read_field(self, record, *names, default=None):
        for name in names:
            if isinstance(record, Mapping) and name in record:
                value = record[name]
                if value is not None and value != "":
                    return value
            if hasattr(record, name):
                value = getattr(record, name)
                if value is not None and value != "":
                    return value
        return default

    def _read_number(self, record, *names, default=0.0):
        value = self._read_field(record, *names, default=default)
        try:
            if value is None or value == "":
                return float(default)
            return float(value)
        except (TypeError, ValueError):
            return float(default)
