"""Deterministic drawing quality evaluation for CEP smart drawing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .annotation_optimizer import OptimizationResult
from .dimension_manager import DimensionPlacement
from .label_manager import LabelPlacement
from .leader_engine import LeaderPath

READABILITY_DEFAULT = 100.0
READABILITY_WARNING_PENALTY = 10.0

SPACING_DEFAULT = 100.0
BOUNDARY_SPACING_PENALTY = 5.0

DIMENSION_DEFAULT = 100.0
DIMENSION_OFFSET_THRESHOLD_MM = 20.0
DIMENSION_OFFSET_PENALTY = 10.0

ANNOTATION_DEFAULT = 100.0

LONG_LEADER_THRESHOLD_MM = 100.0

DIAGONAL_POSITIONS = {"NW", "NE", "SW", "SE"}


@dataclass(frozen=True)
class DrawingQuality:
    overall_score: float
    readability_score: float
    spacing_score: float
    dimension_score: float
    annotation_score: float
    warnings: list[str]


@dataclass(frozen=True)
class BeautificationResult:
    quality: DrawingQuality
    improved: bool
    recommendations: list[str]


class DrawingBeautifier:
    """Evaluates annotation quality and recommends deterministic improvements."""

    def evaluate(
        self,
        placement: Any,
        leader: Any,
        dimension: Any,
        optimization: Any,
    ) -> BeautificationResult:
        resolved_placement = _to_placement(placement)
        resolved_leader = _to_leader(leader)
        resolved_dimension = _to_dimension(dimension)
        resolved_optimization = _to_optimization(optimization)

        warnings: list[str] = []
        recommendations: list[str] = []

        readability_score = self._readability_score(resolved_leader, warnings, recommendations)
        spacing_score = self._spacing_score(resolved_placement, recommendations)
        dimension_score = self._dimension_score(resolved_dimension, recommendations)
        annotation_score = self._annotation_score(resolved_optimization)

        overall_score = round(
            (readability_score + spacing_score + dimension_score + annotation_score) / 4.0,
            3,
        )

        if not recommendations:
            recommendations.append("Drawing already optimized")

        quality = DrawingQuality(
            overall_score=overall_score,
            readability_score=round(readability_score, 3),
            spacing_score=round(spacing_score, 3),
            dimension_score=round(dimension_score, 3),
            annotation_score=round(annotation_score, 3),
            warnings=warnings,
        )

        return BeautificationResult(
            quality=quality,
            improved=False,
            recommendations=recommendations,
        )

    def _readability_score(
        self,
        leader: LeaderPath,
        warnings: list[str],
        recommendations: list[str],
    ) -> float:
        score = READABILITY_DEFAULT
        if leader.length > LONG_LEADER_THRESHOLD_MM:
            warnings.append("Leader length exceeds preferred limit")
            recommendations.append("Reduce leader length")
        score -= READABILITY_WARNING_PENALTY * len(warnings)
        return score

    def _spacing_score(
        self,
        placement: LabelPlacement,
        recommendations: list[str],
    ) -> float:
        score = SPACING_DEFAULT
        if _near_boundary(placement):
            score -= BOUNDARY_SPACING_PENALTY
        return score

    def _dimension_score(
        self,
        dimension: DimensionPlacement,
        recommendations: list[str],
    ) -> float:
        score = DIMENSION_DEFAULT
        if dimension.offset > DIMENSION_OFFSET_THRESHOLD_MM:
            score -= DIMENSION_OFFSET_PENALTY
            recommendations.append("Increase dimension offset")
        return score

    def _annotation_score(self, optimization: OptimizationResult) -> float:
        return float(optimization.score)


def _near_boundary(placement: LabelPlacement, margin: float = 5.0) -> bool:
    _ = margin
    return placement.position_name in DIAGONAL_POSITIONS


def _to_placement(value: Any) -> LabelPlacement:
    if isinstance(value, LabelPlacement):
        return value
    if isinstance(value, dict):
        return LabelPlacement(
            x=float(value["x"]),
            y=float(value["y"]),
            leader_required=bool(value.get("leader_required", False)),
            score=float(value.get("score", 0.0)),
            position_name=str(value.get("position_name", "")),
        )
    raise ValueError("DrawingBeautifier requires a LabelPlacement or compatible mapping.")


def _to_leader(value: Any) -> LeaderPath:
    if isinstance(value, LeaderPath):
        return value
    if isinstance(value, dict):
        return LeaderPath(
            points=list(value.get("points", [])),
            length=float(value.get("length", 0.0)),
            leader_required=bool(value.get("leader_required", False)),
            style=str(value.get("style", "NONE")),
        )
    raise ValueError("DrawingBeautifier requires a LeaderPath or compatible mapping.")


def _to_dimension(value: Any) -> DimensionPlacement:
    if isinstance(value, DimensionPlacement):
        return value
    if isinstance(value, dict):
        return DimensionPlacement(
            start=value["start"],
            end=value["end"],
            text_position=value["text_position"],
            offset=float(value["offset"]),
            orientation=str(value["orientation"]),
            score=float(value.get("score", 0.0)),
        )
    raise ValueError("DrawingBeautifier requires a DimensionPlacement or compatible mapping.")


def _to_optimization(value: Any) -> OptimizationResult:
    if isinstance(value, OptimizationResult):
        return value
    if isinstance(value, dict):
        return OptimizationResult(
            placement=value["placement"],
            leader=value["leader"],
            score=float(value.get("score", 0.0)),
            improved=bool(value.get("improved", False)),
            reason=str(value.get("reason", "")),
        )
    raise ValueError("DrawingBeautifier requires an OptimizationResult or compatible mapping.")
