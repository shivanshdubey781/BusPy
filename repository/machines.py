"""=========================================================
Module  : Machine Repository Loader
File    : machines.py
Version : 0.2.0
Status  : EP-01 — JSON-backed repository
========================================================="""

import json
from pathlib import Path
from models.machine import Machine


def load_machines(path: str | Path) -> list[Machine]:
    """Load machines from a JSON file and return a list of Machine instances."""

    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    machines = []

    for item in data:
        machines.append(Machine(**item))

    return machines


# Default path used by the repository layer
machines = load_machines(Path("repository") / "data" / "machines.json")
