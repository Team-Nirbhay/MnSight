import assert from 'node:assert/strict';
import test from 'node:test';
import React from 'react';
import { renderToStaticMarkup } from 'react-dom/server';
import { ContentState } from '../src/components/ContentState';
import { FilterToolbar } from '../src/components/FilterToolbar';
import { TopNavBar } from '../src/components/TopNavBar';
import { ProductionForecast } from '../src/components/ProductionForecast';

test('empty and error states expose meaningful live regions', () => {
  const empty = renderToStaticMarkup(<ContentState type="empty" />);
  const error = renderToStaticMarkup(<ContentState type="error" onRetry={() => undefined} />);

  assert.match(empty, /role="status"/);
  assert.match(empty, /No data available/);
  assert.match(error, /role="alert"/);
  assert.match(error, />Retry</);
});

test('navigation only renders the risk dot for an unacknowledged risk', () => {
  const commonProps = {
    currentScreen: 'overview' as const,
    onNavigate: () => undefined,
    isDarkMode: false,
    onToggleTheme: () => undefined,
    unacknowledgedAlertsCount: 0,
    onOpenNotifications: () => undefined,
    onOpenHelp: () => undefined,
  };
  const acknowledged = renderToStaticMarkup(<TopNavBar {...commonProps} showRiskAlert={false} />);
  const unacknowledged = renderToStaticMarkup(<TopNavBar {...commonProps} showRiskAlert />);

  assert.doesNotMatch(acknowledged, /Unacknowledged risk alert/);
  assert.match(unacknowledged, /Unacknowledged risk alert/);
  assert.match(acknowledged, /Switch to dark mode/);
});

test('filter toolbar provides labelled mine, region and period controls', () => {
  const html = renderToStaticMarkup(
    <FilterToolbar
      filter={{
        mine: 'Balaghat Block-7',
        region: 'Central Manganese Belt - Madhya Pradesh',
        period: 'Q1 2026 - Week 11 (Mar 9-15)',
      }}
      onFilterChange={() => undefined}
      onReset={() => undefined}
    />,
  );

  assert.match(html, /aria-label="Select mine"/);
  assert.match(html, /aria-label="Select region"/);
  assert.match(html, /aria-label="Select reporting period"/);
  assert.match(html, /Demonstration data/);
});

test('validated forecast displays tonnes per day without inventing a target', () => {
  const html = renderToStaticMarkup(
    <ProductionForecast
      mineId="M01"
      onNavigate={() => undefined}
      onShowToast={() => undefined}
    />,
  );

  assert.match(html, /4,721\.73 tonnes\/day/);
  assert.match(html, /Target and shortfall unavailable/);
  assert.doesNotMatch(html, /1,000/);
  assert.doesNotMatch(html, /-130/);
});
