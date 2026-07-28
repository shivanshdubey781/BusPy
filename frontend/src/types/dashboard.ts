export interface DashboardDataset {
  metadata: {
    architecture_version: string;
    architecture_status: string;
    validation_status: string;
  };
  summary_kpis: {
    utilities: {
      electrical_connected_load_kw: number | null;
      electrical_demand_kw: number | null;
      air_demand_cfm: number | null;
      water_demand_lpd: number | null;
    };
    space: {
      space_utilization_percent: number | null;
      expansion_capacity_percent: number | null;
      equipment_density_per_1000_sq_m: number | null;
    };
    finance: {
      total_investment_inr: number | null;
      investment_density_inr_per_sq_m: number | null;
      replacement_value_inr: number | null;
    };
    lifecycle: {
      critical_assets: number | null;
      lifecycle_risk: string | null;
      remaining_useful_life_years: number | null;
    };
    data_quality: {
      overall_edqi_percent: number | null;
      power_completeness_percent: number | null;
      air_completeness_percent: number | null;
      water_completeness_percent: number | null;
      footprint_completeness_percent: number | null;
      installation_year_completeness_percent: number | null;
    };
  };
  composite_kpis: {
    factory_health_score: number | null;
    factory_readiness_score: number | null;
    expansion_readiness_index: number | null;
    lifecycle_readiness_index: number | null;
    engineering_data_quality_index: number | null;
    power_density_kw_per_sq_m: number | null;
    investment_density_inr_per_sq_m: number | null;
  };
  top_risks: Array<{
    risk: string;
    severity: string | null;
  }>;
  top_opportunities: Array<{
    opportunity: string;
    building?: string;
    utilization_percent?: number | null;
    overall_edqi_percent?: number | null;
  }>;
  executive_insights: {
    highest_investment_building: string | null;
    highest_utilization_building: string | null;
    highest_utility_consumer: string | null;
    expansion_candidate: string | null;
    critical_assets: number | null;
  };
  building_scorecard: Array<{
    building_id: string;
    building: string;
    investment_inr: number | null;
    space_utilization_percent: number | null;
    electrical_load_kw: number | null;
    air_demand_cfm: number | null;
    water_demand_lpd: number | null;
    lifecycle_status: string;
    overall_building_score: number | null;
  }>;
  department_scorecard: Array<{
    department: string;
    investment_inr: number | null;
    space_utilization_percent: number | null;
    equipment_count: number | null;
    lifecycle_risk: string | null;
    department_score: number | null;
  }>;
}
