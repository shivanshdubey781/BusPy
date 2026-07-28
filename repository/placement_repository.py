"""
-------------------------------------------------------
Placement Repository
-------------------------------------------------------
"""

import json

from enums.placement_strategy import PlacementStrategy
from models.placement_rule import PlacementRule


class PlacementRepository:

    def __init__(self):

        self.rules = []

    def load(self):

        self.rules.clear()

        with open(
            "repository/data/placement_rules.json",
            "r",
            encoding="utf-8"
        ) as f:

            data = json.load(f)

        for item in data:

            item["strategy"] = PlacementStrategy(
                item["strategy"]
            )

            self.rules.append(
                PlacementRule(**item)
            )

        return self.rules
