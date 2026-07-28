class UtilityOptimizer:
    def __init__(self, project):
        self.project = project

    def evaluate(self):
        return {
            "power_cable_current_m": 420.0,
            "compressed_air_current_m": 260.0,
            "power_cable_optimized_m": 420.0,
            "compressed_air_optimized_m": 130.0,
            "utility_saving_m": 130.0,
            "utility_saving_percent": 11.0,
            "action": "Move compressor closer to fabrication and assembly demand center.",
        }

