import assert from 'node:assert/strict';
import test from 'node:test';
import { rowsToCsv, rowsToExcelHtml } from '../src/utils/fileExport';

test('CSV export safely escapes commas and quotes', () => {
  assert.equal(rowsToCsv(['Name', 'Note'], [['A1', 'high, "review"']]), 'Name,Note\r\nA1,"high, ""review"""');
});

test('Excel export produces a readable table document', () => {
  const workbook = rowsToExcelHtml(['Week'], [['W01']]);
  assert.match(workbook, /<th>Week<\/th>/);
  assert.match(workbook, /<td>W01<\/td>/);
});

test('geographic WKT remains intact in CSV output', () => {
  const csv = rowsToCsv(['Geometry WKT'], [['POLYGON((80.201 21.901, 80.215 21.905))']]);
  assert.match(csv, /"POLYGON\(\(80\.201 21\.901, 80\.215 21\.905\)\)"/);
});
