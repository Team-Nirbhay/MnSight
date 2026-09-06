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
  confidence: 'HIGH CONFIDENCE' | 'MODERATE CONFIDENCE' | 'LOW CONFIDENCE';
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
