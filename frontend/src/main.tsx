import { StrictMode, useEffect, useState } from 'react';
import { createRoot } from 'react-dom/client';
import { ApiFailure, requestJson } from './api';
import type { Row } from './csv';
import type { ModelInfo, PredictionResult } from './types';
import { OverviewView } from './components/OverviewView';
import { ClassifyView } from './components/ClassifyView';
import { EvaluationView } from './components/EvaluationView';
import { CardsView } from './components/CardsView';
import './styles.css';

type PageKey = 'overview' | 'classify' | 'evaluation' | 'cards';

const navItems: { key: PageKey; index: string; label: string; desc: string }[] = [
  { key: 'overview', index: '01', label: 'Tổng quan & Phạm vi', desc: 'Bài toán & 7 đặc trưng' },
  { key: 'classify', index: '02', label: 'Phân loại', desc: '1 mẫu & Lô CSV' },
  { key: 'evaluation', index: '03', label: 'Đánh giá & Thí nghiệm', desc: 'E01–E04 & Test' },
  { key: 'cards', index: '04', label: 'Hồ sơ Dữ liệu & Mô hình', desc: 'Data/Model Card & Parity' },
];

function App() {
  const [page, setPage] = useState<PageKey>('overview');
  const [model, setModel] = useState<ModelInfo | null>(null);
  const [connection, setConnection] = useState('Đang kết nối API…');
  const [connecting, setConnecting] = useState(true);
  const [attempt, setAttempt] = useState(0);

  // Shared classify state preserved across navigation and reconnects
  const [values, setValues] = useState<Record<string, string>>({});
  const [rows, setRows] = useState<Row[]>([]);
  const [fileName, setFileName] = useState('');
  const [result, setResult] = useState<PredictionResult | null>(null);
  const [message, setMessage] = useState('');
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    window.scrollTo({ top: 0 });
  }, [page]);

  useEffect(() => {
    const controller = new AbortController();
    setConnecting(true);
    setModel(null);
    setConnection('Đang kết nối API…');
    requestJson<ModelInfo>('/api/model', {
      signal: AbortSignal.any([controller.signal, AbortSignal.timeout(10000)]),
    })
      .then(data => {
        setModel(data);
        setConnection(data.status === 'ready' ? 'API kết nối · Mô hình sẵn sàng' : 'API kết nối · Mô hình chưa sẵn sàng');
      })
      .catch(() => {
        if (!controller.signal.aborted) setConnection('Không kết nối được API');
      })
      .finally(() => {
        if (!controller.signal.aborted) setConnecting(false);
      });
    return () => controller.abort();
  }, [attempt]);

  async function classify(input: Row[]) {
    if (model?.status !== 'ready' || busy) return;
    setResult(null);
    setBusy(true);
    setMessage('Đang gửi yêu cầu đến POST /api/raisin-classify…');
    try {
      const body = await requestJson<PredictionResult>('/api/raisin-classify', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ rows: input }),
        signal: AbortSignal.timeout(15000),
      });
      setResult(body);
      const oodCount = body.predictions.filter(p => (p.oodWarnings?.length ?? 0) > 0).length;
      setMessage(
        oodCount > 0
          ? `Đã phân loại ${body.count} mẫu (${oodCount} mẫu có cảnh báo ngoài miền OOD).`
          : `Đã phân loại ${body.count} mẫu thành công.`,
      );
    } catch (error) {
      if (error instanceof ApiFailure) {
        const extra = error.details.length ? `\n• ${error.details.join('\n• ')}` : '';
        setMessage(`${error.message} (HTTP ${error.status})${extra}`);
        if (error.status >= 500) {
          setModel(null);
          setConnection('Mô hình hoặc kết nối chưa sẵn sàng');
        }
      } else {
        setMessage('Không gửi được dữ liệu. Kiểm tra backend và thử kết nối lại.');
        setModel(null);
        setConnection('Không kết nối được API');
      }
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="shell">
      <aside className="sidebar" aria-label="Điều hướng Tuhib">
        <button className="brand" onClick={() => setPage('overview')}>
          <span className="brand-mark" aria-hidden="true">TH</span>
          <span className="brand-text">
            <strong>Tuhib</strong>
            <small>Project 18 · UCI Raisin</small>
          </span>
        </button>

        <nav className="side-nav">
          {navItems.map(item => (
            <button
              key={item.key}
              className={`side-link ${page === item.key ? 'active' : ''}`}
              aria-current={page === item.key ? 'page' : undefined}
              onClick={() => setPage(item.key)}
            >
              <span className="side-index">{item.index}</span>
              <span className="side-label">
                <strong>{item.label}</strong>
                <small>{item.desc}</small>
              </span>
            </button>
          ))}
        </nav>

        <div className="side-footer">
          <div className={`conn-pill ${model?.status === 'ready' ? 'conn-ready' : 'conn-off'}`}>
            <i />
            <span>{connection}</span>
          </div>
          {model?.modelVersion && (
            <div className="side-version mono">{model.modelVersion}</div>
          )}
          {model?.status !== 'ready' && (
            <button
              className="btn btn-retry"
              disabled={connecting || busy}
              onClick={() => setAttempt(a => a + 1)}
            >
              {connecting ? 'Đang thử lại…' : 'Kết nối lại'}
            </button>
          )}
          <div className="side-credit">Đỗ Ngọc Tú · Trần Đức Hiệp<br />Lớp 124241 · CC BY 4.0</div>
        </div>
      </aside>

      <main className="workspace">
        {model?.status !== 'ready' && (
          <div className="conn-alert" role="status">
            <span>
              {connection}. {connecting ? 'Vui lòng chờ.' : 'Dữ liệu bạn đang nhập trên form/CSV được giữ nguyên.'}
            </span>
            <button className="btn btn-outline btn-sm" disabled={connecting || busy} onClick={() => setAttempt(a => a + 1)}>
              Kết nối lại
            </button>
          </div>
        )}

        {page === 'overview' && <OverviewView model={model} onNavigate={setPage} />}
        {page === 'classify' && (
          <ClassifyView
            model={model}
            values={values}
            setValues={setValues}
            rows={rows}
            setRows={setRows}
            fileName={fileName}
            setFileName={setFileName}
            result={result}
            setResult={setResult}
            message={message}
            setMessage={setMessage}
            busy={busy}
            onClassify={classify}
          />
        )}
        {page === 'evaluation' && <EvaluationView model={model} />}
        {page === 'cards' && <CardsView model={model} />}

        <footer className="app-footer">
          <span>Tuhib · Project 18 · Học máy cơ bản</span>
          <span>UCI Raisin ID 850 · CC BY 4.0</span>
          <span>React + TypeScript · Node.js + Express</span>
        </footer>
      </main>
    </div>
  );
}

createRoot(document.getElementById('root')!).render(
  <StrictMode>
    <App />
  </StrictMode>,
);
