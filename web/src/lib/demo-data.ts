import type {
  Assessment,
  CaseRecord,
  EvalReport,
  ModelMetrics,
  Summary,
  UserRecord,
} from "./types";

/**
 * Static fallback used when the FastAPI service is not running.
 * Numbers mirror the synthetic dataset and the latest local eval report.
 */

export const demoSummary: Summary = {
  total_individuals: 100000,
  sampled_individuals: 2000,
  sample_note: "Distributions computed on a deterministic sample of 2,000 of 100,000 people.",
  small_cohort: false,
  kpis: {
    high_priority: 1127,
    high_priority_pct: 56.4,
    care_gaps: 716,
    care_gaps_pct: 35.8,
    well_child_candidates: 493,
    adult_screening_candidates: 1507,
    mean_priority_score: 53.0,
    mean_engagement_probability: 0.495,
  },
  risk_distribution: { high: 1127, moderate: 567, low: 306 },
  care_gap_distribution: {
    "Unknown (no date)": 718,
    Overdue: 716,
    "Up to date": 472,
    "Due soon": 94,
  },
  pathway_distribution: {
    "Adult comprehensive screening + preventive actions": 1507,
    "Well-Child Visit + growth & micronutrient focus": 493,
  },
  engagement_distribution: { low: 489, moderate: 684, high: 827, unknown: 0 },
  segments: {
    age_group: [
      { segment: "adult", n: 1507, high: 861, overdue: 558, high_rate: 57.1, overdue_rate: 37.0 },
      { segment: "child", n: 493, high: 266, overdue: 158, high_rate: 54.0, overdue_rate: 32.0 },
    ],
    sex: [
      { segment: "female", n: 1018, high: 618, overdue: 381, high_rate: 60.7, overdue_rate: 37.4 },
      { segment: "male", n: 982, high: 509, overdue: 335, high_rate: 51.8, overdue_rate: 34.1 },
    ],
    location: [
      { segment: "remote", n: 402, high: 221, overdue: 151, high_rate: 55.0, overdue_rate: 37.6 },
      { segment: "suburban", n: 714, high: 407, overdue: 249, high_rate: 57.0, overdue_rate: 34.9 },
      { segment: "urban", n: 884, high: 499, overdue: 316, high_rate: 56.4, overdue_rate: 35.7 },
    ],
  },
  synthetic_warning:
    "Synthetic population. Simulated engagement, not clinical risk or real outcomes.",
  disclaimer:
    "This is population prioritisation support only. It is not a diagnosis. Final clinical decisions rest with the qualified healthcare provider.",
};

export const demoModelMetrics: ModelMetrics = {
  active_model: "logistic_regression",
  split: { train: 40165, validation: 8607, test: 8607, stratified: true, random_seed: 20261121 },
  selection_note:
    "Logistic regression is the default because it is interpretable and well calibrated. EBM is selected only if it lowers test Brier score by at least 0.01 without a meaningful ROC-AUC loss.",
  models: {
    logistic_regression: {
      test: {
        overall: {
          n: 8607,
          roc_auc: 0.674,
          pr_auc: 0.682,
          brier_score: 0.218,
          calibration_error: 0.011,
          precision: 0.654,
          recall: 0.817,
          f1: 0.727,
          top_k: [
            { fraction: 0.1, k: 861, precision_at_k: 0.735, recall_at_k: 0.13 },
            { fraction: 0.2, k: 1722, precision_at_k: 0.695, recall_at_k: 0.246 },
          ],
        },
      },
      validation: { overall: { roc_auc: 0.688, brier_score: 0.215 } },
    },
    ebm: {
      test: {
        overall: {
          n: 8607,
          roc_auc: 0.677,
          pr_auc: 0.686,
          brier_score: 0.217,
          calibration_error: 0.013,
          precision: 0.656,
          recall: 0.819,
          f1: 0.729,
          top_k: [
            { fraction: 0.1, k: 861, precision_at_k: 0.739, recall_at_k: 0.132 },
            { fraction: 0.2, k: 1722, precision_at_k: 0.714, recall_at_k: 0.253 },
          ],
        },
      },
      validation: { overall: { roc_auc: 0.687, brier_score: 0.216 } },
    },
  },
  limitations: [
    "All data and outcomes are synthetic; metrics describe the simulation only.",
    "Random IID splits can be optimistic when synthetic outcomes share generators with inputs.",
    "No invitation timestamp exists; baseline assessments are assumed available at invitation time.",
    "Engagement is not clinical risk and must never deprioritise preventive care.",
  ],
  synthetic_data_caveat:
    "Synthetic outcomes are not evidence of real-world clinical or behavioural validity.",
};

