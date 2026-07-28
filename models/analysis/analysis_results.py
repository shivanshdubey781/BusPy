from dataclasses import asdict, dataclass, field

from .distance_result import DistanceResult
from .travel_result import TravelResult
from .capacity_result import CapacityResult
from .utilization_result import UtilizationResult
from .cost_result import CostResult
from .kpi_result import KPIResult


@dataclass(slots=True)
class AnalysisResults:

    distance: DistanceResult = field(default_factory=DistanceResult)

    travel: TravelResult = field(default_factory=TravelResult)

    capacity: CapacityResult = field(default_factory=CapacityResult)

    utilization: UtilizationResult = field(default_factory=UtilizationResult)

    cost: CostResult = field(default_factory=CostResult)

    kpi: KPIResult = field(default_factory=KPIResult)

    dashboard: dict = field(default_factory=dict)

    optimization: dict = field(default_factory=dict)

    def __getitem__(self, key):
        return getattr(self, key)

    def __setitem__(self, key, value):
        setattr(self, key, value)

    def get(self, key, default=None):
        return getattr(self, key, default)

    def keys(self):
        return ("distance", "travel", "capacity", "utilization", "cost", "kpi", "dashboard", "optimization")

    def items(self):
        return ((key, getattr(self, key)) for key in self.keys())

    def values(self):
        return (getattr(self, key) for key in self.keys())

    def to_dict(self):
        return {
            "distance": self._distance_dict(),
            "travel": self._travel_dict(),
            "capacity": self._capacity_dict(),
            "utilization": self._utilization_dict(),
            "cost": self._cost_dict(),
            "kpi": asdict(self.kpi),
            "dashboard": self.dashboard,
            "optimization": self.optimization,
        }

    def _distance_dict(self):
        return {
            "total_material_travel": self.distance.total_material_travel,
            "steps": [asdict(step) for step in self.distance.step_distances],
            "calculated": self.distance.calculated,
            "calculation_time": self.distance.calculation_time,
        }

    def _travel_dict(self):
        return {
            "total_travel_time": self.travel.total_travel_time,
            "total_travel_cost": self.travel.total_travel_cost,
            "steps": [asdict(step) for step in self.travel.step_travels],
            "calculated": self.travel.calculated,
            "calculation_time": self.travel.calculation_time,
        }

    def _capacity_dict(self):
        stations = [asdict(step) for step in self.capacity.step_capacities]
        return {
            "factory_capacity": self.capacity.monthly_capacity,
            "hourly_capacity": self.capacity.hourly_capacity,
            "daily_capacity": self.capacity.daily_capacity,
            "monthly_capacity": self.capacity.monthly_capacity,
            "bottleneck": self.capacity.bottleneck_step,
            "bottleneck_machine": self.capacity.bottleneck_machine,
            "stations": stations,
            "step_capacities": stations,
            "calculated": self.capacity.calculated,
            "calculation_time": self.capacity.calculation_time,
        }

    def _utilization_dict(self):
        stations = [asdict(step) for step in self.utilization.step_utilizations]
        return {
            "target_production": self.utilization.target_production,
            "peak_step": self.utilization.peak_step,
            "peak_utilization": self.utilization.peak_utilization,
            "peak_status": self.utilization.peak_status,
            "stations": stations,
            "step_utilizations": stations,
            "calculated": self.utilization.calculated,
            "calculation_time": self.utilization.calculation_time,
        }

    def _cost_dict(self):
        stage_costs = [asdict(step) for step in self.cost.step_costs]
        return {
            "monthly_cost": self.cost.monthly_operating_cost,
            "monthly_operating_cost": self.cost.monthly_operating_cost,
            "annual_cost": self.cost.annual_cost,
            "annual_factory_cost": self.cost.annual_factory_cost,
            "cost_per_bus": self.cost.cost_per_bus,
            "bottleneck": self.cost.bottleneck,
            "most_expensive_stage": self.cost.most_expensive_stage,
            "target_production": self.cost.target_production,
            "labour_cost": self.cost.labour_cost,
            "machine_cost": self.cost.machine_cost,
            "power_cost": self.cost.power_cost,
            "utility_cost": self.cost.utility_cost,
            "material_handling_cost": self.cost.material_handling_cost,
            "maintenance_cost": self.cost.maintenance_cost,
            "factory_overhead": self.cost.factory_overhead,
            "stage_costs": stage_costs,
            "step_costs": stage_costs,
            "calculated": self.cost.calculated,
            "calculation_time": self.cost.calculation_time,
        }
