# Technical Updates

## Model Pipeline — 2026-11-21

### Scope

Implemented the Previa ML engagement-prediction pipeline. Work is limited to
task-specific files; the existing rule engine and Streamlit UI were not modified.

Note: the second prompt file referenced in the request (`.agents/ml-prompt.md`)
does not exist. The actual file is `.agents/ml-prmpt.md`.

### Files added

| File | Purpose |
|---|---|
| `core/config.py` | Paths, random seed, target column, split fractions, leakage blocklist |
| `core/data/pipeline.py` | Load, validate and join the six CSV tables; write data profile |
| `core/data/__init__.py` | Public data helpers; makes `python -m core.data` runnable |
| `core/features.py` | Feature registry, engagement dataset builder, invited-only filter |
| `core/models.py` | Logistic Regression and optional EBM pipelines; 70/15/15 split |
| `core/evaluation.py` | Classification, calibration, top-k, decile and subgroup metrics |
| `core/explainability.py` | Global and local explanations for LR and EBM |
| `core/train.py` | End-to-end training, evaluation, artifact and report generation |
| `core/tests/test_ml_pipeline.py` | Data, leakage, split and model-fit tests |

### Files updated

| File | Change |
|---|---|
| `requirements.txt` | Added `scikit-learn`, `joblib`, `interpret` |
| `pyproject.toml` | Added the same ML dependencies |

### Data inspection findings

- All six tables load with expected row counts and zero orphan keys.
- All primary keys are unique; no duplicate rows.
- No validation warnings: dates parse, ranges are plausible.
- Actual keys use `person_id`, not `individual_id`.
- The dataset is synthetic and generated with seed `20261121`.

### Target definition

- Target: `screening_completed_after_invitation_simulated`.
- 42,621 people were never invited and therefore have a structurally false
  outcome. These rows are excluded.
- Training population: 57,379 invited people.
- Positive rate among invited: 56.4%.
- Split: 40,165 train / 8,607 validation / 8,607 test, stratified.

### Leakage controls

Excluded from model inputs:

- `person_id` and all record identifiers
- `outreach_invited_simulated`
- `outreach_accepted_simulated`
- `screening_completed_after_invitation_simulated` (target)
- `days_invitation_to_action_simulated`
- `followup_completed_simulated`
- `outcome_source`

Because there is no invitation timestamp, baseline assessments (`visit_number == 1`)
are used. Screening events are reduced to count summaries. Missing numeric values
are imputed with explicit missing-value indicators.

### Actual test metrics

| Model | ROC-AUC | PR-AUC | Brier | ECE |
|---|---:|---:|---:|---:|
| Logistic Regression | 0.674 | 0.682 | 0.218 | 0.011 |
| EBM | 0.677 | 0.686 | 0.217 | — |

Active model: **Logistic Regression**. EBM is selected only if it lowers Brier
score by at least 0.01 without a meaningful ROC-AUC loss, so the small EBM gain
does not justify switching the default.

Strongest signals are engagement context, not clinical measurements:

- `outreach_consent_status` (especially `opted_out`)
- `reported_access_barrier`
- `settlement_type_simulated` (remote lower)
- distance to care

This matches the synthetic generation pattern and must not be interpreted as a
clinical finding.

### Outputs

- `artifacts/logistic_regression/model.joblib`
- `artifacts/ebm/model.joblib`
- `artifacts/*/metadata.json`
- `reports/data_profile.md`
- `reports/model_comparison.json`
- `reports/subgroup_evaluation.json`
- `reports/feature_importance.json`
- `reports/training_summary.json`

### Commands

```bash
python -m core.data      # load, validate, join and write data profile
python -m core.train     # train, evaluate, save artifacts and reports
pytest -q                # full test suite
```

### Validation status

- `python -m core.data` ran successfully.
- `python -m core.train` ran successfully for both models.
- Full test suite: 40 passed.

### Limitations and next steps

- All data and outcomes are synthetic; metrics describe the simulation only.
- Subgroup cells below 100 are suppressed; no fairness claim is made.
- No invitation timestamp exists; temporal validity of the baseline assumption
  is unverified.
- Next: shared service/inference layer, FastAPI endpoints, Streamlit wiring,
  and connecting engagement output to the existing preventive rule engine.
