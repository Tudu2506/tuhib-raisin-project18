export type FeatureSchema = {
  name: string;
  label: string;
  unit: string;
  min: number;
  max: number | null;
  exclusiveMin: boolean;
};

export type Score = {
  accuracy: number;
  f1_macro: number;
  roc_auc: number;
  n: number;
  confusion_matrix: number[][];
  per_class: Record<string, { precision: number; recall: number; f1: number; support: number }>;
};

export type SeedResult = {
  seed: number;
  accuracy: number;
  f1_macro: number;
  roc_auc: number;
};

export type CVSummary = {
  id: string;
  experiment: string;
  kind: string;
  params: Record<string, unknown>;
  f1_macro_mean: number;
  f1_macro_std: number;
  train_f1_macro_mean: number;
  accuracy_mean: number;
  accuracy_std: number;
  roc_auc_mean: number;
  roc_auc_std: number;
  mean_leaves: number;
  n_trees: number;
  fit_ms_mean: number;
  predict_ms_mean: number;
  seed_results: SeedResult[];
};

export type ErrorGroup = {
  feature: string;
  group: number;
  lower: number | null;
  upper: number | null;
  interval: string;
  n: number;
  errors: number;
  error_rate: number | null;
};

export type TestError = {
  row_id: string;
  excel_row: number;
  actual: string;
  predicted: string;
  pBesni: number;
  features: Record<string, number>;
};

export type FeatureBound = {
  min: number;
  max: number;
  q1: number;
  median: number;
  q3: number;
  iqr: number;
  mean: number;
  std: number;
  tukey_low: number;
  tukey_high: number;
};

export type DemoSample = {
  sample_id: string;
  label_vi: string;
  description: string;
  row_id: string;
  excel_row: number;
  split: string;
  true_class: string;
  source_file: string;
  sheet_name: string;
  archive_sha256: string;
  features: Record<string, number>;
};

export type TechnicalCase = {
  test_id: string;
  is_technical_test: boolean;
  title: string;
  source_row_id: string;
  source_excel_row: number;
  modified_field: string;
  expected_http: number;
  expected_behavior: string;
  purpose: string;
  features: Record<string, number>;
};

export type OodWarning = {
  feature: string;
  label: string;
  value: number;
  severity: 'outside_observed_range' | 'iqr_extreme';
  bound: string;
  limit: number;
  message: string;
};

export type Prediction = {
  rowIndex: number;
  label: string;
  probabilities: { Kecimen: number; Besni: number };
  oodWarnings?: OodWarning[];
  explanation?: { feature: string; value: number; operator: '≤' | '>'; threshold: number }[] | null;
};

export type PredictionResult = {
  modelVersion: string;
  count: number;
  predictions: Prediction[];
};

export type ModelInfo = {
  status: string;
  appName?: string;
  classes: string[];
  features: FeatureSchema[];
  metrics: Score | null;
  trainMetrics?: Score;
  limitations: string[];
  modelVersion?: string;
  modelSha256?: string;
  candidateId?: string;
  selectedRole?: string;
  comparison?: Record<string, { candidateId: string; train: Score; test: Score; cv: CVSummary; gap: Record<string, number> }>;
  experiments?: CVSummary[];
  errorGroups?: ErrorGroup[];
  errors?: TestError[];
  pairedForestVsTree?: {
    tree_wrong_forest_right: number;
    tree_right_forest_wrong: number;
    both_correct: number;
    both_wrong: number;
    note: string;
  };
  featureImportance?: Record<string, Record<string, number>>;
  permutationImportance?: {
    scoring: string;
    n_repeats: number;
    random_state: number;
    note: string;
    development: Record<string, Record<string, { mean: number; std: number }>>;
    test_descriptive: Record<string, Record<string, { mean: number; std: number }>>;
  };
  devFeatureBounds?: {
    basis: string;
    n_development: number;
    note: string;
    features: Record<string, FeatureBound>;
  };
  split?: { development: number; test: number };
  splitClassCounts?: Record<string, Record<string, number>>;
  source?: string;
  doi?: string;
  license?: string;
  sourceSha256?: string;
  trainedAt?: string;
  evaluatedAt?: string;
  cvSeeds?: number[];
  finalSeed?: number;
  versions?: Record<string, string>;
  parity?: {
    passed: boolean;
    totalCases?: number;
    totalDevelopmentCount?: number;
    totalSyntheticCount?: number;
    tolerance?: number;
    models: {
      role: string;
      cases: number;
      developmentCount: number;
      syntheticCount: number;
      labelMismatches: number;
      maxProbabilityError: number;
      passed: boolean;
    }[];
  };
  demoSamples?: DemoSample[];
  demoCsvPath?: string;
  demoCsvCount?: number;
  technicalCases?: TechnicalCase[];
};