export const demoEvals: EvalReport = {
  status: "pass",
  generated_at_utc: "2026-11-27T06:05:13Z",
  gate_summary: { pass: 34, warn: 0, fail: 0 },
  models: {
    logistic_regression: {
      active_model: true,
      test: {
        overall: {
          roc_auc: 0.674,
          pr_auc: 0.682,
          brier_score: 0.218,
          calibration_error: 0.011,
          top_k: [{ fraction: 0.2, precision_at_k: 0.695, recall_at_k: 0.246 }],
        },
      },
      robustness: {
        baseline_roc_auc: 0.664,
        stressed_roc_auc: 0.663,
        roc_auc_drop: 0.0003,
        missing_fraction: 0.1,
      },
    },
    ebm: {
      active_model: false,
      test: {
        overall: {
          roc_auc: 0.677,
          pr_auc: 0.686,
          brier_score: 0.217,
          calibration_error: 0.013,
          top_k: [{ fraction: 0.2, precision_at_k: 0.714, recall_at_k: 0.253 }],
        },
      },
      robustness: {
        baseline_roc_auc: 0.666,
        stressed_roc_auc: 0.666,
        roc_auc_drop: 0.0003,
        missing_fraction: 0.1,
      },
    },
  },
};

export const demoUsers: UserRecord[] = [
  {
    id: 1,
    name: "Programme Admin",
    email: "admin@previa.local",
    role: "admin",
    created_at: "2026-11-27T06:07:21Z",
  },
  {
    id: 2,
    name: "Dr. Noor",
    email: "noor@previa.local",
    role: "practitioner",
    created_at: "2026-11-27T06:07:21Z",
  },
  {
    id: 3,
    name: "Reviewer",
    email: "reviewer@previa.local",
    role: "viewer",
    created_at: "2026-11-27T06:07:21Z",
  },
];

export const demoCases: CaseRecord[] = [
  {
    id: 3,
    person_id: "P000011",
    title: "Recall after missed visit",
    status: "scheduled",
    priority: "high",
    pathway: "Adult comprehensive screening + preventive actions",
    owner_id: 1,
    owner_name: "Programme Admin",
    summary: "Recall scheduled; confirm attendance.",
    note_count: 1,
    created_at: "2026-11-27T06:07:21Z",
    updated_at: "2026-11-27T06:07:21Z",
  },
  {
    id: 1,
    person_id: "P000002",
    title: "Adult screening follow-up",
    status: "in_review",
    priority: "high",
    pathway: "Adult comprehensive screening + preventive actions",
    owner_id: 2,
    owner_name: "Dr. Noor",
    summary: "Invited, accepted, follow-up pending.",
    note_count: 1,
    created_at: "2026-11-26T09:12:00Z",
    updated_at: "2026-11-27T06:07:21Z",
  },
  {
    id: 4,
    person_id: "P000017",
    title: "Diet counselling",
    status: "open",
    priority: "moderate",
    pathway: "Well-Child Visit + growth & micronutrient focus",
    owner_id: null,
    owner_name: null,
    summary: "Low diet diversity; add pulses and leafy vegetables.",
    note_count: 1,
    created_at: "2026-11-27T06:07:21Z",
    updated_at: "2026-11-27T06:07:21Z",
  },
  {
    id: 2,
    person_id: "P000005",
    title: "Child growth review",
    status: "open",
    priority: "moderate",
    pathway: "Well-Child Visit + growth & micronutrient focus",
    owner_id: 2,
    owner_name: "Dr. Noor",
    summary: "Caregiver prefers WhatsApp; diet diversity review.",
    note_count: 1,
    created_at: "2026-11-25T11:00:00Z",
    updated_at: "2026-11-27T06:07:21Z",
  },
];

