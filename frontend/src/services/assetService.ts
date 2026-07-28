export interface CapexSummary {
  metadata: Record<string, unknown>;
  summary: {
    engine_id: string;
    title: string;
    validation_status: string;
    plant_summary: {
      total_equipment: number;
      equipment_with_known_cost: number;
      equipment_with_missing_cost: number;
      total_equipment_investment_inr: number;
      average_equipment_cost_inr: number;
      highest_value_building_id: string;
      highest_value_building_name: string;
      highest_value_building_investment_inr: number;
      highest_value_department: string;
      highest_value_department_investment_inr: number;
      average_investment_per_equipment_inr: number;
      plant_area_sq_m: number;
      equipment_footprint_area_sq_m: number;
      investment_per_sq_m: number;
      current_replacement_value_inr: number;
    };
    building_summary: Array<{
      building_id: string;
      building_name: string;
      equipment_count: number;
      building_investment_inr: number;
      investment_share_percent: number;
    }>;
  };
}

export interface LifecycleSummary {
  metadata: Record<string, unknown>;
  summary: {
    engine_id: string;
    title: string;
    validation_status: string;
    plant_summary: {
      current_year: number;
      total_equipment: number;
      total_replacement_value_inr: number;
      critical_asset_count: number;
      critical_asset_percent: number;
      lifecycle_risk_index: string;
      lifecycle_distribution: Record<string, number>;
    };
    building_summary: Array<{
      building_id: string;
      building_name: string;
      replacement_value_due_inr: number;
      critical_assets: number;
      healthy_assets: number;
    }>;
  };
}

export class AssetService {
  async getCapex(): Promise<CapexSummary> {
    const response = await fetch('/api/capex', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`CAPEX API failed with status ${response.status}`);
    return (await response.json()) as CapexSummary;
  }

  async getLifecycle(): Promise<LifecycleSummary> {
    const response = await fetch('/api/lifecycle', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Lifecycle API failed with status ${response.status}`);
    return (await response.json()) as LifecycleSummary;
  }
}

export const assetService = new AssetService();
