import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { performance } from 'node:perf_hooks';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const demoProv = JSON.parse(fs.readFileSync(path.join(root, 'data/demo_samples_provenance.json'), 'utf8'));
const sample = demoProv.form_samples[0]; // real UCI development row r0239 (Excel row 240)
const port = 3199;
const base = `http://127.0.0.1:${port}`;

async function waitForHealth(timeoutMs = 10000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const r = await fetch(`${base}/api/health`);
      if (r.ok) return;
    } catch {}
    await new Promise(r => setTimeout(r, 150));
  }
  throw new Error('Timed out waiting for Tuhib API server.');
}

function nearestRankPercentile(sorted, p) {
  const idx = Math.min(sorted.length - 1, Math.max(0, Math.ceil((p / 100) * sorted.length) - 1));
  return sorted[idx];
}

const server = spawn(process.execPath, [path.join(root, 'backend/src/server.js')], {
  env: { ...process.env, PORT: String(port), HOST: '127.0.0.1' },
  stdio: ['ignore', 'pipe', 'pipe'],
});

try {
  await waitForHealth();
  const metadata = await (await fetch(`${base}/api/model`)).json();
  if (metadata.status !== 'ready') throw new Error('Model is not ready for benchmarking.');

  const report = {
    measured_at_utc: new Date().toISOString(),
    app: 'Tuhib',
    modelVersion: metadata.modelVersion,
    platform: process.platform,
    architecture: process.arch,
    cpu: os.cpus()[0]?.model?.trim() ?? 'unknown',
    node: process.version,
    sample_source: {
      row_id: sample.row_id,
      excel_row: sample.excel_row,
      split: sample.split,
      true_class: sample.true_class,
    },
    method:
      'Sequential local HTTP roundtrip against backend/src/server.js; 3 warmups then 30 measured requests per batch size; nearest-rank p50/p95; real UCI development row repeated purely for latency measurement (not accuracy evaluation).',
    results: [],
  };

  for (const n of [1, 1000]) {
    const body = JSON.stringify({ rows: Array(n).fill(sample.features) });
    const times = [];
    for (let i = 0; i < 33; i++) {
      const start = performance.now();
      const response = await fetch(`${base}/api/raisin-classify`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body,
      });
      const result = await response.json();
      if (!response.ok || result.count !== n || result.modelVersion !== metadata.modelVersion) {
        throw new Error(`Benchmark request failed for batch_size=${n}: HTTP ${response.status}`);
      }
      if (i >= 3) times.push(performance.now() - start);
    }
    const sorted = [...times].sort((a, b) => a - b);
    report.results.push({
      batch_size: n,
      requests: times.length,
      min_ms: Number(sorted[0].toFixed(3)),
      median_ms: Number(nearestRankPercentile(sorted, 50).toFixed(3)),
      p95_ms: Number(nearestRankPercentile(sorted, 95).toFixed(3)),
      max_ms: Number(sorted.at(-1).toFixed(3)),
      times_ms: times.map(t => Number(t.toFixed(3))),
    });
  }

  fs.writeFileSync(
    path.join(root, 'reports/performance.json'),
    `${JSON.stringify(report, null, 2)}\n`.replace(/\n/g, '\r\n'),
  );
  console.log(JSON.stringify(report.results.map(({ times_ms, ...summary }) => summary), null, 2));
} finally {
  server.kill();
}
