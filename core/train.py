"""Train, evaluate and save the engagement models.

Run with:
    python -m core.train

Outputs:
    artifacts/logistic_regression/model.joblib
    artifacts/ebm/model.joblib
    reports/data_profile.md
    reports/model_comparison.json
    reports/subgroup_evaluation.json
    reports/feature_importance.json
"""

from __future__ import annotations

import json

from core import config
from core.utils import json_safe, utc_now_iso
from core.data.pipeline import build_person_level, load_tables, validate_tables, write_data_profile
from core.evaluation import evaluate_model
from core.explainability import (
    ebm_global_importance,
    ebm_local_explanation,
    logistic_global_importance,
    logistic_local_explanation,
)
from core.features import (
    BOOLEAN_FEATURES,
    CATEGORICAL_FEATURES,
    FEATURE_REGISTRY,
    NUMERIC_FEATURES,
    build_engagement_dataset,
)
from core.models import build_ebm, build_logistic_regression, save_model, split_dataset

MODEL_VERSION = "0.1.0"


def _write_json(path, payload) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(json_safe(payload), indent=2), encoding="utf-8")


def _select_active_model(logistic_results: dict, ebm_results: dict | None) -> str:
    """Prefer logistic regression unless EBM clearly improves calibration."""
    if ebm_results is None:
        return "logistic_regression"
    logistic_brier = logistic_results["test"]["overall"]["brier_score"]
    ebm_brier = ebm_results["test"]["overall"]["brier_score"]
    logistic_auc = logistic_results["test"]["overall"]["roc_auc"]
    ebm_auc = ebm_results["test"]["overall"]["roc_auc"]
    if ebm_brier is not None and logistic_brier is not None:
        if ebm_brier <= logistic_brier - 0.01 and ebm_auc >= logistic_auc - 0.005:
            return "ebm"
    return "logistic_regression"


def _model_metadata(name: str, size: int, metrics: dict, active: bool) -> dict:
    return {
        "model_name": name,
        "model_version": MODEL_VERSION,
        "training_date_utc": utc_now_iso(),
        "target": config.TARGET_COLUMN,
        "target_definition": (
            "Simulated completion of screening after an invitation, among people "
            "who were invited. Not a real clinical or behavioural outcome."
        ),
        "feature_set_version": config.FEATURE_SET_VERSION,
        "training_rows": size,
        "metrics": metrics,
        "active_model": active,
        "synthetic_data_warning": (
            "All data and outcomes are synthetic. Metrics describe simulation "
            "behaviour only and must not be read as clinical validity."
        ),
    }


