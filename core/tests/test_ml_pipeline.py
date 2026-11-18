"""Tests for the data, feature and engagement-model pipeline."""

from __future__ import annotations

import numpy as np
import pandas as pd

from core import config
from core.data.pipeline import build_person_level, load_tables, validate_tables
from core.features import all_feature_columns, build_engagement_dataset
from core.models import build_logistic_regression, split_dataset


def test_tables_load_with_expected_keys():
    tables = load_tables()
    assert set(tables) == set(config.TABLE_FILES)
    for name, key in config.EXPECTED_KEYS.items():
        assert key in tables[name].columns
        assert tables[name][key].is_unique


def test_validation_and_join_keep_one_row_per_person():
    tables = load_tables()
    checks = validate_tables(tables)
    assert all(check["status"] == "pass" for check in checks)
    people = build_person_level(tables)
    assert len(people) == len(tables["individuals"])
    assert people["person_id"].is_unique


def test_engagement_dataset_uses_invited_people_only_and_no_leakage():
    features, target, subgroups, invited = build_engagement_dataset()
    assert features.index.equals(target.index)
    assert features.index.equals(subgroups.index)
    assert invited[config.INVITATION_COLUMN].all()
    assert len(features) == int(invited[config.INVITATION_COLUMN].sum())
    assert target.isin([0, 1]).all()
    for column in config.LEAKAGE_COLUMNS:
        assert column not in features.columns
    assert set(features.columns) == set(all_feature_columns())


def test_split_is_stratified_and_sized_correctly():
    features, target, subgroups, _ = build_engagement_dataset()
    split = split_dataset(features, target, subgroups)
    sizes = {name: len(part[1]) for name, part in split.items()}
    assert sum(sizes.values()) == len(features)
    assert abs(sizes["train"] / len(features) - 0.70) < 0.01
    assert abs(sizes["validation"] / len(features) - 0.15) < 0.01
    assert abs(sizes["test"] / len(features) - 0.15) < 0.01


def test_logistic_pipeline_fits_and_predicts_probabilities():
    features, target, subgroups, _ = build_engagement_dataset()
    sample = features.sample(3000, random_state=config.RANDOM_SEED)
    sample_target = target.loc[sample.index]
    pipeline = build_logistic_regression()
    pipeline.fit(sample, sample_target)
    probabilities = pipeline.predict_proba(sample)[:, 1]
    assert probabilities.shape == (len(sample),)
    assert np.all((probabilities >= 0) & (probabilities <= 1))
