import { ProductionForecastResult, ShortfallResult } from '../types';

export const FALLBACK_FORECAST: ProductionForecastResult = {
  mine_id: 'M01',
  horizon_days: 7,
  forecast: [
    { date: '2026-09-08', predicted_production: 870 },
    { date: '2026-09-09', predicted_production: 885 },
    { date: '2026-09-10', predicted_production: 900 },
    { date: '2026-09-11', predicted_production: 910 },
    { date: '2026-09-12', predicted_production: 925 },
    { date: '2026-09-13', predicted_production: 935 },
    { date: '2026-09-14', predicted_production: 945 },
  ],
  model_version: 'demo_forecast_v1',
  schema_version: '1.0',
};

export const FALLBACK_SHORTFALL: ShortfallResult = {
  mine_id: 'M01',
  target: 1000,
  forecast: 870,
  shortfall: 130,
  status: 'SHORTFALL',
  risk_level: 'HIGH',
  shortfall_probability: null,
  drivers: ['equipment_availability', 'rainfall'],
  schema_version: '1.0',
};
