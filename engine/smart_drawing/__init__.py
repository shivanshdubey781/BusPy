"""Smart drawing utilities for CEP."""

from .label_manager import (
    LabelCandidate,
    LabelManager,
    LabelPlacement,
    Rect,
)
from .annotation_optimizer import AnnotationOptimizer, OptimizationResult
from .drawing_beautifier import BeautificationResult, DrawingBeautifier, DrawingQuality
from .dimension_manager import (
    DEFAULT_OFFSET,
    HORIZONTAL,
    INSIDE_REGION_BONUS,
    MAX_OFFSET,
    OFFSET_INCREMENT,
    OUTSIDE_REGION_PENALTY,
    VERTICAL,
    DimensionManager,
    DimensionPlacement,
    DimensionPoint,
)
from .smart_drawing_engine import (
    SmartDrawingContext,
    SmartDrawingEngine,
    SmartDrawingResult,
)
from .leader_engine import (
    DOGLEG,
    L_SHAPE,
    LeaderEngine,
    LeaderPath,
    LeaderPoint,
    NONE,
    ORTHOGONAL,
    SPLINE,
    STRAIGHT,
)

__all__ = [
    "LabelCandidate",
    "LabelManager",
    "LabelPlacement",
    "AnnotationOptimizer",
    "OptimizationResult",
    "DrawingBeautifier",
    "DrawingQuality",
    "BeautificationResult",
    "SmartDrawingContext",
    "SmartDrawingEngine",
    "SmartDrawingResult",
    "DimensionManager",
    "DimensionPoint",
    "DimensionPlacement",
    "LeaderEngine",
    "LeaderPath",
    "LeaderPoint",
    "Rect",
    "DEFAULT_OFFSET",
    "OFFSET_INCREMENT",
    "MAX_OFFSET",
    "INSIDE_REGION_BONUS",
    "OUTSIDE_REGION_PENALTY",
    "HORIZONTAL",
    "VERTICAL",
    "NONE",
    "STRAIGHT",
    "L_SHAPE",
    "DOGLEG",
    "SPLINE",
    "ORTHOGONAL",
]
