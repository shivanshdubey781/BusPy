"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — Engine Orchestrator

Description:
Orchestrates the full site recommendation pipeline:
AI zone suggestion → constraint-aware placement →
constraint validation → layout scoring → combined result.

All failure paths in sub-components are handled gracefully
so this engine never propagates an unhandled exception.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

import logging

from engine.site_recommendation import constraint_rules
from engine.site_recommendation import layout_scorer
from engine.site_recommendation.ai_zone_advisor import AIZoneAdvisor
from engine.site_recommendation.constraint_aware_strategy import (
    ConstraintAwareStrategy,
)
from engine.site_recommendation.layout_optimizer import greedy_pack, optimize_layout
from engine.site_recommendation.linear_production_strategy import (
    LinearProductionStrategy,
)
from engine.site_recommendation.relationship_chart import (
    RelationshipChart,
    extract_categories,
    generate_relationship_chart,
)
from engine.site_recommendation.site_model import (
    SiteInputSet,
    SiteRecommendationResult,
)

logger = logging.getLogger(__name__)


class SiteRecommendationEngine:
    """Orchestrates the complete site placement recommendation workflow.

    Parameters
    ----------
    advisor:
        ``AIZoneAdvisor`` instance used to obtain zone suggestions.
        Its ``suggest_zones()`` call is always safe — the advisor
        handles its own fallback.
    strategy:
        ``ConstraintAwareStrategy`` instance used to place machines
        within the suggested zones.
    """

    def __init__(
        self,
        advisor: AIZoneAdvisor,
        strategy: ConstraintAwareStrategy,
    ) -> None:
        self._advisor = advisor
        self._strategy = strategy

    def generate(
        self,
        site: SiteInputSet,
        placement_mode: str = "optimized",
    ) -> SiteRecommendationResult:
        """Run the full recommendation pipeline for a site.

        Steps
        -----
        1. Ask the AI advisor for zone suggestions (falls back silently).
        2. Place machines into zones using the chosen strategy.
        3. Validate the layout against all physical constraints.
        4. Score the layout via the factory intelligence engine.
        5. Return a combined ``SiteRecommendationResult``.

        No exception propagates from this method.  If any step fails
        unexpectedly, a safe default result is returned and the error
        is logged.

        Parameters
        ----------
        site:
            Complete site input containing boundary and machine specs.
        placement_mode:
            "zones" or "linear_production".

        Returns
        -------
        SiteRecommendationResult
            Always a valid result object.
        """
        try:
            return self._run(site, placement_mode)
        except Exception as exc:  # noqa: BLE001
            logger.error(
                "SiteRecommendationEngine.generate() encountered an unexpected "
                "error: %s.  Returning safe empty result.",
                exc,
                exc_info=True,
            )
            return self._safe_empty_result(site)

    # ------------------------------------------------------------------
    # Private
    # ------------------------------------------------------------------

    def _run(self, site: SiteInputSet, placement_mode: str) -> SiteRecommendationResult:
        """Internal pipeline — may raise; wrapped by generate()."""

        # Step 1: AI zone suggestion (advisor handles its own exceptions)
        logger.info("SiteRecommendationEngine: Step 1 — zone suggestion.")
        zones = self._advisor.suggest_zones(site)
        ai_provider = getattr(self._advisor, "_provider", "fallback")

        # Step 2: Choose and execute placement strategy
        logger.info("SiteRecommendationEngine: Step 2 — machine placement (%s).", placement_mode)
        relationship_chart: RelationshipChart | None = None

        if placement_mode == "optimized":
            # SLP v4: relationship chart → greedy pack → SA refinement
            categories = extract_categories(site.machines)
            relationship_chart = generate_relationship_chart(
                categories=categories,
                advisor=self._advisor,
            )
            greedy_result = greedy_pack(site.machines, site.boundary)
            placement_result = optimize_layout(
                initial=greedy_result,
                chart=relationship_chart,
                boundary=site.boundary,
            )
        elif placement_mode == "linear_production":
            strategy = LinearProductionStrategy()
            placement_result = strategy.place(site)
        else:
            # Default legacy path: zone-based constraint-aware strategy
            placement_result = self._strategy.place(site, zones)

        # Step 3: Constraint validation
        logger.info("SiteRecommendationEngine: Step 3 — constraint validation.")
        constraint_report = constraint_rules.validate_layout(placement_result)
        if constraint_report.passed:
            logger.info(
                "SiteRecommendationEngine: all constraints passed."
            )
        else:
            logger.warning(
                "SiteRecommendationEngine: %d constraint violation(s) detected.",
                len(constraint_report.violations),
            )

        # Step 4: Layout scoring
        logger.info("SiteRecommendationEngine: Step 4 — layout scoring.")
        score_summary = layout_scorer.score_layout(placement_result)
        logger.info(
            "SiteRecommendationEngine: factory score = %.1f (%s).",
            score_summary.factory_score,
            score_summary.factory_readiness,
        )

        return SiteRecommendationResult(
            placement_result=placement_result,
            constraint_report=constraint_report,
            score_summary=score_summary,
            zones_used=zones if placement_mode == "zones" else (),
            ai_provider_used=ai_provider if ai_provider != "none" else "fallback",
            relationship_chart=relationship_chart,
        )


    def _safe_empty_result(self, site: SiteInputSet) -> SiteRecommendationResult:
        """Return the safest possible result when the full pipeline fails.

        Places all machines at the site origin (no zones) and marks
        the constraint report as failed with a single generic violation.
        """
        from engine.site_recommendation.site_model import (
            ConstraintReport,
            ConstraintViolation,
            FactoryScoreSummary,
            PlacedMachine,
            PlacementResult,
        )

        min_x, min_y, _, _ = site.boundary.bounding_box()
        sb = min(site.boundary.setbacks_m.values(), default=0.0)

        placements = tuple(
            PlacedMachine(machine=m, x=min_x + sb, y=min_y + sb)
            for m in site.machines
        )

        return SiteRecommendationResult(
            placement_result=PlacementResult(placements=placements, site=site),
            constraint_report=ConstraintReport(
                violations=(
                    ConstraintViolation(
                        machine_code="*",
                        rule="ENGINE_ERROR",
                        description=(
                            "Site recommendation pipeline encountered an error. "
                            "Placements are at site origin only."
                        ),
                    ),
                ),
                passed=False,
            ),
            score_summary=FactoryScoreSummary(
                factory_score=0.0,
                factory_readiness="NOT READY",
                details={"error": "Pipeline failed — see server logs."},
            ),
            zones_used=(),
            ai_provider_used="fallback",
        )
