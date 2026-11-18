"""
Simulated, realistic demo cases for NutriRisk Bridge.

These are NOT real patients. They are hand-crafted profiles that exercise
different branches of the rule engine so evaluators can see high, moderate
and low risk individuals, children and adults, urban and rural, overdue and
up-to-date care, and missing-data edge cases.

Diet groups use the canonical group names from `constants.py`.
"""

from __future__ import annotations

from datetime import date

from core.engine import Individual

AS_OF = date(2026, 11, 20)

CASES: list[Individual] = [
    # 1. Child, low diet diversity + overdue Well-Child Visit -> high
    Individual(
        name="Aarav (child)",
        age_years=7,
        sex="male",
        height_cm=118,
        weight_kg=18,
        diet_groups={
            "Cereals & millets": 250,
            "Pulses & legumes": 0,
            "Sugar & jaggery": 15,
        },
        family_history=[],
        last_visit_date=date(2023, 6, 1),
        location_type="urban",
        as_of=AS_OF,
    ),
    # 2. Child, good diet, up to date -> low
    Individual(
        name="Meera (child)",
        age_years=5,
        sex="female",
        height_cm=108,
        weight_kg=17,
        diet_groups={
            g: 60
            for g in [
                "Cereals & millets", "Pulses & legumes", "Green leafy vegetables",
                "Other vegetables", "Fruits", "Milk & milk products", "Eggs",
                "Nuts & oilseeds", "Fats & oils", "Roots & tubers",
                "Vitamin-A rich fruits/vegetables",
            ]
        },
        family_history=[],
        last_visit_date=date(2026, 9, 1),
        location_type="rural",
        as_of=AS_OF,
    ),
    # 3. Adult, overweight + family history + overdue -> high
    Individual(
        name="Rohit (adult)",
        age_years=34,
        sex="male",
        height_cm=173,
        weight_kg=71,
        waist_cm=92,
        diet_groups={
            "Cereals & millets": 350,
            "Vegetables": 120,
            "Sugar & jaggery": 25,
        },
        family_history=["diabetes"],
        last_visit_date=date(2022, 3, 10),
        location_type="urban",
        as_of=AS_OF,
    ),
    # 4. Adult woman, obese + central obesity + low DDS + overdue -> high
    Individual(
        name="Sunita (adult)",
        age_years=45,
        sex="female",
        height_cm=158,
        weight_kg=68,
        waist_cm=88,
        diet_groups={
            "Cereals & millets": 300,
            "Pulses & legumes": 40,
            "Sugar & jaggery": 30,
        },
        family_history=["diabetes", "hypertension"],
        last_visit_date=date(2021, 1, 5),
        location_type="urban",
        as_of=AS_OF,
    ),
    # 5. Adult, healthy, up to date -> low
    Individual(
        name="Imran (adult)",
        age_years=28,
        sex="male",
        height_cm=175,
        weight_kg=68,
        waist_cm=82,
        diet_groups={
            g: 50 for g in [
                "Cereals & millets", "Pulses & legumes", "Vegetables", "Fruits",
                "Milk & milk products", "Eggs", "Nuts & oilseeds", "Fats & oils",
            ]
        },
        family_history=[],
        last_visit_date=date(2026, 1, 15),
        location_type="urban",
        as_of=AS_OF,
    ),
    # 6. Rural woman, normal BMI, no screening ever -> unknown care gap, moderate
    Individual(
        name="Lakshmi (adult)",
        age_years=38,
        sex="female",
        height_cm=155,
        weight_kg=51,
        waist_cm=76,
        diet_groups={
            "Cereals & millets": 280,
            "Pulses & legumes": 50,
            "Vegetables": 80,
            "Fats & oils": 15,
        },
        family_history=[],
        last_visit_date=None,
        location_type="rural",
        as_of=AS_OF,
    ),
    # 7. Child, good diet but family history anaemia + overdue -> moderate/high
    Individual(
        name="Kabir (child)",
        age_years=10,
        sex="male",
        height_cm=138,
        weight_kg=31,
        diet_groups={
            g: 60 for g in [
                "Cereals & millets", "Pulses & legumes", "Green leafy vegetables",
                "Other vegetables", "Fruits", "Milk & milk products", "Eggs",
                "Nuts & oilseeds", "Fats & oils", "Roots & tubers",
            ]
        },
        family_history=["anaemia"],
        last_visit_date=date(2024, 2, 1),
        location_type="rural",
        as_of=AS_OF,
    ),
    # 8. Older woman, obese, double family history, never screened -> high
    Individual(
        name="Ananya (adult)",
        age_years=52,
        sex="female",
        height_cm=160,
        weight_kg=78,
        waist_cm=94,
        diet_groups={
            "Cereals & millets": 320,
            "Vegetables": 100,
            "Sugar & jaggery": 25,
        },
        family_history=["diabetes", "hypertension"],
        last_visit_date=None,
        location_type="urban",
        as_of=AS_OF,
    ),
    # 9. Young child, moderate DDS, slightly overdue -> moderate
    Individual(
        name="Dev (child)",
        age_years=3,
        sex="male",
        height_cm=95,
        weight_kg=13,
        diet_groups={
            "Cereals & millets": 180,
            "Milk & milk products": 200,
            "Other vegetables": 40,
            "Roots & tubers": 50,
            "Sugar & jaggery": 10,
            "Fats & oils": 8,
        },
        family_history=[],
        last_visit_date=date(2025, 3, 1),
        location_type="rural",
        as_of=AS_OF,
    ),
    # 10. Young woman, underweight + low DDS + overdue -> moderate/high
    Individual(
        name="Priya (adult)",
        age_years=26,
        sex="female",
        height_cm=162,
        weight_kg=45,
        waist_cm=66,
        diet_groups={
            "Cereals & millets": 220,
            "Sugar & jaggery": 20,
        },
        family_history=[],
        last_visit_date=date(2024, 6, 1),
        location_type="rural",
        as_of=AS_OF,
    ),
    # 11. Older man, central obesity + hypertension family history, overdue -> high
    Individual(
        name="Ravi (adult)",
        age_years=61,
        sex="male",
        height_cm=168,
        weight_kg=74,
        waist_cm=99,
        diet_groups={
            "Cereals & millets": 350,
            "Vegetables": 90,
            "Flesh foods (meat/fish/poultry)": 60,
            "Sugar & jaggery": 30,
        },
        family_history=["hypertension"],
        last_visit_date=date(2023, 4, 1),
        location_type="urban",
        as_of=AS_OF,
    ),
    # 12. Adolescent, good diet, up to date -> low
    Individual(
        name="Nisha (child)",
        age_years=16,
        sex="female",
        height_cm=158,
        weight_kg=50,
        diet_groups={
            g: 60 for g in [
                "Cereals & millets", "Pulses & legumes", "Green leafy vegetables",
                "Other vegetables", "Fruits", "Milk & milk products", "Eggs",
                "Nuts & oilseeds", "Fats & oils",
            ]
        },
        family_history=[],
        last_visit_date=date(2026, 6, 1),
        location_type="urban",
        as_of=AS_OF,
    ),
]


def get_cases() -> list[Individual]:
    """Return the bundled simulated cases."""
    return CASES
