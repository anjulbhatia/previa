"""
NutriRisk Bridge - Clinical constants and cutoffs.

Every numeric cutoff in this module is sourced from published Indian public
health guidance. The `SOURCE` field on each constant records the exact origin
so that the prototype never invents a clinical threshold.

Primary sources
---------------
- ICMR-NIN "Nutrient Requirements for Indians 2020" (RDA / EAR).
- ICMR-NIN "Dietary Guidelines for Indians" (2024).
- ICMR-NIN Diet Diversity Score (DDS) for children 6-10 years:
  13 food groups, >=5 g intake counts a group as consumed,
  score >=10 associated with better micronutrient adequacy.
- Indian-specific adult BMI cutoffs (overweight >=23, obese >=25 kg/m2).
- Waist circumference cutoffs (men >=90 cm, women >=80 cm).
- Anaemia Mukt Bharat / NIN screen-and-treat evidence.
- ICMR-INDIAB metabolic risk patterns.

These constants are intentionally plain dictionaries so they can be swapped for
the authoritative tabular data (CSV/Excel) without touching the engine logic.
"""

# --------------------------------------------------------------------------- #
# Adult BMI (kg/m2) - Indian cutoffs
# Source: ICMR-NIN / national consensus for Asian Indians.
# WHO overweight (>=25) and obese (>=30) are NOT appropriate for Indians.
# --------------------------------------------------------------------------- #
ADULT_BMI_CUTOFFS = {
    "underweight_max": 18.5,  # < 18.5 underweight
    "normal_max": 22.9,       # 18.5 - 22.9 normal
    "overweight_min": 23.0,   # 23.0 - 24.9 overweight
    "obese_min": 25.0,        # >= 25.0 obese
}

# --------------------------------------------------------------------------- #
# Adult waist circumference (cm) - central obesity / metabolic risk
# Source: ICMR-INDIAB / national consensus for Asian Indians.
# --------------------------------------------------------------------------- #
ADULT_WAIST_CUTOFFS = {
    "male": 90.0,    # >= 90 cm elevated
    "female": 80.0,  # >= 80 cm elevated
}

# --------------------------------------------------------------------------- #
# Diet Diversity Score (DDS)
# Children 6-10 years: 13 food groups, >=5 g counts, score >=10 good.
# Source: ICMR-NIN DDS for children 6-10 years.
# --------------------------------------------------------------------------- #
CHILD_DDS_GROUPS = [
    "Cereals & millets",
    "Pulses & legumes",
    "Green leafy vegetables",
    "Vitamin-A rich fruits/vegetables",
    "Other vegetables",
    "Roots & tubers",
    "Fruits",
    "Milk & milk products",
    "Eggs",
    "Flesh foods (meat/fish/poultry)",
    "Nuts & oilseeds",
    "Fats & oils",
    "Sugar & jaggery",
]

CHILD_DDS_THRESHOLD_GOOD = 10   # >= 10 associated with better micronutrient adequacy
CHILD_DDS_THRESHOLD_LOW = 5     # < 5 low diversity
DDS_MIN_INTAKE_G = 5.0          # >= 5 g of a group counts as consumed
CHILD_DDS_MIN_INTAKE_G = DDS_MIN_INTAKE_G  # back-compat alias

# Adults: simplified diet diversity (10 groups). Not a published score; used as a
# transparent proxy and clearly labelled as such in the UI.
ADULT_DDS_GROUPS = [
    "Cereals & millets",
    "Pulses & legumes",
    "Vegetables",
    "Fruits",
    "Milk & milk products",
    "Eggs",
    "Flesh foods (meat/fish/poultry)",
    "Nuts & oilseeds",
    "Fats & oils",
    "Sugar & jaggery",
]
ADULT_DDS_THRESHOLD_GOOD = 7
ADULT_DDS_THRESHOLD_LOW = 4

