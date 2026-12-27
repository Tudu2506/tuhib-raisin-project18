import { useState } from 'react';
import { CsvValidationError, parseCsv, type CsvRowIssue, type Row } from '../csv';
import { histogram } from '../histogram';
import { predictionCsv } from '../predictionCsv';
import type { DemoSample, ModelInfo, PredictionResult, TechnicalCase } from '../types';

const sizeKeys = new Set(['Area', 'MajorAxisLength', 'MinorAxisLength', 'ConvexArea', 'Perimeter']);
const percent = (v: number) => `${(100 * v).toFixed(2)}%`;

export function ClassifyView({
  model,
  values,
  setValues,
  rows,
  setRows,
  fileName,
  setFileName,
  result,
  setResult,
  message,
  setMessage,
  busy,
  onClassify,
}: {
  model: ModelInfo | null;
  values: Record<string, string>;
  setValues: (next: Record<string, string>) => void;
  rows: Row[];
  setRows: (next: Row[]) => void;
  fileName: string;
  setFileName: (name: string) => void;
  result: PredictionResult | null;
  setResult: (next: PredictionResult | null) => void;
  message: string;
  setMessage: (msg: string) => void;
  busy: boolean;
  onClassify: (input: Row[]) => Promise<void>;
}) {
  const [mode, setMode] = useState<'single' | 'csv'>('single');
  const [activeProvenance, setActiveProvenance] = useState<DemoSample | null>(null);
  const [activeTechCase, setActiveTechCase] = useState<TechnicalCase | null>(null);
  const [csvIssues, setCsvIssues] = useState<CsvRowIssue[]>([]);
  const [apiErrorDetails, setApiErrorDetails] = useState<string[]>([]);
  const [selectedFeature, setSelectedFeature] = useState('Area');
  const [page, setPage] = useState(0);

  const features = model?.features ?? [];
  const sizeFeatures = features.filter(f => sizeKeys.has(f.name));
  const shapeFeatures = features.filter(f => !sizeKeys.has(f.name));

  function applyDemoSample(sample: DemoSample) {
    setResult(null);
    setApiErrorDetails([]);
    setActiveTechCase(null);
    setActiveProvenance(sample);
    setValues(Object.fromEntries(Object.entries(sample.features).map(([k, v]) => [k, String(v)])));
    setMessage(
      `Đã nạp mẫu thật UCI từ tập phát triển: ${sample.row_id} (dòng Excel ${sample.excel_row}, nhãn nguồn: ${sample.true_class}).`,
    );
  }

  function applyTechCase(tc: TechnicalCase) {
    setResult(null);
    setApiErrorDetails([]);
    setActiveProvenance(null);
    setActiveTechCase(tc);
    setValues(Object.fromEntries(Object.entries(tc.features).map(([k, v]) => [k, String(v)])));
    setMessage(`[CA KIỂM THỬ KỸ THUẬT] ${tc.title} — tạo từ bản sao ${tc.source_row_id} (dòng Excel ${tc.source_excel_row}).`);
  }

  async function submitSingle(event: React.FormEvent) {
    event.preventDefault();
    setApiErrorDetails([]);
    const payload = Object.fromEntries(features.map(f => [f.name, Number(values[f.name])]));
    await onClassify([payload]);
  }

  async function handleCsvFile(file?: File) {
    setResult(null);
    setRows([]);
    setFileName('');
    setCsvIssues([]);
    setApiErrorDetails([]);
    setPage(0);
    if (!file) return;
    if (file.size > 1024 * 1024) {
      setMessage('Tệp CSV vượt giới hạn 1 MB.');
      return;
    }
    try {
      const parsed = parseCsv(await file.text());
      setRows(parsed);
      setFileName(file.name);
      setMessage(`Đã kiểm tra hợp lệ ${parsed.length} dòng từ "${file.name}". Bấm "Phân loại lô CSV" để gửi tới API.`);
    } catch (error) {
      if (error instanceof CsvValidationError) {
        setCsvIssues(error.issues);
        setMessage(error.message);
      } else {
        setMessage(error instanceof Error ? error.message : 'Không đọc được tệp CSV.');
      }
    }
  }

  function downloadCsvResult() {
    if (!result) return;
    const text = predictionCsv(result);
    const url = URL.createObjectURL(new Blob([text], { type: 'text/csv;charset=utf-8' }));
    const link = document.createElement('a');
    link.href = url;
    link.download = 'tuhib-raisin-predictions.csv';
    link.click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  }

  const bins = histogram(rows.map(r => r[selectedFeature]));
  const minVal = bins[0]?.lower ?? 0;
  const maxVal = bins.at(-1)?.upper ?? 0;
  const maxCount = Math.max(...bins.map(b => b.count), 1);

  const singlePred = result?.count === 1 ? result.predictions[0] : null;
  const kecCount = result ? result.predictions.filter(p => p.label === 'Kecimen').length : 0;
  const besCount = result ? result.predictions.filter(p => p.label === 'Besni').length : 0;
  const oodRowCount = result ? result.predictions.filter(p => (p.oodWarnings?.length ?? 0) > 0).length : 0;
  const start = page * 10;

  return (
    <div className="view-stack">
      <div className="view-header">
        <div>
          <span className="eyebrow">Bàn kiểm định trực tiếp</span>
          <h1>Phân loại nho khô</h1>
          <p className="muted">
            Nhập 7 số đo hoặc tải lô CSV chỉ gồm 7 đặc trưng. Kết quả cập nhật ngay ở khung bên phải.
          </p>
        </div>
        <div className="segmented" role="tablist" aria-label="Chọn chế độ nhập liệu">
          <button
            role="tab"
            aria-selected={mode === 'single'}
            className={mode === 'single' ? 'active' : ''}
            onClick={() => { setMode('single'); setResult(null); setMessage(''); setApiErrorDetails([]); }}
          >
            Một mẫu
          </button>
          <button
            role="tab"
            aria-selected={mode === 'csv'}
            className={mode === 'csv' ? 'active' : ''}
            onClick={() => { setMode('csv'); setResult(null); setMessage(''); setApiErrorDetails([]); }}
          >
            Lô CSV
          </button>
        </div>
      </div>

      <div className="split-pane">
        {/* LEFT COLUMN: INPUT */}
        <div className="split-left">
          {mode === 'single' ? (
            <section className="panel">
              <div className="panel-head">
                <div>
                  <h2>Nhập 7 số đo của một quả nho</h2>
                  <p className="muted">Đơn vị theo dữ liệu ảnh UCI gốc (pixel / pixel² / tỷ lệ).</p>
                </div>
              </div>

              {/* Real UCI development sample loaders */}
              {(model?.demoSamples?.length ?? 0) > 0 && (
                <div className="sample-bar">
                  <span className="sample-bar-title">Mẫu thật UCI (tập phát triển, có truy vết):</span>
                  <div className="chip-row">
                    {model!.demoSamples!.map(s => (
                      <button
                        key={s.sample_id}
                        type="button"
                        disabled={busy}
                        className={`chip ${activeProvenance?.sample_id === s.sample_id ? 'chip-active' : ''}`}
                        onClick={() => applyDemoSample(s)}
                      >
                        {s.row_id} · {s.true_class}
                      </button>
                    ))}
                  </div>
                </div>
              )}

              {activeProvenance && (
                <div className="provenance-box">
                  <strong>Truy vết mẫu thật:</strong>{' '}
                  <code>{activeProvenance.row_id}</code> ·{' '}
                  <code>Raisin_Dataset.xlsx</code> (sheet <code>{activeProvenance.sheet_name}</code>, dòng Excel{' '}
                  <strong>{activeProvenance.excel_row}</strong>) · tập <code>{activeProvenance.split}</code> · nhãn gốc:{' '}
                  <strong>{activeProvenance.true_class}</strong>.
                  <br />
                  <small>{activeProvenance.description}</small>
                </div>
              )}

              {activeTechCase && (
                <div className="tech-box">
                  <span className="badge badge-amber">CA KIỂM THỬ KỸ THUẬT</span>
                  <p>
                    <strong>{activeTechCase.title}</strong> — sửa trường <code>{activeTechCase.modified_field}</code> trên bản sao{' '}
                    <code>{activeTechCase.source_row_id}</code> (dòng Excel {activeTechCase.source_excel_row}). Kỳ vọng HTTP{' '}
                    <strong>{activeTechCase.expected_http}</strong>: {activeTechCase.expected_behavior}. Không dùng cho huấn luyện hoặc đánh giá.
                  </p>
                </div>
              )}

              <form onSubmit={submitSingle} noValidate className="measure-form">
                <fieldset className="field-group">
                  <legend>Nhóm 1 · Đặc trưng kích thước (5)</legend>
                  <div className="field-grid-2">
                    {sizeFeatures.map(f => (
                      <label key={f.name} htmlFor={`inp-${f.name}`} className="field">
                        <span className="field-top">
                          <strong>{f.label}</strong>
                          <small>{f.name} ({f.unit})</small>
                        </span>
                        <input
                          id={`inp-${f.name}`}
                          type="number"
                          step="any"
                          disabled={busy}
                          value={values[f.name] ?? ''}
                          placeholder={`${f.exclusiveMin ? '>' : '≥'} ${f.min}`}
                          onChange={e => {
                            setResult(null);
                            setValues({ ...values, [f.name]: e.target.value });
                          }}
                        />
                      </label>
                    ))}
                  </div>
                </fieldset>

                <fieldset className="field-group">
                  <legend>Nhóm 2 · Đặc trưng hình dạng (2)</legend>
                  <div className="field-grid-2">
                    {shapeFeatures.map(f => (
                      <label key={f.name} htmlFor={`inp-${f.name}`} className="field">
                        <span className="field-top">
                          <strong>{f.label}</strong>
                          <small>{f.name} ({f.unit})</small>
                        </span>
                        <input
                          id={`inp-${f.name}`}
                          type="number"
                          step="any"
                          disabled={busy}
                          value={values[f.name] ?? ''}
                          placeholder={`${f.exclusiveMin ? '>' : '≥'} ${f.min}, ≤ ${f.max}`}
                          onChange={e => {
                            setResult(null);
                            setValues({ ...values, [f.name]: e.target.value });
                          }}
                        />
                      </label>
                    ))}
                  </div>
                </fieldset>

                <div className="form-actions">
                  <button className="btn btn-primary" disabled={busy || model?.status !== 'ready'}>
                    {busy ? 'Đang suy luận…' : 'Phân loại mẫu này'}
                  </button>
                  <button
                    type="button"
                    className="btn btn-outline"
                    disabled={busy}
                    onClick={() => {
                      setValues({});
                      setResult(null);
                      setActiveProvenance(null);
                      setActiveTechCase(null);
                      setMessage('');
                      setApiErrorDetails([]);
                    }}
                  >
                    Xóa form
                  </button>
                </div>
              </form>

              {(model?.technicalCases?.length ?? 0) > 0 && (
                <details className="tech-details">
                  <summary>Ca kiểm thử kỹ thuật (lỗi đầu vào &amp; ngoài miền OOD)</summary>
                  <p className="muted">
                    Các bản sao đã chỉnh sửa có chủ đích để kiểm chứng validation API (422) và cảnh báo OOD (200). Tách biệt hoàn toàn khỏi demo dự đoán thông thường.
                  </p>
                  <div className="chip-row">
                    {model!.technicalCases!.map(tc => (
                      <button
                        key={tc.test_id}
                        type="button"
                        className={`chip chip-tech ${activeTechCase?.test_id === tc.test_id ? 'chip-active-amber' : ''}`}
                        onClick={() => applyTechCase(tc)}
                      >
                        [{tc.expected_http}] {tc.title}
                      </button>
                    ))}
                  </div>
                </details>
              )}
            </section>
          ) : (
            <section className="panel">
              <div className="panel-head">
                <div>
                  <h2>Tải lô CSV (tối đa 1.000 dòng / 1 MB)</h2>
                  <p className="muted">Đúng 7 cột đặc trưng, không kèm <code>Class</code> hay <code>row_id</code>.</p>
                </div>
                <a className="btn btn-outline btn-sm" href="/sample_uci_dev.csv" download>
                  Tải CSV mẫu UCI (10 dòng dev)
                </a>
              </div>

              <label className="dropzone">
                <strong>Chọn tệp CSV để kiểm tra &amp; dự đoán</strong>
                <span>Hệ thống kiểm tra toàn bộ dòng và ràng buộc hình học trước khi gửi API.</span>
                <input
                  type="file"
                  accept=".csv,text/csv"
                  disabled={busy}
                  onChange={e => {
                    void handleCsvFile(e.target.files?.[0]);
                    e.target.value = '';
                  }}
                />
              </label>

              {csvIssues.length > 0 && (
                <div className="error-box" role="alert">
                  <strong>Chi tiết lỗi CSV ({csvIssues.length} lỗi):</strong>
                  <ul>
                    {csvIssues.slice(0, 8).map((iss, idx) => (
                      <li key={idx}>
                        Dòng <strong>{iss.row}</strong>, cột <code>{iss.column}</code>: {iss.reason}
                      </li>
                    ))}
                  </ul>
                </div>
              )}

              {rows.length > 0 && (
                <>
                  <div className="inline-meta">
                    <span className="badge badge-teal">{fileName}</span>
                    <span>{rows.length} dòng hợp lệ về định dạng</span>
                  </div>
                  <div className="table-wrap">
                    <table>
                      <caption>Xem trước tối đa 5 dòng đầu</caption>
                      <thead>
                        <tr>
                          <th>#</th>
                          {features.map(f => <th key={f.name}>{f.name}</th>)}
                        </tr>
                      </thead>
                      <tbody>
                        {rows.slice(0, 5).map((r, i) => (
                          <tr key={i}>
                            <td>{i + 1}</td>
                            {features.map(f => <td key={f.name} className="mono">{r[f.name]}</td>)}
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  <div className="hist-card">
                    <div className="panel-head">
                      <h3>Phân bố đặc trưng trong tệp vừa tải</h3>
                      <select
                        aria-label="Chọn đặc trưng xem phân bố"
                        value={selectedFeature}
                        onChange={e => setSelectedFeature(e.target.value)}
                      >
                        {features.map(f => <option key={f.name} value={f.name}>{f.name}</option>)}
                      </select>
                    </div>
                    <div
                      className="histogram"
                      role="img"
                      aria-label={`Phân bố ${selectedFeature}: ${bins.map(b => b.count).join(', ')} mẫu`}
                    >
                      {bins.map((b, i) => (
                        <div className="bin" key={i} title={`[${b.lower.toFixed(2)}, ${b.upper.toFixed(2)}]: ${b.count} mẫu`}>
                          <span className="bin-count">{b.count}</span>
                          <div className="bin-bar" style={{ height: `${(b.count / maxCount) * 96}px` }} />
                          <span className="bin-label">
                            {Math.abs(b.lower) >= 1e5 ? b.lower.toExponential(1) : b.lower.toFixed(2)}
                          </span>
                        </div>
                      ))}
                    </div>
                    <p className="muted">
                      {minVal === maxVal
                        ? `Tất cả ${rows.length} dòng có cùng giá trị ${minVal}.`
                        : `${bins.length} khoảng từ ${minVal.toFixed(2)} đến ${maxVal.toFixed(2)}. Chỉ mô tả tệp vừa tải.`}
                    </p>
                  </div>

                  <div className="form-actions">
                    <button
                      className="btn btn-primary"
                      disabled={busy || model?.status !== 'ready'}
                      onClick={() => void onClassify(rows)}
                    >
                      {busy ? 'Đang suy luận…' : `Phân loại lô CSV (${rows.length} mẫu)`}
                    </button>
                  </div>
                </>
              )}
            </section>
          )}
        </div>

        {/* RIGHT COLUMN: STICKY LIVE RESULTS */}
        <aside className="split-right" aria-label="Kết quả suy luận trực tiếp">
          <section className="panel result-panel">
            <div className="panel-head">
              <div>
                <span className="eyebrow">Đầu ra mô hình</span>
                <h2>{result ? `Kết quả · ${result.count} mẫu` : 'Chờ dữ liệu đầu vào'}</h2>
              </div>
              {result && (
                <button className="btn btn-outline btn-sm" onClick={downloadCsvResult}>
                  Tải CSV kết quả
                </button>
              )}
            </div>

            {message && (
              <div className={`status-banner ${result ? 'banner-ok' : csvIssues.length || message.includes('lỗi') || message.includes('chưa hợp lệ') || message.includes('Không') ? 'banner-warn' : 'banner-info'}`} role="status" aria-live="polite">
                {message}
              </div>
            )}

            {apiErrorDetails.length > 0 && (
              <ul className="error-list">
                {apiErrorDetails.map((err, i) => <li key={i}>{err}</li>)}
              </ul>
            )}

            {!result && (
              <div className="empty-state">
                <p>
                  Chọn một mẫu thật UCI ở cột trái (hoặc tải tệp CSV) rồi bấm <strong>Phân loại</strong> để xem:
                </p>
                <ul className="clean-list">
                  <li>Nhãn dự đoán &amp; xác suất hai lớp</li>
                  <li>Cảnh báo ngoài miền quan sát (OOD)</li>
                  <li>Đường đi chi tiết trong cây quyết định</li>
                  <li>Tệp CSV kết quả kèm phiên bản mô hình</li>
                </ul>
              </div>
            )}

            {singlePred && (
              <div className="single-result">
                <div className={`verdict-box ${singlePred.label === 'Besni' ? 'verdict-besni' : 'verdict-kecimen'}`}>
                  <span>Giống dự đoán</span>
                  <strong>{singlePred.label}</strong>
                  <small className="mono">{result!.modelVersion}</small>
                </div>

                <div className="prob-stack">
                  {(['Kecimen', 'Besni'] as const).map(cls => (
                    <div key={cls} className="prob-row">
                      <div className="prob-meta">
                        <span>{cls}</span>
                        <strong className="mono">{percent(singlePred.probabilities[cls])}</strong>
                      </div>
                      <div className="prob-track">
                        <div
                          className={`prob-fill ${cls === 'Besni' ? 'fill-amber' : 'fill-teal'}`}
                          style={{ width: percent(singlePred.probabilities[cls]) }}
                        />
                      </div>
                    </div>
                  ))}
                </div>

                {(singlePred.oodWarnings?.length ?? 0) > 0 && (
                  <div className="ood-box" role="alert">
                    <strong>Cảnh báo ngoài miền quan sát (OOD — {singlePred.oodWarnings!.length}):</strong>
                    <ul>
                      {singlePred.oodWarnings!.map((w, i) => (
                        <li key={i}>{w.message}</li>
                      ))}
                    </ul>
                    <small>Cảnh báo chỉ mang tính tham khảo, không thay đổi nhãn/xác suất dự đoán.</small>
                  </div>
                )}

                {singlePred.explanation && singlePred.explanation.length > 0 && (
                  <div className="tree-path">
                    <h3>Đường đi trong cây quyết định</h3>
                    <ol>
                      {singlePred.explanation.map((step, i) => (
                        <li key={i}>
                          <strong className="mono">{step.feature}</strong>:{' '}
                          <span className="mono">{step.value.toFixed(4)} {step.operator} {step.threshold.toFixed(4)}</span>
                        </li>
                      ))}
                    </ol>
                  </div>
                )}
              </div>
            )}

            {result && result.count > 1 && (
              <div className="batch-result">
                <div className="mini-kpi-row">
                  <div className="mini-kpi">
                    <span>Kecimen</span>
                    <strong className="text-teal">{kecCount}</strong>
                  </div>
                  <div className="mini-kpi">
                    <span>Besni</span>
                    <strong className="text-amber">{besCount}</strong>
                  </div>
                  <div className="mini-kpi">
                    <span>Cảnh báo OOD</span>
                    <strong>{oodRowCount}</strong>
                  </div>
                </div>
                <div className="table-wrap">
                  <table>
                    <thead>
                      <tr>
                        <th>Dòng</th>
                        <th>Nhãn</th>
                        <th>P(Kecimen)</th>
                        <th>P(Besni)</th>
                        <th>OOD</th>
                      </tr>
                    </thead>
                    <tbody>
                      {result.predictions.slice(start, start + 10).map(p => (
                        <tr key={p.rowIndex}>
                          <td>{p.rowIndex + 1}</td>
                          <td>
                            <span className={`badge ${p.label === 'Besni' ? 'badge-amber' : 'badge-teal'}`}>
                              {p.label}
                            </span>
                          </td>
                          <td className="mono">{percent(p.probabilities.Kecimen)}</td>
                          <td className="mono">{percent(p.probabilities.Besni)}</td>
                          <td>{(p.oodWarnings?.length ?? 0) > 0 ? `${p.oodWarnings!.length} ⚠` : 'OK'}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
                {result.count > 10 && (
                  <div className="pager">
                    <button className="btn btn-outline btn-sm" disabled={page === 0} onClick={() => setPage(page - 1)}>
                      Trước
                    </button>
                    <span className="muted">
                      {start + 1}–{Math.min(start + 10, result.count)} / {result.count}
                    </span>
                    <button
                      className="btn btn-outline btn-sm"
                      disabled={start + 10 >= result.count}
                      onClick={() => setPage(page + 1)}
                    >
                      Sau
                    </button>
                  </div>
                )}
              </div>
            )}

            <p className="footnote">
              Xác suất chưa được hiệu chuẩn; quy tắc nhãn: P(Besni) ≥ 0,5 → Besni.
            </p>
          </section>
        </aside>
      </div>
    </div>
  );
}
