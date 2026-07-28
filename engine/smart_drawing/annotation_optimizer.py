"""Annotation optimization for CEP smart drawing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .label_manager import LabelPlacement, Rect
from .leader_engine import LeaderPath, LeaderPoint

MARGIN_INSET_MM = 5.0
BASE_SCORE = 100.0
OUTSIDE_REGION_PENALTY = 100.0
LONG_LEADER_THRESHOLD_MM = 100.0
LONG_LEADER_PENALTY = 10.0
STRAIGHT_LEADER_BONUS = 10.0
L_SHAPE_LEADER_BONUS = 5.0


@dataclass(frozen=True)
class OptimizationResult:
    placement: LabelPlacement
    leader: LeaderPath
    score: float
    improved: bool
    reason: str


class AnnotationOptimizer:
    """Evaluates and improves annotation placement after layout generation."""

    def optimize(self, placement: Any, leader: Any, drawing_region: Any) -> OptimizationResult:
        resolved_placement = _to_placement(placement)
        resolved_leader = _to_leader(leader)
        region = _to_rect(drawing_region)

        adjusted_placement, improved, reason = self._enforce_margin(resolved_placement, region)
        score = self._score(adjusted_placement, resolved_leader, region)
        return OptimizationResult(
            placement=adjusted_placement,
            leader=resolved_leader,
            score=round(score, 3),
            improved=improved,
            reason=reason,
        )

    def _enforce_margin(self, placement: LabelPlacement, region: Rect) -> tuple[LabelPlacement, bool, str]:
        margin = MARGIN_INSET_MM
        x = placement.x
        y = placement.y
        improved = False
        reasons: list[str] = []

        min_x = region.left + margin
        min_y = region.top + margin
        max_x = region.right - margin
        max_y = region.bottom - margin

        if x < min_x:
            x = min_x
            improved = True
            reasons.append("Maintain 5 mm margin")
        elif x > max_x:
            x = max_x
            improved = True
            reasons.append("Maintain 5 mm margin")

        if y < min_y:
            y = min_y
            improved = True
            if "Maintain 5 mm margin" not in reasons:
                reasons.append("Maintain 5 mm margin")
        elif y > max_y:
            y = max_y
            improved = True
            if "Maintain 5 mm margin" not in reasons:
                reasons.append("Maintain 5 mm margin")

        if improved:
            placement = LabelPlacement(
                x=x,
                y=y,
                leader_required=placement.leader_required,
                score=placement.score,
                position_name=placement.position_name,
            )
            return placement, True, "; ".join(reasons)

        return placement, False, "Already Optimal"

    def _score(self, placement: LabelPlacement, leader: LeaderPath, region: Rect) -> float:
        score = BASE_SCORE
        if not self._inside_margin(placement, region):
            score -= OUTSIDE_REGION_PENALTY

        if leader.length > LONG_LEADER_THRESHOLD_MM:
            score -= LONG_LEADER_PENALTY

        if leader.style == "STRAIGHT":
            score += STRAIGHT_LEADER_BONUS
        elif leader.style == "L_SHAPE":
            score += L_SHAPE_LEADER_BONUS

        return score

    def _inside_margin(self, placement: LabelPlacement, region: Rect) -> bool:
        return (
            placement.x >= region.left + MARGIN_INSET_MM
            and placement.y >= region.top + MARGIN_INSET_MM
            and placement.x <= region.right - MARGIN_INSET_MM
            and placement.y <= region.bottom - MARGIN_INSET_MM
        )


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
    raise ValueError("AnnotationOptimizer requires a LabelPlacement or compatible mapping.")


def _to_leader(value: Any) -> LeaderPath:
    if isinstance(value, LeaderPath):
        return value
    if isinstance(value, dict):
        points = value.get("points", [])
        leader_points = [
            _point_from_any(point)
            for point in points
        ]
        return LeaderPath(
            points=leader_points,
            length=float(value.get("length", 0.0)),
            leader_required=bool(value.get("leader_required", False)),
            style=str(value.get("style", "NONE")),
        )
    raise ValueError("AnnotationOptimizer requires a LeaderPath or compatible mapping.")


def _point_from_any(value: Any):
    if hasattr(value, "x") and hasattr(value, "y"):
        return LeaderPoint(float(value.x), float(value.y))
    if isinstance(value, tuple) and len(value) == 2:
        x, y = value
        return LeaderPoint(float(x), float(y))
    if isinstance(value, dict):
        return LeaderPoint(float(value["x"]), float(value["y"]))
    raise ValueError("LeaderPath points must be LeaderPoint-compatible values.")


def _to_rect(value: Any) -> Rect:
    if isinstance(value, Rect):
        return value
    if isinstance(value, tuple) and len(value) == 4:
        x, y, width, height = value
        return Rect(float(x), float(y), float(width), float(height))
    if isinstance(value, dict):
        return Rect(
            float(value.get("x", value.get("left", 0.0))),
            float(value.get("y", value.get("top", 0.0))),
            float(value.get("width", value.get("w", 0.0))),
            float(value.get("height", value.get("h", 0.0))),
        )

    x = _get_number(value, ("x", "left", "page_x"))
    y = _get_number(value, ("y", "top", "page_y"))
    width = _get_number(value, ("width", "w", "page_width"))
    height = _get_number(value, ("height", "h", "page_height"))

    if width is None or height is None:
        raise ValueError("AnnotationOptimizer requires a drawing_region with x, y, width, and height.")

    return Rect(float(x or 0.0), float(y or 0.0), float(width), float(height))


def _get_number(value: Any, names: tuple[str, ...]) -> float | None:
    for name in names:
        if hasattr(value, name):
            raw = getattr(value, name)
            if raw not in (None, ""):
                return float(raw)
    if isinstance(value, dict):
        for name in names:
            if name in value and value[name] not in (None, ""):
                return float(value[name])
    return None
