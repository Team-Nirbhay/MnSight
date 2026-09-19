import assert from 'node:assert/strict';
import test from 'node:test';
import { ProspectivityResult } from '../src/types';
import { isProspectivityResult, prospectivityToGeoJson } from '../src/utils/prospectivity';

const sample: ProspectivityResult = {
  record_id: 'CELL_0001',
  latitude: 21.845833,
  longitude: 80.228611,
  prospectivity_score: 78.4,
  prospectivity_class: 'HIGH',
  model_version: 'baseline-v1',
  schema_version: 1.0,
  timestamp: '2026-09-08T18:00:00Z',
};

test('Utkarsh sample matches the shared ProspectivityResult contract', () => {
  assert.equal(isProspectivityResult(sample), true);
});

test('ProspectivityResult preserves snake_case fields', () => {
  assert.equal(sample.prospectivity_score, 78.4);
  assert.equal(sample.prospectivity_class, 'HIGH');
  assert.equal('score' in sample, false);
  assert.equal('class' in sample, false);
});

test('GeoJSON conversion uses WGS84 longitude-latitude order', () => {
  const feature = prospectivityToGeoJson(sample);
  assert.deepEqual(feature.geometry.coordinates, [80.228611, 21.845833]);
  assert.equal(feature.properties.record_id, 'CELL_0001');
});

test('invalid score and class values are rejected', () => {
  assert.equal(isProspectivityResult({ ...sample, prospectivity_score: 101 }), false);
  assert.equal(isProspectivityResult({ ...sample, prospectivity_class: 'CRITICAL' }), false);
});

test('loadProspectivity returns live data when backend responds', async () => {
  const { loadProspectivity } = await import('../src/services/dashboardApi');
  const fetcher = async (input: string | URL | Request) => {
    assert.equal(String(input), 'http://localhost:8000/api/prospectivity');
    return new Response(JSON.stringify([
      {
        record_id: 'CELL_0001',
        latitude: 21.8285,
        longitude: 80.2186,
        prospectivity_score: 12.5,
        prospectivity_class: 'LOW',
        model_version: 'mt4-demo-rf-v1',
        schema_version: '1.0',
      }
    ]), { status: 200, headers: { 'content-type': 'application/json' } });
  };
  const result = await loadProspectivity('http://localhost:8000', fetcher as typeof fetch);
  assert.equal(result.mode, 'live');
  assert.equal(result.data.length, 1);
  assert.equal(result.data[0].record_id, 'CELL_0001');
  assert.equal(isProspectivityResult(result.data[0]), true);
});

test('loadProspectivity uses fallback when baseUrl is empty', async () => {
  const { loadProspectivity } = await import('../src/services/dashboardApi');
  const result = await loadProspectivity('');
  assert.equal(result.mode, 'demo');
  assert.equal(result.data.length >= 1, true);
  assert.equal(isProspectivityResult(result.data[0]), true);
});

