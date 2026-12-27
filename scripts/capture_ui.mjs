import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { spawn } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const root = fileURLToPath(new URL('../', import.meta.url));
const shotsDir = path.join(root, 'reports', 'screenshots');
fs.mkdirSync(shotsDir, { recursive: true });

const edgeCandidates = [
  'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Microsoft\\Edge\\Application\\msedge.exe',
  'C:\\Program Files\\Google\\Chrome\\Application\\chrome.exe',
];
const browserExe = edgeCandidates.find(p => fs.existsSync(p));
if (!browserExe) throw new Error('No Edge/Chrome binary found for real screenshot capture.');

const demoProv = JSON.parse(fs.readFileSync(path.join(root, 'data/demo_samples_provenance.json'), 'utf8'));
const techCases = JSON.parse(fs.readFileSync(path.join(root, 'data/technical_test_cases.json'), 'utf8'));
const sampleCsvPath = path.join(root, 'frontend/public/sample_uci_dev.csv');

async function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

async function waitForHttp(url, timeoutMs = 15000) {
  const start = Date.now();
  while (Date.now() - start < timeoutMs) {
    try {
      const res = await fetch(url);
      if (res.ok) return res;
    } catch {}
    await sleep(200);
  }
  throw new Error(`Timed out waiting for ${url}`);
}

class CDPClient {
  constructor(wsUrl) {
    this.ws = new WebSocket(wsUrl);
    this.nextId = 1;
    this.pending = new Map();
    this.ws.addEventListener('message', ev => {
      const msg = JSON.parse(ev.data);
      if (msg.id && this.pending.has(msg.id)) {
        const { resolve, reject } = this.pending.get(msg.id);
        this.pending.delete(msg.id);
        if (msg.error) reject(new Error(msg.error.message));
        else resolve(msg.result);
      }
    });
  }
  async open() {
    if (this.ws.readyState === WebSocket.OPEN) return;
    await new Promise((res, rej) => {
      this.ws.addEventListener('open', res, { once: true });
      this.ws.addEventListener('error', rej, { once: true });
    });
  }
  send(method, params = {}) {
    const id = this.nextId++;
    return new Promise((resolve, reject) => {
      this.pending.set(id, { resolve, reject });
      this.ws.send(JSON.stringify({ id, method, params }));
    });
  }
  async eval(expr) {
    const res = await this.send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
    if (res.exceptionDetails) throw new Error(`Eval error: ${res.exceptionDetails.text}`);
    return res.result?.value;
  }
  async screenshot(filePath, fullPage = false) {
    const res = await this.send('Page.captureScreenshot', { format: 'png', captureBeyondViewport: fullPage });
    fs.writeFileSync(filePath, Buffer.from(res.data, 'base64'));
  }
  close() { this.ws.close(); }
}

const serverPort = 3188;
const debugPort = 9338;
const baseUrl = `http://127.0.0.1:${serverPort}`;
const userDataDir = fs.mkdtempSync(path.join(os.tmpdir(), 'tuhib-cdp-'));

const serverProc = spawn(process.execPath, [path.join(root, 'backend/src/server.js')], {
  env: { ...process.env, PORT: String(serverPort), HOST: '127.0.0.1' },
  stdio: ['ignore', 'pipe', 'pipe'],
});

let browserProc;
const verification = {
  checked_at_utc: new Date().toISOString(),
  app: 'Tuhib',
  browser_binary: browserExe,
  api_probes: {},
  screenshots: [],
  responsive_checks: {},
};

