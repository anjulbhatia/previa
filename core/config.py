"""Shared configuration for the Previa ML pipeline.

Keep paths, the engagement target and feature-set choices here so the training
script, evaluation and future API all agree on one definition.
"""

import os
from datetime import date
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data" / "v1"
ARTIFACTS_DIR = PROJECT_ROOT / "artifacts"
REPORTS_DIR = PROJECT_ROOT / "reports"
DB_PATH = Path(os.environ.get("PREVIA_DB_PATH", PROJECT_ROOT / "data" / "previa.sqlite"))

RANDOM_SEED = 20261121

# Fixed reference date for care-gap calculations when serving the synthetic
# dataset (the dataset was generated around this date). Override with
# PREVIA_AS_OF=YYYY-MM-DD if needed.
try:
    AS_OF_DATE = date.fromisoformat(os.environ.get("PREVIA_AS_OF", "2026-11-20"))
except ValueError:
    AS_OF_DATE = date(2026, 11, 20)

DEFAULT_MODEL = "logistic_regression"
FEATURE_SET_VERSION = "v1"
DEFAULT_SAMPLE_SIZE = 2000

TARGET_COLUMN = "screening_completed_after_invitation_simulated"
INVITATION_COLUMN = "outreach_invited_simulated"

TRAIN_FRACTION = 0.70
VALIDATION_FRACTION = 0.15
TEST_FRACTION = 0.15

MIN_SUBGROUP_SIZE = 100

TABLE_FILES = {
    "individuals": "individuals.csv",
    "assessments": "assessments.csv",
    "family_history": "family_history.csv",
    "exposure_profiles": "exposure_profiles.csv",
    "screening_events": "screening_events.csv",
    "engagement_outcomes": "engagement_outcomes.csv",
}

EXPECTED_KEYS = {
    "individuals": "person_id",
    "assessments": "assessment_id",
    "family_history": "family_history_id",
    "exposure_profiles": "exposure_profile_id",
    "screening_events": "screening_event_id",
    "engagement_outcomes": "outcome_record_id",
}

# Columns that must never enter the model because they are identifiers, the
# target itself, or values recorded after the invitation.
LEAKAGE_COLUMNS = [
    "person_id",
    "outcome_record_id",
    "assessment_id",
    "family_history_id",
    "exposure_profile_id",
    "latest_assessment_id",
    "outreach_invited_simulated",
    "outreach_accepted_simulated",
    TARGET_COLUMN,
    "days_invitation_to_action_simulated",
    "followup_completed_simulated",
    "outcome_source",
]
