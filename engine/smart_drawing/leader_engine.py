"""Deterministic leader geometry for CEP smart drawing."""

from __future__ import annotations

from dataclasses import dataclass
from math import hypot
from typing import Any

from .label_manager import LabelPlacement, Rect

MAX_BENDS = 1
STRAIGHT_BONUS = 10.0
L_SHAPE_BONUS = 5.0

NONE = "NONE"
STRAIGHT = "STRAIGHT"
L_SHAPE = "L_SHAPE"
DOGLEG = "DOGLEG"
SPLINE = "SPLINE"
ORTHOGONAL = "ORTHOGONAL"

SUPPORTED_STYLES = (NONE, STRAIGHT, L_SHAPE)


@dataclass(frozen=True)
class LeaderPoint:
    x: float
    y: float


@dataclass(frozen=True)
class LeaderPath:
    points: list[LeaderPoint]
    length: float
    leader_required: bool
    style: str


class LeaderEngine:
    """Computes the geometric path between an object and its label."""

    def compute_leader(self, object_bbox: Any, label_placement: Any) -> LeaderPath:
        obj = _to_rect(object_bbox)
        placement = _to_placement(label_placement)

        if not placement.leader_required:
            return LeaderPath(points=[], length=0.0, leader_required=False, style=NONE)

        if placement.position_name in {"N", "S", "E", "W"}:
            return self._straight_leader(obj, placement)

        return self._l_shape_leader(obj, placement)

    def _straight_leader(self, obj: Rect, placement: LabelPlacementData) -> LeaderPath:
        start = _side_anchor(obj, placement.position_name)
        end = LeaderPoint(placement.x, placement.y)
        points = [start, end]
        return LeaderPath(
            points=points,
            length=_path_length(points),
            leader_required=True,
            style=STRAIGHT,
        )

    def _l_shape_leader(self, obj: Rect, placement: LabelPlacementData) -> LeaderPath:
        start = _corner_anchor(obj, placement.position_name)
        bend = LeaderPoint(placement.x, start.y)
        end = LeaderPoint(placement.x, placement.y)
        points = [start, bend, end]
        return LeaderPath(
            points=points,
            length=_path_length(points),
            leader_required=True,
            style=L_SHAPE,
        )


@dataclass(frozen=True)
class LabelPlacementData:
    x: float
    y: float
    leader_required: bool
    score: float
    position_name: str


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
        raise ValueError("LeaderEngine requires an object_bbox with x, y, width, and height.")

    return Rect(float(x or 0.0), float(y or 0.0), float(width), float(height))


def _to_placement(value: Any) -> LabelPlacementData:
    if isinstance(value, LabelPlacementData):
        return value
    if isinstance(value, LabelPlacement):
        return LabelPlacementData(
            x=float(value.x),
            y=float(value.y),
            leader_required=bool(value.leader_required),
            score=float(value.score),
            position_name=str(value.position_name),
        )
    if isinstance(value, dict):
        return LabelPlacementData(
            x=float(value["x"]),
            y=float(value["y"]),
            leader_required=bool(value.get("leader_required", False)),
            score=float(value.get("score", 0.0)),
            position_name=str(value.get("position_name", "")),
        )
    raise ValueError("LeaderEngine requires a label placement with x, y, leader_required, score, and position_name.")


def _side_anchor(obj: Rect, position_name: str) -> LeaderPoint:
    if position_name == "N":
        return LeaderPoint(obj.center_x, obj.top)
    if position_name == "S":
        return LeaderPoint(obj.center_x, obj.bottom)
    if position_name == "E":
        return LeaderPoint(obj.right, obj.center_y)
    if position_name == "W":
        return LeaderPoint(obj.left, obj.center_y)
    raise ValueError(f"Unsupported straight leader position: {position_name}")


def _corner_anchor(obj: Rect, position_name: str) -> LeaderPoint:
    if position_name == "NW":
        return LeaderPoint(obj.left, obj.top)
    if position_name == "NE":
        return LeaderPoint(obj.right, obj.top)
    if position_name == "SW":
        return LeaderPoint(obj.left, obj.bottom)
    if position_name == "SE":
        return LeaderPoint(obj.right, obj.bottom)
    raise ValueError(f"Unsupported L-shape leader position: {position_name}")


def _path_length(points: list[LeaderPoint]) -> float:
    if len(points) < 2:
        return 0.0
    total = 0.0
    for first, second in zip(points, points[1:]):
        total += hypot(second.x - first.x, second.y - first.y)
    return round(total, 3)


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