export const demoAssessmentP000002: Assessment = {
  person: {
    person_id: "P000002",
    age_years: 45,
    age_band: "40_59",
    sex: "male",
    preferred_language: "Bengali",
    nationality_group: "South_Asian",
    settlement_type: "suburban",
    household_size: 3,
    preferred_contact_channel: "App",
    outreach_consent_status: "opted_in",
    reported_access_barrier: "none_reported",
    insurance_access_category: "private",
  },
  measurements: {
    height_cm: 171,
    weight_kg: 64.4,
    bmi: 22,
    waist_cm: 99.5,
    diet_diversity_score_12_groups: 5,
    last_completed_screening_date: null,
  },
  screening_history: {
    screening_events_total: 0,
    screening_events_completed: 0,
    screening_events_missed: 0,
    screening_followup_completed: 0,
    screening_followup_pending: 0,
  },
  rule_engine: {
    age_group: "adult",
    risk_score: 60,
    risk_level: "high",
    bmi: 22,
    bmi_category: "Normal",
    waist_elevated: true,
    dds_score: 1,
    dds_max: 10,
    dds_status: "Low",
    care_gap_status: "Unknown (no date)",
    care_gap_reason:
      "No previous visit date recorded — cannot confirm care is up to date.",
    next_due_date: null,
    factors: [
      {
        label: "Family history",
        detail: "Family history of diabetes, hypertension, cardiovascular disease.",
        weight: 30,
        direction: "risk",
      },
      {
        label: "Low diet diversity",
        detail: "Only 1/10 food groups consumed.",
        weight: 15,
        direction: "risk",
      },
      {
        label: "Central obesity (waist)",
        detail: "Waist 99.5 cm ≥ 90.0 cm Indian cutoff.",
        weight: 15,
        direction: "risk",
      },
    ],
    pathway: {
      label: "Adult comprehensive screening + preventive actions",
      timing: "Book the comprehensive screening within 4 weeks.",
      actions: [
        "Adult comprehensive screening: blood pressure, fasting glucose/diabetes risk, lipids, weight/BMI and waist.",
        "Central-obesity counselling (waist above Indian cutoff).",
        "Prioritise diabetes screening (family history of diabetes).",
      ],
      recall: "Recall per comprehensive screening interval (1–3 years per risk).",
      follow_up:
        "Log screening completion and follow-up of any abnormal result within 4 weeks.",
    },
    safeguards_notes: [
      "Screening history missing — flag may be inflated. Confirm with record before outreach.",
      "Prioritisation score is not a probability of disease and must not be used as a diagnosis.",
    ],
    data_quality_notes: [],
  },
  priority: {
    score: 60,
    band: "high",
    care_gap: "Unknown (no date)",
    pathway: "Adult comprehensive screening + preventive actions",
    note: "Deterministic, explainable prioritisation. Not a diagnosis.",
  },
  engagement: {
    probability: 0.709,
    model_name: "logistic_regression",
    model_version: "0.1.0",
    active_model: "logistic_regression",
    top_factors: [
      { feature: "outreach_consent_status opted_in", contribution: 1.28 },
      { feature: "reported_access_barrier none_reported", contribution: 0.62 },
      { feature: "sex male", contribution: -0.18 },
      { feature: "age_band 40_59", contribution: -0.11 },
    ],
    note: "Simulated engagement prediction. It never lowers preventive priority.",
  },
  message: {
    language: "en",
    language_label: "English",
    audience: "adult",
    reason_codes: ["low_dds", "weight", "family_history"],
    text: "Namaste P000002. Our records suggest a comprehensive health screening could be valuable for you soon. The diet includes few food groups, which can affect nutrient intake. Weight and waist measures suggest a metabolic risk to review. Family history adds to the benefit of an early check. Would you like us to help you book a screening at a time and place that suits you? You may also ask for more information or decline.",
    note: "Suggested message for human review. Nothing is sent automatically.",
  },
  synthetic_data: true,
  synthetic_warning:
    "All records are synthetic. Engagement outcomes are simulated, not observed. The ML model does not predict clinical risk.",
  disclaimer:
    "This is population prioritisation support only. It is not a diagnosis. Final clinical decisions rest with the qualified healthcare provider.",
};

