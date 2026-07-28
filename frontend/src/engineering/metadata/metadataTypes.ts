import { EngineeringItemType } from '../types/engineering';

export interface LayoutMetadataObject {
  svg_id: string;
  guid: string;
  type: Exclude<EngineeringItemType, 'site'>;
  code: string;
  name: string;
  building?: string | null;
  department?: string | null;
  status: string;
  x?: number;
  y?: number;
  width?: number;
  height?: number;
}

export interface LayoutMetadataDocument {
  version: string;
  layout: string;
  generated_at: string;
  objects: LayoutMetadataObject[];
}
