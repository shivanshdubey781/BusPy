"""
-------------------------------------------------------
Flow Repository
-------------------------------------------------------
"""

import json

from models.flow_step import FlowStep


class FlowRepository:

    def __init__(self):

        self.steps = []

    def load(self):

        self.steps.clear()

        with open(
            "repository/data/production_flow.json",
            "r",
            encoding="utf-8"
        ) as file:

            data = json.load(file)

        for item in data:

            self.steps.append(
                FlowStep(**item)
            )

        return self.steps
