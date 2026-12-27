import test from 'node:test';
import assert from 'node:assert/strict';
import { histogram } from '../src/histogram.ts';

test('histogram handles constant series as a single bin', () => {
  const bins = histogram([5, 5, 5]);
  assert.equal(bins.length, 1);
  assert.equal(bins[0].count, 3);
});

test('histogram preserves total count across bins', () => {
  const bins = histogram([10, 20, 30, 40, 50, 60, 70], 5);
  assert.equal(bins.reduce((s, b) => s + b.count, 0), 7);
});
