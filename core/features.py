"""Feature definitions for the engagement models.

Only columns available at invitation time are used. Accept/reject, completion,
follow-up and days-to-action are deliberately excluded.
"""

from __future__ import annotations

import pandas as pd

from core import config
from core.data.pipeline import build_person_level, load_tables

# Continuous and count features. Missing values are allowed and imputed by the
# model pipeline; the imputer also adds missing-value indicators.
NUMERIC_FEATURES = [
    "age_years",
    "household_size",
    "screening_event_count",
    "screening_events_total",
    "screening_events_completed",
    "screening_events_missed",
    "screening_events_scheduled",
    "screening_events_cancelled",
    "screening_followup_completed",
    "screening_followup_pending",
    "height_cm",
    "weight_kg",
    "bmi_kg_m2",
    "waist_circumference_cm",
    "diet_diversity_score_12_groups",
    "estimated_fiber_g_day",
    "estimated_protein_g_day",
    "estimated_iron_mg_day",
    "estimated_calcium_mg_day",
    "estimated_vitamin_c_mg_day",
    "estimated_sodium_mg_day",
    "estimated_energy_kcal_day",
    "physical_activity_minutes_week_simulated",
    "sleep_hours_day_self_reported",
    "systolic_bp_mmHg_if_measured",
    "diastolic_bp_mmHg_if_measured",
    "hba1c_percent_if_measured",
    "hemoglobin_g_dl_if_measured",
    "data_completeness_score_simulated",
    "heat_exposure_index_0_1_simulated",
    "air_quality_exposure_index_0_1_simulated",
    "estimated_distance_to_primary_care_km_simulated",
]

# Yes/no fields stored as booleans in the CSV. Cast to 0/1 for modelling.
BOOLEAN_FEATURES = [
    "caregiver_available",
    "outdoor_work_exposure",
    "first_degree_diabetes",
    "first_degree_hypertension",
    "first_degree_cardiovascular_disease",
    "family_history_anaemia",
    "family_history_obesity",
]

CATEGORICAL_FEATURES = [
    "age_band",
    "sex",
    "nationality_group_simulated",
    "preferred_language",
    "settlement_type_simulated",
    "food_pattern_self_reported_simulated",
    "preferred_contact_channel",
    "outreach_consent_status",
    "insurance_access_category",
    "reported_access_barrier",
    "outreach_channel_simulated",
    "food_insecurity_category_self_reported_simulated",
]

FEATURE_REGISTRY = {
    "demographic": ["age_years", "age_band", "sex", "nationality_group_simulated",
                    "preferred_language", "settlement_type_simulated", "household_size"],
    "engagement_context": ["preferred_contact_channel", "outreach_consent_status",
                            "insurance_access_category", "reported_access_barrier",
                            "outreach_channel_simulated"],
    "anthropometric": ["height_cm", "weight_kg", "bmi_kg_m2", "waist_circumference_cm"],
    "nutritional": ["diet_diversity_score_12_groups", "estimated_fiber_g_day",
                    "estimated_protein_g_day", "estimated_iron_mg_day",
                    "estimated_calcium_mg_day", "estimated_vitamin_c_mg_day",
                    "estimated_sodium_mg_day", "estimated_energy_kcal_day"],
    "clinical": ["systolic_bp_mmHg_if_measured", "diastolic_bp_mmHg_if_measured",
                 "hba1c_percent_if_measured", "hemoglobin_g_dl_if_measured"],
    "behavioural_environmental": ["physical_activity_minutes_week_simulated",
                                    "sleep_hours_day_self_reported",
                                    "heat_exposure_index_0_1_simulated",
                                    "air_quality_exposure_index_0_1_simulated",
                                    "food_insecurity_category_self_reported_simulated",
                                    "estimated_distance_to_primary_care_km_simulated",
                                    "outdoor_work_exposure"],
    "family_history": ["first_degree_diabetes", "first_degree_hypertension",
                       "first_degree_cardiovascular_disease", "family_history_anaemia",
                       "family_history_obesity"],
    "screening_history": ["screening_event_count", "screening_events_total",
                          "screening_events_completed", "screening_events_missed",
                          "screening_events_scheduled", "screening_events_cancelled",
                          "screening_followup_completed", "screening_followup_pending"],
}

SUBGROUP_COLUMNS = [
    "age_band",
    "sex",
    "preferred_language",
    "nationality_group_simulated",
    "settlement_type_simulated",
]


def all_feature_columns() -> list[str]:
    return NUMERIC_FEATURES + BOOLEAN_FEATURES + CATEGORICAL_FEATURES


def build_feature_frame(people: pd.DataFrame) -> pd.DataFrame:
    """Select and type-cast model features from a person-level table."""
    columns = all_feature_columns()
    missing = [column for column in columns if column not in people.columns]
    if missing:
        raise ValueError(f"Missing feature columns after join: {missing}")

    features = people[columns].copy()
    features[BOOLEAN_FEATURES] = features[BOOLEAN_FEATURES].astype(int)
    return features


def build_engagement_dataset(tables: dict[str, pd.DataFrame] | None = None):
    """Return (X, y, subgroups, invited_people) for the engagement task.

    Only invited people are included because completion after invitation is
    structurally impossible for people who were never invited.
    """
    if tables is None:
        tables = load_tables()

    people = build_person_level(tables)
    invited = people[people[config.INVITATION_COLUMN].eq(True)].copy()
    if invited.empty:
        raise ValueError("No invited people found; cannot build engagement dataset")

    features = build_feature_frame(invited)
    target = invited[config.TARGET_COLUMN].astype(int)
    subgroups = invited[SUBGROUP_COLUMNS].copy()
    return features, target, subgroups, invited
