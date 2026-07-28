"""Smart drawing orchestration layer for CEP."""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from .annotation_optimizer import AnnotationOptimizer, OptimizationResult
from .dimension_manager import DimensionManager, DimensionPlacement
from .drawing_beautifier import DrawingBeautifier, DrawingQuality
from .label_manager import LabelManager, LabelPlacement
from .leader_engine import LeaderEngine, LeaderPath


@dataclass
class SmartDrawingContext:
    object_bbox: Any
    drawing_region: Any
    label: LabelPlacement | None = None
    leader: LeaderPath | None = None
    optimization: OptimizationResult | None = None
    dimension: DimensionPlacement | None = None
    quality: DrawingQuality | None = None


@dataclass(frozen=True)
class SmartDrawingResult:
    label: LabelPlacement
    leader: LeaderPath
    optimization: OptimizationResult
    dimension: DimensionPlacement
    quality: DrawingQuality


class SmartDrawingEngine:
    """Coordinates the Smart Drawing subsystem in a deterministic sequence."""

    def __init__(
        self,
        label_manager: LabelManager | None = None,
        leader_engine: LeaderEngine | None = None,
        annotation_optimizer: AnnotationOptimizer | None = None,
        dimension_manager: DimensionManager | None = None,
        drawing_beautifier: DrawingBeautifier | None = None,
    ) -> None:
        self.label_manager = label_manager or LabelManager()
        self.leader_engine = leader_engine or LeaderEngine()
        self.annotation_optimizer = annotation_optimizer or AnnotationOptimizer()
        self.dimension_manager = dimension_manager or DimensionManager()
        self.drawing_beautifier = drawing_beautifier or DrawingBeautifier()
        self.context: SmartDrawingContext | None = None

    def process(
        self,
        object_bbox: Any,
        drawing_region: Any,
        start_point: Any,
        end_point: Any,
    ) -> SmartDrawingResult:
        print("Smart Drawing Engine")

        self.context = SmartDrawingContext(object_bbox=object_bbox, drawing_region=drawing_region)

        print("Step 1")
        print("Label Manager")
        label = self.label_manager.place_label(object_bbox, drawing_region)
        self.context.label = label
        print("OK")

        print("Step 2")
        print("Leader Engine")
        leader = self.leader_engine.compute_leader(object_bbox, label)
        self.context.leader = leader
        print("OK")

        print("Step 3")
        print("Annotation Optimizer")
        optimization = self.annotation_optimizer.optimize(label, leader, drawing_region)
        self.context.optimization = optimization
        print("OK")

        print("Step 4")
        print("Dimension Manager")
        dimension = self.dimension_manager.place_dimension(start_point, end_point, drawing_region)
        self.context.dimension = dimension
        print("OK")

        print("Step 5")
        print("Drawing Beautifier")
        quality = self.drawing_beautifier.evaluate(label, leader, dimension, optimization)
        self.context.quality = quality.quality
        print("OK")

        print("Drawing Quality")
        print(_format_quality(quality.quality.overall_score))
        print("Smart Drawing Complete")

        return SmartDrawingResult(
            label=label,
            leader=leader,
            optimization=optimization,
            dimension=dimension,
            quality=quality.quality,
        )


def _format_quality(value: float) -> str:
    rounded = round(float(value), 3)
    if rounded.is_integer():
        return str(int(rounded))
    return str(rounded)
