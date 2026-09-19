import { ProductionForecastResult, ShortfallResult, ProspectivityResult } from '../types';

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

export const FALLBACK_PROSPECTIVITY: ProspectivityResult[] = [
  {
    record_id: 'CELL_0001',
    latitude: 21.8285068,
    longitude: 80.21865039,
    prospectivity_score: 0.0,
    prospectivity_class: 'LOW',
    model_version: 'mt4-demo-rf-v1',
    schema_version: '1.0',
  },
  {
    record_id: 'CELL_0002',
    latitude: 21.82851138,
    longitude: 80.21961793,
    prospectivity_score: 0.33,
    prospectivity_class: 'LOW',
    model_version: 'mt4-demo-rf-v1',
    schema_version: '1.0',
  },
  {
    record_id: 'CELL_0003',
    latitude: 21.82851595,
    longitude: 80.22058548,
    prospectivity_score: 1.33,
    prospectivity_class: 'LOW',
    model_version: 'mt4-demo-rf-v1',
    schema_version: '1.0',
  },
  {
    record_id: 'CELL_0100',
    latitude: 21.834000,
    longitude: 80.224000,
    prospectivity_score: 72.4,
    prospectivity_class: 'HIGH',
    model_version: 'mt4-demo-rf-v1',
    schema_version: '1.0',
  },
  {
    record_id: 'CELL_0200',
    latitude: 21.839000,
    longitude: 80.228000,
    prospectivity_score: 48.6,
    prospectivity_class: 'MEDIUM',
    model_version: 'mt4-demo-rf-v1',
    schema_version: '1.0',
  },
];

