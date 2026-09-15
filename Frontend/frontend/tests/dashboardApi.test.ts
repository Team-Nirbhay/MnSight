import assert from 'node:assert/strict';
import test from 'node:test';
import { DashboardApiError, loadProductionForecast, loadShortfallRisk } from '../src/services/dashboardApi';

test('forecast request follows the frozen mnsight_io API contract', async () => {
  let requestedUrl = '';
  const fetcher = async (input: string | URL | Request) => {
    requestedUrl = String(input);
    return new Response(JSON.stringify({
      mine_id: 'M01',
      horizon_days: 7,
      forecast: [{ date: '2026-09-08', predicted_production: 120 }],
      model_version: 'forecast_v1',
      schema_version: '1.0',
    }), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const result = await loadProductionForecast('M01', 7, 'http://localhost:8000', fetcher as typeof fetch);
  assert.equal(requestedUrl, 'http://localhost:8000/api/forecast/M01?horizon_days=7');
  assert.equal(result.mode, 'live');
  assert.equal(result.data.forecast[0].predicted_production, 120);
});

test('risk response preserves snake_case fields and nullable probability', async () => {
  const fetcher = async () => new Response(JSON.stringify({
    mine_id: 'M01', target: 1000, forecast: 870, shortfall: 130,
    status: 'SHORTFALL', risk_level: 'HIGH', shortfall_probability: null,
    drivers: ['equipment_availability', 'rainfall'], schema_version: '1.0',
  }), { status: 200, headers: { 'content-type': 'application/json' } });
  const result = await loadShortfallRisk('M01', 'http://localhost:8000', fetcher as typeof fetch);
  assert.equal(result.data.risk_level, 'HIGH');
  assert.equal(result.data.shortfall_probability, null);
  assert.deepEqual(result.data.drivers, ['equipment_availability', 'rainfall']);
});

test('missing backend uses contract-compatible forecast fallback', async () => {
  const result = await loadProductionForecast('M01', 7, '');
  assert.equal(result.mode, 'demo');
  assert.equal(result.data.mine_id, 'M01');
  assert.equal(result.data.schema_version, '1.0');
  assert.equal(result.data.horizon_days, 7);
});

test('controlled backend error is not hidden by fallback data', async () => {
  const fetcher = async () => new Response(JSON.stringify({
    error: 'MINE_NOT_FOUND', message: 'No mine found for mine_id=M99', schema_version: '1.0',
  }), { status: 404, headers: { 'content-type': 'application/json' } });
  await assert.rejects(
    () => loadShortfallRisk('M99', 'http://localhost:8000', fetcher as typeof fetch),
    (error: unknown) => error instanceof DashboardApiError && error.status === 404,
  );
});

test('recommendations request calls /api/recommendations/{mine_id}', async () => {
  let requestedUrl = '';
  const fetcher = async (input: string | URL | Request) => {
    requestedUrl = String(input);
    return new Response(JSON.stringify({
      response_id: 'RESP-001',
      timestamp: '2026-09-09T00:00:00Z',
      engine_status: 'SUCCESS',
      selected_recommendations: [],
      ranked_but_not_selected: [],
      unoptimizable_recommendations: [],
      infeasible_recommendations: [],
      optimization_explanation: 'All constraints met',
    }), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const { loadRecommendations } = await import('../src/services/dashboardApi');
  const result = await loadRecommendations('M01', 'http://localhost:8000', fetcher as typeof fetch);
  assert.equal(requestedUrl, 'http://localhost:8000/api/recommendations/M01');
  assert.equal(result.mode, 'live');
  assert.equal(result.data.engine_status, 'SUCCESS');
});

test('recommendations fallback works when backend is unavailable', async () => {
  const { loadRecommendations } = await import('../src/services/dashboardApi');
  const result = await loadRecommendations('M01', '');
  assert.equal(result.mode, 'demo');
  assert.equal(result.data.engine_status, 'DEMO_FALLBACK');
});
