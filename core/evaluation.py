"""Evaluation metrics, calibration and subgroup diagnostics."""

from __future__ import annotations

import math

import numpy as np
import pandas as pd
from sklearn.calibration import calibration_curve
from sklearn.metrics import (
    average_precision_score,
    brier_score_loss,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from core import config


def _clean(value):
    """Convert numpy values to JSON-safe Python values."""
    if value is None:
        return None
    if isinstance(value, (np.integer,)):
        return int(value)
    if isinstance(value, (np.floating, float)):
        return None if math.isnan(float(value)) or math.isinf(float(value)) else float(value)
    return value


def calibration_error(y_true, y_prob, n_bins: int = 10) -> float | None:
    """Expected calibration error using uniform probability bins."""
    y_true = np.asarray(y_true)
    y_prob = np.asarray(y_prob)
    edges = np.linspace(0.0, 1.0, n_bins + 1)
    total = 0.0
    for low, high in zip(edges[:-1], edges[1:]):
        mask = (y_prob >= low) & (y_prob < high)
        if not mask.any():
            continue
        gap = abs(y_true[mask].mean() - y_prob[mask].mean())
        total += gap * mask.mean()
    return float(total)


def top_k_metrics(y_true, y_prob, fraction: float) -> dict:
    y_true = np.asarray(y_true)
    y_prob = np.asarray(y_prob)
    k = max(1, int(math.ceil(len(y_true) * fraction)))
    order = np.argsort(-y_prob)[:k]
    selected = y_true[order]
    positives = int(selected.sum())
    return {
        "k": k,
        "fraction": fraction,
        "precision_at_k": positives / k,
        "recall_at_k": positives / y_true.sum() if y_true.sum() else None,
    }


def decile_table(y_true, y_prob) -> list[dict]:
    frame = pd.DataFrame({"actual": np.asarray(y_true), "predicted": np.asarray(y_prob)})
    frame["decile"] = pd.qcut(frame["predicted"], 10, labels=False, duplicates="drop")
    table = frame.groupby("decile").agg(
        n=("actual", "size"),
        mean_predicted=("predicted", "mean"),
        actual_rate=("actual", "mean"),
    )
    return [
        {
            "decile": int(index) + 1,
            "n": int(row["n"]),
            "mean_predicted": float(row["mean_predicted"]),
            "actual_rate": float(row["actual_rate"]),
        }
        for index, row in table.iterrows()
    ]


def evaluate_predictions(y_true, y_prob, threshold: float = 0.5) -> dict:
    y_true = np.asarray(y_true).astype(int)
    y_prob = np.asarray(y_prob)
    y_pred = (y_prob >= threshold).astype(int)

    result = {
        "n": int(len(y_true)),
        "positive_rate": float(y_true.mean()),
        "threshold": threshold,
        "roc_auc": _clean(roc_auc_score(y_true, y_prob)),
        "pr_auc": _clean(average_precision_score(y_true, y_prob)),
        "brier_score": _clean(brier_score_loss(y_true, y_prob)),
        "precision": _clean(precision_score(y_true, y_pred, zero_division=0)),
        "recall": _clean(recall_score(y_true, y_pred, zero_division=0)),
        "f1": _clean(f1_score(y_true, y_pred, zero_division=0)),
        "accuracy": _clean((y_pred == y_true).mean()),
        "confusion_matrix": confusion_matrix(y_true, y_pred).tolist(),
        "calibration_error": _clean(calibration_error(y_true, y_prob)),
        "top_k": [top_k_metrics(y_true, y_prob, f) for f in (0.10, 0.20)],
        "deciles": decile_table(y_true, y_prob),
    }

    prob_true, prob_pred = calibration_curve(y_true, y_prob, n_bins=10, strategy="quantile")
    result["calibration_curve"] = [
        {"mean_predicted": float(pred), "actual_rate": float(true)}
        for pred, true in zip(prob_pred, prob_true)
    ]
    return result


def evaluate_model(pipeline, features: pd.DataFrame, target: pd.Series, groups: pd.DataFrame) -> dict:
    probabilities = pipeline.predict_proba(features)[:, 1]
    overall = evaluate_predictions(target, probabilities)
    subgroups = evaluate_subgroups(target, probabilities, groups)
    return {"overall": overall, "subgroups": subgroups}


def evaluate_subgroups(
    y_true,
    y_prob,
    groups: pd.DataFrame,
    min_size: int = config.MIN_SUBGROUP_SIZE,
) -> dict:
    """Per-subgroup metrics, suppressing cells below the minimum size."""
    frame = groups.copy()
    frame["actual"] = np.asarray(y_true)
    frame["predicted"] = np.asarray(y_prob)
    output = {}

    for column in groups.columns:
        rows = []
        suppressed = 0
        for value, subset in frame.groupby(column, dropna=False):
            n = int(len(subset))
            if n < min_size:
                suppressed += 1
                continue
            has_both_classes = subset["actual"].nunique() == 2
            metrics = {
                "group": str(value),
                "n": n,
                "positive_rate": float(subset["actual"].mean()),
                "roc_auc": _clean(roc_auc_score(subset["actual"], subset["predicted"]))
                if has_both_classes
                else None,
                "average_precision": _clean(
                    average_precision_score(subset["actual"], subset["predicted"])
                ),
                "brier_score": _clean(
                    brier_score_loss(subset["actual"], subset["predicted"])
                ),
                "calibration_error": _clean(
                    calibration_error(subset["actual"], subset["predicted"])
                ),
            }
            rows.append(metrics)
        output[column] = {"groups": rows, "suppressed_cells": suppressed}
    return output
