"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Layout Scorer

Description:
Maps a PlacementResult into the shape expected by
FactoryIntelligenceEngine and calls it read-only to
produce a FactoryScoreSummary.  No changes are made to
the engine or any of its dependencies.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

import logging
import uuid

from engine.factory_intelligence.digital_factory_model import (
    AnalysisInputSet,
    DigitalFactoryModel,
    FactoryObject,
    LayoutSource,
)
from engine.factory_intelligence.factory_intelligence_engine import (
    FactoryIntelligenceEngine,
)
from engine.site_recommendation.site_model import (
    FactoryScoreSummary,
    PlacedMachine,
    PlacementResult,
)

logger = logging.getLogger(__name__)


# ---------------------------------------------------------------------------
# Project adapter
# ---------------------------------------------------------------------------

class _SiteProjectAdapter:
    """Minimal duck-typed project object accepted by FactoryIntelligenceEngine.

    The engine accesses ``project.analysis`` (via ``_analysis()``) and
    ``project.digital_factory_model`` (via context setup).  Both are
    provided here as lightweight dict/None values so the engine's
    defensive ``getattr()`` / ``isinstance(Mapping)`` checks resolve
    correctly without a real project instance.
    """

    def __init__(self) -> None:
        self.analysis: dict = {}
        self.digital_factory_model = None  # engine will use the passed kwarg instead


# ---------------------------------------------------------------------------
# Conversion helpers
# ---------------------------------------------------------------------------

def _placed_machine_to_factory_object(pm: PlacedMachine, index: int) -> FactoryObject:
    """Convert a PlacedMachine to a FactoryObject for the intelligence engine.

    Machine footprints are represented as rectangular polygons.

    Parameters
    ----------
    pm:
        The placed machine to convert.
    index:
        Sequential index (used to build a stable object_id).

    Returns
    -------
    FactoryObject
        Immutable data object compatible with DigitalFactoryModel.
    """
    w, h = pm.machine.footprint_m
    x0, y0 = pm.x, pm.y
    x1, y1 = x0 + w, y0 + h

    coordinates: tuple[tuple[float, float], ...] = (
        (x0, y0), (x1, y0), (x1, y1), (x0, y1)
    )
    area = round(w * h, 4)

    object_id = f"site-machine-{index:04d}-{pm.machine.code}"
    layer = "site_recommendation"

    # Use a human-readable geometry descriptor
    geometry: dict = {
        "type": "rectangle",
        "x": x0,
        "y": y0,
        "width": w,
        "height": h,
        "rotation_deg": pm.rotation_deg,
    }

    metadata: dict = {
        "code": pm.machine.code,
        "power_kw": pm.machine.power_kw,
        "phase": pm.machine.phase,
        "fire_class": pm.machine.fire_class,
        "heat_output": pm.machine.heat_output,
    }

    return FactoryObject(
        object_id=object_id,
        object_type="Equipment",  # matches engine's type vocabulary
        geometry=geometry,
        layer=layer,
        coordinates=coordinates,
        area=area,
        length=None,
        relationships={},
        metadata=metadata,
    )


def _build_digital_factory_model(result: PlacementResult) -> DigitalFactoryModel:
    """Build a minimal DigitalFactoryModel from a PlacementResult.

    The model is used exclusively as a read-only input to
    FactoryIntelligenceEngine — no writes or mutations occur.

    Parameters
    ----------
    result:
        Placement result containing all placed machines.

    Returns
    -------
    DigitalFactoryModel
        Synthetic model with Equipment objects derived from placements.
    """
    factory_objects: tuple[FactoryObject, ...] = tuple(
        _placed_machine_to_factory_object(pm, idx)
        for idx, pm in enumerate(result.placements)
    )

    # Synthetic layout metrics for the scoring pipeline
    total_area = sum(obj.area or 0.0 for obj in factory_objects)
    min_x, min_y, max_x, max_y = result.site.boundary.bounding_box()
    site_width = max(max_x - min_x, 1.0)
    site_height = max(max_y - min_y, 1.0)

    layout_metrics: dict = {
        "layout_name": "site-recommendation-layout",
        "capacity": total_area,
        "material_travel": site_width + site_height,  # perimeter proxy
        "operating_cost": total_area * 0.5,            # nominal cost proxy
        "expandability": 100.0 - min(100.0, (total_area / (site_width * site_height)) * 100.0),
        "safety": 100.0,
        "utility_efficiency": 75.0,
    }

    scenario_record: dict = {
        "name": "site-recommendation-baseline",
        "target_production": total_area,
        "additional_shift": 0.0,
        "capacity_multiplier": 1.0,
        "travel_multiplier": 1.0,
        "cost_multiplier": 1.0,
        "notes": "Auto-generated by SiteRecommendationEngine.",
    }

    analysis_inputs = AnalysisInputSet(
        capacities=(),
        utilizations=(),
        layouts=(layout_metrics,),
        scenarios=(scenario_record,),
    )

    source = LayoutSource(
        path="site-recommendation://synthetic",
        format="synthetic",
        supported=True,
        size_bytes=0,
        width=float(max_x - min_x),
        height=float(max_y - min_y),
    )

    model_id = f"site-rec-{uuid.uuid4().hex[:8]}"

    return DigitalFactoryModel(
        model_id=model_id,
        title="Site Recommendation Layout",
        revision="1",
        status="DRAFT",
        source=source,
        objects=factory_objects,
        analysis_inputs=analysis_inputs,
        notes="Synthetic model produced by SiteRecommendationEngine.",
    )


# ---------------------------------------------------------------------------
# Public scoring function
# ---------------------------------------------------------------------------

def score_layout(result: PlacementResult) -> FactoryScoreSummary:
    """Score a placement result using FactoryIntelligenceEngine.

    The engine is called read-only — no modifications are made to it or
    its dependencies.  All exceptions are caught and surfaced as a
    zero-score fallback so the overall site recommendation pipeline never
    crashes due to a scoring failure.

    Parameters
    ----------
    result:
        The placement result to score.

    Returns
    -------
    FactoryScoreSummary
        Scoring output including factory_score (0–100), readiness string,
        and a details dict.
    """
    try:
        dfm = _build_digital_factory_model(result)
        project_adapter = _SiteProjectAdapter()
        engine = FactoryIntelligenceEngine()

        intelligence_result = engine.analyze(
            project=project_adapter,
            digital_factory_model=dfm,
        )

        return FactoryScoreSummary(
            factory_score=float(intelligence_result.factory_score),
            factory_readiness=str(intelligence_result.factory_readiness),
            details={
                "machine_count": len(result.placements),
                "digital_factory_model_id": dfm.model_id,
            },
        )

    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "SiteLayoutScorer: scoring failed — returning zero-score fallback. "
            "Error: %s",
            exc,
        )
        return FactoryScoreSummary(
            factory_score=0.0,
            factory_readiness="NOT READY",
            details={
                "error": str(exc),
                "machine_count": len(result.placements),
            },
        )
