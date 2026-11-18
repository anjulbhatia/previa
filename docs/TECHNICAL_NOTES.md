# NutriRisk Bridge â€” Technical Notes

This document covers the exact sources, decision rules, assumptions, limitations, and the mapping of features to the **five challenge requirements** for Challenge 04 (Precision Prevention and Screening).

> **Core stance:** NutriRisk Bridge is *screening/prioritisation support*. It does **not** diagnose disease. All numeric cutoffs are drawn from published Indian public-health guidance; where a cutoff requires age/sex-specific growth references not available as a simple constant, the engine states the limitation rather than inventing a threshold.

---

## 1. Sources (exact)

| Constant | Value used | Source |
|---|---|---|
| Adult BMI â€” underweight | < 18.5 kg/mÂ² | WHO / ICMR-NIN adult categories |
| Adult BMI â€” normal | 18.5 â€“ 22.9 kg/mÂ² | Indian (Asian Indian) BMI cutoffs |
| Adult BMI â€” overweight | 23.0 â€“ 24.9 kg/mÂ² | Indian-specific cutoff (â‰¥ 23) |
| Adult BMI â€” obese | â‰¥ 25.0 kg/mÂ² | Indian-specific cutoff (â‰¥ 25) |
| Waist â€” men | â‰¥ 90 cm elevated | ICMR-INDIAB / Asian Indian central obesity |
| Waist â€” women | â‰¥ 80 cm elevated | ICMR-INDIAB / Asian Indian central obesity |
| Child DDS groups | 13 food groups | ICMR-NIN Diet Diversity Score, children 6â€“10 y |
| DDS minimum intake | â‰¥ 5 g per group counts | ICMR-NIN DDS method |
| DDS adequacy | score â‰¥ 10 | ICMR-NIN DDS (better micronutrient adequacy) |
| Anaemia | women 15â€“49 y screened | Anaemia Mukt Bharat / NIN screen-and-treat |
| Diabetes population screening | from age 30; earlier if BMI â‰¥ 23 + family history / central obesity | ICMR-INDIAB metabolic risk patterns |
| Well-Child cadence | age-based recall intervals | India RBSK / national child screening cadence *(prototype approximation)* |
| Adult screening cadence | 1â€“3 years by risk | NPCDCS / ICMR-INDIAB *(prototype approximation)* |

**Note on DDS groups (children 6â€“10 y):** cereals & millets, pulses & legumes, green leafy vegetables, vitamin-A rich fruits/vegetables, other vegetables, roots & tubers, fruits, milk & milk products, eggs, flesh foods, nuts & oilseeds, fats & oils, sugar & jaggery.

**Note on adult DDS:** a simplified 10-group proxy is used because no single published adult DDS is mandated. It is labelled as a proxy in the UI and is not used to make a diagnostic claim.

---

## 2. Decision rules

The engine (`core/engine.py`) is pure and deterministic. `assess(Individual) -> RiskResult`.

### 2.1 Anthropometry (adults)
- BMI = weight (kg) / height (m)Â².
- Category applied with the Indian cutoffs above.
- Waist compared to the sex-specific cutoff.

### 2.2 Diet diversity
- Score = number of canonical food groups with intake â‰¥ 5 g.
- Children: 13 groups; **Adequate â‰¥ 10**, **Low < 5**, else **Moderate**.
- Adults: 10-group proxy; **Adequate â‰¥ 7**, **Low â‰¤ 4**, else **Moderate**.

### 2.3 Care-gap / overdue screening
- **Children:** recall interval by age (0â€“2 m â‰ˆ 3 m; 3â€“24 m â‰ˆ 6 m; 2â€“5 y â‰ˆ 12 m; 6â€“18 y â‰ˆ 24 m). Status = Overdue if elapsed > interval; Due soon if within 1 month of due; else Up to date.
- **Adults:** interval = 1 year if high-priority (family history / BMI â‰¥ 23 / elevated waist) or age < 30, else 3 years (diabetes repeat interval). Overdue if elapsed > interval; Due soon if within 3 months; else Up to date.
- No recorded date â†’ **Unknown**, flagged as a data-quality limitation (not silently scored).

### 2.4 Risk score (additive, capped at 100)
Weights live in `core.constants.RISK_WEIGHTS`:

