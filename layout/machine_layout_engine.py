"""=========================================================
Module  : Machine Layout Engine
File    : machine_layout_engine.py
Version : 0.2.0
Status  : EP-01 Step-3

Pipeline position:
    Repository → Project → Geometry → [MachineLayoutEngine] → Renderers → SVG

Coordinate system:
    machine.page_x / page_y are stored in *effective metres*:
        effective_metres = SVG_mm × geometry.scale

    The renderer converts back to SVG mm via self.scale():
        svg_mm = effective_metres / geometry.scale

    This keeps all coordinate arithmetic out of the renderer.
========================================================="""


from core.base_engine import BaseEngine

class MachineLayoutEngine(BaseEngine):
    name = "Machine Layout"
    """
    Calculates and writes layout coordinates onto each Machine object.

    Coordinate chain:
        building.page_x  (effective metres, set by apply_transitional_layout)
              +
        machine.offset_x  (real-world metres from building corner)
              ↓
        machine.page_x    (effective metres — written here)
              ↓
        renderer: self.scale(machine.page_x) → SVG mm
    """

    def __init__(self, project, geometry=None):
        """
        Args:
            project:  SimpleNamespace with .buildings and .machines
            geometry: GeometryEngine instance (optional, used by describe())
        """
        self.project  = project
        self.geometry = geometry

        # O(1) building lookup — recommended optimisation
        self._building_index = {
            b.building_id: b for b in project.buildings
        }

    def get_building(self, code: str):
        """Return the building with the given code, or None."""
        return self._building_index.get(code)

    def execute(self) -> None:
        """
        Execute the machine layout pipeline.
        """
        self.calculate()
        self.describe()

    def calculate(self) -> None:
        """
        Resolve page coordinates for every machine.

        After this call:
            machine.page_x  — effective metres (= SVG_mm × scale)
            machine.page_y  — effective metres (= SVG_mm × scale)
        """
        for machine in self.project.machines:
            if not machine.visible:
                continue

            building = self.get_building(machine.building_code)
            if building is None:
                continue

            machine.page_x, machine.page_y = building.local_to_page(
                machine.offset_x,
                machine.offset_y,
            )

    def describe(self) -> None:
        """
        Print a verification table of resolved machine positions.

        Example output:
            Machine Layout

              M001
                Building : B002
                Local    : (10.0, 10.0)
                Page     : (111.667, 58.667)
        """
        scale = self.geometry.scale if self.geometry else 1.0

        print("\nMachine Layout\n")

        for machine in self.project.machines:
            building = self.get_building(machine.building_code)

            if building is None:
                print(f"  {machine.code}  "
                      f"WARNING: building '{machine.building_code}' not found")
                continue

            svg_x = machine.page_x / scale
            svg_y = machine.page_y / scale

            print(f"  {machine.code}")
            print(f"    Building : {building.building_id}  {building.name}")
            print(f"    Local    : ({machine.offset_x}, {machine.offset_y})")
            print(f"    Page     : ({svg_x:.3f}, {svg_y:.3f})")
            print()
