import { spawn } from 'node:child_process';
import net from 'node:net';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const serverEntry = path.join(root, 'backend', 'src', 'server.js');
const host = process.env.HOST || '127.0.0.1';
const requestedPort = Number(process.env.PORT || 4000);
const noBrowser = process.env.NO_BROWSER === '1';

function checkPortFree(port) {
  return new Promise(resolve => {
    const server = net.createServer();
    server.once('error', () => resolve(false));
    server.once('listening', () => {
      server.close(() => resolve(true));
    });
    server.listen(port, host);
  });
}

async function findFreePort(startPort) {
  for (let p = startPort; p < startPort + 50; p += 1) {
    if (await checkPortFree(p)) return p;
  }
  throw new Error(`Không tìm được cổng trống từ ${startPort} đến ${startPort + 49}.`);
}

function openBrowser(url) {
  const opener = spawn('cmd.exe', ['/c', 'start', '', url], {
    detached: true,
    stdio: 'ignore',
  });
  opener.unref();
}

async function pollAndOpen(url) {
  for (let i = 0; i < 40; i += 1) {
    try {
      const res = await fetch(`${url}/api/health`);
      if (res.ok) {
        const data = await res.json();
        if (data?.app === 'Tuhib') {
          openBrowser(url);
          return;
        }
      }
    } catch {
      // Server still starting
    }
    await new Promise(resolve => setTimeout(resolve, 250));
  }
  console.warn(`[Tuhib] Khong xac minh duoc /api/health tai ${url} sau 10 giay; vui long mo trinh duyet thu cong.`);
}

const port = await findFreePort(requestedPort);
if (port !== requestedPort) {
  console.log(`[Tuhib] Cong ${requestedPort} dang ban. Tu dong chuyen sang cong ${port}.`);
}
const url = `http://${host}:${port}`;

console.log('');
console.log('========================================================');
console.log('  TUHIB - Phan loai giong nho kho (Project 18)');
console.log(`  URL: ${url}`);
console.log('  Nhan Ctrl+C de dung may chu.');
console.log('========================================================');
console.log('');

const child = spawn(process.execPath, [serverEntry], {
  cwd: root,
  env: { ...process.env, HOST: host, PORT: String(port) },
  stdio: 'inherit',
});

const forwardSignal = signal => {
  if (!child.killed) child.kill(signal);
};
process.on('SIGINT', () => forwardSignal('SIGINT'));
process.on('SIGTERM', () => forwardSignal('SIGTERM'));

if (!noBrowser) {
  pollAndOpen(url);
}

child.on('exit', code => {
  process.exit(code ?? 0);
});
