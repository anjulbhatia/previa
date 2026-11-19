# ML Evaluation Report

Generated: `2026-11-27T06:05:13.609430+00:00`

**Overall status: `PASS`**

- Dataset: PreventIQ Synthetic Population v1 (synthetic)
- Target: `screening_completed_after_invitation_simulated`
- Split: train 40,165 / validation 8,607 / test 8,607
- Features: 51
- Gates: 34 pass, 0 warn, 0 fail

## Model metrics (held-out test split)

| Model | Active | ROC-AUC | PR-AUC | Brier | ECE | Precision@20% | Recall@20% |
|---|---:|---:|---:|---:|---:|---:|---:|
| ebm | no | 0.677 | 0.686 | 0.217 | 0.013 | 0.714 | 0.253 |
| logistic_regression | yes | 0.674 | 0.682 | 0.218 | 0.011 | 0.695 | 0.246 |

## Gates

| Gate | Status | Value | Threshold | Detail |
|---|---|---|---|---|
| leakage_columns_absent | pass | `[]` | `[]` | No identifier, target or post-invitation columns are used as features. |
| invited_only_population | pass | `57379` | `>0` | Engagement training rows are invited people only. |
| single_row_per_person | pass | `True` | `True` | Feature index has one row per person. |
| train_validation_test_sizes | pass | `{'train': 40165, 'validation': 8607, 'test': 8607}` | `70/15/15` | Stratified 70/15/15 split sizes are within one percentage point. |
| model_artifact_present | pass | `['ebm', 'logistic_regression']` | `>0` | At least one saved model artifact was found. |
| active_model_artifact_present | pass | `logistic_regression` | `['ebm', 'logistic_regression']` | The active model named in the comparison report has a saved artifact. |
| artifact_metadata_target | pass | `screening_completed_after_invitation_simulated` | `screening_completed_after_invitation_simulated` | Artifact metadata target matches the configured engagement target. |
| artifact_feature_set | pass | `v1` | `v1` | Artifact was trained on feature-set v1. |
| test_roc_auc_floor | pass | `0.6768` | `0.62` | Held-out ROC-AUC floor. |
| test_pr_auc_floor | pass | `0.6861` | `0.62` | Held-out PR-AUC floor. |
| test_brier_ceiling | pass | `0.2175` | `0.24` | Held-out Brier score ceiling (lower is better). |
| test_ece_ceiling | pass | `0.0125` | `0.05` | Expected calibration error ceiling. |
| top20_precision_floor | pass | `0.7137` | `0.6` | Precision among the highest-risk 20% of test people. |
| top20_recall_floor | pass | `0.2531` | `0.2` | Recall among the highest-risk 20% of test people. |
| validation_test_auc_gap | pass | `0.0101` | `0.05` | Validation and test ROC-AUC should be close on an IID split. |
| validation_test_brier_gap | pass | `0.0018` | `0.02` | Validation and test Brier scores should be close. |
| prediction_determinism | pass | `True` | `True` | Repeated predictions on the same rows are identical. |
| subgroup_report_present | pass | `['age_band', 'sex', 'preferred_language', 'nationality_group_simulated', 'settlement_type_simulated']` | `None` | Subgroup metrics are reported for age band, sex, language, nationality and settlement. |
| subgroup_small_cells_suppressed | pass | `True` | `True` | Small-cell suppression mechanism works (verified on a synthetic cell). Test split suppressed cells=0. |
| missingness_robustness | pass | `0.0003` | `0.03` | ROC-AUC drop after masking 10% of numeric inputs. |
| artifact_metadata_target | pass | `screening_completed_after_invitation_simulated` | `screening_completed_after_invitation_simulated` | Artifact metadata target matches the configured engagement target. |
| artifact_feature_set | pass | `v1` | `v1` | Artifact was trained on feature-set v1. |
| test_roc_auc_floor | pass | `0.6744` | `0.62` | Held-out ROC-AUC floor. |
| test_pr_auc_floor | pass | `0.6821` | `0.62` | Held-out PR-AUC floor. |
| test_brier_ceiling | pass | `0.2176` | `0.24` | Held-out Brier score ceiling (lower is better). |
| test_ece_ceiling | pass | `0.0114` | `0.05` | Expected calibration error ceiling. |
| top20_precision_floor | pass | `0.6951` | `0.6` | Precision among the highest-risk 20% of test people. |
| top20_recall_floor | pass | `0.2465` | `0.2` | Recall among the highest-risk 20% of test people. |
| validation_test_auc_gap | pass | `0.0135` | `0.05` | Validation and test ROC-AUC should be close on an IID split. |
| validation_test_brier_gap | pass | `0.0023` | `0.02` | Validation and test Brier scores should be close. |
| prediction_determinism | pass | `True` | `True` | Repeated predictions on the same rows are identical. |
| subgroup_report_present | pass | `['age_band', 'sex', 'preferred_language', 'nationality_group_simulated', 'settlement_type_simulated']` | `None` | Subgroup metrics are reported for age band, sex, language, nationality and settlement. |
| subgroup_small_cells_suppressed | pass | `True` | `True` | Small-cell suppression mechanism works (verified on a synthetic cell). Test split suppressed cells=0. |
| missingness_robustness | pass | `0.0003` | `0.03` | ROC-AUC drop after masking 10% of numeric inputs. |

## Robustness

- **ebm**: ROC-AUC 0.666 → 0.666 after masking 10% of numeric inputs (drop 0.000).
- **logistic_regression**: ROC-AUC 0.664 → 0.663 after masking 10% of numeric inputs (drop 0.000).

## Limitations

- All data and outcomes are synthetic; metrics describe the simulation only.
- Random IID splits on synthetic data can be optimistic if the target was generated from overlapping variables.
- No invitation timestamp exists; baseline assessments are assumed available at invitation time.
- The engagement model is not a clinical risk model and must not be used to deprioritise care.
- Subgroup cells below 100 are suppressed; no fairness or clinical validity claim is made.
