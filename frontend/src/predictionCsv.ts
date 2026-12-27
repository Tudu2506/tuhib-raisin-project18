type PredictionCsvResult = {
  modelVersion: string;
  predictions: Array<{
    rowIndex: number;
    label: string;
    probabilities: { Kecimen: number; Besni: number };
    oodWarnings?: Array<{ feature: string }>;
  }>;
};

export function predictionCsv(result: PredictionCsvResult) {
  return [
    'row,label,p_Kecimen,p_Besni,ood_warning_count,model_version',
    ...result.predictions.map(p =>
      `${p.rowIndex + 1},${p.label},${p.probabilities.Kecimen},${p.probabilities.Besni},${p.oodWarnings?.length ?? 0},${result.modelVersion}`,
    ),
  ].join('\r\n');
}
