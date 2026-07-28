from typing import Any

from app.repositories.base import JSONRepository


class UtilityRepository(JSONRepository):
    def get_electrical_summary(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/electrical/electrical_summary.json")

    def get_air_summary(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/air/air_summary.json")

    def get_water_summary(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/water/water_summary.json")

    def get_space_summary(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/space/space_summary.json")

    def get_capex_summary(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/capex/capex_summary.json")

    def get_lifecycle_summary(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/lifecycle/lifecycle_summary.json")
