from typing import Any

from app.repositories.base import JSONRepository


class ReportRepository(JSONRepository):
    def get_dashboard_dataset(self) -> dict[str, Any]:
        return self.read_json("PDP/Package-2/ICVMSP/05_ECR/kpi/dashboard_dataset.json")
