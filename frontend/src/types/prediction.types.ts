export type RiskLevel = 'Bajo' | 'Moderado' | 'Alto';
export type ActualOutcome = 'pending' | 'checked_in' | 'canceled';

export interface BookingInputPayload {
  hotel: 'City Hotel' | 'Resort Hotel';
  lead_time: number;
  arrival_date_month: string;
  arrival_date_week_number: number;
  arrival_date_day_of_month: number;
  stays_in_weekend_nights: number;
  stays_in_week_nights: number;
  adults: number;
  children: number;
  babies: number;
  meal: 'BB' | 'FB' | 'HB' | 'SC' | 'Undefined';
  market_segment:
    | 'Online TA'
    | 'Offline TA/TO'
    | 'Groups'
    | 'Direct'
    | 'Corporate'
    | 'Complementary'
    | 'Aviation'
    | 'Undefined';
  distribution_channel: 'TA/TO' | 'Direct' | 'Corporate' | 'GDS' | 'Undefined';
  is_repeated_guest: number;
  previous_cancellations: number;
  previous_bookings_not_canceled: number;
  reserved_room_type: 'A' | 'B' | 'C' | 'D' | 'E' | 'F' | 'G' | 'H' | 'L';
  booking_changes: number;
  deposit_type: 'No Deposit' | 'Non Refund' | 'Refundable';
  has_agent: number;
  has_company: number;
  days_in_waiting_list: number;
  customer_type: 'Transient' | 'Transient-Party' | 'Contract' | 'Group';
  adr: number;
  required_car_parking_spaces: number;
  total_of_special_requests: number;
}

export interface CreatePredictionPayload extends BookingInputPayload {
  booking_label: string;
  notes?: string;
  save_to_history?: boolean;
  check_in_date?: string;
  check_out_date?: string;
}

export interface UpdatePredictionPayload {
  booking_label?: string;
  actual_outcome?: ActualOutcome;
  notes?: string;
}

export interface ModelOutcome {
  model_name: string;
  will_cancel: boolean;
  cancel_probability: number;
  risk_level: RiskLevel;
}

export interface FeatureFactor {
  feature: string;
  importance: number;
  input_value: unknown;
}

export interface PredictionRecord {
  id: string | null;
  booking_label: string;
  booking_input: BookingInputPayload & {
    total_nights?: number;
    total_guests?: number;
    is_family?: number;
  };
  xgboost_result: ModelOutcome;
  baseline_result: ModelOutcome;
  top_factors: FeatureFactor[];
  actual_outcome: ActualOutcome;
  notes: string;
  check_in_date?: string | null;
  check_out_date?: string | null;
  estimated_revenue?: number;
  recommended_action?: string;
  created_at: string;
}

export interface LiveFeedbackMetrics {
  closed_count: number;
  correct_count: number;
  accuracy: number | null;
  confusion_matrix: {
    tn: number;
    fp: number;
    fn: number;
    tp: number;
  };
}

export interface OperationalSummary {
  total_reservations: number;
  pending_count: number;
  checked_in_count: number;
  canceled_count: number;
  high_risk_pending_count: number;
  active_projected_revenue: number;
  revenue_at_risk: number;
  expected_arrivals: number;
  expected_cancellations: number;
  expected_confirmed_revenue: number;
  live_feedback: LiveFeedbackMetrics;
}

export type BatchSaveMode = 'none' | 'high_risk_only' | 'all';

export interface BatchPredictionPayload {
  items: CreatePredictionPayload[];
  save_mode: BatchSaveMode;
}

export interface BatchPredictionResponse {
  total_evaluated: number;
  saved_count: number;
  high_risk_count: number;
  moderate_risk_count: number;
  low_risk_count: number;
  expected_arrivals: number;
  items: PredictionRecord[];
}

export interface ModelMetricRow {
  model: string;
  accuracy: number;
  precision: number;
  recall: number;
  f1_score: number;
  roc_auc: number;
  pr_auc: number;
  confusion_matrix?: {
    tn: number;
    fp: number;
    fn: number;
    tp: number;
  };
}

export interface RepresentativeCase {
  case_id: string;
  title: string;
  category: string;
  description: string;
  expected_risk: string;
  features: BookingInputPayload;
  xgboost_prediction: {
    will_cancel: boolean;
    cancel_probability: number;
    risk_level: RiskLevel;
  };
  baseline_prediction: {
    model: string;
    will_cancel: boolean;
    cancel_probability: number;
    risk_level: RiskLevel;
  };
}

export interface FeatureImportanceItem {
  feature: string;
  importance: number;
}

export interface EvaluationReport {
  evaluated_on: string;
  test_metrics: ModelMetricRow[];
  top_20_feature_importances: FeatureImportanceItem[];
  representative_cases: RepresentativeCase[];
  xgb_subgroup_audit?: Record<
    string,
    Array<{
      group: string;
      count: number;
      actual_cancel_rate: number;
      accuracy: number;
      recall: number;
      precision: number;
    }>
  >;
}

export interface DatasetSummary {
  name: string;
  authors: string;
  license: string;
  doi: string;
  cleaning?: {
    raw_rows: number;
    clean_rows: number;
    clean_feature_count: number;
    removed_exact_duplicates: number;
    clean_target_distribution: {
      not_canceled_0: number;
      canceled_1: number;
      not_canceled_pct: number;
      canceled_pct: number;
    };
  };
}
