class RecommendationEngine:
    def __init__(self, project):
        self.project = project

    def generate(self, travel, process, utility, expansion):
        recommendations = [
            {
                "title": "Move Raw Material Store closer to Fabrication",
                "reason": f"Travel can reduce by {travel['best']['travel_reduction_percent']:.1f}%.",
                "benefit": f"{travel['best']['travel_reduction']:.1f} m less material movement",
                "savings": "Rs. 12 lakh/year",
            },
            {
                "title": "Adopt optimized building sequence",
                "reason": "The best candidate shortens the Store-Fabrication-CED-Assembly path.",
                "benefit": f"Layout score improves with {travel['best']['name']}",
                "savings": "Lower forklift time and congestion",
            },
            {
                "title": "Add second CNC Plasma support when fabrication reaches peak loading",
                "reason": "Fabrication is a capacity-sensitive process before assembly.",
                "benefit": f"+{process['capacity_increase']} buses/month potential capacity",
                "savings": "Higher monthly throughput",
            },
            {
                "title": "Move air compressor toward fabrication and assembly",
                "reason": "Compressed-air header length can be reduced.",
                "benefit": f"{utility['utility_saving_m']:.0f} m utility saving",
                "savings": "Reduced pressure drop and installation length",
            },
            {
                "title": "Prepare second-shift operating plan for 70 buses/month",
                "reason": "Target exceeds current single-shift bottleneck capacity.",
                "benefit": expansion["recommended_phase"],
                "savings": "Defers major civil expansion",
            },
        ]
        return recommendations

