"""
Factory Intelligence

Bottleneck analysis only.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


CRITICAL_UTILIZATION = 90.0
HIGH_UTILIZATION = 75.0
MEDIUM_UTILIZATION = 50.0

DEFAULT_RECOMMENDATIONS = {
    "critical": (
        "Increase capacity at {department}",
        "Add second shift",
    ),
    "high": (
        "Balance workload across adjacent stages",
        "Monitor utilization",
    ),
    "medium": (
        "Improve process flow",
        "Monitor utilization",
    ),
    "low": (
        "Monitor utilization",
        "Balance workload",
    ),
}

DEPARTMENT_RECOMMENDATIONS = {
    "painting": (
        "Add second CED line",
        "Increase painting shift",
    ),
    "assembly": (
        "Add second {department} line",
        "Increase assembly shift",
    ),
    "fabrication": (
        "Add second {department} line",
        "Increase fabrication shift",
    ),
}


@dataclass(frozen=True, slots=True)
class Bottleneck:
    department: str
    capacity: float
    utilization: float
    severity: str
    reason: str


@dataclass(slots=True)
class BottleneckAnalysis:
    primary: Bottleneck | None = None
    secondary: Bottleneck | None = None
    factory_capacity: float = 0.0
    recommendations: list[str] = field(default_factory=list)


class BottleneckAnalyzer:
    def analyze(self, capacities, utilizations):
        capacity_records = self._normalize_records(capacities)
        utilization_records = self._normalize_records(utilizations)

        merged = self._merge_records(capacity_records, utilization_records)
        ranked = sorted(
            merged,
            key=lambda record: (
                -record["utilization"],
                record["capacity"],
                record["department"].casefold(),
            ),
        )

        primary = self._build_bottleneck(ranked[0]) if ranked else None
        secondary = self._build_bottleneck(ranked[1]) if len(ranked) > 1 else None
        capacity_source = capacity_records or merged
        factory_capacity = min((record["capacity"] for record in capacity_source), default=0.0)
        recommendations = self._build_recommendations(primary, secondary)

        return BottleneckAnalysis(
            primary=primary,
            secondary=secondary,
            factory_capacity=factory_capacity,
            recommendations=recommendations,
        )

    def _normalize_records(self, records):
        normalized = []
        for record in records or []:
            department = self._read_field(record, "department", "step_name", "name", default="")
            if not department:
                continue
            normalized.append(
                {
                    "department": str(department),
                    "capacity": self._read_number(record, "capacity", "monthly_capacity", "available_capacity"),
                    "utilization": self._read_number(record, "utilization", "peak_utilization"),
                }
            )
        return normalized

    def _merge_records(self, capacity_records, utilization_records):
        merged = {}
        for record in capacity_records:
            key = record["department"].casefold()
            merged[key] = {
                "department": record["department"],
                "capacity": record["capacity"],
                "utilization": 0.0,
            }

        for record in utilization_records:
            key = record["department"].casefold()
            existing = merged.get(key)
            if existing is None:
                merged[key] = {
                    "department": record["department"],
                    "capacity": 0.0,
                    "utilization": record["utilization"],
                }
                continue
            existing["utilization"] = record["utilization"]

        return list(merged.values())

    def _build_bottleneck(self, record):
        utilization = float(record["utilization"])
        severity = self._severity_for(utilization)
        department = record["department"]
        capacity = float(record["capacity"])
        reason = f"Highest utilization at {utilization:.1f}%"
        return Bottleneck(
            department=department,
            capacity=capacity,
            utilization=utilization,
            severity=severity,
            reason=reason,
        )

    def _build_recommendations(self, primary, secondary):
        recommendations = []
        for bottleneck in (primary, secondary):
            if bottleneck is None:
                continue
            for recommendation in self._recommendations_for(bottleneck):
                if recommendation not in recommendations:
                    recommendations.append(recommendation)
        return recommendations

    def _recommendations_for(self, bottleneck):
        department = bottleneck.department.strip()
        normalized = department.casefold()
        severity_key = bottleneck.severity.casefold()

        templates = None
        for keyword, keyword_templates in DEPARTMENT_RECOMMENDATIONS.items():
            if keyword in normalized:
                templates = keyword_templates
                break

        if templates is None:
            templates = DEFAULT_RECOMMENDATIONS.get(severity_key, ())

        return [
            template.format(department=department)
            for template in templates
        ]

    def _severity_for(self, utilization):
        utilization = float(utilization or 0.0)
        if utilization >= CRITICAL_UTILIZATION:
            return "CRITICAL"
        if utilization >= HIGH_UTILIZATION:
            return "HIGH"
        if utilization >= MEDIUM_UTILIZATION:
            return "MEDIUM"
        return "LOW"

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
