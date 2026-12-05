export type ScreenId =
  | 'overview'
  | 'exploration'
  | 'production'
  | 'risk'
  | 'recommendations'
  | 'monitoring'
  | 'system';

export interface MineFilter {
  mine: string;
  region: string;
  period: string;
  isDemo: boolean;
}

export interface ProspectivityArea {
  id: string;
  name: string;
  code: string;
  index: number;
  priority: string;
  priorityColor: string;
  location: string;
  coordinates: string;
  areaKm2: number;
  depthEstimate: string;
  confidence: string;
  description: string;
  evidence: {
    structuralLineaments: number;
    magneticHighAnomaly: number;
    geochemicalAssays: number;
    historicalCoreProximity: number;
  };
}

export interface WeeklyRunRate {
  week: string;
  actual?: number;
  forecast?: number;
  target: number;
  variance: number;
  status: 'Normal' | 'Moderate' | 'Attention' | 'Shortfall';
  isCurrent?: boolean;
  isForecast?: boolean;
}

export interface OperationalAsset {
  id: string;
  name: string;
  type: string;
  location: string;
  status: 'Online' | 'Attention' | 'Offline';
  telemetryMetric: string;
  healthScore: number;
  acknowledged?: boolean;
}

export interface TelemetryAlert {
  id: string;
  title: string;
  time: string;
  severity: 'warning' | 'advisory' | 'critical';
  description: string;
  sensorId: string;
  acknowledged: boolean;
}

export interface ScenarioOption {
  id: 'baseline' | 'scenarioA' | 'scenarioB';
  name: string;
  tag: string;
  forecast: number;
  remainingGap: number;
  deltaFromBaseline: number;
  feasibility: 'High' | 'Moderate' | 'Low';
  costImpact: 'Low' | 'Moderate' | 'High';
  operationalShift: 'Minimal' | 'Significant' | 'Extensive';
  description: string;
  levers: {
    title: string;
    gain: string;
    description: string;
  }[];
}

// Mirrors shared/mnsight_io and the backend JSON contract exactly.
export interface ForecastPoint {
  date: string;
  predicted_production: number;
}

export interface ProductionForecastResult {
  mine_id: string;
  horizon_days: 7 | 30 | 90;
  forecast: ForecastPoint[];
  model_version: string;
  schema_version: string;
}

export interface ShortfallResult {
  mine_id: string;
  target: number | null;
  forecast: number | null;
  shortfall: number | null;
  status: 'NO_SHORTFALL' | 'SHORTFALL' | null;
  risk_level: 'LOW' | 'MEDIUM' | 'HIGH' | null;
  shortfall_probability: number | null;
  drivers: string[] | null;
  schema_version: string;
}

export interface ApiErrorResponse {
  error: string;
  message: string;
  schema_version: string;
}

// Mirrors shared/mnsight_io ProspectivityResult exactly.
export interface ProspectivityResult {
  record_id: string;
  latitude: number;
  longitude: number;
  prospectivity_score: number;
  prospectivity_class: 'LOW' | 'MEDIUM' | 'HIGH';
  model_version: string;
  schema_version: string | number;
  timestamp?: string;
}

// GET /api/prospectivity returns this shared array contract. Optional fields
// support older summary responses without changing the endpoint's primary type.
export type ProspectivityApiResponse = ProspectivityResult[] & {
  available?: boolean;
  mine_id?: string | null;
  prospectivity_score?: number | null;
  model_name?: string | null;
  model_version?: string | null;
  data_source?: string | null;
  message?: string;
};