export const demoAssessmentP000005: Assessment = {
  ...demoAssessmentP000002,
  person: {
    person_id: "P000005",
    age_years: 43,
    age_band: "40_59",
    sex: "female",
    preferred_language: "Arabic",
    nationality_group: "MENA_non_UAE",
    settlement_type: "remote",
    household_size: 4,
    preferred_contact_channel: "App",
    outreach_consent_status: "opted_in",
    reported_access_barrier: "none_reported",
    insurance_access_category: "public",
  },
  rule_engine: {
    ...demoAssessmentP000002.rule_engine,
    risk_score: 72,
    bmi: 30.7,
    bmi_category: "Obese",
    waist_elevated: true,
    dds_score: 6,
    dds_status: "Moderate",
    factors: [
      {
        label: "Obesity (Indian BMI cutoff)",
        detail: "BMI 30.7 ≥ 25 kg/m² (Indian obese cutoff).",
        weight: 25,
        direction: "risk",
      },
      {
        label: "Central obesity (waist)",
        detail: "Waist 95.2 cm ≥ 80.0 cm Indian cutoff.",
        weight: 15,
        direction: "risk",
      },
      {
        label: "Family history",
        detail: "Family history of cardiovascular disease.",
        weight: 15,
        direction: "risk",
      },
      {
        label: "Anaemia risk (reproductive-age woman)",
        detail: "Women 15–49 y are prioritised for anaemia screening.",
        weight: 10,
        direction: "risk",
      },
      {
        label: "Moderate diet diversity",
        detail: "6/10 food groups consumed.",
        weight: 7,
        direction: "risk",
      },
    ],
  },
  priority: {
    score: 72,
    band: "high",
    care_gap: "Unknown (no date)",
    pathway: "Adult comprehensive screening + preventive actions",
    note: "Deterministic, explainable prioritisation. Not a diagnosis.",
  },
  engagement: {
    ...demoAssessmentP000002.engagement,
    probability: 0.554,
  },
  message: {
    ...demoAssessmentP000002.message,
    text: "Namaste P000005. Our records suggest a comprehensive health screening could be valuable for you soon. Weight and waist measures suggest a metabolic risk to review. Would you like us to help you book a screening at a time and place that suits you? You may also ask for more information or decline.",
  },
};

export function demoAssessmentFor(id: string): Assessment {
  if (id === "P000005") return demoAssessmentP000005;
  const caseRecord = demoCases.find((item) => item.person_id === id);
  if (caseRecord) {
    return {
      ...demoAssessmentP000002,
      person: {
        ...demoAssessmentP000002.person,
        person_id: id,
      },
      priority: {
        ...demoAssessmentP000002.priority,
        score: caseRecord.priority === "high" ? 68 : 41,
        band: caseRecord.priority,
      },
      rule_engine: {
        ...demoAssessmentP000002.rule_engine,
        risk_score: caseRecord.priority === "high" ? 68 : 41,
        risk_level: caseRecord.priority,
      },
    };
  }
  return demoAssessmentP000002;
}

export const demoHistory = [
  { id: 1, at: "2026-11-27 06:07", actor: "Dr. Noor", action: "Case opened", detail: "Adult screening follow-up for P000002." },
  { id: 2, at: "2026-11-27 06:07", actor: "Dr. Noor", action: "Message drafted", detail: "Choice-based English message generated; not sent." },
  { id: 3, at: "2026-11-26 14:20", actor: "Programme Admin", action: "Recall scheduled", detail: "P000011 recall logged as scheduled." },
  { id: 4, at: "2026-11-25 11:00", actor: "Dr. Noor", action: "Diet note added", detail: "P000017 diet counselling case opened." },
];
