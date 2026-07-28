import json
from pathlib import Path
from models.process_step import ProcessStep


class ProcessRepository:

    def __init__(self):
        self.steps = []
        self._data_path = Path("repository") / "data" / "process.json"

    def load(self):
        with open(self._data_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.steps = []
        for item in data:
            self.steps.append(ProcessStep(**item))

        return self.steps
