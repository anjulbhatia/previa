"""Model builders and reproducible train/validation/test split."""

from __future__ import annotations

import joblib
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import train_test_split
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler

from core import config
from core.features import BOOLEAN_FEATURES, CATEGORICAL_FEATURES, NUMERIC_FEATURES

try:
    from interpret.glassbox import ExplainableBoostingClassifier

    EBM_AVAILABLE = True
except Exception:
    ExplainableBoostingClassifier = None
    EBM_AVAILABLE = False


def make_preprocessor() -> ColumnTransformer:
    """Impute, scale numeric features and one-hot encode categoricals."""
    numeric_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="median", add_indicator=True)),
            ("scaler", StandardScaler()),
        ]
    )
    categorical_pipeline = Pipeline(
        steps=[
            ("imputer", SimpleImputer(strategy="most_frequent")),
            ("onehot", OneHotEncoder(handle_unknown="ignore", sparse_output=False)),
        ]
    )
    return ColumnTransformer(
        transformers=[
            ("numeric", numeric_pipeline, NUMERIC_FEATURES + BOOLEAN_FEATURES),
            ("categorical", categorical_pipeline, CATEGORICAL_FEATURES),
        ],
        remainder="drop",
    )


def build_logistic_regression() -> Pipeline:
    return Pipeline(
        steps=[
            ("preprocessor", make_preprocessor()),
            (
                "model",
                LogisticRegression(
                    max_iter=1000,
                    random_state=config.RANDOM_SEED,
                    solver="lbfgs",
                ),
            ),
        ]
    )


def build_ebm() -> Pipeline | None:
    """Return the EBM pipeline, or None when InterpretML is unavailable."""
    if not EBM_AVAILABLE:
        return None
    return Pipeline(
        steps=[
            ("preprocessor", make_preprocessor()),
            (
                "model",
                ExplainableBoostingClassifier(
                    random_state=config.RANDOM_SEED,
                    interactions=0,
                ),
            ),
        ]
    )


def split_dataset(features: pd.DataFrame, target: pd.Series, subgroups: pd.DataFrame) -> dict:
    """Create a stratified 70/15/15 train/validation/test split."""
    X_train, X_rest, y_train, y_rest, groups_train, groups_rest = train_test_split(
        features,
        target,
        subgroups,
        test_size=config.VALIDATION_FRACTION + config.TEST_FRACTION,
        stratify=target,
        random_state=config.RANDOM_SEED,
    )
    X_val, X_test, y_val, y_test, groups_val, groups_test = train_test_split(
        X_rest,
        y_rest,
        groups_rest,
        test_size=0.5,
        stratify=y_rest,
        random_state=config.RANDOM_SEED,
    )
    return {
        "train": (X_train, y_train, groups_train),
        "validation": (X_val, y_val, groups_val),
        "test": (X_test, y_test, groups_test),
    }


def save_model(pipeline: Pipeline, path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(pipeline, path)


def load_model(path) -> Pipeline:
    return joblib.load(path)
