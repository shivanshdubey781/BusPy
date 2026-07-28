"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Module:
Site Recommendation — AI Zone Advisor

Description:
Queries an external AI provider (Groq or Gemini) to
obtain zone layout suggestions for a given site.
All failure paths (missing key, timeout, bad JSON,
provider error) fall back to a deterministic rule-based
zone computation that always succeeds with no network
calls.

Version:
0.7.0-beta add-on
-------------------------------------------------------
"""

from __future__ import annotations

import json
import logging
from typing import Literal

from engine.site_recommendation.config import AIProviderConfig
from engine.site_recommendation.site_model import (
    MachineSpec,
    SiteInputSet,
    ZoneSuggestion,
)

logger = logging.getLogger(__name__)


class AIZoneAdvisor:
    """Suggest machine placement zones using an AI provider, with fallback.

    Parameters
    ----------
    provider:
        "groq" or "gemini".  Any other value silently engages the fallback.
    config:
        Provider configuration produced by ``get_ai_provider_config()``.
    """

    def __init__(
        self,
        provider: Literal["groq", "gemini", "none"],
        config: AIProviderConfig,
    ) -> None:
        self._provider = provider
        self._config = config

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def suggest_zones(self, site: SiteInputSet) -> tuple[ZoneSuggestion, ...]:
        """Return a tuple of zone suggestions for the given site.

        Attempts to call the configured AI provider.  If the key is
        missing, the call times out, or the response cannot be parsed,
        falls back to ``_fallback_zones()`` which is guaranteed to
        succeed.

        Parameters
        ----------
        site:
            Site boundary and machine specifications.

        Returns
        -------
        tuple[ZoneSuggestion, ...]
            One or more zone suggestions.  Never empty (fallback ensures
            at least one zone is always returned).
        """
        if not self._config.api_key or self._provider == "none":
            logger.info(
                "Site Recommendation: no AI API key configured — using fallback zones."
            )
            return self._fallback_zones(site)

        for attempt in range(max(1, self._config.max_retries)):
            try:
                prompt = self._build_prompt(site)
                raw = self._call_provider(prompt)
                zones = self._parse_response(raw)
                if zones:
                    logger.info(
                        "Site Recommendation: AI provider '%s' returned %d zone(s) "
                        "(attempt %d).",
                        self._provider,
                        len(zones),
                        attempt + 1,
                    )
                    return zones
                logger.warning(
                    "Site Recommendation: AI provider returned an empty zone list "
                    "on attempt %d — retrying.",
                    attempt + 1,
                )
            except Exception as exc:  # noqa: BLE001
                logger.warning(
                    "Site Recommendation: AI provider call failed on attempt %d: %s",
                    attempt + 1,
                    exc,
                )

        logger.warning(
            "Site Recommendation: all %d attempt(s) failed — using fallback zones.",
            self._config.max_retries,
        )
        return self._fallback_zones(site)

    # ------------------------------------------------------------------
    # Private — prompt building
    # ------------------------------------------------------------------

    def _build_prompt(self, site: SiteInputSet) -> str:
        """Build a concise JSON-structured prompt for the AI provider.

        The response is expected to be a JSON array of zone objects with
        the following keys per zone:
            zone_id, label, polygon, allowed_machine_codes

        Parameters
        ----------
        site:
            Site input set used to populate the prompt context.

        Returns
        -------
        str
            Complete prompt string ready to send to the provider.
        """
        min_x, min_y, max_x, max_y = site.boundary.bounding_box()

        machine_list = [
            {
                "code": m.code,
                "footprint_m": list(m.footprint_m),
                "power_kw": m.power_kw,
                "phase": m.phase,
                "heat_output": m.heat_output,
                "vibration": m.vibration,
                "fire_class": m.fire_class,
            }
            for m in site.machines
        ]

        context = {
            "site_boundary_bbox": {
                "min_x": min_x, "min_y": min_y,
                "max_x": max_x, "max_y": max_y,
            },
            "setbacks_m": site.boundary.setbacks_m,
            "machines": machine_list,
        }

        instructions = (
            "You are an industrial site layout advisor.\n"
            "Given the following site and machine data, propose 2–4 placement zones.\n"
            "Each zone is a rectangular region inside the site boundary.\n\n"
            "Respond with ONLY a JSON array. Each element must have:\n"
            '  "zone_id"              : short identifier string\n'
            '  "label"               : human-readable zone name\n'
            '  "polygon"             : array of [x, y] pairs (rectangle corners in metres)\n'
            '  "allowed_machine_codes": array of machine code strings\n\n'
            "Rules:\n"
            "- Heavy machines (power_kw >= 50) should be in separate zones from light machines.\n"
            "- Fire-classed machines must have their own zone.\n"
            "- All zones must fit within the site boundary.\n\n"
            f"Site data:\n{json.dumps(context, indent=2)}"
        )

        return instructions

    # ------------------------------------------------------------------
    # Private — provider call
    # ------------------------------------------------------------------

    def _call_provider(self, prompt: str) -> str:
        """Dispatch to the correct provider client.

        Raises any network / SDK exception — the caller handles retries
        and fallback.

        Parameters
        ----------
        prompt:
            The prompt string to send.

        Returns
        -------
        str
            Raw text response from the provider.
        """
        if self._provider == "groq":
            return self._call_groq(prompt)
        if self._provider == "gemini":
            return self._call_gemini(prompt)
        raise ValueError(f"Unknown provider: {self._provider!r}")

    def _call_groq(self, prompt: str) -> str:
        """Call the Groq API using the groq Python SDK."""
        import groq  # type: ignore[import]

        client = groq.Groq(api_key=self._config.api_key)
        response = client.chat.completions.create(
            model=self._config.model,
            messages=[{"role": "user", "content": prompt}],
            timeout=self._config.timeout_sec,
            temperature=0.2,
        )
        return response.choices[0].message.content or ""

    def _call_gemini(self, prompt: str) -> str:
        """Call the Google Gemini API using google-generativeai."""
        import google.generativeai as genai  # type: ignore[import]

        genai.configure(api_key=self._config.api_key)
        model = genai.GenerativeModel(self._config.model)
        response = model.generate_content(prompt)
        return response.text or ""

    # ------------------------------------------------------------------
    # Private — response parsing
    # ------------------------------------------------------------------

    def _parse_response(self, raw: str) -> tuple[ZoneSuggestion, ...]:
        """Parse the AI provider's raw text into ZoneSuggestion objects.

        Wraps ``json.loads`` in try/except so any malformed response
        returns an empty tuple, triggering the fallback at the call site.

        Parameters
        ----------
        raw:
            Raw text returned by the AI provider (expected: JSON array).

        Returns
        -------
        tuple[ZoneSuggestion, ...]
            Parsed zones, or empty tuple on any parse failure.
        """
        try:
            # Strip code fences that some models add
            text = raw.strip()
            if text.startswith("```"):
                lines = text.splitlines()
                text = "\n".join(
                    line for line in lines
                    if not line.strip().startswith("```")
                )

            data = json.loads(text)

            if not isinstance(data, list):
                logger.warning(
                    "Site Recommendation: AI response is not a JSON array."
                )
                return ()

            zones: list[ZoneSuggestion] = []
            for item in data:
                if not isinstance(item, dict):
                    continue
                zone_id = str(item.get("zone_id", "Z?"))
                label = str(item.get("label", "Zone"))
                raw_poly = item.get("polygon", [])
                polygon: tuple[tuple[float, float], ...] = tuple(
                    (float(pt[0]), float(pt[1]))
                    for pt in raw_poly
                    if isinstance(pt, (list, tuple)) and len(pt) >= 2
                )
                raw_codes = item.get("allowed_machine_codes", [])
                allowed: tuple[str, ...] = tuple(str(c) for c in raw_codes)
                zones.append(
                    ZoneSuggestion(
                        zone_id=zone_id,
                        label=label,
                        polygon=polygon,
                        allowed_machine_codes=allowed,
                    )
                )

            return tuple(zones)

        except Exception as exc:  # noqa: BLE001
            logger.warning(
                "Site Recommendation: failed to parse AI response: %s", exc
            )
            return ()

    # ------------------------------------------------------------------
    # Private — deterministic fallback (always succeeds, no network)
    # ------------------------------------------------------------------

    def _fallback_zones(self, site: SiteInputSet) -> tuple[ZoneSuggestion, ...]:
        """Produce deterministic zones by partitioning the bounding box.

        Zone assignment strategy:
        - Fire-classed machines → dedicated Fire Safety Zone (Zone F)
        - Heavy machines (power_kw ≥ 50 kW) → Heavy Machinery Zone (Zone H)
        - Light machines → Light Machinery Zone (Zone L)

        The bounding box is split into up to three horizontal strips.
        Machines are assigned to zones based solely on their specs — no
        external calls of any kind.

        Parameters
        ----------
        site:
            Site input set from which boundary and machine specs are read.

        Returns
        -------
        tuple[ZoneSuggestion, ...]
            Always at least one zone.  Never raises.
        """
        min_x, min_y, max_x, max_y = site.boundary.bounding_box()
        min_setback = min(site.boundary.setbacks_m.values(), default=0.0)

        # Shrink by setback
        x0 = min_x + min_setback
        y0 = min_y + min_setback
        x1 = max_x - min_setback
        y1 = max_y - min_setback

        # Guard against degenerate boundary
        if x1 <= x0 or y1 <= y0:
            x0, y0, x1, y1 = (min_x, min_y, max_x, max_y)
        if x1 <= x0:
            x1 = x0 + 1.0
        if y1 <= y0:
            y1 = y0 + 1.0

        # Bucket machines
        fire_codes: list[str] = []
        heavy_codes: list[str] = []
        light_codes: list[str] = []

        for m in site.machines:
            if m.fire_class is not None:
                fire_codes.append(m.code)
            elif m.power_kw >= 50.0:
                heavy_codes.append(m.code)
            else:
                light_codes.append(m.code)

        # Build up to 3 horizontal strips
        buckets: list[tuple[str, str, list[str]]] = []
        if fire_codes:
            buckets.append(("ZF", "Fire Safety Zone", fire_codes))
        if heavy_codes:
            buckets.append(("ZH", "Heavy Machinery Zone", heavy_codes))
        if light_codes:
            buckets.append(("ZL", "Light Machinery Zone", light_codes))

        # If no buckets at all (no machines), return a single catch-all zone
        if not buckets:
            all_codes = [m.code for m in site.machines]
            return (
                ZoneSuggestion(
                    zone_id="Z1",
                    label="General Placement Zone",
                    polygon=(
                        (x0, y0), (x1, y0), (x1, y1), (x0, y1)
                    ),
                    allowed_machine_codes=tuple(all_codes),
                ),
            )

        n = len(buckets)
        height_per_zone = (y1 - y0) / n
        zones: list[ZoneSuggestion] = []

        for idx, (zone_id, label, codes) in enumerate(buckets):
            zy0 = y0 + idx * height_per_zone
            zy1 = zy0 + height_per_zone
            polygon: tuple[tuple[float, float], ...] = (
                (x0, zy0), (x1, zy0), (x1, zy1), (x0, zy1)
            )
            zones.append(
                ZoneSuggestion(
                    zone_id=zone_id,
                    label=label,
                    polygon=polygon,
                    allowed_machine_codes=tuple(codes),
                )
            )

        return tuple(zones)