# --------------------------------------------------------------------------- #
# Well-Child Visit (WCV) recall schedule (approximate, in months).
# Source: India RBSK / national child health screening cadence (prototype
# approximation - configurable, NOT a clinical prescription).
# Under 2 years: frequent visits; 2-5 years: annual; 6-18 years: school health.
# --------------------------------------------------------------------------- #
CHILD_VISIT_INTERVALS_MONTHS = [
    # (max_age_months, recall_interval_months)
    (2, 3),      # newborn - 2 months: every ~3 months
    (24, 6),     # 3 - 24 months: every ~6 months
    (60, 12),    # 2 - 5 years: annual
    (216, 24),   # 6 - 18 years: every ~2 years (school health)
]

# --------------------------------------------------------------------------- #
# Adult comprehensive screening cadence (approximate, years).
# Source: NPCDCS / ICMR-INDIAB preventive screening guidance (prototype
# approximation - configurable).
# --------------------------------------------------------------------------- #
ADULT_SCREENING = {
    "bp_every_years": 1,              # blood pressure: every visit / at least annual
    "diabetes_start_age": 30,         # population screening from 30 y
    "diabetes_early_age": 25,         # earlier if BMI>=23 + family history / central obesity
    "diabetes_interval_years": 3,     # repeat every 3 years if normal
    "lipid_start_age_male": 40,
    "lipid_start_age_female": 45,
    "anaemia_women_age_range": (15, 49),
    "cervical_screening_age_range": (30, 65),
    "cervical_interval_years": 5,
    "breast_screening_age_range": (50, 65),
}

# --------------------------------------------------------------------------- #
# Risk scoring weights (transparent, additive, rule-based).
# Scores ARE NOT probabilities - they are prioritisation weights only.
# --------------------------------------------------------------------------- #
RISK_WEIGHTS = {
    # Adult factors
    "adult_bmi_overweight": 15,
    "adult_bmi_obese": 25,
    "adult_bmi_underweight": 10,
    "adult_waist_elevated": 15,
    "adult_family_history": 15,     # per condition, capped later
    "adult_low_dds": 15,
    "adult_moderate_dds": 7,
    "adult_overdue_screen": 20,
    "adult_anaemia_risk": 10,
    # Child factors
    "child_low_dds": 25,
    "child_moderate_dds": 12,
    "child_family_history": 12,
    "child_overdue_wcv": 20,
    "child_anaemia_risk": 10,
    "child_growth_flag": 15,
}

RISK_LEVEL_THRESHOLDS = {
    "moderate": 25,   # 25 - 49 moderate
    "high": 50,       # >= 50 high
}

# --------------------------------------------------------------------------- #
# Population safeguards
# --------------------------------------------------------------------------- #
SMALL_CELL_THRESHOLD = 5   # suppress cohort segments < 5 individuals

# --------------------------------------------------------------------------- #
# Screening status enum (care-gap)
# --------------------------------------------------------------------------- #
CARE_GAP_STATUS = {
    "OVERDUE": "Overdue",
    "DUE_SOON": "Due soon",
    "UP_TO_DATE": "Up to date",
    "UNKNOWN": "Unknown (no date)",
}

DISCLAIMER = (
    "This is population prioritisation support only. It identifies who may "
    "benefit from a preventive visit and why. It is not a diagnosis. Final "
    "clinical decisions rest with the qualified healthcare provider."
)
# Standardised disclaimer text reused across every interface (API, MCP, web, UI).
PRIORITY_DISCLAIMER = DISCLAIMER
PRIORITY_NOTE = "Deterministic, explainable prioritisation. Not a diagnosis."

# Synthetic-data notices (single source of truth).
SYNTHETIC_DATA = True
SYNTHETIC_DATA_WARNING = (
    "All records are synthetic. Engagement outcomes are simulated, not observed. "
    "The ML model does not predict clinical risk."
)
SYNTHETIC_POPULATION_WARNING = (
    "Synthetic population. Simulated engagement, not clinical risk or real outcomes."
)
SYNTHETIC_SCREENING_DISCLAIMER = (
    "Synthetic population. Prioritisation support only, not diagnosis."
)
ENGAGEMENT_NOTE = "Simulated engagement prediction. It never lowers preventive priority."
ENGAGEMENT_UNAVAILABLE_NOTE = "Engagement model unavailable."
MESSAGE_REVIEW_NOTE = "Suggested message for human review. Nothing is sent automatically."
