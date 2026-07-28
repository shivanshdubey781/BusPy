"""
Factory Intelligence

Capacity planning only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


READY_STATUS = "READY"
EXPAND_STATUS = "EXPAND"
PRIORITY_STATUS = "PRIORITY"

PRIORITY_EXPANSION_RATIO = 0.25

READY_RECOMMENDATIONS = {
    "painting": ("Monitor CED utilization",),
    "assembly": ("Monitor assembly utilization",),
    "fabrication": ("Monitor fabrication utilization",),
}

EXPANSION_RECOMMENDATIONS = {
    "painting": (
        "Expand CED line",
        "Add second shift",
    ),
    "assembly": (
        "Expand assembly shop",
        "Add second shift",
    ),
    "fabrication": (
        "Install additional fabrication line",
        "Add second shift",
    ),
}

GENERAL_EXPANSION_RECOMMENDATIONS = (
    "Increase {department} capacity",
    "Add second shift",
)


@dataclass(frozen=True, slots=True)
class CapacityRequirement:
    department: str
    current_capacity: float
    required_capacity: float
    additional_capacity: float
    utilization_after_expansion: float
    status: str


@dataclass(frozen=True, slots=True)
class CapacityPlan:
    target_production: float
    current_factory_capacity: float
    achievable: bool
    capacity_gap: float
    requirements: tuple[CapacityRequirement, ...] = field(default_factory=tuple)
    recommendations: tuple[str, ...] = field(default_factory=tuple)


class CapacityPlanner:
    def plan(self, target_production, capacities, utilizations):
        target = float(target_production or 0.0)
        capacity_records = self._normalize_capacities(capacities)
        utilization_records = self._normalize_utilizations(utilizations)
        utilization_lookup = {
            record["department"].casefold(): record["utilization"]
            for record in utilization_records
        }

        current_factory_capacity = min((record["capacity"] for record in capacity_records), default=0.0)
        capacity_gap = max(0.0, target - current_factory_capacity)
        achievable = capacity_gap <= 0.0

        requirements = tuple(
            self._build_requirement(record, target)
            for record in capacity_records
        )
        recommendations = self._build_recommendations(requirements, achievable, utilization_lookup)

        return CapacityPlan(
            target_production=target,
            current_factory_capacity=current_factory_capacity,
            achievable=achievable,
            capacity_gap=capacity_gap,
            requirements=requirements,
            recommendations=recommendations,
        )

    def _normalize_capacities(self, capacities):
        normalized = []
        for record in capacities or []:
            department = self._read_field(record, "department", "step_name", "name", default="")
            if not department:
                continue
            normalized.append(
                {
                    "department": str(department),
                    "capacity": self._read_number(record, "capacity", "monthly_capacity"),
                }
            )
        return normalized

    def _normalize_utilizations(self, utilizations):
        normalized = []
        for record in utilizations or []:
            department = self._read_field(record, "department", "step_name", "name", default="")
            if not department:
                continue
            normalized.append(
                {
                    "department": str(department),
                    "utilization": self._read_number(record, "utilization", "peak_utilization"),
                }
            )
        return normalized

    def _build_requirement(self, record, target):
        department = record["department"]
        current_capacity = float(record["capacity"])
        required_capacity = max(current_capacity, target)
        additional_capacity = max(0.0, target - current_capacity)
        utilization_after_expansion = self._utilization_after_expansion(target, required_capacity)
        status = self._status_for(current_capacity, additional_capacity)

        return CapacityRequirement(
            department=department,
            current_capacity=current_capacity,
            required_capacity=required_capacity,
            additional_capacity=additional_capacity,
            utilization_after_expansion=utilization_after_expansion,
            status=status,
        )

    def _build_recommendations(self, requirements, achievable, utilization_lookup):
        recommendations = []
        if achievable:
            bottleneck = self._lowest_capacity_requirement(requirements, utilization_lookup)
            if bottleneck is not None:
                for recommendation in self._ready_recommendations_for(bottleneck.department):
                    if recommendation not in recommendations:
                        recommendations.append(recommendation)
            return tuple(recommendations)

        for requirement in requirements:
            if requirement.status == READY_STATUS:
                continue
            for recommendation in self._expansion_recommendations_for(requirement):
                if recommendation not in recommendations:
                    recommendations.append(recommendation)

        return tuple(recommendations)

    def _lowest_capacity_requirement(self, requirements, utilization_lookup):
        if not requirements:
            return None
        return min(
            requirements,
            key=lambda requirement: (
                requirement.current_capacity,
                -float(utilization_lookup.get(requirement.department.casefold(), 0.0)),
                requirement.department.casefold(),
            ),
        )

    def _ready_recommendations_for(self, department):
        normalized = department.casefold()
        for keyword, recommendations in READY_RECOMMENDATIONS.items():
            if keyword in normalized:
                return recommendations
        return (f"Monitor {department} utilization",)

    def _expansion_recommendations_for(self, requirement):
        department = requirement.department
        normalized = department.casefold()
        for keyword, recommendations in EXPANSION_RECOMMENDATIONS.items():
            if keyword in normalized:
                return recommendations
        return tuple(
            recommendation.format(department=department)
            for recommendation in GENERAL_EXPANSION_RECOMMENDATIONS
        )

    def _utilization_after_expansion(self, target, required_capacity):
        if required_capacity <= 0:
            return 0.0
        return round((float(target) / required_capacity) * 100.0, 1)

    def _status_for(self, current_capacity, additional_capacity):
        if additional_capacity <= 0.0:
            return READY_STATUS
        if current_capacity <= 0.0:
            return PRIORITY_STATUS
        if (additional_capacity / current_capacity) > PRIORITY_EXPANSION_RATIO:
            return PRIORITY_STATUS
        return EXPAND_STATUS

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
