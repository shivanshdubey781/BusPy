"""
-------------------------------------------------------
Crestview Engineering Platform (CEP)

Engine Manager
-------------------------------------------------------
"""


class EngineManager:
    """
    Executes engineering engines
    in the configured order.
    """

    def __init__(self):
        self.engines = []

    def add(self, engine, enabled=True):
        self.engines.append({"engine": engine, "enabled": enabled})

    def execute(self):
        print()
        print("Executing Engineering Engines")
        print("--------------------------------")

        for entry in self.engines:
            if not entry["enabled"]:
                continue
            engine = entry["engine"]
            engine_name = getattr(engine, "name", engine.__class__.__name__)
            print(f"> {engine_name}")
            engine.execute()

        print("--------------------------------")
        print("Engineering Pipeline Complete.")
        print()
