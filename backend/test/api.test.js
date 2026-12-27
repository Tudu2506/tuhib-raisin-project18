import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { createApp } from '../src/app.js';
import { loadModel } from '../src/model.js';

const demoProv = JSON.parse(
  fs.readFileSync(new URL('../../data/demo_samples_provenance.json', import.meta.url), 'utf8'),
);
const techCases = JSON.parse(
  fs.readFileSync(new URL('../../data/technical_test_cases.json', import.meta.url), 'utf8'),
);

async function withServer(app, fn) {
  const server = app.listen(0, '127.0.0.1');
  await new Promise(resolve => server.once('listening', resolve));
  const { port } = server.address();
  try {
    await fn(`http://127.0.0.1:${port}`);
  } finally {
    server.close();
  }
}

test('health and model endpoints expose Tuhib ready state', async () => {
  const app = createApp();
  await withServer(app, async base => {
    const h = await fetch(`${base}/api/health`).then(r => r.json());
    assert.equal(h.status, 'ok');
    assert.equal(h.app, 'Tuhib');
    assert.equal(h.modelReady, true);

    const m = await fetch(`${base}/api/model`).then(r => r.json());
    assert.equal(m.status, 'ready');
    assert.equal(m.features.length, 7);
    assert.ok(m.modelVersion.startsWith('tuhib-raisin-1-'));
  });
});

test('POST /api/raisin-classify predicts real UCI dev sample and includes tree explanation', async () => {
  const app = createApp();
  const sample = demoProv.form_samples[0].features;
  await withServer(app, async base => {
    const res = await fetch(`${base}/api/raisin-classify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rows: [sample] }),
    });
    assert.equal(res.status, 200);
    const body = await res.json();
    assert.equal(body.count, 1);
    assert.ok(['Kecimen', 'Besni'].includes(body.predictions[0].label));
    assert.ok(Array.isArray(body.predictions[0].explanation));
    assert.ok(Array.isArray(body.predictions[0].oodWarnings));
  });
});

test('POST /api/raisin-classify rejects invalid geometry and range with HTTP 422', async () => {
  const app = createApp();
  const invalids = techCases.cases.filter(c => c.expected_http === 422);
  await withServer(app, async base => {
    for (const c of invalids) {
      const res = await fetch(`${base}/api/raisin-classify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rows: [c.features] }),
      });
      assert.equal(res.status, 422, c.test_id);
      const body = await res.json();
      assert.equal(body.code, 'INVALID_INPUT');
      assert.ok(body.errors.length >= 1);
    }
  });
});

test('POST /api/raisin-classify returns OOD warnings on out-of-range valid geometry sample', async () => {
  const app = createApp();
  const oodCase = techCases.cases.find(c => c.test_id === 'tech_ood_range_warning');
  await withServer(app, async base => {
    const res = await fetch(`${base}/api/raisin-classify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rows: [oodCase.features] }),
    });
    assert.equal(res.status, 200);
    const body = await res.json();
    assert.ok(body.predictions[0].oodWarnings.length >= 1);
  });
});

test('API handles wrong content-type (415), invalid JSON (400), unknown API (404), and unavailable model (503)', async () => {
  const normal = createApp();
  await withServer(normal, async base => {
    const r415 = await fetch(`${base}/api/raisin-classify`, { method: 'POST', body: '{}' });
    assert.equal(r415.status, 415);

    const r400 = await fetch(`${base}/api/raisin-classify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: '{bad json',
    });
    assert.equal(r400.status, 400);

    const r404 = await fetch(`${base}/api/does-not-exist`);
    assert.equal(r404.status, 404);
  });

  const unavailable = createApp({ modelState: loadModel('C:/missing-model-dir') });
  const sample = demoProv.form_samples[0].features;
  await withServer(unavailable, async base => {
    const r503 = await fetch(`${base}/api/raisin-classify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rows: [sample] }),
    });
    assert.equal(r503.status, 503);
  });
});

test('API exposes CORS headers and responds 204 to OPTIONS preflight', async () => {
  const app = createApp();
  await withServer(app, async base => {
    const getRes = await fetch(`${base}/api/health`);
    assert.equal(getRes.status, 200);
    assert.equal(getRes.headers.get('access-control-allow-origin'), '*');

    const optRes = await fetch(`${base}/api/raisin-classify`, { method: 'OPTIONS' });
    assert.equal(optRes.status, 204);
    assert.equal(optRes.headers.get('access-control-allow-origin'), '*');
    assert.ok(optRes.headers.get('access-control-allow-methods')?.includes('POST'));
  });
});
