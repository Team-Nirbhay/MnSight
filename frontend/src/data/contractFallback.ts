import { ProductionForecastResult, ShortfallResult } from '../types';

export const FALLBACK_FORECAST: ProductionForecastResult = {
  mine_id: 'M01',
  horizon_days: 7,
  forecast: [
    { date: '2026-09-20', predicted_production: 4721.73 },
    { date: '2026-09-21', predicted_production: 3700.40 },
    { date: '2026-09-22', predicted_production: 4306.81 },
    { date: '2026-09-23', predicted_production: 4516.18 },
    { date: '2026-09-24', predicted_production: 4461.34 },
    { date: '2026-09-25', predicted_production: 4359.76 },
    { date: '2026-09-26', predicted_production: 3945.82 },
  ],
  model_version: 'xgb-v1',
  schema_version: '1.0',
};

export const FALLBACK_SHORTFALL: ShortfallResult = {
  mine_id: 'M01',
  target: null,
  forecast: null,
  shortfall: null,
  status: null,
  risk_level: null,
  shortfall_probability: null,
  drivers: [],
  schema_version: '1.0',
};
