export interface ElectricalSummary {
  metadata: Record<string, unknown>;
  summary: {
    engine_id: string;
    title: string;
    diversity_factor: number;
    transformer_power_factor: number;
    dg_power_factor: number;
    validation_status: string;
    plant_summary: {
      total_equipment: number;
      powered_equipment: number;
      equipment_with_missing_power: number;
      shared_equipment: number;
      connected_load_kw: number;
      demand_load_kw: number;
      required_transformer_kva: number;
      recommended_transformer_rating_kva: number;
      required_dg_kva: number;
      recommended_dg_rating_kva: number;
      largest_consumer_building_id: string;
      largest_consumer_building_name: string;
      largest_consumer_connected_load_kw: number;
      largest_consumer_demand_load_kw: number;
    };
    building_summary: Array<{
      building_id: string;
      building_name: string;
      equipment_count: number;
      connected_load_kw: number;
      demand_load_kw: number;
      transformer_allocation: string;
      remarks?: string;
    }>;
    department_summary: Array<{
      department_name: string;
      equipment_count: number;
      connected_load_kw: number;
      demand_load_kw: number;
    }>;
  };
}

export interface AirSummary {
  metadata: Record<string, unknown>;
  summary: {
    engine_id: string;
    title: string;
    diversity_factor: number;
    validation_status: string;
    plant_summary: {
      total_equipment: number;
      air_equipment_count: number;
      air_equipment_with_null_requirement: number;
      shared_equipment: number;
      connected_load_cfm: number;
      demand_load_cfm: number;
      required_compressor_capacity_cfm: number;
      recommended_standard_compressor_cfm: number;
      largest_consumer_building_id: string;
      largest_consumer_building_name: string;
      largest_consumer_connected_load_cfm: number;
      largest_consumer_demand_load_cfm: number;
    };
    building_summary: Array<{
      building_id: string;
      building_name: string;
      equipment_count: number;
      connected_load_cfm: number;
      demand_load_cfm: number;
      compressor_allocation: string;
      remarks?: string;
    }>;
    department_summary: Array<{
      department_name: string;
      equipment_count: number;
      connected_load_cfm: number;
      demand_load_cfm: number;
    }>;
  };
}

export interface WaterSummary {
  metadata: Record<string, unknown>;
  summary: {
    engine_id: string;
    title: string;
    diversity_factor: number;
    validation_status: string;
    plant_summary: {
      total_equipment: number;
      water_equipment_processed: number;
      shared_equipment: number;
      connected_water_demand_lpd: number;
      peak_water_demand_lpd: number;
      one_day_storage_lpd: number;
      recommended_underground_water_tank_lpd: number;
      recommended_transfer_pump_flow_lpm: number;
      recommended_pressure_pump_flow_lpm: number;
      largest_consumer_building_id: string;
      largest_consumer_building_name: string;
      largest_consumer_connected_water_lpd: number;
      largest_consumer_peak_water_lpd: number;
    };
    building_summary: Array<{
      building_id: string;
      building_name: string;
      equipment_count: number;
      connected_water_demand_lpd: number;
      peak_water_demand_lpd: number;
      water_allocation: string;
      remarks?: string;
    }>;
  };
}

export interface SpaceSummary {
  metadata: Record<string, unknown>;
  summary: {
    engine_id: string;
    title: string;
    validation_status: string;
    plant_summary: {
      total_plant_area_sq_m: number;
      total_building_area_sq_m: number;
      occupied_area_sq_m: number;
      free_area_sq_m: number;
      overall_utilization_percent: number;
      expansion_capacity_percent: number;
      equipment_density_per_1000_sq_m: number;
      total_equipment: number;
      known_footprint_count: number;
      missing_footprint_count: number;
    };
    building_summary: Array<{
      building_id: string;
      building_name: string;
      total_floor_area_sq_m: number;
      occupied_area_sq_m: number;
      free_area_sq_m: number;
      utilization_percent: number;
      expansion_capacity_percent: number;
    }>;
  };
}

export class UtilityService {
  async getElectrical(): Promise<ElectricalSummary> {
    const response = await fetch('/api/electrical', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Electrical API failed with status ${response.status}`);
    return (await response.json()) as ElectricalSummary;
  }

  async getAir(): Promise<AirSummary> {
    const response = await fetch('/api/air', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Air API failed with status ${response.status}`);
    return (await response.json()) as AirSummary;
  }

  async getWater(): Promise<WaterSummary> {
    const response = await fetch('/api/water', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Water API failed with status ${response.status}`);
    return (await response.json()) as WaterSummary;
  }

  async getSpace(): Promise<SpaceSummary> {
    const response = await fetch('/api/space', { headers: { Accept: 'application/json' } });
    if (!response.ok) throw new Error(`Space API failed with status ${response.status}`);
    return (await response.json()) as SpaceSummary;
  }
}

export const utilityService = new UtilityService();
