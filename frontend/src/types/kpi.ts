export interface SummaryKpi {
  label: string;
  value: string;
  unit?: string;
}

export interface BuildingScore {
  building: string;
  investment: string;
  utilization: string;
  lifecycle: string;
  score: number;
}
