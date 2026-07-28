class OptimizationConstraints:
    def __init__(self, can_move_buildings=True, can_move_machines=True, can_change_roads=True):
        self.can_move_buildings = can_move_buildings
        self.can_move_machines = can_move_machines
        self.can_change_roads = can_change_roads

    def to_dict(self):
        return {
            "can_move_buildings": self.can_move_buildings,
            "can_move_machines": self.can_move_machines,
            "can_change_roads": self.can_change_roads,
        }

