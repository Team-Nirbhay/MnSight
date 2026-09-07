import test from 'node:test';
import assert from 'node:assert/strict';
import { hasDisplayData, nextTheme, readableApiError, REPORTING_PERIODS, shouldShowRiskIndicator, themeIconName } from '../src/utils/uiState';

test('reporting period control offers multiple periods', () => {
  assert.equal(REPORTING_PERIODS.length, 3);
  assert.match(REPORTING_PERIODS[2], /Week 11/);
});

test('empty-state helper detects empty and populated results', () => {
  assert.equal(hasDisplayData([]), false);
  assert.equal(hasDisplayData(undefined), false);
  assert.equal(hasDisplayData([1]), true);
});

test('API errors are converted into readable messages', () => {
  assert.equal(readableApiError(new Error('Forecast service unavailable')), 'Forecast service unavailable');
  assert.equal(readableApiError(null), 'Data could not be loaded. Please retry.');
});

test('theme interaction returns the opposite theme', () => {
  assert.equal(nextTheme('light'), 'dark');
  assert.equal(nextTheme('dark'), 'light');
});

test('risk indicator clears after acknowledgement', () => {
  assert.equal(shouldShowRiskIndicator(false), true);
  assert.equal(shouldShowRiskIndicator(true), false);
});

test('theme icon matches the active theme', () => {
  assert.equal(themeIconName(true), 'moon');
  assert.equal(themeIconName(false), 'sun');
});
