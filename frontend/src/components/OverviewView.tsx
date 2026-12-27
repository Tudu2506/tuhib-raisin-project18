import type { ModelInfo } from '../types';

const sizeFeatures = new Set(['Area', 'MajorAxisLength', 'MinorAxisLength', 'ConvexArea', 'Perimeter']);

const formatBound = (value?: number) => {
  if (value === undefined) return '—';
  return value >= 1000 ? Math.round(value).toLocaleString('vi-VN') : value.toFixed(3);
};

export function OverviewView({
  model,
  onNavigate,
}: {
  model: ModelInfo | null;
  onNavigate: (page: 'classify' | 'evaluation' | 'cards') => void;
}) {
  const f1Test = model?.metrics ? `${(model.metrics.f1_macro * 100).toFixed(2)}%` : '—';
  const accTest = model?.metrics ? `${(model.metrics.accuracy * 100).toFixed(2)}%` : '—';

  return (
    <div className="view-stack">
      <section className="panel hero-band">
        <div className="hero-band-copy">
          <span className="eyebrow">Project 18 · Học máy cơ bản · Lớp 124241</span>
          <h1>Phân loại giống nho khô Kecimen &amp; Besni</h1>
          <p className="lead">
            <strong>Tuhib</strong> là hệ thống học máy tái lập hoàn toàn và ứng dụng web hỗ trợ sàng lọc hai giống nho khô
            từ <strong>7 đặc trưng hình học</strong> đã trích xuất (bộ dữ liệu UCI Raisin ID 850). Huấn luyện chạy offline bằng Python;
            suy luận chạy trực tiếp trên Node.js bằng mô hình đã khóa checksum.
          </p>
          <div className="hero-cta-row">
            <button className="btn btn-primary" onClick={() => onNavigate('classify')}>
              Bắt đầu phân loại mẫu
            </button>
            <button className="btn btn-outline" onClick={() => onNavigate('evaluation')}>
              Xem bằng chứng thí nghiệm
            </button>
          </div>
        </div>
        <div className="hero-band-card">
          <h3>Thông tin đề tài &amp; nhóm</h3>
          <dl className="compact-dl">
            <dt>Sinh viên 1</dt>
            <dd>Đỗ Ngọc Tú · MSSV 12424032</dd>
            <dt>Sinh viên 2</dt>
            <dd>Trần Đức Hiệp · MSSV 12424010</dd>
            <dt>Giảng viên HD</dt>
            <dd>PGS.TS. Nguyễn Văn Hậu</dd>
            <dt>Đơn vị</dt>
            <dd>ĐH Công nghệ Kỹ thuật Hưng Yên</dd>
            <dt>Mô hình phục vụ</dt>
            <dd className="mono">{model?.modelVersion ?? 'Đang tải…'}</dd>
          </dl>
        </div>
      </section>

      <section className="kpi-strip" aria-label="Tóm tắt quy mô và kết quả">
        <div className="kpi-tile">
          <span className="kpi-label">Bộ dữ liệu UCI</span>
          <strong className="kpi-value">900</strong>
          <span className="kpi-sub">450 Kecimen · 450 Besni</span>
        </div>
        <div className="kpi-tile">
          <span className="kpi-label">Đầu vào hình học</span>
          <strong className="kpi-value">07</strong>
          <span className="kpi-sub">5 kích thước · 2 hình dạng</span>
        </div>
        <div className="kpi-tile">
          <span className="kpi-label">Tập phát triển / Test</span>
          <strong className="kpi-value">720 / 180</strong>
          <span className="kpi-sub">Chia phân tầng · Seed 2026</span>
        </div>
        <div className="kpi-tile kpi-accent">
          <span className="kpi-label">F1-macro test độc lập</span>
          <strong className="kpi-value">{f1Test}</strong>
          <span className="kpi-sub">Accuracy: {accTest}</span>
        </div>
      </section>

      <section className="panel">
        <div className="panel-head">
          <div>
            <h2>Từ điển 7 đặc trưng hình học</h2>
            <p className="muted">
              Dữ liệu gốc từ <code>Raisin_Dataset.xlsx</code> (sheet <code>Raisin_Grains_Dataset</code>). Cột khoảng quan sát tính chỉ từ 720 mẫu phát triển.
            </p>
          </div>
          <span className="badge badge-teal">CC BY 4.0</span>
        </div>
        <div className="table-wrap">
          <table>
            <thead>
              <tr>
                <th>Nhóm</th>
                <th>Tên đặc trưng</th>
                <th>Ý nghĩa tiếng Việt</th>
                <th>Đơn vị</th>
                <th>Miền hợp lệ API</th>
                <th>Khoảng quan sát (dev, n=720)</th>
              </tr>
            </thead>
            <tbody>
              {(model?.features ?? []).map(f => {
                const b = model?.devFeatureBounds?.features[f.name];
                const isSize = sizeFeatures.has(f.name);
                return (
                  <tr key={f.name}>
                    <td>
                      <span className={`badge ${isSize ? 'badge-slate' : 'badge-amber'}`}>
                        {isSize ? 'Kích thước' : 'Hình dạng'}
                      </span>
                    </td>
                    <td className="mono strong-cell">{f.name}</td>
                    <td>{f.label}</td>
                    <td>{f.unit}</td>
                    <td>
                      {f.exclusiveMin ? '>' : '≥'} {f.min}
                      {f.max !== null ? ` và ≤ ${f.max}` : ''}
                    </td>
                    <td className="mono">
                      {b ? `${formatBound(b.min)} – ${formatBound(b.max)}` : '—'}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      </section>

      <section className="two-col-grid">
        <article className="panel">
          <h2>Câu hỏi nghiên cứu</h2>
          <ol className="clean-list">
            <li>Các quy tắc của cây quyết định có tổng quát trên tập test độc lập hay không?</li>
            <li>Độ sâu cây và cắt tỉa <code>ccp_alpha</code> giảm chênh lệch train–validation như thế nào?</li>
            <li>Random Forest (50 / 100 / 300 cây) cải thiện bao nhiêu so với cây cắt tỉa?</li>
            <li>Mô hình JSON chạy trên Node.js có giữ nguyên nhãn &amp; xác suất với Python scikit-learn không?</li>
          </ol>
        </article>
        <article className="panel warning-panel">
          <h2>Phạm vi sử dụng có trách nhiệm</h2>
          <ul className="clean-list">
            <li>Hệ thống nhận <strong>7 số đo đã trích xuất</strong>, không nhận ảnh thô hoặc camera trực tiếp.</li>
            <li>Chỉ mang vai trò <strong>hỗ trợ sàng lọc tham khảo</strong>; tuyệt đối không tự động loại sản phẩm.</li>
            <li>Xác suất là tỷ lệ lớp tại lá (chưa hiệu chuẩn), không phải cam kết chắc chắn cho từng quả nho.</li>
            <li>Đã tích hợp <strong>cảnh báo ngoài miền (OOD)</strong> theo dải min–max / IQR của 720 mẫu phát triển.</li>
          </ul>
          <button className="btn btn-text" onClick={() => onNavigate('cards')}>
            Xem đầy đủ Data Card &amp; Model Card →
          </button>
        </article>
      </section>
    </div>
  );
}
