import type { ModelInfo } from '../types';

export function CardsView({ model }: { model: ModelInfo | null }) {
  const parity = model?.parity;
  return (
    <div className="view-stack">
      <div className="view-header">
        <div>
          <span className="eyebrow">Quản trị &amp; Minh bạch</span>
          <h1>Hồ sơ Dữ liệu &amp; Mô hình</h1>
          <p className="muted">
            Truy nguồn dữ liệu UCI, khóa checksum, giao thức chia tập và bằng chứng tương đương Python–Node.
          </p>
        </div>
      </div>

      <div className="two-col-grid">
        {/* DATA CARD */}
        <section className="panel">
          <div className="panel-head">
            <h2>Data Card — UCI Raisin (ID 850)</h2>
            <span className="badge badge-teal">{model?.license ?? 'CC BY 4.0'}</span>
          </div>
          <dl className="card-dl">
            <dt>Nguồn chính thức</dt>
            <dd>
              <a href={model?.source ?? 'https://archive.ics.uci.edu/dataset/850/raisin'} target="_blank" rel="noreferrer">
                UCI Machine Learning Repository · ID 850
              </a>
            </dd>
            <dt>DOI</dt>
            <dd>
              <a href={model?.doi ?? 'https://doi.org/10.24432/C5660T'} target="_blank" rel="noreferrer">
                10.24432/C5660T
              </a>
            </dd>
            <dt>Tệp nguồn xử lý</dt>
            <dd className="mono">Raisin_Dataset.xlsx · sheet Raisin_Grains_Dataset</dd>
            <dt>SHA-256 (ZIP)</dt>
            <dd className="mono break-all">{model?.sourceSha256 ?? '—'}</dd>
            <dt>Cơ sở checksum</dt>
            <dd>Checksum SHA-256 do dự án tự tính từ gói UCI (không phải checksum nhà cung cấp công bố).</dd>
            <dt>Quy mô &amp; lớp</dt>
            <dd>900 mẫu (450 Kecimen, 450 Besni); 7 đặc trưng số hữu hạn; 0 ô thiếu; 0 vector trùng; 0 lỗi hình học.</dd>
            <dt>Chia tập cố định</dt>
            <dd>
              {model?.split?.development ?? 720} phát triển (360/360) · {model?.split?.test ?? 180} test độc lập (90/90) · seed 2026.
            </dd>
            <dt>Mẫu demo web</dt>
            <dd>
              Toàn bộ mẫu form và <code>sample_uci_dev.csv</code> ({model?.demoCsvCount ?? 10} dòng) trích từ tập phát triển, truy vết trong <code>data/demo_samples_provenance.json</code>.
            </dd>
          </dl>
        </section>

        {/* MODEL CARD */}
        <section className="panel">
          <div className="panel-head">
            <h2>Model Card — Tuhib</h2>
            <span className="badge badge-amber">Chưa hiệu chuẩn</span>
          </div>
          <dl className="card-dl">
            <dt>Phiên bản phục vụ</dt>
            <dd className="mono">{model?.modelVersion ?? '—'}</dd>
            <dt>Ứng viên đã khóa</dt>
            <dd className="mono">{model?.candidateId ?? '—'} (vai trò: {model?.selectedRole ?? '—'})</dd>
            <dt>SHA-256 (serving.json)</dt>
            <dd className="mono break-all">{model?.modelSha256 ?? '—'}</dd>
            <dt>Giao thức chọn</dt>
            <dd>
              5-fold Stratified CV × 5 seed ({model?.cvSeeds?.join(', ') ?? '11, 23, 42, 67, 101'}). Chọn bằng F1-macro trước khi mở test; seed cuối {model?.finalSeed ?? 42}.
            </dd>
            <dt>Ngưỡng ra nhãn</dt>
            <dd>P(Besni) ≥ 0,5 → Besni; ngược lại Kecimen.</dd>
            <dt>Huấn luyện / Đánh giá</dt>
            <dd>
              {model?.trainedAt ? new Date(model.trainedAt).toLocaleString('vi-VN') : '—'} /{' '}
              {model?.evaluatedAt ? new Date(model.evaluatedAt).toLocaleString('vi-VN') : '—'}
            </dd>
            <dt>Phần mở rộng</dt>
            <dd>
              Cảnh báo ngoài miền quan sát (OOD) theo min–max/IQR của 720 mẫu phát triển; Permutation Importance mô tả (n_repeats = 30).
            </dd>
            <dt>Thư viện khóa</dt>
            <dd className="mono">
              {model?.versions
                ? Object.entries(model.versions).map(([k, v]) => `${k} ${v}`).join(' · ')
                : '—'}
            </dd>
          </dl>
        </section>
      </div>

      {/* PARITY EVIDENCE */}
      <section className="panel">
        <div className="panel-head">
          <div>
            <h2>Đối chiếu tương đương Python (scikit-learn) ↔ Node.js</h2>
            <p className="muted">
              Chỉ dùng dữ liệu phát triển thật và đầu vào kỹ thuật tại ngưỡng float32. Không dùng tập test. Nguồn: <code>reports/parity.json</code>.
            </p>
          </div>
          <span className={`badge ${parity?.passed ? 'badge-teal' : 'badge-amber'}`}>
            {parity?.passed ? `Đạt · ${parity.totalCases ?? 0} ca` : 'Chưa xác minh'}
          </span>
        </div>
        {parity && (
          <div className="table-wrap">
            <table>
              <thead>
                <tr>
                  <th>Mô hình</th>
                  <th>Tổng ca</th>
                  <th>Dòng thật (dev)</th>
                  <th>Ca kỹ thuật (ngưỡng)</th>
                  <th>Lệch nhãn</th>
                  <th>Sai số xác suất max</th>
                  <th>Trạng thái</th>
                </tr>
              </thead>
              <tbody>
                {parity.models.map(m => (
                  <tr key={m.role}>
                    <td className="mono strong-cell">{m.role}</td>
                    <td className="mono">{m.cases}</td>
                    <td className="mono">{m.developmentCount}</td>
                    <td className="mono">{m.syntheticCount}</td>
                    <td className="mono">{m.labelMismatches}</td>
                    <td className="mono">{m.maxProbabilityError}</td>
                    <td>{m.passed ? 'Đạt' : 'Lỗi'}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}
      </section>

      {/* LIMITATIONS */}
      <section className="panel warning-panel">
        <h2>Giới hạn &amp; Sử dụng có trách nhiệm</h2>
        <ul className="clean-list">
          {(model?.limitations ?? []).map((text, idx) => (
            <li key={idx}>{text}</li>
          ))}
        </ul>
      </section>
    </div>
  );
}
