"""=========================================================
Module  : Style Manager
File    : style_manager.py
Version : 0.2.0
Status  : EP-01 Step-5

Single source of truth for all visual styles in CEP.
Renderers call style_manager.get("machine") — never hardcode colours.

Usage:
    from core.style_manager import style_manager

    style = style_manager.get("machine")
    fill         = style["fill"]
    stroke       = style["stroke"]
    stroke_width = style["stroke_width"]
========================================================="""

import json
from pathlib import Path


class StyleManager:
    """
    Loads and serves visual styles from config/styles.json.

    Styles are loaded once at first access (lazy singleton).
    Renderers should import the module-level `style_manager` instance.
    """

    _STYLES_FILE = Path("config") / "styles.json"

    def __init__(self):
        self._styles: dict = {}
        self._loaded: bool = False

    def _load(self) -> None:
        if self._loaded:
            return

        if not self._STYLES_FILE.exists():
            raise FileNotFoundError(
                f"Styles file not found: {self._STYLES_FILE}"
            )

        with open(self._STYLES_FILE, "r", encoding="utf-8") as f:
            self._styles = json.load(f)

        self._loaded = True

    def get(self, name: str) -> dict:
        """
        Return the style dict for a given element name.

        Args:
            name: Style key, e.g. "machine", "building", "road"

        Returns:
            dict with keys: fill, stroke, stroke_width

        Raises:
            KeyError: if the style name is not found in styles.json
        """
        self._load()

        if name not in self._styles:
            raise KeyError(
                f"Style '{name}' not found in {self._STYLES_FILE}. "
                f"Available styles: {list(self._styles.keys())}"
            )

        return self._styles[name]

    def fill(self, name: str) -> str:
        return self.get(name)["fill"]

    def stroke(self, name: str) -> str:
        return self.get(name)["stroke"]

    def stroke_width(self, name: str) -> str:
        return self.get(name)["stroke_width"]


# Module-level singleton — import this directly
style_manager = StyleManager()
