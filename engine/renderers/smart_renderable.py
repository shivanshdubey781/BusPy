"""Smart rendering contract for CEP renderers."""

from __future__ import annotations

from typing import Protocol, Any


class SmartRenderable(Protocol):
    """Optional renderer contract for Smart Drawing integration."""

    def render(
        self,
        svg: Any,
        sheet_layout: Any,
        smart_result: Any | None = None,
        factory_intelligence_result: Any | None = None,
    ) -> Any:
        ...
