"""Deterministic dimension placement for CEP smart drawing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

DEFAULT_OFFSET = 5.0
OFFSET_INCREMENT = 5.0
MAX_OFFSET = 25.0
INSIDE_REGION_BONUS = 20.0
OUTSIDE_REGION_PENALTY = -100.0

HORIZONTAL = "HORIZONTAL"
VERTICAL = "VERTICAL"


@dataclass(frozen=True)
class DimensionPoint:
    x: float
    y: float


@dataclass(frozen=True)
class DimensionPlacement:
    start: DimensionPoint
    end: DimensionPoint
    text_position: DimensionPoint
    offset: float
    orientation: str
    score: float


class DimensionManager:
    """Computes dimension geometry before rendering."""

    def place_dimension(self, start_point: Any, end_point: Any, drawing_region: Any) -> DimensionPlacement:
        start = _to_point(start_point)
        end = _to_point(end_point)
        region = _to_rect(drawing_region)
        orientation = self._orientation(start, end)

        best: DimensionPlacement | None = None
        best_key: tuple[float, float] | None = None
        for offset in _offset_sequence():
            for sign in self._sign_order(start, end, region, orientation):
                candidate = self._build_placement(start, end, region, orientation, offset, sign)
                candidate_key = (candidate.score, -candidate.offset)
                if best is None or best_key is None or candidate_key > best_key:
                    best = candidate
                    best_key = candidate_key
                if self._inside_region(candidate, region):
                    return candidate

        if best is None:
            raise ValueError("Unable to place dimension.")
        return best

    def _orientation(self, start: DimensionPoint, end: DimensionPoint) -> str:
        dx = abs(end.x - start.x)
        dy = abs(end.y - start.y)
        return HORIZONTAL if dx >= dy else VERTICAL

    def _build_placement(
        self,
        start: DimensionPoint,
        end: DimensionPoint,
        region: _Rect,
        orientation: str,
        offset: float,
        sign: int,
    ) -> DimensionPlacement:
        if orientation == HORIZONTAL:
            y = _clamp_value((start.y + end.y) / 2.0 + (sign * offset), region.top, region.bottom)
            adjusted_start = DimensionPoint(start.x, y)
            adjusted_end = DimensionPoint(end.x, y)
            text = DimensionPoint((adjusted_start.x + adjusted_end.x) / 2.0, y)
        else:
            x = _clamp_value((start.x + end.x) / 2.0 + (sign * offset), region.left, region.right)
            adjusted_start = DimensionPoint(x, start.y)
            adjusted_end = DimensionPoint(x, end.y)
            text = DimensionPoint(x, (adjusted_start.y + adjusted_end.y) / 2.0)

        score = self._score(adjusted_start, adjusted_end, text, region, offset)
        return DimensionPlacement(
            start=adjusted_start,
            end=adjusted_end,
            text_position=text,
            offset=float(offset),
            orientation=orientation,
            score=round(score, 3),
        )

    def _score(
        self,
        start: DimensionPoint,
        end: DimensionPoint,
        text: DimensionPoint,
        region: _Rect,
        offset: float,
    ) -> float:
        inside = self._points_inside_region((start, end, text), region)
        score = 100.0
        if inside:
            score += INSIDE_REGION_BONUS
        else:
            score += OUTSIDE_REGION_PENALTY
        return score

    def _inside_region(self, placement: DimensionPlacement, region: _Rect) -> bool:
        return self._points_inside_region((placement.start, placement.end, placement.text_position), region)

    def _points_inside_region(self, points: tuple[DimensionPoint, ...], region: _Rect) -> bool:
        return all(region.contains_point(point) for point in points)

    def _sign_order(self, start: DimensionPoint, end: DimensionPoint, region: _Rect, orientation: str) -> tuple[int, int]:
        return (-1, 1)

def _offset_sequence() -> tuple[float, ...]:
    values: list[float] = []
    offset = DEFAULT_OFFSET
    while offset <= MAX_OFFSET + 1e-9:
        values.append(round(offset, 3))
        offset += OFFSET_INCREMENT
    return tuple(values)


@dataclass(frozen=True)
class _Rect:
    left: float
    top: float
    width: float
    height: float

    @property
    def right(self) -> float:
        return self.left + self.width

    @property
    def bottom(self) -> float:
        return self.top + self.height

    def contains_point(self, point: DimensionPoint) -> bool:
        return self.left <= point.x <= self.right and self.top <= point.y <= self.bottom


def _to_point(value: Any) -> DimensionPoint:
    if isinstance(value, DimensionPoint):
        return value
    if isinstance(value, tuple) and len(value) == 2:
        x, y = value
        return DimensionPoint(float(x), float(y))
    if isinstance(value, dict):
        return DimensionPoint(float(value["x"]), float(value["y"]))
    x = _get_number(value, ("x", "page_x", "left"))
    y = _get_number(value, ("y", "page_y", "top"))
    if x is None or y is None:
        raise ValueError("DimensionManager requires points with x and y coordinates.")
    return DimensionPoint(float(x), float(y))


def _to_rect(value: Any) -> _Rect:
    if isinstance(value, _Rect):
        return value
    if isinstance(value, tuple) and len(value) == 4:
        left, top, width, height = value
        return _Rect(float(left), float(top), float(width), float(height))
    if isinstance(value, dict):
        return _Rect(
            float(value.get("x", value.get("left", 0.0))),
            float(value.get("y", value.get("top", 0.0))),
            float(value.get("width", value.get("w", 0.0))),
            float(value.get("height", value.get("h", 0.0))),
        )

    left = _get_number(value, ("x", "left", "page_x"))
    top = _get_number(value, ("y", "top", "page_y"))
    width = _get_number(value, ("width", "w", "page_width"))
    height = _get_number(value, ("height", "h", "page_height"))
    if left is None or top is None or width is None or height is None:
        raise ValueError("DimensionManager requires a drawing region with x, y, width, and height.")
    return _Rect(float(left), float(top), float(width), float(height))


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


def _clamp_value(value: float, lower: float, upper: float) -> float:
    if lower > upper:
        return value
    return max(lower, min(upper, value))