try {
  await waitForHttp(`${baseUrl}/api/health`);
  const health = await fetch(`${baseUrl}/api/health`).then(r => r.json());
  const modelMeta = await fetch(`${baseUrl}/api/model`).then(r => r.json());
  verification.api_probes.health = health;
  verification.api_probes.modelVersion = modelMeta.modelVersion;

  // Probe real UCI sample
  const s0 = demoProv.form_samples[0];
  const rSingle = await fetch(`${baseUrl}/api/raisin-classify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rows: [s0.features] }),
  }).then(r => r.json());
  verification.api_probes.single_real_dev_sample = {
    row_id: s0.row_id,
    excel_row: s0.excel_row,
    true_class: s0.true_class,
    predicted_label: rSingle.predictions[0].label,
    probabilities: rSingle.predictions[0].probabilities,
    ood_warning_count: rSingle.predictions[0].oodWarnings?.length ?? 0,
    explanation_steps: rSingle.predictions[0].explanation?.length ?? 0,
  };

  // Probe 10-row dev CSV
  const batchRows = demoProv.batch_csv_samples.map(s => s.features);
  const rBatch = await fetch(`${baseUrl}/api/raisin-classify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rows: batchRows }),
  }).then(r => r.json());
  verification.api_probes.batch_10_dev_csv = {
    count: rBatch.count,
    correct_on_dev_subset: rBatch.predictions.filter((p, i) => p.label === demoProv.batch_csv_samples[i].true_class).length,
    labels: rBatch.predictions.map(p => p.label),
  };

  // Probe technical error & OOD cases
  const oodCase = techCases.cases.find(c => c.test_id === 'tech_ood_range_warning');
  const rOod = await fetch(`${baseUrl}/api/raisin-classify`, {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ rows: [oodCase.features] }),
  }).then(r => r.json());
  verification.api_probes.ood_case = {
    test_id: oodCase.test_id,
    warning_count: rOod.predictions[0].oodWarnings?.length ?? 0,
    flagged_features: (rOod.predictions[0].oodWarnings ?? []).map(w => w.feature),
  };

  const invalidStatuses = {};
  for (const tc of techCases.cases.filter(c => c.expected_http === 422)) {
    const resp = await fetch(`${baseUrl}/api/raisin-classify`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ rows: [tc.features] }),
    });
    invalidStatuses[tc.test_id] = resp.status;
  }
  verification.api_probes.invalid_422_cases = invalidStatuses;

  // Launch headless browser
  browserProc = spawn(browserExe, [
    '--headless=new',
    `--remote-debugging-port=${debugPort}`,
    '--no-first-run',
    '--no-default-browser-check',
    '--disable-gpu',
    '--no-sandbox',
    `--user-data-dir=${userDataDir}`,
    'about:blank',
  ], { stdio: 'ignore' });

  const targetsRes = await waitForHttp(`http://127.0.0.1:${debugPort}/json/list`);
  const targets = await targetsRes.json();
  const pageTarget = targets.find(t => t.type === 'page') ?? targets[0];
  const cdp = new CDPClient(pageTarget.webSocketDebuggerUrl);
  await cdp.open();
  await cdp.send('Page.enable');
  await cdp.send('Runtime.enable');
  await cdp.send('DOM.enable');
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 1440, height: 920, deviceScaleFactor: 1, mobile: false });

  await cdp.send('Page.navigate', { url: baseUrl });
  await sleep(1500);
  await cdp.eval(`new Promise(r => { const t = setInterval(() => { if (document.querySelector('.kpi-value')?.textContent?.includes('%')) { clearInterval(t); r(true); } }, 100); setTimeout(() => { clearInterval(t); r(false); }, 6000); })`);

  // 1. Overview screenshot
  await cdp.screenshot(path.join(shotsDir, 'overview.png'), false);
  verification.screenshots.push('reports/screenshots/overview.png');
  verification.responsive_checks.desktop_overview_no_overflow = await cdp.eval('document.documentElement.scrollWidth <= document.documentElement.clientWidth');

  // 2. Classify - Single real UCI sample
  await cdp.eval(`document.querySelectorAll('.side-link')[1].click()`);
  await sleep(400);
  await cdp.eval(`document.querySelector('.sample-bar .chip')?.click()`);
  await sleep(300);
  await cdp.eval(`document.querySelector('.measure-form .btn-primary')?.click()`);
  await sleep(800);
  await cdp.screenshot(path.join(shotsDir, 'classify-single.png'), false);
  verification.screenshots.push('reports/screenshots/classify-single.png');

  // 3. Classify - CSV batch (upload real sample_uci_dev.csv via DOM.setFileInputFiles)
  await cdp.eval(`document.querySelectorAll('.segmented button')[1].click()`);
  await sleep(400);
  const docNode = await cdp.send('DOM.getDocument');
  const fileInput = await cdp.send('DOM.querySelector', { nodeId: docNode.root.nodeId, selector: 'input[type="file"]' });
  await cdp.send('DOM.setFileInputFiles', { nodeId: fileInput.nodeId, files: [sampleCsvPath] });
  await sleep(700);
  await cdp.eval(`document.querySelector('.split-left .btn-primary')?.click()`);
  await sleep(900);
  await cdp.screenshot(path.join(shotsDir, 'classify-csv.png'), false);
  verification.screenshots.push('reports/screenshots/classify-csv.png');

  // 4. Evaluation dashboard
  await cdp.eval(`document.querySelectorAll('.side-link')[2].click()`);
  await sleep(700);
  await cdp.screenshot(path.join(shotsDir, 'evaluation.png'), false);
  verification.screenshots.push('reports/screenshots/evaluation.png');

  // 5. Evaluation E02 tab
  await cdp.eval(`document.querySelectorAll('.tab-btn')[2].click()`);
  await sleep(700);
  await cdp.screenshot(path.join(shotsDir, 'evaluation-e02.png'), false);
  verification.screenshots.push('reports/screenshots/evaluation-e02.png');

  // 6. Data & Model Cards
  await cdp.eval(`document.querySelectorAll('.side-link')[3].click()`);
  await sleep(500);
  await cdp.screenshot(path.join(shotsDir, 'cards.png'), false);
  verification.screenshots.push('reports/screenshots/cards.png');

  // 7. Mobile responsive (375x812)
  await cdp.send('Emulation.setDeviceMetricsOverride', { width: 375, height: 812, deviceScaleFactor: 2, mobile: true });
  await cdp.eval(`document.querySelectorAll('.side-link')[0].click()`);
  await sleep(500);
  verification.responsive_checks.mobile_overview_no_overflow = await cdp.eval('document.documentElement.scrollWidth <= document.documentElement.clientWidth');
  await cdp.screenshot(path.join(shotsDir, 'mobile.png'), false);
  verification.screenshots.push('reports/screenshots/mobile.png');

  cdp.close();
  fs.writeFileSync(path.join(root, 'reports/verification.json'), `${JSON.stringify(verification, null, 2)}\n`.replace(/\n/g, '\r\n'));
  console.log(JSON.stringify(verification, null, 2));
} finally {
  if (browserProc) browserProc.kill();
  serverProc.kill();
  try { fs.rmSync(userDataDir, { recursive: true, force: true }); } catch {}
}