| Factor | Points |
|---|---|
| Child low DDS / moderate DDS | 25 / 12 |
| Adult low / moderate DDS | 15 / 7 |
| Adult BMI obese / overweight / underweight | 25 / 15 / 10 |
| Adult waist elevated | 15 |
| Family history | 15 per condition (child 12), capped |
| Overdue care (child / adult) | 20 / 20 |
| Anaemia risk (adult woman 15â€“49 / child family history) | 10 / 10 |

Risk level: **High â‰¥ 50**, **Moderate 25â€“49**, **Low < 25**.

### 2.5 Pathway
- **Child:** Well-Child Visit + growth monitoring + DDS counselling + anaemia screen/IFA if indicated; timing tightened when overdue or high risk.
- **Adult:** comprehensive screening (BP, glucose, lipids, BMI, waist) + weight/central-obesity counselling + anaemia screen + family-history-driven diabetes prioritisation + cervical/breast screening when in national programme age ranges.

---

## 3. Assumptions & limitations

- **Synthetic data only.** No real patient or genomic data. The 12 cases in `core/data/simulated_cases.py` are hand-crafted to exercise engine branches.
- **No child BMI-for-age classification.** This requires WHO/IAP growth charts (z-scores). The engine surfaces child BMI but does **not** classify it, to avoid inventing a cutoff. Growth flagging would be added by wiring in a growth-reference table.
- **Adult diet diversity is a proxy**, not a validated published score.
- **Screening cadence is a configurable approximation** of national programme scheduling, not a clinical prescription.
- **Priority score is a ranking weight, not a calibrated probability.** No calibration is claimed until labelled outcomes exist.
- **Missing records over-flag.** An absent last-visit date produces "Unknown", which is surfaced to the user rather than treated as up to date.
- **Not culturally exhaustive.** English and Hindi only in this build; the message layer is data-driven and extensible.
- **No paid external APIs, no production auth, no database** (per prototype scope).
- Differentiation between **population prioritisation** and **individual clinical decision-making** is stated in the UI on every result.

---

## 4. How the 5 challenge requirements are met

| # | Requirement | Where it is met |
|---|---|---|
| 1 | **Transparent risk and care-gap identification** | `engine.assess()` emits a `Factor` list with label, plain-language detail and point weight; every flag is explainable. Care-gap status (overdue/due soon/up to date/unknown) is computed from recorded visit dates. Shown in the **Assess** and **Cohort** tabs. |
| 2 | **Personalized preventive pathways** | `Pathway` objects give the correct Well-Child or adult comprehensive pathway, timing, recall window, follow-up, and condition-specific actions. The UI states explicitly that this is population prioritisation, not individual clinical decision-making. |
| 3 | **Culturally appropriate engagement** | `core/messages.py` provides English + Hindi, choice-based, caregiver-friendly templates, with a language selector and "Would you like toâ€¦" framing that preserves the right to decline. |
| 4 | **Local population safeguards** | **Safeguards** tab reports segment reach and recommendation rates by age group, sex and urban/rural; suppresses cells below `SMALL_CELL_THRESHOLD` (5); warns on small cohorts; documents false-positive/false-negative reasoning and missing-data warnings. |
| 5 | **Outcome-based evaluation** | **Outcomes** tab defines completion, timely attendance, recall completion, diet-diversity change, calibration and downstream clinical value. Metrics are clearly marked **MOCKED**; calibration methodology (reliability curve, Brier score) is described but not claimed. |

---

## 5. Screening vs diagnosis (explicit)

- The tool answers **"who may benefit from a preventive visit, and why"** â€” a prioritisation question.
- It does **not** answer **"what disease does this person have"** â€” a diagnostic question.
- Every result displays: *"This is population prioritisation support onlyâ€¦ It is not a diagnosis. Final clinical decisions rest with the qualified healthcare provider."*

---

## 6. Extending with authoritative data

`core/constants.py` is a plain set of dictionaries. To plug in the official ICMR-NIN tables (RDA/EAR, full DDS food-group definitions, growth references) or your own cohort data:

1. Replace the relevant dictionary values from the authoritative table.
2. For child growth, add a BMI-for-age z-score reference table and a `child_growth_flag` rule in `core/engine.py`.
3. Optionally load simulated/cohort cases from CSV and map columns into `Individual`.

No engine logic needs to change to adopt authoritative cutoffs â€” only the constants and, if desired, one new rule.

