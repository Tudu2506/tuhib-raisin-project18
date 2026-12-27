import test from 'node:test';
import assert from 'node:assert/strict';
import { checkOodWarnings, explainRow, loadModel, predictRows, validateArtifact } from '../src/model.js';

const sampleArtifact = {
  schemaVersion: 1,
  inputDtype: 'float32',
  threshold: 0.5,
  tieClass: 'Besni',
  features: ['Area', 'MajorAxisLength', 'MinorAxisLength', 'Eccentricity', 'ConvexArea', 'Extent', 'Perimeter'],
  classes: ['Kecimen', 'Besni'],
  trees: [{ left: [1, -1, -1], right: [2, -1, -1], feature: [6, -2, -2], threshold: [1100.0, -2, -2], pBesni: [0.5, 0.1, 0.9] }],
};

test('validateArtifact accepts valid single tree and rejects cyclic tree', () => {
  assert.doesNotThrow(() => validateArtifact(sampleArtifact));
  const cyclic = structuredClone(sampleArtifact);
  cyclic.trees[0].left[0] = 0;
  assert.throws(() => validateArtifact(cyclic));
});

test('predictRows applies float32 casting and threshold tie-breaking toward Besni', () => {
  const row = { Area: 60000, MajorAxisLength: 350, MinorAxisLength: 220, Eccentricity: 0.77, ConvexArea: 62000, Extent: 0.7, Perimeter: 1100 };
  const [pred] = predictRows(sampleArtifact, [row]);
  assert.equal(pred.label, 'Kecimen');
  assert.equal(pred.probabilities.Besni, 0.1);
  const path = explainRow(sampleArtifact, row);
  assert.equal(path.length, 1);
  assert.equal(path[0].operator, '≤');
});

test('checkOodWarnings flags values outside observed development min/max', () => {
  const bounds = {
    features: {
      Area: { min: 25000, max: 200000, tukey_low: 10000, tukey_high: 180000 },
      MajorAxisLength: { min: 200, max: 900, tukey_low: 150, tukey_high: 850 },
      MinorAxisLength: { min: 140, max: 500, tukey_low: 100, tukey_high: 450 },
      Eccentricity: { min: 0.3, max: 0.96, tukey_low: 0.5, tukey_high: 0.95 },
      ConvexArea: { min: 26000, max: 210000, tukey_low: 10000, tukey_high: 190000 },
      Extent: { min: 0.37, max: 0.85, tukey_low: 0.5, tukey_high: 0.82 },
      Perimeter: { min: 600, max: 2400, tukey_low: 500, tukey_high: 2100 },
    },
  };
  const warnings = checkOodWarnings(
    { Area: 250000, MajorAxisLength: 400, MinorAxisLength: 250, Eccentricity: 0.75, ConvexArea: 260000, Extent: 0.7, Perimeter: 1100 },
    bounds,
  );
  assert.ok(warnings.some(w => w.feature === 'Area' && w.severity === 'outside_observed_range'));
  assert.ok(warnings.some(w => w.feature === 'ConvexArea' && w.severity === 'outside_observed_range'));
});

test('loadModel returns ready:false when directory is missing', () => {
  const state = loadModel('C:/non-existent-tuhib-models');
  assert.equal(state.ready, false);
});
