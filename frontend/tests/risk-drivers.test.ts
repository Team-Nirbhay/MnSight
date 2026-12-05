import test from 'node:test';
import assert from 'node:assert/strict';
import { formatRiskDrivers } from '../src/utils/riskDrivers';

test('the risk screen can render nullable driver lists returned by FastAPI', () => {
  assert.equal(formatRiskDrivers(null), 'Not provided');
  assert.equal(formatRiskDrivers(undefined), 'Not provided');
  assert.equal(formatRiskDrivers([]), 'Not provided');
  assert.equal(formatRiskDrivers(['Schedule', 'Capacity']), 'Schedule, Capacity');
});
