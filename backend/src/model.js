import fs from 'node:fs';
import crypto from 'node:crypto';
import { fileURLToPath } from 'node:url';
import features from '../../shared/features.json' with { type: 'json' };

const modelsDir = fileURLToPath(new URL('../../models/', import.meta.url));

export function validateArtifact(model) {
  if (
    !model ||
    typeof model !== 'object' ||
    model.schemaVersion !== 1 ||
    model.inputDtype !== 'float32' ||
    model.threshold !== 0.5 ||
    model.tieClass !== 'Besni' ||
    JSON.stringify(model.features) !== JSON.stringify(features.map(f => f.name)) ||
    JSON.stringify(model.classes) !== JSON.stringify(['Kecimen', 'Besni']) ||
    !Array.isArray(model.trees) ||
    model.trees.length < 1 ||
    model.trees.length > 300
  ) {
    throw new Error('Invalid model schema.');
  }
  for (const tree of model.trees) {
    const n = tree.left?.length;
    if (
      !Number.isInteger(n) ||
      n < 1 ||
      n > 2000 ||
      !['left', 'right', 'feature', 'threshold', 'pBesni'].every(
        key => Array.isArray(tree[key]) && tree[key].length === n,
      )
    ) {
      throw new Error('Invalid tree arrays.');
    }
    const visited = new Set();
    function visit(i) {
      if (!Number.isInteger(i) || i < 0 || i >= n || visited.has(i)) {
        throw new Error('Invalid/cyclic tree.');
      }
      visited.add(i);
      if (
        !Number.isFinite(tree.pBesni[i]) ||
        tree.pBesni[i] < 0 ||
        tree.pBesni[i] > 1 ||
        !Number.isFinite(tree.threshold[i])
      ) {
        throw new Error('Invalid tree value.');
      }
      if (tree.left[i] === -1 && tree.right[i] === -1) return;
      if (
        !Number.isInteger(tree.feature[i]) ||
        tree.feature[i] < 0 ||
        tree.feature[i] >= features.length
      ) {
        throw new Error('Invalid tree feature.');
      }
      visit(tree.left[i]);
      visit(tree.right[i]);
    }
    visit(0);
    if (visited.size !== n) throw new Error('Unreachable tree node.');
  }
  return model;
}

export function checkOodWarnings(row, devBounds) {
  if (!devBounds?.features) return [];
  const warnings = [];
  for (const f of features) {
    const b = devBounds.features[f.name];
    const value = row[f.name];
    if (!b || !Number.isFinite(value)) continue;
    if (value < b.min) {
      warnings.push({
        feature: f.name,
        label: f.label,
        value,
        severity: 'outside_observed_range',
        bound: 'min',
        limit: b.min,
        message: `${f.name} = ${value} nhỏ hơn giá trị nhỏ nhất quan sát trên tập phát triển (${b.min}).`,
      });
    } else if (value > b.max) {
      warnings.push({
        feature: f.name,
        label: f.label,
        value,
        severity: 'outside_observed_range',
        bound: 'max',
        limit: b.max,
        message: `${f.name} = ${value} lớn hơn giá trị lớn nhất quan sát trên tập phát triển (${b.max}).`,
      });
    } else if (value < b.tukey_low || value > b.tukey_high) {
      warnings.push({
        feature: f.name,
        label: f.label,
        value,
        severity: 'iqr_extreme',
        bound: value < b.tukey_low ? 'tukey_low' : 'tukey_high',
        limit: value < b.tukey_low ? b.tukey_low : b.tukey_high,
        message: `${f.name} = ${value} nằm ngoài hàng rào Tukey IQR [${b.tukey_low.toFixed(3)}, ${b.tukey_high.toFixed(3)}] của tập phát triển.`,
      });
    }
  }
  return warnings;
}

export function predictRows(model, rows, devBounds = null) {
  return rows.map((row, rowIndex) => {
    // scikit-learn casts tree inputs to float32 before comparing full-precision thresholds.
    const x = model.features.map(name => Math.fround(row[name]));
    let pBesni = 0;
    for (const tree of model.trees) {
      let i = 0;
      while (tree.left[i] !== -1) {
        i = x[tree.feature[i]] <= tree.threshold[i] ? tree.left[i] : tree.right[i];
      }
      pBesni += tree.pBesni[i];
    }
    pBesni = Math.min(1, Math.max(0, pBesni / model.trees.length));
    const entry = {
      rowIndex,
      label: pBesni >= model.threshold ? 'Besni' : 'Kecimen',
      probabilities: { Kecimen: 1 - pBesni, Besni: pBesni },
    };
    if (devBounds) {
      entry.oodWarnings = checkOodWarnings(row, devBounds);
    }
    return entry;
  });
}

export function explainRow(model, row) {
  if (model.trees.length !== 1) return null;
  const tree = model.trees[0];
  const x = model.features.map(name => Math.fround(row[name]));
  const path = [];
  let node = 0;
  while (tree.left[node] !== -1) {
    const featureIndex = tree.feature[node];
    const goLeft = x[featureIndex] <= tree.threshold[node];
    path.push({
      feature: model.features[featureIndex],
      value: x[featureIndex],
      operator: goLeft ? '≤' : '>',
      threshold: tree.threshold[node],
    });
    node = goLeft ? tree.left[node] : tree.right[node];
  }
  return path;
}

export function loadModel(directory = modelsDir) {
  try {
    const bytes = fs.readFileSync(`${directory}/serving.json`);
    const sha = crypto.createHash('sha256').update(bytes).digest('hex');
    const lock = JSON.parse(fs.readFileSync(`${directory}/selection_lock.json`, 'utf8'));
    const metadata = JSON.parse(fs.readFileSync(`${directory}/metadata.json`, 'utf8'));
    if (sha !== lock.serving_sha256 || sha !== metadata.modelSha256) {
      throw new Error('Model checksum mismatch.');
    }
    let devBounds = null;
    const boundsPath = `${directory}/dev_feature_bounds.json`;
    if (fs.existsSync(boundsPath)) {
      const bBytes = fs.readFileSync(boundsPath);
      const bSha = crypto.createHash('sha256').update(bBytes).digest('hex');
      if (lock.dev_feature_bounds_sha256 && bSha !== lock.dev_feature_bounds_sha256) {
        throw new Error('Development feature bounds checksum mismatch.');
      }
      devBounds = JSON.parse(bBytes);
    }
    const artifact = validateArtifact(JSON.parse(bytes));
    return { ready: true, artifact, metadata, devBounds };
  } catch (error) {
    return { ready: false, error: error.message };
  }
}
