"""
=========================================================
CEP Configuration Engine

Version : 0.1.0
=========================================================
"""

from __future__ import annotations

import json
from pathlib import Path


class ConfigNode:
    def __init__(self, data=None):
        self._data = data or {}

    def __getattr__(self, name):
        if isinstance(self._data, dict) and name in self._data:
            return self._wrap(self._data[name])
        raise AttributeError(name)

    def __getitem__(self, key):
        return self._wrap(self._data[key])

    def get(self, key, default=None):
        if isinstance(self._data, dict):
            return self._wrap(self._data.get(key, default))
        return default

    def to_dict(self):
        return self._data

    def _wrap(self, value):
        if isinstance(value, dict):
            return ConfigNode(value)
        if isinstance(value, list):
            return [self._wrap(item) for item in value]
        return value


class Config(ConfigNode):
    DEFAULTS = {
        "project_name": "Crestview Engineering Platform",
        "version": "0.7.0",
        "company": "Crestview Corporate Consultancy Pvt. Ltd.",
        "author": "Krishna Kumar",
        "units": "Metric",
        "drawing_scale": "1:100",
        "output_folder": "output",
        "log_folder": "logs",
        "smart_drawing": {
            "enabled": True,
            "render_labels": True,
            "render_leaders": True,
            "render_dimensions": True,
            "dashboard_metrics": True,
            "report_metrics": True,
            "quality_threshold": 85,
            "log_execution": True,
        },
    }

    def __init__(self):
        super().__init__(self.DEFAULTS.copy())
        self.data = dict(self.DEFAULTS)

    def load(self):
        yaml_file = Path("config") / "settings.yaml"
        json_file = Path("config") / "settings.json"

        if yaml_file.exists():
            self.data = self._merge_defaults(self._load_yaml(yaml_file))
        elif json_file.exists():
            self.data = self._merge_defaults(self._load_json(json_file))
        else:
            self.data = self._merge_defaults({})

        self._data = self.data
        return self

    def get(self, key, default=None):
        if isinstance(self.data, dict):
            return self._wrap(self.data.get(key, default))
        return default

    def _load_yaml(self, path):
        with open(path, "r", encoding="utf-8") as fp:
            raw = fp.read()

        try:
            import yaml  # type: ignore

            data = yaml.safe_load(raw)
        except Exception:
            data = json.loads(raw)

        return data or {}

    def _load_json(self, path):
        with open(path, "r", encoding="utf-8") as fp:
            return json.load(fp) or {}

    def _merge_defaults(self, data):
        merged = dict(self.DEFAULTS)
        if isinstance(data, dict):
            for key, value in data.items():
                if key == "smart_drawing" and isinstance(value, dict):
                    smart = dict(self.DEFAULTS["smart_drawing"])
                    smart.update(value)
                    merged[key] = smart
                else:
                    merged[key] = value
        return merged
