"""Deterministic label placement for CEP smart drawing."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Callable, Iterable

DEFAULT_CANDIDATE_OFFSET_MM = 10.0
BASE_SCORE = 100.0

OUTSIDE_DRAWING_REGION_PENALTY = 100.0
TOUCH_OBJECT_PENALTY = 50.0
TOUCH_BUILDING_PENALTY = 50.0
TOUCH_MACHINE_PENALTY = 40.0
TOUCH_ROAD_PENALTY = 30.0
TOO_CLOSE_TO_LABEL_PENALTY = 25.0
LONG_LEADER_PENALTY = 10.0

POSITION_PENALTIES = {
    "NE": 0.0,
    "E": 5.0,
    "SE": 7.0,
    "N": 10.0,
    "S": 12.0,
    "W": 15.0,
    "NW": 20.0,
    "SW": 30.0,
}

POSITION_ORDER = ("NW", "N", "NE", "W", "E", "SW", "S", "SE")


@dataclass(frozen=True)
class Rect:
    """Simple axis-aligned rectangle used internally by the label manager."""

    x: float
    y: float
    width: float
    height: float

    @property
    def left(self) -> float:
        return self.x

    @property
    def right(self) -> float:
        return self.x + self.width

    @property
    def top(self) -> float:
        return self.y

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def center_x(self) -> float:
        return self.x + self.width / 2.0

    @property
    def center_y(self) -> float:
        return self.y + self.height / 2.0

    def contains(self, other: "Rect") -> bool:
        return (
            other.left >= self.left
            and other.right <= self.right
            and other.top >= self.top
            and other.bottom <= self.bottom
        )

    def intersects(self, other: "Rect") -> bool:
        return self.left < other.right and self.right > other.left and self.top < other.bottom and self.bottom > other.top

    def intersection_area(self, other: "Rect") -> float:
        if not self.intersects(other):
            return 0.0
        x1 = max(self.left, other.left)
        y1 = max(self.top, other.top)
        x2 = min(self.right, other.right)
        y2 = min(self.bottom, other.bottom)
        return max(0.0, x2 - x1) * max(0.0, y2 - y1)

    def outside_area(self, region: "Rect") -> float:
        inside_width = max(0.0, min(self.right, region.right) - max(self.left, region.left))
        inside_height = max(0.0, min(self.bottom, region.bottom) - max(self.top, region.top))
        inside_area = inside_width * inside_height
        return max(0.0, self.width * self.height - inside_area)


@dataclass(frozen=True)
class LabelCandidate:
    x: float
    y: float
    score: float
    reason: str
    position_name: str


@dataclass(frozen=True)
class LabelPlacement:
    x: float
    y: float
    leader_required: bool
    score: float
    position_name: str


class LabelManager:
    """Selects the best geometric label position for an object."""

    def __init__(
        self,
        candidate_offset_mm: float = DEFAULT_CANDIDATE_OFFSET_MM,
        scoring_rules: Iterable[Callable[[Rect, Rect, str], tuple[float, str]]] | None = None,
    ) -> None:
        self.candidate_offset_mm = max(0.0, float(candidate_offset_mm))
        self.scoring_rules = tuple(scoring_rules or ())

    def generate_candidates(self, object_bbox: Any, drawing_region: Any) -> list[LabelCandidate]:
        obj = _to_rect(object_bbox)
        region = _to_rect(drawing_region)
        candidates: list[LabelCandidate] = []

        for position_name in POSITION_ORDER:
            candidate_rect = self._candidate_rect(obj, position_name)
            score, reason = self._score_candidate(candidate_rect, obj, region, position_name)
            candidates.append(
                LabelCandidate(
                    x=candidate_rect.x,
                    y=candidate_rect.y,
                    score=score,
                    reason=reason,
                    position_name=position_name,
                )
            )

        return candidates

    def score_candidates(self, object_bbox: Any, drawing_region: Any) -> list[LabelCandidate]:
        return self.generate_candidates(object_bbox, drawing_region)

    def place_label(self, object_bbox: Any, drawing_region: Any) -> LabelPlacement:
        candidates = self.generate_candidates(object_bbox, drawing_region)
        best = max(
            candidates,
            key=lambda candidate: (candidate.score, -POSITION_ORDER.index(candidate.position_name)),
        )
        return LabelPlacement(
            x=best.x,
            y=best.y,
            leader_required=self._leader_required(best.position_name),
            score=best.score,
            position_name=best.position_name,
        )

    def _candidate_rect(self, obj: Rect, position_name: str) -> Rect:
        offset = self.candidate_offset_mm
        width = 0.0
        height = 0.0

        if position_name == "NW":
            return Rect(obj.left - offset, obj.top - offset, width, height)
        if position_name == "N":
            return Rect(obj.center_x, obj.top - offset, width, height)
        if position_name == "NE":
            return Rect(obj.right + offset, obj.top - offset, width, height)
        if position_name == "W":
            return Rect(obj.left - offset, obj.center_y, width, height)
        if position_name == "E":
            return Rect(obj.right + offset, obj.center_y, width, height)
        if position_name == "SW":
            return Rect(obj.left - offset, obj.bottom + offset, width, height)
        if position_name == "S":
            return Rect(obj.center_x, obj.bottom + offset, width, height)
        if position_name == "SE":
            return Rect(obj.right + offset, obj.bottom + offset, width, height)
        raise ValueError(f"Unsupported position name: {position_name}")

    def _score_candidate(self, candidate: Rect, obj: Rect, region: Rect, position_name: str) -> tuple[float, str]:
        score = BASE_SCORE
        penalties: list[str] = []

        if not region.contains(candidate):
            score -= OUTSIDE_DRAWING_REGION_PENALTY
            penalties.append("Outside Drawing Region")

        if candidate.intersects(obj):
            score -= TOUCH_OBJECT_PENALTY
            penalties.append("Touches Object")

        # Reserved penalties for later packages. Kept centralized so the scoring model can evolve
        # without changing the public API.
        score -= 0.0 * TOUCH_BUILDING_PENALTY
        score -= 0.0 * TOUCH_MACHINE_PENALTY
        score -= 0.0 * TOUCH_ROAD_PENALTY
        score -= 0.0 * TOO_CLOSE_TO_LABEL_PENALTY
        score -= 0.0 * LONG_LEADER_PENALTY

        score -= POSITION_PENALTIES[position_name]

        for rule in self.scoring_rules:
            extra_penalty, reason = rule(candidate, obj, position_name)
            score -= float(extra_penalty)
            if reason:
                penalties.append(str(reason))

        if not penalties:
            penalties.append("Best Available Position")

        return round(score, 3), "; ".join(penalties)

    def _leader_required(self, position_name: str) -> bool:
        return False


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
        raise ValueError("LabelManager requires object_bbox and drawing_region with x, y, width, and height.")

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
