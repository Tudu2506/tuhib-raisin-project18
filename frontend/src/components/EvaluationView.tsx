import { useState } from 'react';
import type { ModelInfo } from '../types';

const percent = (v: number) => `${(100 * v).toFixed(2)}%`;
const roleLabels: Record<string, string> = {
  majority: 'Lớp phổ biến (baseline)',
  stump: 'Decision stump (max_depth=1)',
  tree: 'Cây cắt tỉa (ccp_alpha=0.01)',
  forest: 'Random Forest (300 cây)',
};

type ExpTab = 'summary' | 'e01' | 'e02' | 'e03' | 'e04' | 'errors';

export function EvaluationView({ model }: { model: ModelInfo | null }) {
  const [tab, setTab] = useState<ExpTab>('summary');

  if (!model || model.status !== 'ready' || !model.metrics) {
    return (
      <section className="panel empty-panel">
        <h2>Chưa có kết quả đánh giá đã xác minh</h2>
        <p className="muted">Kiểm tra kết nối backend và các tệp kết quả đã khóa trong <code>models/</code> và <code>reports/</code>.</p>
      </section>
    );
  }

  const experiments = model.experiments ?? [];
  const depthRows = experiments.filter(e => e.experiment === 'depth');
  const alphaRows = experiments.filter(e => e.experiment === 'pruning');
  const forestRows = experiments.filter(e => e.experiment === 'forest');

  return (
    <div className="view-stack">
      <div className="view-header">
        <div>
          <span className="eyebrow">Hồ sơ thực nghiệm</span>
          <h1>Đánh giá mô hình &amp; 4 thí nghiệm</h1>
          <p className="muted">
            Số liệu đọc trực tiếp từ <code>reports/evaluation.json</code> và <code>reports/cv_summary.json</code> của lần chạy mới.
          </p>
        </div>
        <span className="badge badge-teal">Test độc lập: {model.metrics.n} mẫu</span>
      </div>

      {/* Top row: Test KPIs + Confusion Matrix side by side */}
      <section className="eval-top-grid">
        <div className="panel">
          <div className="panel-head">
            <h2>Mô hình đang phục vụ: {roleLabels[model.selectedRole ?? ''] ?? model.candidateId}</h2>
            <span className="mono muted">{model.candidateId}</span>
          </div>
          <div className="kpi-strip-3">
            <div className="kpi-tile">
              <span className="kpi-label">Accuracy (test)</span>
              <strong className="kpi-value">{percent(model.metrics.accuracy)}</strong>
              <span className="kpi-sub">{model.metrics.n} mẫu độc lập</span>
            </div>
            <div className="kpi-tile kpi-accent">
              <span className="kpi-label">F1-macro (test)</span>
              <strong className="kpi-value">{model.metrics.f1_macro.toFixed(4)}</strong>
              <span className="kpi-sub">Tiêu chí chọn đã khóa</span>
            </div>
            <div className="kpi-tile">
              <span className="kpi-label">ROC-AUC (test)</span>
              <strong className="kpi-value">{model.metrics.roc_auc.toFixed(4)}</strong>
              <span className="kpi-sub">Xếp hạng Besni</span>
            </div>
          </div>
          <div className="table-wrap">
            <table>
              <caption>Chất lượng theo từng giống trên tập test (n = 180)</caption>
              <thead>
                <tr>
                  <th>Giống</th>
                  <th>Precision</th>
                  <th>Recall</th>
                  <th>F1-score</th>
                  <th>Support</th>
                </tr>
              </thead>
              <tbody>
                {Object.entries(model.metrics.per_class).map(([cls, s]) => (
                  <tr key={cls}>
                    <td><strong>{cls}</strong></td>
                    <td className="mono">{s.precision.toFixed(4)}</td>
                    <td className="mono">{s.recall.toFixed(4)}</td>
                    <td className="mono">{s.f1.toFixed(4)}</td>
                    <td className="mono">{s.support}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="panel">
          <h2>Ma trận nhầm lẫn (Test)</h2>
          <p className="muted">Hàng = nhãn thật · Cột = nhãn dự đoán</p>
          <div className="cm-grid">
            <div className="cm-corner">Thật \ Dự đoán</div>
            <div className="cm-head">Kecimen</div>
            <div className="cm-head">Besni</div>
            {model.metrics.confusion_matrix.map((row, i) => (
              <div className="cm-row-contents" key={i}>
                <div className="cm-head">{model.classes[i]}</div>
                {row.map((val, j) => (
                  <div key={j} className={`cm-cell ${i === j ? 'cm-hit' : 'cm-miss'}`}>
                    <strong>{val}</strong>
                    <span>{i === j ? 'Đúng' : 'Nhầm'}</span>
                  </div>
                ))}
              </div>
            ))}
          </div>
          {model.pairedForestVsTree && (
            <p className="footnote">
              So sánh cặp mô tả Tree vs RF 300: cùng đúng {model.pairedForestVsTree.both_correct}, cùng sai{' '}
              {model.pairedForestVsTree.both_wrong}, Tree sai/RF đúng {model.pairedForestVsTree.tree_wrong_forest_right},
              Tree đúng/RF sai {model.pairedForestVsTree.tree_right_forest_wrong}.
            </p>
          )}
        </div>
      </section>

      {/* Experiment Tabs */}
      <section className="panel">
        <div className="tab-bar" role="tablist" aria-label="Chọn nhóm thí nghiệm">
          {[
            ['summary', 'So sánh 4 mô hình'],
            ['e01', 'E01 · Độ sâu'],
            ['e02', 'E02 · Cắt tỉa'],
            ['e03', 'E03 · Random Forest'],
            ['e04', 'E04 · 5 Seed'],
            ['errors', 'Phân tích lỗi & Importance'],
          ].map(([key, label]) => (
            <button
              key={key}
              role="tab"
              aria-selected={tab === key}
              className={`tab-btn ${tab === key ? 'active' : ''}`}
              onClick={() => setTab(key as ExpTab)}
            >
              {label}
            </button>
          ))}
        </div>

        {tab === 'summary' && (
          <div className="tab-content">
            <div className="table-wrap">
              <table>
                <caption>Nguồn: <code>reports/evaluation.json</code>. CV mean ± std tính trên 5 trung bình theo seed (ddof=1).</caption>
                <thead>
                  <tr>
                    <th>Mô hình</th>
                    <th>F1-macro CV (dev)</th>
                    <th>Accuracy test</th>
                    <th>F1-macro test</th>
                    <th>ROC-AUC test</th>
                    <th>Gap F1 (train–test)</th>
                  </tr>
                </thead>
                <tbody>
                  {Object.entries(model.comparison ?? {}).map(([role, item]) => (
                    <tr key={role} className={role === model.selectedRole ? 'row-selected' : ''}>
                      <td>
                        <strong>{roleLabels[role] ?? role}</strong>
                        {role === model.selectedRole && <span className="badge badge-teal ml-sm">Đang dùng</span>}
                      </td>
                      <td className="mono">{item.cv.f1_macro_mean.toFixed(4)} ± {item.cv.f1_macro_std.toFixed(4)}</td>
                      <td className="mono">{percent(item.test.accuracy)}</td>
                      <td className="mono">{item.test.f1_macro.toFixed(4)}</td>
                      <td className="mono">{item.test.roc_auc.toFixed(4)}</td>
                      <td className="mono">{(item.gap.f1_macro * 100).toFixed(2)} đ.%</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <div className="fig-pair">
              <figure className="fig-card">
                <img src="/figures/train_test_gap.png" alt="So sánh F1-macro giữa tập train và test" />
                <figcaption>Chênh lệch train–test của 4 mô hình. Nguồn: <code>reports/evaluation.json</code>.</figcaption>
              </figure>
              <figure className="fig-card">
                <img src="/figures/roc_test.png" alt="Đường cong ROC trên tập test" />
                <figcaption>Đường cong ROC trên 180 mẫu test độc lập. Nguồn: <code>reports/evaluation.json</code>.</figcaption>
              </figure>
            </div>
            <figure className="fig-card mt-md">
              <img src="/figures/confusion_matrices.png" alt="Ma trận nhầm lẫn của 4 mô hình" />
              <figcaption>Ma trận nhầm lẫn của cả 4 mô hình trên tập test độc lập. Nguồn: <code>reports/evaluation.json</code>.</figcaption>
            </figure>
          </div>
        )}

        {tab === 'e01' && (
          <div className="tab-content exp-split">
            <figure className="fig-card">
              <img src="/figures/depth_curve.png" alt="E01: Train và Validation theo độ sâu cây" />
              <figcaption>E01 · Nguồn: <code>reports/cv_summary.json</code> (25 lượt CV/ứng viên trên 720 mẫu dev).</figcaption>
            </figure>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>max_depth</th><th>F1 train TB</th><th>F1 val (mean ± std)</th><th>Số lá TB</th></tr>
                </thead>
                <tbody>
                  {depthRows.map(r => (
                    <tr key={r.id}>
                      <td className="mono">{String(r.params.max_depth ?? 'None')}</td>
                      <td className="mono">{r.train_f1_macro_mean.toFixed(4)}</td>
                      <td className="mono">{r.f1_macro_mean.toFixed(4)} ± {r.f1_macro_std.toFixed(4)}</td>
                      <td className="mono">{r.mean_leaves.toFixed(1)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === 'e02' && (
          <div className="tab-content">
            <div className="fig-pair">
              <figure className="fig-card">
                <img src="/figures/alpha_curve.png" alt="E02: Chọn ccp_alpha" />
                <figcaption>F1-macro theo <code>ccp_alpha</code>. Nguồn: <code>reports/cv_summary.json</code>.</figcaption>
              </figure>
              <figure className="fig-card">
                <img src="/figures/pruning_path.png" alt="E02: Pruning path" />
                <figcaption>Đường cắt tỉa trên train của seed 11, fold 1. Nguồn: <code>reports/pruning_path.json</code>.</figcaption>
              </figure>
            </div>
            <div className="table-wrap mt-md">
              <table>
                <thead>
                  <tr><th>ccp_alpha</th><th>F1 train TB</th><th>F1 val (mean ± std)</th><th>Số lá TB</th></tr>
                </thead>
                <tbody>
                  {alphaRows.map(r => (
                    <tr key={r.id} className={r.id === model.candidateId ? 'row-selected' : ''}>
                      <td className="mono">{String(r.params.ccp_alpha)}</td>
                      <td className="mono">{r.train_f1_macro_mean.toFixed(4)}</td>
                      <td className="mono">{r.f1_macro_mean.toFixed(4)} ± {r.f1_macro_std.toFixed(4)}</td>
                      <td className="mono">{r.mean_leaves.toFixed(2)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
            <figure className="fig-card mt-md">
              <img src="/figures/final_tree.png" alt="Cây quyết định cắt tỉa cuối cùng" />
              <figcaption>Cây quyết định cắt tỉa cuối cùng (<code>ccp_alpha = 0.01</code>, seed 42, tập phát triển n = 720).</figcaption>
            </figure>
          </div>
        )}

        {tab === 'e03' && (
          <div className="tab-content exp-split">
            <figure className="fig-card">
              <img src="/figures/forest_curve.png" alt="E03: Random Forest 50, 100, 300 cây" />
              <figcaption>E03 · Random Forest (max_depth=8, min_samples_leaf=2, max_features="sqrt").</figcaption>
            </figure>
            <div className="table-wrap">
              <table>
                <thead>
                  <tr><th>Số cây</th><th>F1 val (mean ± std)</th><th>AUC val TB</th><th>Fit TB (ms)</th></tr>
                </thead>
                <tbody>
                  {forestRows.map(r => (
                    <tr key={r.id}>
                      <td className="mono">{String(r.params.n_estimators)}</td>
                      <td className="mono">{r.f1_macro_mean.toFixed(4)} ± {r.f1_macro_std.toFixed(4)}</td>
                      <td className="mono">{r.roc_auc_mean.toFixed(4)}</td>
                      <td className="mono">{r.fit_ms_mean.toFixed(1)}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        {tab === 'e04' && (
          <div className="tab-content">
            <figure className="fig-card">
              <img src="/figures/seed_stability.png" alt="E04: Độ ổn định qua 5 seed" />
              <figcaption>E04 · F1-macro validation trung bình 5 fold qua từng seed 11, 23, 42, 67, 101.</figcaption>
            </figure>
            <div className="fig-pair mt-md">
              <figure className="fig-card">
                <img src="/figures/eda_distributions.png" alt="Phân bố 7 đặc trưng tập phát triển" />
                <figcaption>Phân bố 7 đặc trưng trên 720 mẫu phát triển (chỉ dùng EDA trên dev).</figcaption>
              </figure>
              <figure className="fig-card">
                <img src="/figures/eda_correlation.png" alt="Tương quan Pearson tập phát triển" />
                <figcaption>Ma trận tương quan Pearson trên 720 mẫu phát triển.</figcaption>
              </figure>
            </div>
          </div>
        )}

        {tab === 'errors' && (
          <div className="tab-content">
            <div className="fig-pair">
              <figure className="fig-card">
                <img src="/figures/error_groups.png" alt="Tỷ lệ lỗi theo nhóm tứ phân vị" />
                <figcaption>Tỷ lệ lỗi theo tứ phân vị <code>Area</code> và <code>Eccentricity</code> (ngưỡng tính từ tập phát triển).</figcaption>
              </figure>
              <figure className="fig-card">
                <img src="/figures/permutation_importance.png" alt="Permutation importance vs Gini importance" />
                <figcaption>Phần mở rộng (chỉ mô tả, không suy diễn nhân quả): Gini vs Permutation Importance (n_repeats=30).</figcaption>
              </figure>
            </div>
            <div className="table-wrap mt-md">
              <table>
                <caption>Các nhóm tứ phân vị trên tập test (nguồn: <code>reports/evaluation.json</code>)</caption>
                <thead>
                  <tr><th>Đặc trưng</th><th>Nhóm</th><th>Ngưỡng</th><th>Lỗi / Tổng</th><th>Tỷ lệ lỗi</th></tr>
                </thead>
                <tbody>
                  {(model.errorGroups ?? []).map((g, i) => (
                    <tr key={i}>
                      <td className="mono">{g.feature}</td>
                      <td>Q{g.group}</td>
                      <td className="mono">
                        {g.lower !== null ? g.lower.toFixed(2) : '−∞'} – {g.upper !== null ? g.upper.toFixed(2) : '+∞'}
                      </td>
                      <td className="mono">{g.errors} / {g.n}</td>
                      <td className="mono">{g.error_rate !== null ? percent(g.error_rate) : '—'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </section>
    </div>
  );
}
