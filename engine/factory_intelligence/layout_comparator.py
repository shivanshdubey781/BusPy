"""
Factory Intelligence

Layout comparison only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


CAPACITY_WEIGHT = 30.0
MATERIAL_TRAVEL_WEIGHT = 20.0
OPERATING_COST_WEIGHT = 20.0
EXPANDABILITY_WEIGHT = 10.0
SAFETY_WEIGHT = 10.0
UTILITY_EFFICIENCY_WEIGHT = 10.0

WEIGHT_TOTAL = (
    CAPACITY_WEIGHT
    + MATERIAL_TRAVEL_WEIGHT
    + OPERATING_COST_WEIGHT
    + EXPANDABILITY_WEIGHT
    + SAFETY_WEIGHT
    + UTILITY_EFFICIENCY_WEIGHT
)

HIGHER_BETTER_FIELDS = (
    "capacity",
    "expandability",
    "safety",
    "utility_efficiency",
)

METRIC_FIELDS = (
    "capacity",
    "material_travel",
    "operating_cost",
    "expandability",
    "safety",
    "utility_efficiency",
)


@dataclass(frozen=True, slots=True)
class LayoutMetrics:
    layout_name: str
    capacity: float
    material_travel: float
    operating_cost: float
    expandability: float
    safety: float
    utility_efficiency: float


@dataclass(frozen=True, slots=True)
class LayoutScore:
    layout_name: str
    capacity_score: float
    travel_score: float
    cost_score: float
    expandability_score: float
    safety_score: float
    utility_score: float
    overall_score: float
    rank: int


@dataclass(frozen=True, slots=True)
class LayoutComparison:
    best_layout: str
    rankings: tuple[LayoutScore, ...] = field(default_factory=tuple)
    recommendations: tuple[str, ...] = field(default_factory=tuple)


class LayoutComparator:
    def compare(self, layouts):
        metrics = tuple(
            self._normalize_layout(layout, index)
            for index, layout in enumerate(layouts or [], start=1)
        )
        if not metrics:
            return LayoutComparison(best_layout="", rankings=(), recommendations=())

        scores = self._score_layouts(metrics)
        ordered = sorted(
            scores,
            key=lambda score: (
                -score.overall_score,
                score.layout_name.casefold(),
            ),
        )

        ranked = tuple(
            LayoutScore(
                layout_name=score.layout_name,
                capacity_score=score.capacity_score,
                travel_score=score.travel_score,
                cost_score=score.cost_score,
                expandability_score=score.expandability_score,
                safety_score=score.safety_score,
                utility_score=score.utility_score,
                overall_score=score.overall_score,
                rank=index,
            )
            for index, score in enumerate(ordered, start=1)
        )

        recommendations = self._build_recommendations(metrics, ranked)
        return LayoutComparison(
            best_layout=ranked[0].layout_name,
            rankings=ranked,
            recommendations=recommendations,
        )

    def _normalize_layout(self, layout, index=1):
        layout_name = self._read_field(layout, "layout_name", "name", default="")
        if not layout_name:
            layout_name = f"Layout {index}"
        return LayoutMetrics(
            layout_name=str(layout_name),
            capacity=self._read_number(layout, "capacity"),
            material_travel=self._read_number(layout, "material_travel"),
            operating_cost=self._read_number(layout, "operating_cost"),
            expandability=self._read_number(layout, "expandability"),
            safety=self._read_number(layout, "safety"),
            utility_efficiency=self._read_number(layout, "utility_efficiency"),
        )

    def _score_layouts(self, metrics):
        normalized = {
            field_name: self._normalize_series(
                [getattr(metric, field_name) for metric in metrics],
                higher_better=field_name in HIGHER_BETTER_FIELDS,
            )
            for field_name in METRIC_FIELDS
        }

        results = []
        for index, metric in enumerate(metrics):
            capacity_score = normalized["capacity"][index]
            travel_score = normalized["material_travel"][index]
            cost_score = normalized["operating_cost"][index]
            expandability_score = normalized["expandability"][index]
            safety_score = normalized["safety"][index]
            utility_score = normalized["utility_efficiency"][index]

            overall_score = round(
                (
                    capacity_score * CAPACITY_WEIGHT
                    + travel_score * MATERIAL_TRAVEL_WEIGHT
                    + cost_score * OPERATING_COST_WEIGHT
                    + expandability_score * EXPANDABILITY_WEIGHT
                    + safety_score * SAFETY_WEIGHT
                    + utility_score * UTILITY_EFFICIENCY_WEIGHT
                )
                / WEIGHT_TOTAL,
                1,
            )

            results.append(
                LayoutScore(
                    layout_name=metric.layout_name,
                    capacity_score=capacity_score,
                    travel_score=travel_score,
                    cost_score=cost_score,
                    expandability_score=expandability_score,
                    safety_score=safety_score,
                    utility_score=utility_score,
                    overall_score=overall_score,
                    rank=0,
                )
            )

        return results

    def _normalize_series(self, values, higher_better):
        if not values:
            return []

        minimum = min(values)
        maximum = max(values)
        normalized = []
        for index, value in enumerate(values):
            if maximum == minimum:
                score = 100.0
            else:
                ratio = (value - minimum) / (maximum - minimum)
                if not higher_better:
                    ratio = 1.0 - ratio
                score = ratio * 100.0
            normalized.append(round(max(0.0, min(100.0, score)), 1))
        return normalized

    def _build_recommendations(self, metrics, rankings):
        recommendations = []

        best_capacity = self._best_layout_name(metrics, "capacity", higher_better=True)
        best_travel = self._best_layout_name(metrics, "material_travel", higher_better=False)
        best_cost = self._best_layout_name(metrics, "operating_cost", higher_better=False)
        best_expandability = self._best_layout_name(metrics, "expandability", higher_better=True)

        messages = [
            f"{rankings[0].layout_name} is recommended overall.",
            f"{best_capacity} provides the highest capacity.",
            f"{best_travel} minimizes travel distance.",
            f"{best_cost} has the lowest operating cost.",
            f"{best_expandability} is recommended for future expansion.",
        ]

        for message in messages:
            if message not in recommendations:
                recommendations.append(message)

        return tuple(recommendations)

    def _best_layout_name(self, metrics, field_name, higher_better):
        ranked = sorted(
            metrics,
            key=lambda metric: (
                -getattr(metric, field_name) if higher_better else getattr(metric, field_name),
                metric.layout_name.casefold(),
            ),
        )
        return ranked[0].layout_name if ranked else ""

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

    def _read_number(self, record, *names):
        value = self._read_field(record, *names, default=0.0)
        try:
            return float(value or 0.0)
        except (TypeError, ValueError):
            return 0.0
