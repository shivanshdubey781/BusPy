import { EngineeringDataset, EngineeringRecord } from '../types/engineering';

const endpoints = {
  buildings: '/api/buildings',
  departments: '/api/departments',
  equipment: '/api/equipment'
} as const;

function asArray(payload: unknown): Record<string, unknown>[] {
  if (Array.isArray(payload)) {
    return payload as Record<string, unknown>[];
  }
  if (payload && typeof payload === 'object') {
    const objectPayload = payload as Record<string, unknown>;
    const values = Object.values(objectPayload).find(Array.isArray);
    return Array.isArray(values) ? (values as Record<string, unknown>[]) : [];
  }
  return [];
}

function pick(record: Record<string, unknown>, keys: string[]): string | number | undefined {
  for (const key of keys) {
    const value = record[key];
    if (typeof value === 'string' || typeof value === 'number') {
      return value;
    }
  }
  return undefined;
}

function normalize(record: Record<string, unknown>, type: EngineeringRecord['type'], index: number): EngineeringRecord {
  const snakeId = type + '_id';
  const camelId = type + 'Id';
  const snakeCode = type + '_code';
  const camelCode = type + 'Code';
  const snakeName = type + '_name';
  const camelName = type + 'Name';
  const id = String(pick(record, ['id', 'uuid', snakeId, camelId, 'code', snakeCode]) ?? type + '-' + index);
  const name = String(pick(record, ['name', snakeName, camelName, 'label', 'title']) ?? id);

  // Map power: backend sends power_requirement_kw for equipment
  const power = pick(record, ['power', 'power_kw', 'powerKw', 'power_requirement_kw', 'load', 'connected_load', 'connectedLoad']);
  // Map air: backend sends air_requirement for equipment
  const air = pick(record, ['air', 'air_consumption', 'airConsumption', 'air_requirement']);
  // Map water: backend sends water_requirement for equipment
  const water = pick(record, ['water', 'water_consumption', 'waterConsumption', 'water_requirement']);
  // Map space: backend sends floor_space_sqft for equipment
  const space = pick(record, ['space', 'floor_space_sqft', 'area']);
  // Map building name: backend sends area_building for equipment
  const buildingName = pick(record, ['building', 'building_name', 'buildingName', 'area_building'])?.toString();
  // Map department: backend sends category for equipment
  const departmentName = pick(record, ['department', 'department_name', 'departmentName', 'category'])?.toString();
  // Lifecycle from useful_life_years
  const lifecycle = pick(record, ['lifecycle', 'lifecycle_status', 'lifecycleStatus', 'useful_life_years']);
  // Replacement value from unit_cost_inr or total_cost_inr
  const replacementValue = pick(record, ['replacement_value', 'replacementValue', 'unit_cost_inr', 'total_cost_inr']);

  return {
    id,
    type,
    name,
    code: pick(record, ['code', snakeCode, camelCode])?.toString(),
    buildingId: pick(record, ['building_id', 'buildingId'])?.toString(),
    buildingName,
    departmentId: pick(record, ['department_id', 'departmentId'])?.toString(),
    departmentName,
    area: pick(record, ['area', 'space_area', 'built_up_area']),
    departments: pick(record, ['departments', 'department_count', 'departmentCount']),
    equipmentCount: pick(record, ['equipment_count', 'equipmentCount', 'equipment']),
    connectedLoad: pick(record, ['connected_load', 'connectedLoad']),
    power,
    air,
    airConsumption: air,
    water,
    waterConsumption: water,
    space,
    lifecycle: lifecycle != null ? String(lifecycle) + (typeof lifecycle === 'number' ? ' years' : '') : undefined,
    replacementValue: replacementValue != null ? (typeof replacementValue === 'number' ? '₹' + Number(replacementValue).toLocaleString('en-IN') : replacementValue) : undefined,
    status: pick(record, ['status', 'health', 'state'])?.toString(),
    raw: record
  };
}

async function getEndpoint(path: string, signal?: AbortSignal): Promise<Record<string, unknown>[]> {
  const response = await fetch(path, { headers: { Accept: 'application/json' }, signal });
  if (!response.ok) {
    throw new Error(path + ' failed with status ' + response.status);
  }
  return asArray(await response.json());
}

export class EngineeringApiService {
  async getEngineeringDataset(signal?: AbortSignal): Promise<EngineeringDataset> {
    const [buildings, departments, equipment] = await Promise.all([
      getEndpoint(endpoints.buildings, signal),
      getEndpoint(endpoints.departments, signal),
      getEndpoint(endpoints.equipment, signal)
    ]);

    return {
      buildings: buildings.map((record, index) => normalize(record, 'building', index)),
      departments: departments.map((record, index) => normalize(record, 'department', index)),
      equipment: equipment.map((record, index) => normalize(record, 'equipment', index))
    };
  }
}

export const engineeringApiService = new EngineeringApiService();
