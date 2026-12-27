import test from 'node:test';
import assert from 'node:assert/strict';
import { CsvValidationError, parseCsv } from '../src/csv.ts';

const validCsv = [
  'Area,MajorAxisLength,MinorAxisLength,Eccentricity,ConvexArea,Extent,Perimeter',
  '80000,400,260,0.76,82000,0.7,1100',
].join('\n');

test('parseCsv parses valid 7-feature CSV', () => {
  const rows = parseCsv(validCsv);
  assert.equal(rows.length, 1);
  assert.equal(rows[0].Area, 80000);
});

test('parseCsv rejects extra Class column', () => {
  const bad = 'Area,MajorAxisLength,MinorAxisLength,Eccentricity,ConvexArea,Extent,Perimeter,Class\n80000,400,260,0.76,82000,0.7,1100,Kecimen';
  assert.throws(() => parseCsv(bad), err => err instanceof CsvValidationError);
});

test('parseCsv reports row and column for geometry error', () => {
  const bad = 'Area,MajorAxisLength,MinorAxisLength,Eccentricity,ConvexArea,Extent,Perimeter\n80000,200,260,0.76,82000,0.7,1100';
  assert.throws(() => parseCsv(bad), err => err instanceof CsvValidationError && err.issues[0].row === 1 && err.issues[0].column === 'MajorAxisLength');
});
