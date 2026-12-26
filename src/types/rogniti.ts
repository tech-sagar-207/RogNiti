export type Language = 'en' | 'hi';

export type AppView =
  | 'welcome'
  | 'assess'
  | 'result'
  | 'reasoning'
  | 'models'
  | 'history'
  | 'safety'
  | 'privacy'
  | 'terms'
  | 'cookies'
  | 'refund'
  | 'business'
  | 'admin';

export interface AuthUser {
  id: string;
  email: string;
  role: 'user' | 'admin';
}

export interface AuthStatusPayload {
  authenticated: boolean;
  user: AuthUser | null;
  admin_env_configured: boolean;
  admin_claimed: boolean;
  needs_admin_setup: boolean;
  consent_version: string;
}

export interface SymptomItem {
  id: string;
  label_en: string;
  label_hi: string;
  group: string;
  synonyms: string[];
}

export interface SymptomGroup {
  id: string;
  label_en: string;
  label_hi: string;
}

export interface FollowUpOption {
  value: string;
  label_en: string;
  label_hi: string;
}

export interface FollowUpQuestion {
  id: string;
  trigger_any: string[];
  question_en: string;
  question_hi: string;
  helper_en: string;
  helper_hi: string;
  options: FollowUpOption[];
}

export interface CatalogueResponse {
  version: string;
  symptoms: SymptomItem[];
  groups: SymptomGroup[];
  follow_up_questions: FollowUpQuestion[];
  age_bands: string[];
  durations: string[];
  severities: string[];
}

export interface AssessmentContext {
  age_band: string;
  duration: string;
  severity: string;
}

export interface TriggeredRule {
  id: string;
  title_en: string;
  title_hi: string;
  reason_en: string;
  reason_hi: string;
  action_en: string;
  action_hi: string;
}

export interface CautionNote {
  id: string;
  label_en: string;
  label_hi: string;
}

export interface SafetyResult {
  rule_version: string;
  urgency_level: 'emergency' | 'caution' | 'standard';
  emergency_triggered: boolean;
  triggered_rules: TriggeredRule[];
  caution_notes: CautionNote[];
  emergency_guidance?: {
    india_emergency: string;
    ambulance: string;
    general_en: string;
    general_hi: string;
  };
}

export interface LocalSignal {
  symptom_id: string;
  label_en: string;
  label_hi: string;
  model_reliance_delta: number;
  global_importance: number;
  direction: 'supports' | 'opposes' | 'neutral';
}

export interface DecisionStep {
  type: 'split' | 'leaf' | 'truncated';
  step: number;
  symptom_id?: string;
  label_en?: string;
  label_hi?: string;
  present?: boolean;
  samples?: number;
  predicted_condition?: string;
  summary_en: string;
  summary_hi: string;
}

export interface CandidateOutput {
  condition: string;
  raw_score: number;
}

export interface PredictionResult {
  model_version: string;
  dataset_version: string;
  inconclusive: boolean;
  inconclusive_reasons_en: string[];
  inconclusive_reasons_hi: string[];
  primary_possible_condition: string | null;
  agreement_status: 'agree' | 'partial_agree' | 'disagree';
  models: {
    random_forest: {
      name: string;
      top_label: string;
      top_raw_score: number;
      top_candidates: CandidateOutput[];
      local_signals: LocalSignal[];
    };
    decision_tree: {
      name: string;
      top_label: string;
      top_raw_score: number;
      top_candidates: CandidateOutput[];
      decision_path: DecisionStep[];
    };
  };
  uncertainty_note_en: string;
  uncertainty_note_hi: string;
  causation_note_en: string;
  causation_note_hi: string;
}

export interface SpecialistRecommendation {
  mapping_version: string;
  specialist_en: string;
  specialist_hi: string;
  rationale_en: string;
  rationale_hi: string;
  primary_care_note_en: string;
  primary_care_note_hi: string;
  home_care_en: string[];
  home_care_hi: string[];
  source_basis: string;
}

export interface AssessmentVersions {
  model_version: string;
  dataset_version: string;
  preprocessing_version?: string;
  catalogue_version?: string;
  safety_rule_version: string;
  mapping_version: string;
}

export interface AssessmentResponse {
  status: 'emergency' | 'assessed' | 'inconclusive' | 'unsupported';
  timestamp: string;
  language: Language;
  disclaimer_en: string;
  disclaimer_hi: string;
  versions: AssessmentVersions;
  input: {
    symptom_ids: string[];
    unsupported_symptoms: string[];
    duplicates_ignored: number;
    context: AssessmentContext;
    follow_ups: Record<string, string>;
  };
  safety: SafetyResult;
  prediction: PredictionResult | null;
  specialist: SpecialistRecommendation | null;
  condition_label_hi?: string | null;
  summary_en?: string | null;
  summary_hi?: string | null;
  next_steps_en?: string[];
  next_steps_hi?: string[];
  message_en?: string;
  message_hi?: string;
}

export interface PerClassMetric {
  condition: string;
  precision: number;
  recall: number;
  f1: number;
  support: number;
}

export interface ModelMetricsBlock {
  accuracy: number;
  balanced_accuracy: number;
  macro_precision: number;
  macro_recall: number;
  macro_f1: number;
  train_accuracy: number;
  overfit_gap: number;
  cv_accuracy_mean: number;
  cv_accuracy_std: number;
  cv_macro_f1_mean: number;
  cv_macro_f1_std: number;
  tree_depth?: number;
  tree_leaves?: number;
  tree_nodes?: number;
  n_estimators?: number;
  per_class: PerClassMetric[];
  confusion_matrix: number[][];
}

export interface ModelInfoPayload {
  model_version: string;
  dataset_version: string;
  preprocessing_version: string;
  catalogue_version: string;
  trained_at: string;
  environment: {
    python: string;
    pandas: string;
    scikit_learn: string;
    numpy: string;
  };
  split: {
    strategy: string;
    train_rows: number;
    test_rows: number;
  };
  labels: string[];
  data_audit: {
    raw_rows: number;
    clean_rows: number;
    feature_count: number;
    class_count: number;
    missing_symptom_cells_imputed: number;
    exact_duplicates_removed: number;
    overlapping_identical_symptom_rows: number;
    single_feature_leakage_flags: string[];
    rare_classes_under_30: string[];
    class_distribution: Record<string, number>;
  };
  decision_tree: ModelMetricsBlock;
  random_forest: ModelMetricsBlock;
  comparison: {
    primary_model: string;
    baseline_model: string;
    test_agreement_rate: number;
    test_disagreement_count: number;
    accuracy_delta_rf_minus_dt: number;
    macro_f1_delta_rf_minus_dt: number;
    selection_note: string;
  };
  rf_feature_importances: Array<{
    symptom_id: string;
    importance: number;
    label_en: string;
    label_hi: string;
  }>;
  calibration_note: string;
}

export interface HistoryItem {
  id: string;
  created_at: string;
  language: Language;
  symptom_ids: string[];
  urgency_level: 'emergency' | 'caution' | 'standard';
  inconclusive: boolean;
  possible_condition: string | null;
  agreement_status: string | null;
  specialist_en: string | null;
  specialist_hi: string | null;
  versions: AssessmentVersions;
  result: AssessmentResponse;
}
