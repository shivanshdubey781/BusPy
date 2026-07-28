"""
Factory Intelligence

Recommendation generation only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


PRIORITY_ORDER = {
    "CRITICAL": 0,
    "HIGH": 1,
    "MEDIUM": 2,
    "LOW": 3,
}

CATEGORY_ORDER = {
    "Capacity": 0,
    "Layout": 1,
    "Logistics": 2,
    "Cost": 3,
    "Utilities": 4,
    "Safety": 5,
    "Production": 6,
}

BOTTLE_ENGINE = "BottleneckAnalyzer"
CAPACITY_ENGINE = "CapacityPlanner"
LAYOUT_ENGINE = "LayoutComparator"
SCENARIO_ENGINE = "ScenarioSimulator"

RULE_TITLES = {
    "expand_bottleneck": "Expand {department}",
    "increase_capacity": "Increase Capacity",
    "adopt_layout": "Consider adopting higher-ranked layout",
    "execute_scenario": "Execute preferred expansion scenario",
    "reduce_material_travel": "Reduce Material Travel",
    "reduce_operating_cost": "Reduce Operating Cost",
    "monitor_utilities": "Monitor Utilities",
    "improve_safety": "Improve Safety",
}


@dataclass(frozen=True, slots=True)
class Recommendation:
    id: str
    priority: str
    title: str
    category: str
    severity: str
    expected_benefit: str
    reason: str
    source_engine: str


@dataclass(frozen=True, slots=True)
class RecommendationReport:
    recommendations: tuple[Recommendation, ...] = field(default_factory=tuple)
    critical: tuple[Recommendation, ...] = field(default_factory=tuple)
    high: tuple[Recommendation, ...] = field(default_factory=tuple)
    medium: tuple[Recommendation, ...] = field(default_factory=tuple)
    low: tuple[Recommendation, ...] = field(default_factory=tuple)


class RecommendationEngine:
    def generate(
        self,
        bottleneck_analysis,
        capacity_plan,
        layout_comparison,
        scenario_comparison,
    ):
        candidates = []

        self._from_bottleneck(bottleneck_analysis, candidates)
        self._from_capacity_plan(capacity_plan, candidates)
        self._from_layout_comparison(layout_comparison, candidates)
        self._from_scenario_comparison(scenario_comparison, candidates)

        merged = self._merge_candidates(candidates)
        ordered = self._sort_candidates(merged)
        recommendations = self._materialize_recommendations(ordered)

        return RecommendationReport(
            recommendations=recommendations,
            critical=tuple(item for item in recommendations if item.severity == "CRITICAL"),
            high=tuple(item for item in recommendations if item.severity == "HIGH"),
            medium=tuple(item for item in recommendations if item.severity == "MEDIUM"),
            low=tuple(item for item in recommendations if item.severity == "LOW"),
        )

    def _from_bottleneck(self, bottleneck_analysis, candidates):
        primary = self._read_field(bottleneck_analysis, "primary")
        if primary is None:
            return

        severity = str(self._read_field(primary, "severity", default="")).upper()
        department = str(self._read_field(primary, "department", default="")).strip()
        if severity == "CRITICAL" and department:
            title = RULE_TITLES["expand_bottleneck"].format(department=department)
            reason = f"Primary bottleneck severity is CRITICAL at {department}."
            self._add_candidate(
                candidates,
                title=title,
                priority="CRITICAL",
                category="Capacity",
                severity="CRITICAL",
                expected_benefit=f"Relieve the {department} bottleneck",
                reason=reason,
                source_engine=BOTTLE_ENGINE,
            )

    def _from_capacity_plan(self, capacity_plan, candidates):
        gap = float(self._read_number(capacity_plan, "capacity_gap"))
        if gap <= 0.0:
            return

        title = RULE_TITLES["increase_capacity"]
        self._add_candidate(
            candidates,
            title=title,
            priority="HIGH",
            category="Capacity",
            severity="HIGH",
            expected_benefit=f"Close the {gap:.1f} buses/month gap",
            reason=f"Capacity gap is {gap:.1f} buses/month.",
            source_engine=CAPACITY_ENGINE,
        )

        requirements = self._read_field(capacity_plan, "requirements", default=())
        priority_requirements = [
            requirement for requirement in requirements or []
            if str(self._read_field(requirement, "status", default="")).upper() == "PRIORITY"
        ]
        if priority_requirements:
            department = str(self._read_field(priority_requirements[0], "department", default="")).strip()
            if department:
                self._add_candidate(
                    candidates,
                    title=RULE_TITLES["expand_bottleneck"].format(department=department),
                    priority="HIGH",
                    category="Capacity",
                    severity="HIGH",
                    expected_benefit=f"Add {self._read_number(priority_requirements[0], 'additional_capacity'):.1f} buses/month",
                    reason=f"{department} requires priority expansion.",
                    source_engine=CAPACITY_ENGINE,
                )

    def _from_layout_comparison(self, layout_comparison, candidates):
        rankings = tuple(self._read_field(layout_comparison, "rankings", default=()) or ())
        if not rankings:
            return

        best = rankings[0]
        runner_up = rankings[1] if len(rankings) > 1 else None

        if runner_up is not None:
            best_score = float(self._read_number(best, "overall_score"))
            runner_up_score = float(self._read_number(runner_up, "overall_score"))
            if best_score > runner_up_score:
                score_delta = best_score - runner_up_score
                self._add_candidate(
                    candidates,
                    title=RULE_TITLES["adopt_layout"],
                    priority="MEDIUM",
                    category="Layout",
                    severity="MEDIUM",
                    expected_benefit=f"Improve overall score by {score_delta:.1f} points",
                    reason=f"{self._read_field(best, 'layout_name', default='Best layout')} ranks above {self._read_field(runner_up, 'layout_name', default='runner-up')}.",
                    source_engine=LAYOUT_ENGINE,
                )

        best_layout_name = str(self._read_field(best, "layout_name", default="")).strip()
        travel_layout = self._best_by_metric(rankings, "travel_score", reverse=True)
        cost_layout = self._best_by_metric(rankings, "cost_score", reverse=True)
        safety_layout = self._best_by_metric(rankings, "safety_score", reverse=True)
        utility_layout = self._best_by_metric(rankings, "utility_score", reverse=True)

        if travel_layout and self._layout_name(travel_layout) != best_layout_name:
            self._add_candidate(
                candidates,
                title=RULE_TITLES["reduce_material_travel"],
                priority="MEDIUM",
                category="Logistics",
                severity="MEDIUM",
                expected_benefit=f"Use {self._layout_name(travel_layout)} to lower movement",
                reason=f"{self._layout_name(travel_layout)} minimizes travel distance.",
                source_engine=LAYOUT_ENGINE,
            )

        if cost_layout and self._layout_name(cost_layout) != best_layout_name:
            self._add_candidate(
                candidates,
                title=RULE_TITLES["reduce_operating_cost"],
                priority="MEDIUM",
                category="Cost",
                severity="MEDIUM",
                expected_benefit=f"Use {self._layout_name(cost_layout)} to reduce operating cost",
                reason=f"{self._layout_name(cost_layout)} has the lowest operating cost.",
                source_engine=LAYOUT_ENGINE,
            )

        if safety_layout and self._layout_score(safety_layout, "safety_score") < 70.0:
            self._add_candidate(
                candidates,
                title=RULE_TITLES["improve_safety"],
                priority="LOW",
                category="Safety",
                severity="LOW",
                expected_benefit=f"Improve safety conditions at {self._layout_name(safety_layout)}",
                reason=f"Top safety score is only {self._layout_score(safety_layout, 'safety_score'):.1f}.",
                source_engine=LAYOUT_ENGINE,
            )

        if utility_layout and self._layout_score(utility_layout, "utility_score") < 70.0:
            self._add_candidate(
                candidates,
                title=RULE_TITLES["monitor_utilities"],
                priority="LOW",
                category="Utilities",
                severity="LOW",
                expected_benefit=f"Improve utility efficiency at {self._layout_name(utility_layout)}",
                reason=f"Utility efficiency is below the preferred threshold.",
                source_engine=LAYOUT_ENGINE,
            )
        elif utility_layout and self._layout_name(utility_layout) == best_layout_name:
            self._add_candidate(
                candidates,
                title=RULE_TITLES["monitor_utilities"],
                priority="LOW",
                category="Utilities",
                severity="LOW",
                expected_benefit=f"Maintain utility performance at {best_layout_name}",
                reason=f"{best_layout_name} is the current best utility option.",
                source_engine=LAYOUT_ENGINE,
            )

    def _from_scenario_comparison(self, scenario_comparison, candidates):
        best = self._read_field(scenario_comparison, "best_scenario", default="")
        results = tuple(self._read_field(scenario_comparison, "results", default=()) or ())
        if not results:
            return

        best_result = self._best_scenario_result(results)
        if best_result is None:
            return

        factory_ready = bool(self._read_field(best_result, "factory_ready", default=False))
        capacity_gap = float(self._read_number(best_result, "capacity_gap"))

        if not factory_ready or capacity_gap > 0.0:
            scenario_name = self._scenario_name(best_result) or str(best)
            self._add_candidate(
                candidates,
                title=RULE_TITLES["execute_scenario"],
                priority="HIGH",
                category="Production",
                severity="HIGH",
                expected_benefit=f"Proceed with {scenario_name}",
                reason=f"{scenario_name} is the preferred expansion scenario.",
                source_engine=SCENARIO_ENGINE,
            )

    def _merge_candidates(self, candidates):
        merged = {}
        for item in candidates:
            key = (
                item["title"].casefold(),
                item["category"].casefold(),
            )
            existing = merged.get(key)
            if existing is None:
                merged[key] = {
                    "priority": item["priority"],
                    "title": item["title"],
                    "category": item["category"],
                    "severity": item["severity"],
                    "expected_benefit": item["expected_benefit"],
                    "reason": item["reason"],
                    "sources": [item["source_engine"]],
                }
                continue
            self._append_unique(existing["sources"], item["source_engine"])
            if PRIORITY_ORDER[item["priority"]] < PRIORITY_ORDER[existing["priority"]]:
                existing["priority"] = item["priority"]
                existing["severity"] = item["severity"]
                existing["expected_benefit"] = item["expected_benefit"]
                existing["reason"] = item["reason"]

        return list(merged.values())

    def _sort_candidates(self, merged):
        return sorted(
            merged,
            key=lambda item: (
                PRIORITY_ORDER[item["priority"]],
                PRIORITY_ORDER[item["severity"]],
                CATEGORY_ORDER.get(item["category"], 99),
                item["title"].casefold(),
            ),
        )

    def _materialize_recommendations(self, ordered):
        recommendations = []
        for index, item in enumerate(ordered, start=1):
            recommendations.append(
                Recommendation(
                    id=f"FI-{index:03d}",
                    priority=item["priority"],
                    title=item["title"],
                    category=item["category"],
                    severity=item["severity"],
                    expected_benefit=item["expected_benefit"],
                    reason=item["reason"],
                    source_engine="+".join(item["sources"]),
                )
            )
        return tuple(recommendations)

    def _add_candidate(self, candidates, *, title, priority, category, severity, expected_benefit, reason, source_engine):
        candidates.append(
            {
                "title": title,
                "priority": priority,
                "category": category,
                "severity": severity,
                "expected_benefit": expected_benefit,
                "reason": reason,
                "source_engine": source_engine,
            }
        )

    def _best_by_metric(self, rankings, metric_name, reverse=True):
        if not rankings:
            return None
        return sorted(
            rankings,
            key=lambda item: (
                -self._layout_score(item, metric_name) if reverse else self._layout_score(item, metric_name),
                self._layout_name(item).casefold(),
            ),
        )[0]

    def _best_scenario_result(self, results):
        return sorted(
            results,
            key=lambda item: (
                0 if bool(self._read_field(item, "factory_ready", default=False)) else 1,
                -float(self._read_number(item, "factory_capacity")),
                float(self._read_number(item, "estimated_cost")),
                float(self._read_number(item, "estimated_travel")),
                self._scenario_name(item).casefold(),
            ),
        )[0]

    def _layout_name(self, layout):
        return str(self._read_field(layout, "layout_name", "name", default="")).strip()

    def _layout_score(self, layout, field_name):
        return float(self._read_number(layout, field_name))

    def _scenario_name(self, scenario):
        return str(self._read_field(scenario, "scenario_name", "name", default="")).strip()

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
