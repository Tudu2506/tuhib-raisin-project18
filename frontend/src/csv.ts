import Papa from 'papaparse';
import features from '../../shared/features.json' with { type: 'json' };

export type Row = Record<string, number>;

export type CsvRowIssue = {
  row: number;
  column: string;
  reason: string;
};

export class CsvValidationError extends Error {
  issues: CsvRowIssue[];
  constructor(message: string, issues: CsvRowIssue[] = []) {
    super(message);
    this.name = 'CsvValidationError';
    this.issues = issues;
  }
}

/** Validate the entire CSV batch before returning any rows for inference. */
export function parseCsv(text: string): Row[] {
  const parsed = Papa.parse<Record<string, string>>(text, {
    header: true,
    skipEmptyLines: 'greedy',
    transformHeader: header => header.trim(),
  });
  const headers = parsed.meta.fields ?? [];
  const missingCols = features.map(f => f.name).filter(name => !headers.includes(name));
  const extraCols = headers.filter(name => !features.some(f => f.name === name));
  if (parsed.errors.length) {
    throw new CsvValidationError(`Lỗi cú pháp CSV ở dòng ${parsed.errors[0].row ?? '?'}: ${parsed.errors[0].message}`);
  }
  if (missingCols.length || extraCols.length) {
    const parts = [];
    if (missingCols.length) parts.push(`thiếu cột: ${missingCols.join(', ')}`);
    if (extraCols.length) parts.push(`dư cột không hợp lệ (không kèm Class/row_id): ${extraCols.join(', ')}`);
    throw new CsvValidationError(`Header CSV không đúng 7 đặc trưng (${parts.join('; ')}).`);
  }
  if (!parsed.data.length || parsed.data.length > 1000) {
    throw new CsvValidationError('CSV cần có từ 1 đến 1.000 dòng dữ liệu.');
  }

  const issues: CsvRowIssue[] = [];
  const rows: Row[] = [];
  parsed.data.forEach((row, index) => {
    const rowNum = index + 1;
    const numeric: Row = {};
    for (const f of features) {
      const raw = row[f.name]?.trim();
      const value = Number(raw);
      if (
        !raw ||
        !Number.isFinite(value) ||
        !Number.isFinite(Math.fround(value)) ||
        (f.exclusiveMin ? value <= f.min : value < f.min) ||
        (f.max !== null && value > f.max)
      ) {
        issues.push({
          row: rowNum,
          column: f.name,
          reason: `giá trị "${raw ?? ''}" thiếu hoặc ngoài miền ${f.exclusiveMin ? '>' : '≥'} ${f.min}${f.max !== null ? ` và ≤ ${f.max}` : ''}.`,
        });
      } else {
        numeric[f.name] = value;
      }
    }
    if (
      Number.isFinite(numeric.MajorAxisLength) &&
      Number.isFinite(numeric.MinorAxisLength) &&
      numeric.MajorAxisLength < numeric.MinorAxisLength
    ) {
      issues.push({
        row: rowNum,
        column: 'MajorAxisLength',
        reason: `MajorAxisLength (${numeric.MajorAxisLength}) < MinorAxisLength (${numeric.MinorAxisLength}).`,
      });
    }
    if (
      Number.isFinite(numeric.ConvexArea) &&
      Number.isFinite(numeric.Area) &&
      numeric.ConvexArea < numeric.Area
    ) {
      issues.push({
        row: rowNum,
        column: 'ConvexArea',
        reason: `ConvexArea (${numeric.ConvexArea}) < Area (${numeric.Area}).`,
      });
    }
    rows.push(numeric);
  });

  if (issues.length) {
    const preview = issues.slice(0, 5).map(i => `Dòng ${i.row}, cột ${i.column}: ${i.reason}`).join('\n');
    throw new CsvValidationError(`Phát hiện ${issues.length} lỗi dữ liệu trong CSV (đã từ chối toàn bộ lô):\n${preview}`, issues);
  }
  return rows;
}
