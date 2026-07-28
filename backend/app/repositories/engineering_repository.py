from typing import Any

from app.repositories.base import JSONRepository


class EngineeringRepository(JSONRepository):
    def get_dashboard_dataset(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/kpi/dashboard_dataset.json")

    def get_equipment_master(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/04_PMDB/equipment_master.json")

    def get_layout_metadata(self) -> dict[str, Any]:
        return self.read_json("output/ga001.metadata.json")
