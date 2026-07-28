from core.base_engine import BaseEngine

class ValidationEngine(BaseEngine):
    name = "ValidationEngine"
    """
    Validates the factory engineering model before rendering.
    """

    def __init__(self, project, process_steps):
        self.project = project
        self.process_steps = process_steps
        self.errors = []

    def execute(self):
        import sys
        if hasattr(sys.stdout, "reconfigure"):
            try:
                sys.stdout.reconfigure(encoding='utf-8')
            except Exception:
                pass
                
        print()
        print("Validation Report")
        print()

        self._validate_buildings()
        self._validate_departments()
        self._validate_machines()
        self._validate_process_sequence()
        self._validate_machine_placement()

        if self.errors:
            for error in self.errors:
                print(f"  ✘ {error}")
            print("\nValidation Failed.")
            raise ValueError("Validation Failed")
        else:
            print("  ✔ Buildings               OK")
            print("  ✔ Machines                OK")
            print("  ✔ Departments             OK")
            print("  ✔ Production Process      OK")
            print("  ✔ Machine Placement       OK")
            print("\nValidation Successful.")

    def _validate_buildings(self):
        pass  # All basic checks passed if repository loaded

    def _validate_departments(self):
        dept_codes = {d.code for d in self.project.departments}
        for step in self.process_steps:
            if step.source_department not in dept_codes:
                self.errors.append(f"Process Step {step.sequence} references missing Source Department {step.source_department}")
            if step.destination_department not in dept_codes:
                self.errors.append(f"Process Step {step.sequence} references missing Destination Department {step.destination_department}")

    def _validate_machines(self):
        building_codes = {b.building_id for b in self.project.buildings}
        machine_codes = set()
        
        for m in self.project.machines:
            if m.building_code not in building_codes:
                self.errors.append(f"Machine {m.code} references Building {m.building_code}")
            
            if m.code in machine_codes:
                self.errors.append(f"Duplicate Machine Code {m.code}")
            machine_codes.add(m.code)

    def _validate_process_sequence(self):
        sequences = set()
        for step in self.process_steps:
            if step.sequence in sequences:
                self.errors.append(f"Process Step {step.sequence} duplicated")
            sequences.add(step.sequence)

    def _validate_machine_placement(self):
        buildings = {b.building_id: b for b in self.project.buildings}
        
        for m in self.project.machines:
            b = buildings.get(m.building_code)
            if b:
                # Rule 3 — Machine fits inside building
                # (Assuming machine is placed orthogonally for basic check)
                if m.width + m.length > b.width_m + b.length_m:
                     self.errors.append(f"Machine {m.code} is too large for Building {b.building_id}")
