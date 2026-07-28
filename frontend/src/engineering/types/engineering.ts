export type EngineeringItemType = 'site' | 'building' | 'department' | 'equipment';

export interface EngineeringRecord {
  id: string;
  type: EngineeringItemType;
  name: string;
  code?: string;
  buildingId?: string;
  buildingName?: string;
  departmentId?: string;
  departmentName?: string;
  area?: string | number;
  departments?: string | number;
  equipmentCount?: string | number;
  connectedLoad?: string | number;
  power?: string | number;
  air?: string | number;
  airConsumption?: string | number;
  water?: string | number;
  waterConsumption?: string | number;
  space?: string | number;
  lifecycle?: string;
  replacementValue?: string | number;
  status?: string;
  raw: Record<string, unknown>;
}

export interface EngineeringTreeNode {
  id: string;
  type: EngineeringItemType;
  label: string;
  code?: string;
  children?: EngineeringTreeNode[];
}

export interface EngineeringDataset {
  buildings: EngineeringRecord[];
  departments: EngineeringRecord[];
  equipment: EngineeringRecord[];
}
