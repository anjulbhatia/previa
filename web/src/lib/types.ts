export type RiskBand = "low" | "moderate" | "high";

export type Factor = {
  label: string;
  detail: string;
  weight: number;
  direction?: string;
};

export type Pathway = {
  label: string;
  timing: string;
  actions: string[];
  recall?: string;
  follow_up?: string;
};

export type RuleEngine = {
  age_group: string;
  risk_score: number;
  risk_level: RiskBand;
  bmi?: number | null;
  bmi_category?: string | null;
  waist_elevated?: boolean | null;
  dds_score?: number | null;
  dds_max?: number | null;
  dds_status?: string | null;
  care_gap_status: string;
  care_gap_reason?: string;
  next_due_date?: string | null;
  factors: Factor[];
  pathway?: Pathway | null;
  safeguards_notes?: string[];
  data_quality_notes?: string[];
};

export type Engagement = {
  probability: number | null;
  model_name?: string;
  model_version?: string;
  active_model?: string;
  top_factors?: { feature: string; contribution: number }[];
  note?: string;
};

export type Assessment = {
  person: {
    person_id: string;
    age_years: number;
    age_band?: string;
    sex: string;
    preferred_language?: string;
    nationality_group?: string;
    settlement_type?: string;
    household_size?: number;
    preferred_contact_channel?: string;
    outreach_consent_status?: string;
    reported_access_barrier?: string;
    insurance_access_category?: string;
  };
  measurements?: Record<string, number | string | null>;
  screening_history?: Record<string, number>;
  rule_engine: RuleEngine;
  priority: {
    score: number;
    band: RiskBand;
    care_gap: string;
    pathway?: string | null;
    note?: string;
  };
  engagement: Engagement;
  message: {
    language: string;
    language_label?: string;
    audience?: string;
    reason_codes?: string[];
    text: string;
    note?: string;
  };
  synthetic_data?: boolean;
  synthetic_warning?: string;
  disclaimer?: string;
};

export type CaseRecord = {
  id: number;
  person_id: string;
  title: string;
  status: "open" | "in_review" | "scheduled" | "closed";
  priority: RiskBand;
  pathway?: string | null;
  owner_id?: number | null;
  owner_name?: string | null;
  summary?: string | null;
  note_count?: number;
  created_at: string;
  updated_at: string;
};

export type UserRecord = {
  id: number;
  name: string;
  email: string;
  role: "admin" | "practitioner" | "viewer";
  created_at: string;
};

export type Summary = {
  total_individuals: number;
  sampled_individuals: number;
  sample_note: string;
  small_cohort: boolean;
  kpis: {
    high_priority: number;
    high_priority_pct: number;
    care_gaps: number;
    care_gaps_pct: number;
    well_child_candidates: number;
    adult_screening_candidates: number;
    mean_priority_score: number | null;
    mean_engagement_probability: number | null;
  };
  risk_distribution: Record<string, number>;
  care_gap_distribution: Record<string, number>;
  pathway_distribution: Record<string, number>;
  engagement_distribution: Record<string, number>;
  segments: Record<string, { segment: string; n: number; high: number | string; overdue: number | string; high_rate: number | string; overdue_rate: number | string }[]>;
  synthetic_warning: string;
  disclaimer: string;
};

export type ModelMetrics = {
  active_model?: string;
  split?: Record<string, number | boolean>;
  selection_note?: string;
  models?: Record<
    string,
    {
      test?: {
        overall?: {
          n?: number;
          roc_auc?: number;
          pr_auc?: number;
          brier_score?: number;
          calibration_error?: number;
          precision?: number;
          recall?: number;
          f1?: number;
          top_k?: { fraction: number; k: number; precision_at_k: number; recall_at_k: number | null }[];
        };
      };
      validation?: {
        overall?: {
          roc_auc?: number;
          brier_score?: number;
        };
      };
    }
  >;
  limitations?: string[];
  synthetic_data_caveat?: string;
};

export type EvalReport = {
  status?: string;
  generated_at_utc?: string;
  gate_summary?: { pass?: number; warn?: number; fail?: number };
  models?: Record<
    string,
    {
      active_model?: boolean;
      test?: { overall?: { roc_auc?: number; pr_auc?: number; brier_score?: number; calibration_error?: number; top_k?: { fraction: number; precision_at_k: number; recall_at_k: number | null }[] } };
      robustness?: { baseline_roc_auc?: number; stressed_roc_auc?: number; roc_auc_drop?: number; missing_fraction?: number };
    }
  >;
};
