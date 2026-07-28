"""Public configuration entry point for CEP.

This module keeps callers on the stable ``core.config`` import path while the
implementation lives in ``engine.config``.
"""

from engine.config import Config, ConfigNode

__all__ = ["Config", "ConfigNode"]
