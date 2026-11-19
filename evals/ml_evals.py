"""Evaluation harness for the Previa ML engagement pipeline.

This is a *gate-based* evaluation suite, not a set of unit tests. It rebuilds the
deterministic 70/15/15 split, loads the saved model artifacts, and checks:

1. Artifact and metadata integrity.
2. Leakage controls (no identifiers / post-invitation / target columns).
3. Discrimination and calibration floors on the held-out test split.
4. Operational usefulness (precision/recall at top-k capacity).
5. Validation-to-test stability.
6. Subgroup reporting and small-cell suppression.
7. Prediction determinism.
8. Missing-value robustness (stress test).

Outputs ``reports/ml_evals.json`` and ``reports/ml_evals.md``.

Usage
-----
    python -m evals.ml_evals            # run, write reports, print summary
    python -m evals.ml_evals --json     # print the full JSON artefact
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from core import config
from core.data.pipeline import load_tables
from core.evaluation import evaluate_model, evaluate_predictions
from core.features import NUMERIC_FEATURES, build_engagement_dataset
from core.models import load_model, split_dataset
from core.utils import json_safe, read_json, utc_now_iso

PASS = "pass"
WARN = "warn"
FAIL = "fail"

MISSINGNESS_FRACTION = 0.10
ROBUSTNESS_ROWS = 4000


def _gate(
    name: str,
    ok: bool,
    detail: str,
    value: Any = None,
    threshold: Any = None,
    warn_only: bool = False,
) -> dict:
    status = PASS if ok else (WARN if warn_only else FAIL)
    return {
        "name": name,
        "status": status,
        "detail": detail,
        "value": value,
        "threshold": threshold,
    }


def _read_json(path: Path) -> dict:
    return read_json(path, default={})


# Back-compat alias; JSON-safety lives in core.utils.json_safe.
_json_safe = json_safe


def capacity_table(y_true, y_prob, thresholds=(0.3, 0.4, 0.5, 0.6, 0.7)) -> list[dict]:
    """Precision / recall / coverage at fixed probability thresholds."""
    y_true = np.asarray(y_true)
    y_prob = np.asarray(y_prob)
    rows = []
    for threshold in thresholds:
        selected = y_prob >= threshold
        coverage = float(selected.mean())
        if not selected.any():
            precision = recall = None
        else:
            precision = float(y_true[selected].mean())
            positives = int(y_true.sum())
            recall = float(y_true[selected].sum() / positives) if positives else None
        rows.append(
            {
                "threshold": threshold,
                "coverage": round(coverage, 4),
                "precision": None if precision is None else round(precision, 4),
                "recall": None if recall is None else round(recall, 4),
            }
        )
    return rows


def missingness_stress(
    frame: pd.DataFrame,
    target: pd.Series,
    model,
    rows: int = ROBUSTNESS_ROWS,
    fraction: float = MISSINGNESS_FRACTION,
    seed: int = config.RANDOM_SEED,
) -> dict:
    """Mask a fraction of numeric inputs and measure ROC-AUC degradation."""
    from sklearn.metrics import roc_auc_score

    rng = np.random.default_rng(seed)
    sample = frame.sample(n=min(rows, len(frame)), random_state=seed)
    y = target.loc[sample.index].astype(int)

    baseline = model.predict_proba(sample)[:, 1]
    baseline_auc = float(roc_auc_score(y, baseline))

    stressed = sample.copy()
    numeric = [c for c in NUMERIC_FEATURES if c in stressed.columns]
    mask = rng.random((len(stressed), len(numeric))) < fraction
    for position, column in enumerate(numeric):
        stressed.loc[mask[:, position], column] = np.nan

    stressed_prob = model.predict_proba(stressed)[:, 1]
    stressed_auc = float(roc_auc_score(y, stressed_prob))
    return {
        "n": int(len(sample)),
        "missing_fraction": fraction,
        "baseline_roc_auc": round(baseline_auc, 4),
        "stressed_roc_auc": round(stressed_auc, 4),
        "roc_auc_drop": round(baseline_auc - stressed_auc, 4),
        "mean_prediction_shift": round(
            float(np.abs(baseline - stressed_prob).mean()), 4
        ),
    }


def _evaluate_artifact(
    name: str,
    model,
    X_val,
    y_val,
    groups_val,
    X_test,
    y_test,
    groups_test,
    metadata: dict,
    comparison: dict,
) -> dict:
    validation = evaluate_model(model, X_val, y_val, groups_val)
    test = evaluate_model(model, X_test, y_test, groups_test)
    probabilities = model.predict_proba(X_test)[:, 1]
    repeated = model.predict_proba(X_test)[:, 1]

    operational = test["overall"]
    gates: list[dict] = []

    gates.append(
        _gate(
            "artifact_metadata_target",
            metadata.get("target") == config.TARGET_COLUMN,
            "Artifact metadata target matches the configured engagement target.",
            metadata.get("target"),
            config.TARGET_COLUMN,
        )
    )
    gates.append(
        _gate(
            "artifact_feature_set",
            metadata.get("feature_set_version") == config.FEATURE_SET_VERSION,
            f"Artifact was trained on feature-set {config.FEATURE_SET_VERSION}.",
            metadata.get("feature_set_version"),
            config.FEATURE_SET_VERSION,
        )
    )

    roc_auc = float(operational["roc_auc"])
    pr_auc = float(operational["pr_auc"])
    brier = float(operational["brier_score"])
    ece = float(operational["calibration_error"])

    gates.append(_gate("test_roc_auc_floor", roc_auc >= 0.62, "Held-out ROC-AUC floor.", round(roc_auc, 4), 0.62))
    gates.append(_gate("test_pr_auc_floor", pr_auc >= 0.62, "Held-out PR-AUC floor.", round(pr_auc, 4), 0.62))
    gates.append(_gate("test_brier_ceiling", brier <= 0.24, "Held-out Brier score ceiling (lower is better).", round(brier, 4), 0.24))
    gates.append(_gate("test_ece_ceiling", ece <= 0.05, "Expected calibration error ceiling.", round(ece, 4), 0.05))

    top20 = next((row for row in operational["top_k"] if row["fraction"] == 0.20), None)
    if top20:
        gates.append(
            _gate(
                "top20_precision_floor",
                float(top20["precision_at_k"] or 0) >= 0.60,
                "Precision among the highest-risk 20% of test people.",
                round(float(top20["precision_at_k"]), 4),
                0.60,
            )
        )
        gates.append(
            _gate(
                "top20_recall_floor",
                float(top20["recall_at_k"] or 0) >= 0.20,
                "Recall among the highest-risk 20% of test people.",
                round(float(top20["recall_at_k"]), 4),
                0.20,
            )
        )

    val_auc = float(validation["overall"]["roc_auc"])
    val_brier = float(validation["overall"]["brier_score"])
    gates.append(
        _gate(
            "validation_test_auc_gap",
            abs(val_auc - roc_auc) <= 0.05,
            "Validation and test ROC-AUC should be close on an IID split.",
            round(abs(val_auc - roc_auc), 4),
            0.05,
        )
    )
    gates.append(
        _gate(
            "validation_test_brier_gap",
            abs(val_brier - brier) <= 0.02,
            "Validation and test Brier scores should be close.",
            round(abs(val_brier - brier), 4),
            0.02,
        )
    )

    deterministic = bool(np.allclose(probabilities, repeated))
    gates.append(
        _gate(
            "prediction_determinism",
            deterministic,
            "Repeated predictions on the same rows are identical.",
            deterministic,
            True,
        )
    )

    subgroup_columns = list(test["subgroups"].keys())
    suppressed = sum(v.get("suppressed_cells", 0) for v in test["subgroups"].values())
    suppression_works = _suppression_selftest()
    gates.append(
        _gate(
            "subgroup_report_present",
            bool(subgroup_columns),
            "Subgroup metrics are reported for age band, sex, language, nationality and settlement.",
            subgroup_columns,
            None,
        )
    )
    gates.append(
        _gate(
            "subgroup_small_cells_suppressed",
            suppression_works,
            "Small-cell suppression mechanism works (verified on a synthetic cell). "
            f"Test split suppressed cells={suppressed}.",
            suppression_works,
            True,
        )
    )

    stress = missingness_stress(X_test, y_test, model)
    gates.append(
        _gate(
            "missingness_robustness",
            stress["roc_auc_drop"] <= 0.03,
            "ROC-AUC drop after masking 10% of numeric inputs.",
            stress["roc_auc_drop"],
            0.03,
            warn_only=True,
        )
    )

    active = comparison.get("active_model", name) == name
    return {
        "model": name,
        "active_model": active,
        "metadata": metadata,
        "validation": validation,
        "test": test,
        "operational": {
            "capacity_table": capacity_table(y_test, probabilities),
            "top_k": operational["top_k"],
            "deciles": operational["deciles"],
            "calibration_curve": operational["calibration_curve"],
            "confusion_matrix": operational["confusion_matrix"],
        },
        "robustness": stress,
        "gates": gates,
        "status": _overall_status(gates),
    }


def _suppression_selftest() -> bool:
    """Verify that evaluate_subgroups suppresses a cell below the threshold."""
    from core.evaluation import evaluate_subgroups

    n_small, n_large = 5, 150
    y = np.array([0, 1, 0, 1, 0] + [0, 1] * (n_large // 2))
    p = np.linspace(0.1, 0.9, len(y))
    groups = pd.DataFrame(
        {"probe": ["tiny"] * n_small + ["large"] * n_large},
        index=range(len(y)),
    )
    result = evaluate_subgroups(y, p, groups, min_size=config.MIN_SUBGROUP_SIZE)
    return result["probe"]["suppressed_cells"] == 1


def _overall_status(gates: list[dict]) -> str:
    statuses = {g["status"] for g in gates}
    if FAIL in statuses:
        return FAIL
    if WARN in statuses:
        return WARN
    return PASS


def run(write: bool = True) -> dict:
    """Execute the ML evaluation suite and return the artefact as a dict."""
    tables = load_tables()
    features, target, subgroups, invited = build_engagement_dataset(tables)
    split = split_dataset(features, target, subgroups)

    X_train, y_train, _ = split["train"]
    X_val, y_val, groups_val = split["validation"]
    X_test, y_test, groups_test = split["test"]

    comparison = _read_json(config.REPORTS_DIR / "model_comparison.json")
    leakage = sorted(set(features.columns) & set(config.LEAKAGE_COLUMNS))
    dataset_gates = [
        _gate(
            "leakage_columns_absent",
            not leakage,
            "No identifier, target or post-invitation columns are used as features.",
            leakage,
            [],
        ),
        _gate(
            "invited_only_population",
            bool(invited[config.INVITATION_COLUMN].all()),
            "Engagement training rows are invited people only.",
            int(len(invited)),
            ">0",
        ),
        _gate(
            "single_row_per_person",
            bool(features.index.is_unique),
            "Feature index has one row per person.",
            bool(features.index.is_unique),
            True,
        ),
        _gate(
            "train_validation_test_sizes",
            abs(len(X_train) / len(features) - 0.70) < 0.01
            and abs(len(X_val) / len(features) - 0.15) < 0.01
            and abs(len(X_test) / len(features) - 0.15) < 0.01,
            "Stratified 70/15/15 split sizes are within one percentage point.",
            {"train": len(X_train), "validation": len(X_val), "test": len(X_test)},
            "70/15/15",
        ),
    ]

    artifacts = sorted(path for path in config.ARTIFACTS_DIR.iterdir() if path.is_dir())
    models: dict[str, dict] = {}
    for folder in artifacts:
        model_path = folder / "model.joblib"
        metadata_path = folder / "metadata.json"
        if not model_path.exists() or not metadata_path.exists():
            continue
        metadata = _read_json(metadata_path)
        model = load_model(model_path)
        models[folder.name] = _evaluate_artifact(
            folder.name,
            model,
            X_val,
            y_val,
            groups_val,
            X_test,
            y_test,
            groups_test,
            metadata,
            comparison,
        )

    artifact_gates = [
        _gate(
            "model_artifact_present",
            bool(models),
            "At least one saved model artifact was found.",
            list(models),
            ">0",
        ),
        _gate(
            "active_model_artifact_present",
            comparison.get("active_model") in models,
            "The active model named in the comparison report has a saved artifact.",
            comparison.get("active_model"),
            list(models),
        ),
    ]

    all_gates = dataset_gates + artifact_gates
    for result in models.values():
        all_gates.extend(result["gates"])

    report = {
        "generated_at_utc": utc_now_iso(),
        "dataset": "PreventIQ Synthetic Population v1 (synthetic)",
        "target": config.TARGET_COLUMN,
        "split": {
            "train": int(len(X_train)),
            "validation": int(len(X_val)),
            "test": int(len(X_test)),
            "stratified": True,
            "random_seed": config.RANDOM_SEED,
        },
        "feature_count": int(features.shape[1]),
        "leakage_columns_checked": config.LEAKAGE_COLUMNS,
        "dataset_gates": dataset_gates,
        "artifact_gates": artifact_gates,
        "models": models,
        "status": _overall_status(all_gates),
        "gate_summary": {
            "pass": sum(1 for g in all_gates if g["status"] == PASS),
            "warn": sum(1 for g in all_gates if g["status"] == WARN),
            "fail": sum(1 for g in all_gates if g["status"] == FAIL),
        },
        "limitations": [
            "All data and outcomes are synthetic; metrics describe the simulation only.",
            "Random IID splits on synthetic data can be optimistic if the target was generated from overlapping variables.",
            "No invitation timestamp exists; baseline assessments are assumed available at invitation time.",
            "The engagement model is not a clinical risk model and must not be used to deprioritise care.",
            "Subgroup cells below 100 are suppressed; no fairness or clinical validity claim is made.",
        ],
        "synthetic_data_caveat": comparison.get(
            "synthetic_data_caveat",
            "Synthetic outcomes are not evidence of real-world validity.",
        ),
    }
    report = json_safe(report)

    if write:
        config.REPORTS_DIR.mkdir(parents=True, exist_ok=True)
        (config.REPORTS_DIR / "ml_evals.json").write_text(
            json.dumps(report, indent=2), encoding="utf-8"
        )
        (config.REPORTS_DIR / "ml_evals.md").write_text(
            _markdown(report), encoding="utf-8"
        )
    return report


def _markdown(report: dict) -> str:
    lines = [
        "# ML Evaluation Report",
        "",
        f"Generated: `{report['generated_at_utc']}`",
        "",
        f"**Overall status: `{report['status'].upper()}`**",
        "",
        f"- Dataset: {report['dataset']}",
        f"- Target: `{report['target']}`",
        f"- Split: train {report['split']['train']:,} / validation "
        f"{report['split']['validation']:,} / test {report['split']['test']:,}",
        f"- Features: {report['feature_count']}",
        f"- Gates: {report['gate_summary']['pass']} pass, "
        f"{report['gate_summary']['warn']} warn, {report['gate_summary']['fail']} fail",
        "",
        "## Model metrics (held-out test split)",
        "",
        "| Model | Active | ROC-AUC | PR-AUC | Brier | ECE | Precision@20% | Recall@20% |",
        "|---|---:|---:|---:|---:|---:|---:|---:|",
    ]
    for name, result in report["models"].items():
        overall = result["test"]["overall"]
        top20 = next((row for row in overall["top_k"] if row["fraction"] == 0.20), {})
        lines.append(
            f"| {name} | {'yes' if result['active_model'] else 'no'} "
            f"| {overall['roc_auc']:.3f} | {overall['pr_auc']:.3f} "
            f"| {overall['brier_score']:.3f} | {overall['calibration_error']:.3f} "
            f"| {top20.get('precision_at_k', 0):.3f} | {top20.get('recall_at_k', 0):.3f} |"
        )

    lines += ["", "## Gates", "", "| Gate | Status | Value | Threshold | Detail |", "|---|---|---|---|---|"]
    all_gates = report["dataset_gates"] + report["artifact_gates"]
    for result in report["models"].values():
        all_gates.extend(result["gates"])
    for gate in all_gates:
        lines.append(
            f"| {gate['name']} | {gate['status']} | `{gate['value']}` | "
            f"`{gate['threshold']}` | {gate['detail']} |"
        )

    lines += ["", "## Robustness", ""]
    for name, result in report["models"].items():
        stress = result["robustness"]
        lines.append(
            f"- **{name}**: ROC-AUC {stress['baseline_roc_auc']:.3f} → "
            f"{stress['stressed_roc_auc']:.3f} after masking "
            f"{stress['missing_fraction']:.0%} of numeric inputs (drop "
            f"{stress['roc_auc_drop']:.3f})."
        )

    lines += ["", "## Limitations", ""]
    lines += [f"- {item}" for item in report["limitations"]]
    lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="Print the full JSON artefact")
    parser.add_argument("--no-write", action="store_true", help="Do not write report files")
    args = parser.parse_args()

    report = run(write=not args.no_write)
    if args.json:
        print(json.dumps(report, indent=2))
        return

    print(f"Overall status: {report['status'].upper()}")
    print(
        "Gates: {pass} pass, {warn} warn, {fail} fail".format(**report["gate_summary"])
    )
    for name, result in report["models"].items():
        overall = result["test"]["overall"]
        print(
            f"  {name}: ROC-AUC={overall['roc_auc']:.3f} "
            f"PR-AUC={overall['pr_auc']:.3f} Brier={overall['brier_score']:.3f} "
            f"ECE={overall['calibration_error']:.3f} status={result['status']}"
        )
    if not args.no_write:
        print(f"Reports written: {config.REPORTS_DIR / 'ml_evals.json'}")
        print(f"                 {config.REPORTS_DIR / 'ml_evals.md'}")


if __name__ == "__main__":
    main()
