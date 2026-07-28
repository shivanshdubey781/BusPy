/**
 * Crestview Engineering Platform (CEP)
 *
 * TypeScript interfaces for the Site Recommendation feature.
 * Mirrors backend Pydantic schemas in backend/app/schemas/site_recommendation.py.
 */

// ---------------------------------------------------------------------------
// Request types
// ---------------------------------------------------------------------------

export interface MachineSpec {
  code: string;
  footprint_m: [number, number];
  power_kw: number;
  phase: 1 | 3;
  label: string;
  assigned_area: string | null;
  heat_output: 'normal' | 'high' | 'critical';
  vibration: 'normal' | 'high';
  fire_class: string | null;
  noise_db: number | null;
  clearance_service_m: number;
  /** Ground-truth category from xlsx import; empty for manually-typed machines. */
  category: string;
}

export interface SiteBoundary {
  /** Ordered list of [x, y] vertices in metres (at least 3). */
  polygon: [number, number][];
  /** Setback distances per direction in metres, e.g. { north: 3.0 }. */
  setbacks_m: Record<string, number>;
  /** Arbitrary utility metadata. */
  utilities: Record<string, unknown>;
  /** Optional shop sub-boundaries, e.g. { "Fabrication Shop": [...] } */
  sub_boundaries?: Record<string, [number, number][]>;
}

export interface SiteInputRequest {
  boundary: SiteBoundary;
  machines: MachineSpec[];
  placement_mode: 'optimized' | 'zones' | 'linear_production';
}

// ---------------------------------------------------------------------------
// Response types
// ---------------------------------------------------------------------------

export interface PlacedMachine {
  machine: MachineSpec;
  /** Bottom-left X coordinate in metres. */
  x: number;
  /** Bottom-left Y coordinate in metres. */
  y: number;
  rotation_deg: number;
}

export interface ZoneSuggestion {
  zone_id: string;
  label: string;
  /** Zone boundary vertices in metres. */
  polygon: [number, number][];
  /** Machine codes allowed in this zone. Empty = open zone. */
  allowed_machine_codes: string[];
}

export interface ConstraintViolation {
  machine_code: string;
  /** Rule identifier, e.g. 'NO_OVERLAP', 'SETBACK', 'FIRE_SEPARATION', 'UNPLACED'. */
  rule: string;
  description: string;
}

export interface ConstraintReport {
  violations: ConstraintViolation[];
  passed: boolean;
}

export interface FactoryScoreSummary {
  factory_score: number;
  /** 'READY' | 'GOOD' | 'IMPROVEMENT REQUIRED' | 'NOT READY' */
  factory_readiness: string;
  details: Record<string, unknown>;
}

/** SLP closeness rating values. */
export type ClosenessRating = 'A' | 'E' | 'I' | 'O' | 'U' | 'X';

/** A single SLP category-pair relationship entry. */
export interface RelationshipEntry {
  category_a: string;
  category_b: string;
  /** SLP closeness rating: A=Absolutely necessary, E=Especially important, I=Important, O=Ordinary, U=Unimportant, X=Must be apart. */
  rating: ClosenessRating;
  reason: string;
  /** 'ai' = AI-rated, 'rule' = hard safety override. */
  source: 'ai' | 'rule';
}

export interface SiteRecommendationResponse {
  placements: PlacedMachine[];
  constraint_report: ConstraintReport;
  score_summary: FactoryScoreSummary;
  zones_used: ZoneSuggestion[];
  /** Provider that generated zones: 'groq', 'gemini', or 'fallback'. */
  ai_provider_used: string;
  /** SLP relationship chart entries — present when placement_mode='optimized', null otherwise. */
  relationship_chart?: RelationshipEntry[] | null;
}

// ---------------------------------------------------------------------------
// Import / Vision types
// ---------------------------------------------------------------------------

export interface ImportedMachine {
  code: string;
  footprint_m: [number, number];
  power_kw: number;
  phase: number;
  label: string;
  assigned_area: string | null;
  fire_class: string | null;
  clearance_service_m: number;
  category: string;
}

export interface ImportResultResponse {
  machines: ImportedMachine[];
  warnings: string[];
  total_parsed: number;
  total_expanded: number;
}

export interface PDFExtractionResponse {
  boundary: SiteBoundary;
  confidence: number;
  status: 'DRAFT_NEEDS_REVIEW' | 'EXTRACTION_FAILED';
  /** Page 1 rendered preview as a base64 Data URI */
  raw_text: string;
}

// ---------------------------------------------------------------------------
// UI helper types
// ---------------------------------------------------------------------------

/** Bounding box in metres derived from a polygon. */
export interface BoundingBox {
  minX: number;
  minY: number;
  maxX: number;
  maxY: number;
  width: number;
  height: number;
}

/** Default empty machine spec for form initialisation. */
export const DEFAULT_MACHINE_SPEC: MachineSpec = {
  code: '',
  footprint_m: [2.0, 2.0],
  power_kw: 10.0,
  phase: 3,
  label: '',
  assigned_area: null,
  heat_output: 'normal',
  vibration: 'normal',
  fire_class: null,
  noise_db: null,
  clearance_service_m: 1.0,
  category: '',
};

/** Default site boundary — full 103 m × 122 m industrial plot with building phase sub-boundaries. */
export const DEFAULT_BOUNDARY: SiteBoundary = {
  polygon: [
    [0, 0], [103, 0], [103, 122], [0, 122],
  ],
  setbacks_m: { south: 20, north: 30, west: 6, east: 9.45 },
  utilities: { power_phase: 3 },
  sub_boundaries: {
    'Phase 1 Shop': [[6, 20], [93, 20], [93, 58.5], [6, 58.5]],
    'Phase 2 Shop': [[6, 58.5], [93, 58.5], [93, 105.25], [6, 105.25]],
    'Building C / Rear Shop': [[6, 105.25], [86.5, 105.25], [86.5, 122], [6, 122]],
  },
};
