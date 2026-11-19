# Data Profile

Generated from the synthetic PreventIQ population v1 dataset.
All records are synthetic; outcomes are simulated, not observed.

## Tables

| Table | Rows | Columns | Duplicate rows | Columns with missing values |
|---|---:|---:|---:|---:|
| individuals | 100,000 | 21 | 0 | 0 |
| assessments | 165,000 | 42 | 0 | 8 |
| family_history | 100,000 | 8 | 0 | 0 |
| exposure_profiles | 100,000 | 8 | 0 | 0 |
| screening_events | 135,962 | 9 | 0 | 0 |
| engagement_outcomes | 100,000 | 9 | 0 | 1 |

## Validation checks

| Check | Status | Detail |
|---|---|---|
| individuals: has primary key person_id | pass | columns=21 |
| individuals: unique person_id | pass | duplicate keys=0 |
| assessments: has primary key assessment_id | pass | columns=42 |
| assessments: unique assessment_id | pass | duplicate keys=0 |
| family_history: has primary key family_history_id | pass | columns=8 |
| family_history: unique family_history_id | pass | duplicate keys=0 |
| exposure_profiles: has primary key exposure_profile_id | pass | columns=8 |
| exposure_profiles: unique exposure_profile_id | pass | duplicate keys=0 |
| screening_events: has primary key screening_event_id | pass | columns=9 |
| screening_events: unique screening_event_id | pass | duplicate keys=0 |
| engagement_outcomes: has primary key outcome_record_id | pass | columns=9 |
| engagement_outcomes: unique outcome_record_id | pass | duplicate keys=0 |
| assessments: person_id reference | pass | orphan rows=0 |
| family_history: person_id reference | pass | orphan rows=0 |
| exposure_profiles: person_id reference | pass | orphan rows=0 |
| screening_events: person_id reference | pass | orphan rows=0 |
| engagement_outcomes: person_id reference | pass | orphan rows=0 |
| assessments: parse assessment_date | pass | invalid dates=0 |
| screening_events: parse event_date | pass | invalid dates=0 |
| assessments: bmi_kg_m2 range | pass | outside [5, 80]=0 |
| assessments: height_cm range | pass | outside [30, 250]=0 |
| assessments: weight_kg range | pass | outside [1, 400]=0 |
| assessments: systolic_bp_mmHg_if_measured range | pass | outside [50, 300]=0 |
| assessments: diastolic_bp_mmHg_if_measured range | pass | outside [20, 200]=0 |
| assessments: hba1c_percent_if_measured range | pass | outside [2, 20]=0 |
| assessments: hemoglobin_g_dl_if_measured range | pass | outside [1, 25]=0 |
| individuals: age_years range | pass | outside [0, 120]=0 |

## Missingness (columns with nulls)

### assessments
- `waist_circumference_cm`: 39,756 (24.1%)
- `pediatric_bmi_for_age_z_simulated`: 125,244 (75.9%)
- `pediatric_height_for_age_z_simulated`: 125,244 (75.9%)
- `pediatric_weight_for_age_z_simulated`: 125,244 (75.9%)
- `systolic_bp_mmHg_if_measured`: 46,341 (28.1%)
- `diastolic_bp_mmHg_if_measured`: 46,341 (28.1%)
- `hba1c_percent_if_measured`: 95,736 (58.0%)
- `hemoglobin_g_dl_if_measured`: 107,704 (65.3%)

### engagement_outcomes
- `days_invitation_to_action_simulated`: 67,630 (67.6%)

## Engagement target

- Target column: `screening_completed_after_invitation_simulated`
- Total people: 100,000
- Invited people: 57,379 (57.4%)
- Positive outcomes among invited: 32,370 (56.4%)

### Invitation status

- `True`: 57,379
- `False`: 42,621

### Target distribution among invited people

- `True`: 32,370
- `False`: 25,009

## Modelling implications

- People who were not invited cannot complete screening after an invitation, so the engagement models are trained on the invited subset only.
- The baseline assessment is used because the engagement table has no invitation date. Post-invitation fields (acceptance, completion, follow-up, days-to-action) are excluded to avoid target leakage.
- Synthetic outcomes may have been generated from the same self-reported context used as model input. Any performance number describes this simulation only.
