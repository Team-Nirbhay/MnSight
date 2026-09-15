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
  drivers: string[];
  schema_version: string;
}

export interface ApiErrorResponse {
  error: string;
  message: string;
  schema_version: string;
}

// ---------------------------------------------------------------------------
// Backend Recommendation Engine response types (mirrors src/models.py)
// ---------------------------------------------------------------------------

export interface EngineImpactEstimate {
  metric: string;
  value: number | null;
  unit: string;
  available: boolean;
}

export interface EngineRecommendation {
  recommendation_id: string;
  rec_type: string;
  description: string;
  target_mine_id: string;
  impact: {
    estimated_production_increase?: EngineImpactEstimate | null;
    estimated_cost_impact?: EngineImpactEstimate | null;
    estimated_time_to_implement_hours?: EngineImpactEstimate | null;
  };
  model_confidence_score: number | null;
}

export interface EngineRankedRecommendation {
  recommendation: EngineRecommendation;
  rank: number;
  ranking_score: number;
  score_components: Record<string, number>;
  unavailable_components: string[];
  ranking_explanation: string;
}

export interface EngineResponse {
  response_id: string;
  timestamp: string;
  engine_status: string;
  selected_recommendations: EngineRankedRecommendation[];
  ranked_but_not_selected: EngineRankedRecommendation[];
  unoptimizable_recommendations: EngineRankedRecommendation[];
  infeasible_recommendations: unknown[];
  optimization_explanation: string;
}

// ---------------------------------------------------------------------------
// Adapter: EngineResponse  →  Record<string, ScenarioOption>
//
// The existing UI renders three ScenarioOption cards (baseline, scenarioA,
// scenarioB).  The engine may return a variable number of ranked
// recommendations.  This adapter maps the engine output into the fixed
// three-slot structure the UI expects.
// ---------------------------------------------------------------------------

export function mapEngineResponseToScenarios(
  resp: EngineResponse,
): Record<string, ScenarioOption> {
  // Collect all ranked recommendations (selected first, then unselected,
  // then unoptimizable) in rank order.
  const allRanked = [
    ...resp.selected_recommendations,
    ...resp.ranked_but_not_selected,
    ...resp.unoptimizable_recommendations,
  ].sort((a, b) => a.rank - b.rank);

  // Helper: extract a production-gain value from a recommendation's impact.
  const getGain = (r: EngineRankedRecommendation): number => {
    const est = r.recommendation.impact.estimated_production_increase;
    return est?.available && est.value != null ? est.value : 0;
  };

  // Helper: map a recommendation type enum into a human-readable lever title.
  const typeLabel = (t: string): string =>
    t.replace(/_/g, ' ').replace(/\b\w/g, (c) => c.toUpperCase());

  // Build Baseline (always present — the "do nothing" scenario).
  const baseline: ScenarioOption = {
    id: 'baseline',
    name: 'Current Plan',
    tag: `Engine: ${resp.engine_status}`,
    forecast: 1000,        // target placeholder
    remainingGap: 0,
    deltaFromBaseline: 0,
    feasibility: 'High',
    costImpact: 'Low',
    operationalShift: 'Minimal',
    description: resp.optimization_explanation || 'Baseline operating parameters.',
    levers: [],
  };

  const buildScenario = (
    id: 'scenarioA' | 'scenarioB',
    ranked: EngineRankedRecommendation[],
    label: string,
    feasibility: 'High' | 'Moderate' | 'Low',
    costImpact: 'Low' | 'Moderate' | 'High',
    operationalShift: 'Minimal' | 'Significant' | 'Extensive',
  ): ScenarioOption => {
    const totalGain = ranked.reduce((sum, r) => sum + getGain(r), 0);
    return {
      id,
      name: label,
      tag: ranked.length > 0 ? `${ranked.length} recommendation(s)` : 'No recommendations',
      forecast: 1000 + totalGain,
      remainingGap: -Math.max(0, -totalGain),
      deltaFromBaseline: totalGain,
      feasibility,
      costImpact,
      operationalShift,
      description: ranked.map((r) => r.recommendation.description).join(' ') || 'No recommendations generated.',
      levers: ranked.map((r) => ({
        title: typeLabel(r.recommendation.rec_type),
        gain: getGain(r) > 0 ? `+${getGain(r)}t` : 'Impact N/A',
        description: r.recommendation.description,
      })),
    };
  };

  // Split ranked recommendations: first half → Scenario A, rest → Scenario B
  const midpoint = Math.ceil(allRanked.length / 2);
  const groupA = allRanked.slice(0, midpoint);
  const groupB = allRanked.slice(midpoint);

  return {
    baseline,
    scenarioA: buildScenario('scenarioA', groupA, 'Engine Scenario A', 'High', 'Low', 'Minimal'),
    scenarioB: buildScenario('scenarioB', groupB, 'Engine Scenario B', 'Moderate', 'Moderate', 'Significant'),
  };
}

