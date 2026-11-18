"""Global and local explanations for the two engagement models."""

from __future__ import annotations

import numpy as np
import pandas as pd


def _transformed_names(pipeline) -> list[str]:
    return list(pipeline.named_steps["preprocessor"].get_feature_names_out())


def logistic_global_importance(pipeline, top_n: int = 30) -> list[dict]:
    """Largest standardized logistic-regression coefficients."""
    names = _transformed_names(pipeline)
    coefficients = pipeline.named_steps["model"].coef_[0]
    rows = [
        {"feature": name, "coefficient": float(value)}
        for name, value in zip(names, coefficients)
    ]
    rows.sort(key=lambda row: abs(row["coefficient"]), reverse=True)
    return rows[:top_n]


def ebm_global_importance(pipeline, top_n: int = 30) -> list[dict]:
    """EBM global importance scores for each transformed feature."""
    model = pipeline.named_steps["model"]
    names = _transformed_names(pipeline)
    data = model.explain_global().data()
    scores = np.asarray(data["scores"], dtype=float)
    rows = [
        {"feature": name, "importance": float(score)}
        for name, score in zip(names, scores)
    ]
    rows.sort(key=lambda row: row["importance"], reverse=True)
    return rows[:top_n]


def logistic_local_explanation(pipeline, features: pd.DataFrame, top_n: int = 10) -> list[dict]:
    """Contribution of each transformed feature for one or more rows."""
    names = _transformed_names(pipeline)
    transformed = pipeline.named_steps["preprocessor"].transform(features)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    coefficients = pipeline.named_steps["model"].coef_[0]
    contributions = np.asarray(transformed)[0] * coefficients
    rows = [
        {"feature": name, "contribution": float(value)}
        for name, value in zip(names, contributions)
    ]
    rows.sort(key=lambda row: abs(row["contribution"]), reverse=True)
    return rows[:top_n]


def ebm_local_explanation(pipeline, features: pd.DataFrame, top_n: int = 10) -> list[dict]:
    """EBM local contribution scores for the first row in ``features``."""
    model = pipeline.named_steps["model"]
    names = _transformed_names(pipeline)
    transformed = pipeline.named_steps["preprocessor"].transform(features)
    if hasattr(transformed, "toarray"):
        transformed = transformed.toarray()
    explanation = model.explain_local(transformed[:1])
    try:
        data = explanation.data(0)
    except TypeError:
        data = explanation.data()

    def resolve(name: str) -> str:
        # EBM reports generic names like "feature_0042"; map them back to the
        # transformed column names so the explanation is readable.
        if name.startswith("feature_"):
            index = int(name.split("_")[1])
            if index < len(names):
                return names[index]
        return str(name)

    rows = [
        {"feature": resolve(name), "contribution": float(score)}
        for name, score in zip(data["names"], data["scores"])
    ]
    rows.sort(key=lambda row: abs(row["contribution"]), reverse=True)
    return rows[:top_n]
