import assert from 'node:assert/strict';
import test from 'node:test';
import { DashboardApiError, loadProductionForecast, loadProspectivity, loadShortfallRisk } from '../src/services/dashboardApi';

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
  assert.equal(result.data.model_version, 'xgb-v1');
  assert.deepEqual(result.data.forecast[0], {
    date: '2026-09-20',
    predicted_production: 4721.73,
  });
});

test('fallback risk remains unavailable without an authoritative target', async () => {
  const result = await loadShortfallRisk('M01', '');
  assert.equal(result.mode, 'demo');
  assert.equal(result.data.target, null);
  assert.equal(result.data.forecast, null);
  assert.equal(result.data.shortfall, null);
  assert.equal(result.data.status, null);
  assert.equal(result.data.risk_level, null);
  assert.deepEqual(result.data.drivers, []);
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

test('prospectivity response follows the exact availability contract', async () => {
  const fetcher = async () => new Response(JSON.stringify({
    available: true,
    mine_id: 'M01',
    prospectivity_score: 72.5,
    model_name: 'pending',
    model_version: 'pending',
    data_source: null,
    message: 'Ground truth pending',
  }), { status: 200, headers: { 'content-type': 'application/json' } });
  const result = await loadProspectivity('http://localhost:8000', fetcher as typeof fetch);
  assert.equal(result.mode, 'live');
  assert.equal(result.data.available, true);
  assert.equal(result.data.prospectivity_score, 72.5);
  assert.equal(result.cells.length, 0);
});

test('invalid prospectivity response uses demonstration fallback', async () => {
  const fetcher = async () => new Response(JSON.stringify({ available: true, message: 42 }), { status: 200 });
  const result = await loadProspectivity('http://localhost:8000', fetcher as typeof fetch);
  assert.equal(result.mode, 'demo');
  assert.equal(result.cells.length, 0);
  assert.match(result.message, /fallback|fixtures/i);
});
