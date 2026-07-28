from typing import Any

from app.repositories.base import JSONRepository


class DashboardRepository(JSONRepository):
    def get_dashboard_dataset(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/kpi/dashboard_dataset.json")

    def get_engineering_kpi(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/kpi/engineering_kpi.json")