def main() -> dict:
    print("Loading and validating data ...")
    tables = load_tables()
    checks = validate_tables(tables)
    people = build_person_level(tables)
    profile_path = write_data_profile(tables, checks, people)
    print(f"  data profile: {profile_path}")

    print("Building engagement dataset ...")
    features, target, subgroups, invited = build_engagement_dataset(tables)
    print(f"  invited rows: {len(features):,}; positive rate: {target.mean():.1%}")

    split = split_dataset(features, target, subgroups)
    X_train, y_train, _ = split["train"]
    X_val, y_val, groups_val = split["validation"]
    X_test, y_test, groups_test = split["test"]
    print(f"  train={len(X_train):,} validation={len(X_val):,} test={len(X_test):,}")

    results = {}
    pipelines = {}

    print("Training logistic regression ...")
    logistic = build_logistic_regression()
    logistic.fit(X_train, y_train)
    pipelines["logistic_regression"] = logistic
    results["logistic_regression"] = {
        "validation": evaluate_model(logistic, X_val, y_val, groups_val),
        "test": evaluate_model(logistic, X_test, y_test, groups_test),
    }
    print(
        "  test ROC-AUC={roc_auc:.3f} Brier={brier_score:.3f} PR-AUC={pr_auc:.3f}".format(
            **results["logistic_regression"]["test"]["overall"]
        )
    )

    print("Training EBM (optional) ...")
    ebm = build_ebm()
    if ebm is None:
        print("  EBM skipped: InterpretML is not installed.")
    else:
        ebm.fit(X_train, y_train)
        pipelines["ebm"] = ebm
        results["ebm"] = {
            "validation": evaluate_model(ebm, X_val, y_val, groups_val),
            "test": evaluate_model(ebm, X_test, y_test, groups_test),
        }
        print(
            "  test ROC-AUC={roc_auc:.3f} Brier={brier_score:.3f} PR-AUC={pr_auc:.3f}".format(
                **results["ebm"]["test"]["overall"]
            )
        )

    active_model = _select_active_model(results["logistic_regression"], results.get("ebm"))
    print(f"Active model: {active_model}")

    # Save model artifacts.
    artifact_metadata = {}
    for name, pipeline in pipelines.items():
        folder = config.ARTIFACTS_DIR / name
        save_model(pipeline, folder / "model.joblib")
        metadata = _model_metadata(
            name=name,
            size=len(X_train),
            metrics={"validation": results[name]["validation"]["overall"],
                     "test": results[name]["test"]["overall"]},
            active=name == active_model,
        )
        _write_json(folder / "metadata.json", metadata)
        artifact_metadata[name] = metadata
        print(f"  saved: {folder / 'model.joblib'}")

    # Comparison report.
    comparison = {
        "generated_at_utc": utc_now_iso(),
        "dataset": "PreventIQ Synthetic Population v1 (synthetic)",
        "target": config.TARGET_COLUMN,
        "target_population": "invited people only",
        "split": {
            "train": len(X_train),
            "validation": len(X_val),
            "test": len(X_test),
            "stratified": True,
            "random_seed": config.RANDOM_SEED,
        },
        "feature_set_version": config.FEATURE_SET_VERSION,
        "active_model": active_model,
        "selection_note": (
            "Logistic regression is the default because it is interpretable and "
            "well calibrated. EBM is selected only if it lowers test Brier score "
            "by at least 0.01 without a meaningful ROC-AUC loss."
        ),
        "models": results,
        "feature_registry": FEATURE_REGISTRY,
        "excluded_leakage_columns": config.LEAKAGE_COLUMNS,
        "synthetic_data_caveat": (
            "Synthetic outcomes may have been generated from some of the same "
            "self-reported variables used as features. Random-split performance can "
            "therefore be optimistic and is not evidence of real-world validity."
        ),
        "limitations": [
            "No invitation timestamp exists, so baseline assessment values are assumed available at invitation time.",
            "Screening events have no reliable link to the invitation date; only count summaries are used.",
            "Missing clinical values are explicitly imputed with missing-value indicators rather than treated as normal.",
            "Small subgroup cells (<100) are suppressed and no fairness claim is made.",
        ],
    }
    comparison_path = config.REPORTS_DIR / "model_comparison.json"
    _write_json(comparison_path, comparison)
    print(f"Comparison report: {comparison_path}")

    # Test-set subgroup report.
    subgroup_report = {
        "generated_at_utc": utc_now_iso(),
        "split": "test",
        "minimum_cell_size": config.MIN_SUBGROUP_SIZE,
        "models": {name: results[name]["test"]["subgroups"] for name in results},
        "note": (
            "Subgroups below the minimum cell size are suppressed. Absence of a "
            "warning does not establish fairness or clinical validity."
        ),
    }
    subgroup_path = config.REPORTS_DIR / "subgroup_evaluation.json"
    _write_json(subgroup_path, subgroup_report)
    print(f"Subgroup report: {subgroup_path}")

    # Global and one local explanation per model.
    example = X_test.iloc[[0]]
    importance = {
        "logistic_regression": {
            "global": logistic_global_importance(logistic),
            "local_example": logistic_local_explanation(logistic, example),
        }
    }
    if "ebm" in pipelines:
        importance["ebm"] = {
            "global": ebm_global_importance(pipelines["ebm"]),
            "local_example": ebm_local_explanation(pipelines["ebm"], example),
        }
    importance_path = config.REPORTS_DIR / "feature_importance.json"
    _write_json(importance_path, importance)
    print(f"Feature importance: {importance_path}")

    # Quick machine-readable summary.
    summary = {
        "active_model": active_model,
        "target": config.TARGET_COLUMN,
        "models": {
            name: {
                "test": results[name]["test"]["overall"],
                "validation": results[name]["validation"]["overall"],
            }
            for name in results
        },
        "artifacts": artifact_metadata,
    }
    _write_json(config.REPORTS_DIR / "training_summary.json", summary)
    return summary


if __name__ == "__main__":
    main()
