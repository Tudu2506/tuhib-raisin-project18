import test from 'node:test';
import assert from 'node:assert/strict';
import { predictionCsv } from '../src/predictionCsv.ts';

test('predictionCsv includes OOD count and model version', () => {
  const text = predictionCsv({
    modelVersion: 'tuhib-raisin-1-abc123',
    predictions: [
      { rowIndex: 0, label: 'Kecimen', probabilities: { Kecimen: 0.9, Besni: 0.1 }, oodWarnings: [] },
      { rowIndex: 1, label: 'Besni', probabilities: { Kecimen: 0.2, Besni: 0.8 }, oodWarnings: [{ feature: 'Area' }] },
    ],
  });
  const lines = text.split('\r\n');
  assert.equal(lines[0], 'row,label,p_Kecimen,p_Besni,ood_warning_count,model_version');
  assert.equal(lines[2], '2,Besni,0.2,0.8,1,tuhib-raisin-1-abc123');
});
