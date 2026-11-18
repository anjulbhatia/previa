# Prompt for Claude Code — Previa ML
## Future Health Digital Innovation Challenge | Precision Prevention and Screening

You are the lead AI/ML engineer responsible for building **Previa ML**, an explainable AI-enabled precision prevention and screening support system.

Your task is to build a complete, working prototype using the existing synthetic population dataset. The system must combine transparent preventive prioritisation, care-gap identification, explainable engagement prediction, personalised preventive pathways, culturally appropriate communication, and population-level evaluation.

This is a working hackathon prototype. Prioritise a complete, demonstrable, technically sound system over unnecessary infrastructure or UI decoration.

---

# 1. Hackathon Context

**Event:** Future Health Digital Innovation Challenge  
**Organizer:** Future Health — A Global Initiative by Abu Dhabi, with Hack2skill, Microsoft, Inception and MBZUAI  
**Prize pool:** USD 105,000  
**Submission deadline:** 20 November 2026  
**Focus area:** Population Health  
**Challenge:** Precision Prevention and Screening (Challenge 04)

### Challenge question

How might we identify children, adults and communities with unmet or elevated health risk and connect them to the right preventive intervention, Well-Child Visit or Adult comprehensive screening pathway, at the right time, through approaches that are personalised and culturally appropriate?

### Objective

Use relevant health, family-history, behavioural, screening and contextual information to identify unmet preventive needs and connect individuals to appropriate preventive pathways.

The prototype must address five requirements:

1. **Transparent risk and care-gap identification:** Identify potential elevated health needs and missed or overdue care, showing the major factors behind each flag.
2. **Personalised preventive pathways:** Recommend an appropriate preventive pathway, test, visit or follow-up, including timing where supported by approved guidance.
3. **Culturally appropriate engagement:** Tailor language, communication channel and message to individuals, parents and caregivers, while preserving choice.
4. **Local population safeguards:** Evaluate recommendation rates, reach, subgroup performance, missingness and potential disparities. Suppress small cells and flag insufficient evidence.
5. **Outcome-based evaluation:** Evaluate preventive-care completion, attendance, follow-up and engagement, with appropriate model calibration and limitations.

---

# 2. Product Identity

**Product name:** Previa ML

**Category:** Explainable AI for Precision Prevention and Screening

**One-line pitch:**

Previa ML turns population health data into explainable preventive priorities, personalised care pathways and culturally appropriate engagement — helping identify who may need preventive attention and how to connect them to care.

### Product principles

- Prevention before late intervention.
- Explainability over black-box predictions.
- Individual needs and population priorities are different.
- Clinical prioritisation and engagement prediction are separate tasks.
- Recommendations must be grounded in available evidence.
- Human clinical oversight remains essential.
- Missing information must be visible, not silently treated as normal.
- Synthetic results must never be represented as real clinical outcomes.

---

# 3. Problem Scope

Preventive screening systems can miss individuals whose needs are distributed across multiple dimensions:

- Anthropometric measurements
- Nutritional status and dietary diversity
- Biomarkers and clinical measurements
- Family medical history
- Behavioural factors
- Environmental exposure
- Social determinants and access barriers
- Previous screening and preventive-care history

Broad demographic rules alone may not identify all relevant preventive needs or access barriers.

Previa ML aims to connect these data dimensions through a transparent system that:

1. Identifies potential preventive-health flags.
2. Detects potential care gaps from available screening history.
3. Explains why an individual has been prioritised.
4. Recommends an appropriate preventive pathway.
5. Predicts simulated engagement with an invitation or preventive intervention.
6. Supports personalised, culturally appropriate communication.
7. Evaluates patterns at the population level.

**Important distinction:** The system is a screening-support and preventive-prioritisation prototype. It does not diagnose disease or replace clinical judgement.

---

# 4. Data Foundation

## 4.1 Existing synthetic dataset

Use the existing synthetic population dataset. Do not generate an entirely new dataset unless a genuine schema gap requires it.

The ZIP is expected to contain six linked CSV files and a data dictionary.

| File | Expected rows | Purpose |
|---|---:|---|
| individuals.csv | 100,000 | Demographic and individual context |
| assessments.csv | 165,000 | Health, anthropometric, dietary and biomarker assessments |
| family_history.csv | 100,000 | Family medical history |
| exposure_profiles.csv | 100,000 | Environmental and social determinants |
| screening_events.csv | 135,962 | Screening, invitations and attendance |
| engagement_outcomes.csv | 100,000 | Simulated engagement outcomes |

Expected total: 635,962 records across six tables.

### Non-negotiable data-inspection task

Before implementing the ML pipeline:

1. Extract the dataset.
2. Read `DATA_DICTIONARY.md`.
3. Inspect every actual CSV header.
4. Inspect data types, null counts, unique values and representative rows.
5. Identify primary and foreign keys.
6. Validate relationships and duplicates.
7. Identify the actual simulated engagement target.
8. Identify the variables and logic used to generate the synthetic outcome labels, if documented.
9. Produce a data profiling report.
10. Create a canonical feature mapping from actual source columns to internal feature names.

The schema below is a conceptual reference, not a replacement for the actual data dictionary. Do not invent columns or assume that every listed field exists.

## 4.2 Logical schema

### A. individuals.csv

Demographic and individual context.

Potential fields:

- `individual_id`
- `age`
- `sex`
- `age_band`
- `nationality_group`
- `preferred_language`
- `area`
- `settlement_type`
- `household_size`
- `preferred_contact_channel`
- `insurance_access`
- `access_barrier`

### B. assessments.csv

Longitudinal health and assessment information.

Potential fields:

- `assessment_id`
- `individual_id`
- `assessment_date`
- `height_cm`
- `weight_kg`
- `bmi`
- `waist_circumference_cm`
- `diet_diversity_score`
- `fiber_intake`
- `protein_intake`
- `iron_intake`
- `calcium_intake`
- `sodium_intake`
- `physical_activity`
- `sleep_duration`
- `systolic_bp`
- `diastolic_bp`
- `hba1c`
- `hemoglobin`

### C. family_history.csv

Family-history information.

Potential fields:

- `individual_id`
- `family_diabetes`
- `family_hypertension`
- `family_anaemia`
- Other available family-history indicators.

### D. exposure_profiles.csv

Environmental and social determinants.

Potential fields:

- `individual_id`
- `heat_exposure`
- `air_quality_exposure`
- `food_insecurity`
- `distance_to_care`
- `access_barrier`
- Available profile timestamps.

### E. screening_events.csv

Screening and preventive-care history.

Potential fields:

- `screening_event_id`
- `individual_id`
- `screening_type`
- `invitation_date`
- `scheduled_date`
- `attendance_date`
- `event_status`
- `followup_required`
- `followup_completed`

### F. engagement_outcomes.csv

Simulated outreach and engagement outcomes.

Potential fields:

- `individual_id`
- `invitation_sent`
- `invitation_date`
- `invitation_channel`
- `invitation_language`
- `invitation_accepted`
- `appointment_booked`
- `screening_completed`
- `followup_completed`
- `engagement_outcome`

Use the actual available fields and actual target definition.

## 4.3 Data limitations

The dataset is synthetic. It is not a clinically validated or statistically representative population.

Do not claim:
- Real-world clinical accuracy.
- Validated disease-risk prediction.
- Real-world screening uptake.
- Clinical effectiveness.
- Actual population prevalence.

The engagement target is simulated. Model performance measures how well the model predicts the synthetic outcome, not whether it will predict real human behaviour.

No real genomic or patient records should be assumed to exist.

---

# 5. System Architecture

Build the system using a modular Python architecture.

The system has two separate intelligence components.

## Component A — Preventive Priority and Care-Gap Engine

A transparent, deterministic engine that identifies potential preventive needs and produces explainable pathway recommendations.

It answers:

- Why might this individual need preventive attention?
- Which factors contributed to the flag?
- Is there evidence of a potential screening gap?
- Which preventive pathway may be appropriate?
- What information is missing?
- Does this case require human clinical review?

This component must not pretend to be a clinically trained ML model.

## Component B — Engagement Prediction Models

Train two explainable models:

1. Logistic Regression
2. Explainable Boosting Machine (EBM)

They predict the simulated probability of completing screening or another defined engagement outcome following an invitation.

They answer:

- How likely is this individual to complete the simulated preventive action?
- Which factors influence the prediction?
- Which engagement channel or language may be relevant?
- Where might additional outreach support be useful?

A high engagement probability must never reduce an individual's preventive priority.

An individual with high preventive priority and low predicted engagement should receive more appropriate engagement support, not lower priority.

## Component C — Care Navigation and Engagement

Combine the outputs of the two components into a structured result:

- Preventive priority
- Identified flags
- Potential care gaps
- Recommended pathway
- Follow-up suggestion
- Engagement probability
- Explanation
- Language and communication preferences
- Uncertainty
- Human-review requirement

## Component D — Interfaces

Two interfaces must be provided:

**Individual/family and practitioner-facing Streamlit application**
- Individual assessment
- Preventive pathway
- Explanation
- Population dashboard
- Evaluation and safeguards

**FastAPI service**
- Structured assessment endpoints
- Model inference
- Population summaries
- Integration-ready service layer

The same service functions must power both interfaces.

---

# 6. ML Pipeline

This is a major technical component of Previa ML.

Implement a reproducible ML pipeline with proper preprocessing, feature engineering, training, evaluation, explainability and saved artifacts.

## 6.1 Data ingestion and validation

Implement:

`previa/data.py`

Responsibilities:

- Load all six CSV files.
- Validate schemas.
- Validate data types.
- Validate primary and foreign keys.
- Identify duplicates.
- Profile missingness.
- Validate date columns.
- Detect impossible values.
- Document units and ranges.
- Join the tables using verified relationships.
- Select the latest valid assessment for individual-level inference.
- Preserve longitudinal information where it is relevant to screening history.
- Generate a data-quality report.

Do not silently discard invalid records.

## 6.2 Feature engineering

Implement:

`previa/features.py`

Create a documented feature registry.

Feature categories:

**Demographic**
- Age
- Age band
- Sex
- Nationality group
- Language
- Settlement type

**Anthropometric**
- BMI
- Waist circumference
- Height
- Weight

**Nutritional**
- Diet diversity score
- Fibre intake
- Protein intake
- Iron intake
- Calcium intake
- Sodium intake

**Clinical**
- Blood pressure
- HbA1c
- Haemoglobin

**Family history**
- Diabetes
- Hypertension
- Anaemia
- Other available family history

**Behavioural and environmental**
- Physical activity
- Sleep
- Heat exposure
- Air quality
- Food insecurity
- Distance to care
- Access barriers

**Engagement context**
- Preferred language
- Preferred contact channel
- Insurance access
- Relevant invitation-time context

Rules:

- Use only actual source columns.
- Document derived features.
- Handle missingness explicitly.
- Preserve meaningful units.
- Avoid target leakage.
- Do not use information recorded after the invitation to predict an earlier engagement outcome.
- Do not use the target itself or downstream completion/follow-up fields as model inputs.
- Avoid using person identifiers as predictive features.

## 6.3 Engagement prediction target

Use the actual simulated engagement outcome from `engagement_outcomes.csv`.

Preferred target, if present and correctly defined:

`screening_completed_after_invitation_simulated`

If the actual column has another name, map it explicitly.

Before training:

1. Inspect the target distribution.
2. Check class imbalance.
3. Verify the event sequence.
4. Establish which features were available at invitation time.
5. Identify whether the target was generated from any of the input variables.
6. Document possible synthetic label-generation bias.

Do not create an artificial target simply to make model training possible.

If the available data cannot support a valid engagement prediction task, report the limitation and implement the pipeline only after defining a defensible target from existing data.

## 6.4 Train Logistic Regression

Implement:

`previa/models.py`

Logistic Regression is the baseline model.

Use:
- `ColumnTransformer`
- `Pipeline`
- `SimpleImputer`
- `StandardScaler` for numerical variables
- `OneHotEncoder` for categorical variables
- `LogisticRegression`
- Fixed random seeds
- Class weighting where appropriate

Keep preprocessing and the estimator together in one saved pipeline.

Generate:
- Model coefficients
- Feature contributions
- Predicted probabilities
- Global explanation
- Individual-level explanation

## 6.5 Train Explainable Boosting Machine

Use:

`interpret` / `ExplainableBoostingClassifier`

EBM should be the second model and should provide interpretable nonlinear feature effects.

Start with:
- Main effects.
- No interactions initially.
- Fixed random seed.
- Reasonable training parameters.
- Explicit missing-value handling.

Generate:
- Global feature importance.
- Feature response plots.
- Local explanation for an individual.
- Predicted probabilities.

EBM must be optional. If its dependency is unavailable, the Logistic Regression pipeline must still run.

## 6.6 Model evaluation

Use reproducible data splits:

- 70% training.
- 15% validation.
- 15% testing.
- Stratification where appropriate.
- Fixed random seed.

If meaningful timestamps exist, consider a temporal evaluation split as an additional check.

Evaluate:

**Classification metrics**
- ROC-AUC
- PR-AUC / Average Precision
- Precision
- Recall
- F1
- Confusion matrix

**Calibration**
- Brier score
- Calibration curve
- Calibration error where appropriate

**Operational metrics**
- Precision at top-k
- Recall at top-k
- Actual vs predicted engagement by score decile
- Performance at different invitation-capacity thresholds

**Subgroup diagnostics**

Where available, evaluate:
- Age band
- Sex
- Preferred language
- Nationality group
- Settlement type

For each subgroup, report:
- Sample size
- Positive outcome rate
- ROC-AUC
- Precision
- Recall
- Calibration

Suppress small cells, using a minimum sample-size threshold of 100 for displayed subgroup metrics. Do not make fairness claims when the evidence is insufficient.

Compare Logistic Regression and EBM in a single report.

Model selection should consider:
- Predictive performance
- Calibration
- Interpretability
- Subgroup behaviour
- Operational usefulness

Do not select a model solely on ROC-AUC.

## 6.7 Synthetic-data caveat

The synthetic outcome may have been generated using some of the same variables supplied to the models.

This can produce artificially strong test performance.

Investigate and document:
- Target-generation logic.
- Potential feature leakage.
- Synthetic correlations.
- Class balance.
- Limitations of random train/test splits on synthetic data.

Never present synthetic model performance as evidence of real-world clinical or behavioural validity.

---

# 7. Preventive Priority and Care-Gap Engine

Implement:

`previa/rules.py`

This is the transparent preventive-support engine.

It should operate independently of the engagement ML models.

## 7.1 Inputs

Use available data from:
- Demographics
- Health assessments
- Anthropometry
- Nutrition
- Family history
- Screening events
- Environmental exposures
- Social determinants

## 7.2 Outputs

Return:

- `priority_score`
- `priority_band`
- `flags`
- `contributing_factors`
- `identified_care_gaps`
- `recommended_pathway`
- `suggested_followup`
- `missing_information`
- `uncertainty`
- `requires_clinician_review`
- `disclaimer`

## 7.3 Potential pathway categories

- Well-Child Visit
- Adult comprehensive screening
- Nutrition-focused preventive intervention
- Screening recall or follow-up
- Human clinical review

## 7.4 Explainability

Every flag must have:
- A source variable.
- An explanation.
- A rule or threshold.
- A clear distinction between observed value and derived interpretation.

Do not generate unexplained composite scores.

## 7.5 Clinical rule configuration

Store thresholds and decision rules separately:

`previa/config.py`

The original clinical concept references:
- ICMR-NIN Nutrient Requirements 2020.
- Dietary Guidelines for Indians 2024.
- ICMR-NIN Diet Diversity Score.
- Indian-specific BMI thresholds.
- Waist circumference thresholds.
- Anaemia Mukt Bharat.
- ICMR-INDIAB metabolic risk patterns.

However, the synthetic dataset has an Abu Dhabi-style population context.

Therefore:

1. Do not represent Indian thresholds as Abu Dhabi clinical guidelines.
2. Do not silently apply Indian adult BMI thresholds to all population groups.
3. Do not apply adult BMI thresholds to children.
4. Keep clinical thresholds jurisdiction-configurable.
5. Record the source, population, age range, units and applicability of every threshold.
6. If no applicable approved source is available, mark the rule as illustrative and require clinical review.
7. Do not invent screening intervals.
8. Do not classify someone as overdue merely because no screening record exists.

The prototype should clearly distinguish:
- Observed measurements.
- Rule-based flags.
- Potential care gaps.
- Clinician-confirmed decisions.

---

# 8. Personalised Preventive Pathways

Implement:

`previa/pathways.py`

Use the preventive engine output to recommend a pathway.

Examples:

**Child**
- Well-Child Visit.
- Growth and nutritional assessment.
- Diet diversity review.
- Micronutrient-related preventive discussion.
- Follow-up where appropriate.

**Adult**
- Adult comprehensive screening pathway.
- Relevant preventive screening discussion.
- Nutrition and lifestyle support.
- Follow-up or recall.

Every recommendation should include:

- Pathway name.
- Reason for recommendation.
- Contributing factors.
- Suggested next step.
- Timing only where supported by approved guidance.
- Whether human review is required.

Do not prescribe treatment or supplements from the prototype's score alone.

---

# 9. Culturally Appropriate Engagement

Implement:

`previa/messages.py`

Provide at least:
- English templates.
- Hindi templates.

If the dataset includes Arabic or other preferred languages, make the messaging architecture extensible.

Personalise based on:
- Preferred language.
- Preferred contact channel.
- Adult vs child/caregiver context.
- Relevant preventive pathway.
- Access barriers.

Use choice-based language.

Example:

"Your recent health information suggests that a preventive check-up may be useful. Would you like help finding an appropriate appointment?"

For caregivers:

"A routine preventive visit may help review your child's growth and nutritional needs. Would you like to explore the next available steps?"

Do not:
- Use fear-based messaging.
- State that someone has a disease.
- Expose sensitive information unnecessarily.
- Treat predicted engagement as consent.
- Automatically send messages or book appointments.

The prototype should generate message suggestions for review, not claim that an invitation was sent.

---

# 10. FastAPI Backend

Implement:

`api.py`

Use FastAPI with Pydantic request and response schemas.

The API must expose:

### GET `/health`

Returns:
- API status.
- Data loaded status.
- Model loaded status.
- Active model.

### GET `/model`

Returns:
- Model name.
- Model version.
- Training date.
- Target definition.
- Feature-set version.

### GET `/metrics`

Returns:
- Logistic Regression metrics.
- EBM metrics, if available.
- Calibration results.
- Evaluation split information.

### GET `/population/summary`

Returns:
- Total individuals.
- Priority distribution.
- Potential care-gap counts.
- Pathway distribution.
- Engagement prediction distribution.
- Data completeness summary.

### GET `/population/subgroups`

Returns:
- Available subgroup metrics.
- Sample sizes.
- Suppressed small-cell indicators.
- Missing-data warnings.

### GET `/individual/{individual_id}`

Returns the available synthetic individual record and relevant assessment summary.

### POST `/assess`

Input:
- `individual_id`
- Optional model selection.

Output:
- Preventive priority.
- Priority factors.
- Potential care gaps.
- Recommended pathway.
- Engagement probability.
- Model explanation.
- Suggested engagement message.
- Missing information.
- Human-review flag.
- Synthetic-data disclaimer.

### POST `/assess/batch`

Runs assessment for a population or supplied list of synthetic identifiers.

Return aggregate outputs where possible. Do not unnecessarily expose individual-level records.

Use consistent response schemas and useful validation errors.

Do not train models automatically during API startup. Require the training pipeline to run first.

---

# 11. Streamlit Application

Implement:

`ui.py`

The Streamlit application is the main hackathon demonstration interface.

Use a clean, professional healthcare analytics design. The interface should communicate clinical relevance, explainability and trust.

Do not spend excessive time on decorative design.

## 11.1 Individual assessment

Features:
- Search by synthetic individual ID.
- Display demographic summary.
- Display health and nutritional measurements.
- Display family-history information.
- Display environmental and access context.
- Display screening history.
- Show preventive priority band.
- Show contributing factors.
- Show potential care gaps.
- Show recommended pathway.
- Show engagement probability.
- Show Logistic Regression or EBM explanation.
- Show suggested message in the preferred language.
- Show missing-data and uncertainty warnings.

Clearly distinguish:

**Preventive priority ≠ predicted engagement probability.**

## 11.2 Population dashboard

Display:

KPI cards:
- Total individuals.
- High-priority individuals.
- Potential care gaps.
- Well-Child pathway candidates.
- Adult screening pathway candidates.
- Follow-up candidates.

Charts:
- Priority distribution.
- Pathway distribution.
- Screening-event status.
- Simulated screening completion.
- Engagement prediction distribution.
- Relevant risk/context factor prevalence.

Allow filtering by:
- Age band.
- Sex.
- Language.
- Settlement type.

## 11.3 Model evaluation dashboard

Display:
- Logistic Regression vs EBM.
- ROC curves.
- Precision-recall curves.
- Calibration curves.
- Confusion matrices.
- Feature importance.
- Local model explanations.

Include a clear note that all metrics are based on synthetic data.

## 11.4 Population safeguards

Display:
- Subgroup sample sizes.
- Subgroup performance.
- Missingness patterns.
- Recommendation distributions.
- Small-cell suppression.
- Warnings where subgroup evidence is insufficient.

Do not make unsupported fairness claims.

## 11.5 Methodology and limitations

Include:
- Dataset description.
- Synthetic-data status.
- Feature-engineering approach.
- Preventive-priority rules.
- ML model descriptions.
- Evaluation methodology.
- Clinical limitations.
- Data-governance assumptions.
- Human oversight.

---

# 12. Project Structure

Use the following structure unless the existing repository already has a sensible equivalent.

```text
previa/
│
├── api.py
├── ui.py
├── requirements.txt
├── README.md
├── TECHNICAL_NOTES.md
├── prompt.md
│
├── core/
│   ├── __init__.py
│   ├── config.py
│   ├── data.py
│   ├── validation.py
│   ├── features.py
│   ├── rules.py
│   ├── pathways.py
│   ├── messages.py
│   ├── models.py
│   ├── train.py
│   ├── evaluation.py
│   ├── explainability.py
│   ├── service.py
│   └── schemas.py
│
├── data/
│   └── v1/
│       ├── individuals.csv
│       ├── assessments.csv
│       ├── family_history.csv
│       ├── exposure_profiles.csv
│       ├── screening_events.csv
│       ├── engagement_outcomes.csv
│       └── DATA_DICTIONARY.md
│
├── artifacts/
│   ├── logistic_regression/
│   └── ebm/
│
├── reports/
│   ├── data_profile.md
│   ├── model_comparison.json
│   ├── subgroup_evaluation.json
│   └── figures/
│
└── tests/
    ├── test_data.py
    ├── test_features.py
    ├── test_rules.py
    ├── test_models.py
    └── test_api.py
```
---

# 13. Technology Stack

Use:

**Data and ML**
- Python
- pandas
- NumPy
- scikit-learn
- InterpretML
- joblib

**Backend**
- FastAPI
- Uvicorn
- Pydantic

**Frontend**
- Streamlit
- Plotly
- Requests

**Testing**
- pytest
- httpx

No paid APIs are required.

Do not introduce:
- A complex database.
- Kubernetes.
- Distributed infrastructure.
- Multiple microservices.
- Unnecessary agent frameworks.
- External paid LLM APIs.

The prototype should run locally with a straightforward Python environment.

---

# 14. Execution Commands

The project must support:

```bash
pip install -r requirements.txt

# Inspect and validate the data
python -m previa.data

# Train models and generate reports
python -m previa.train

# Start FastAPI
uvicorn api:app --reload

# Start Streamlit in another terminal
streamlit run ui.py
```

If the package is renamed to `previa`, update the commands accordingly.

Do not leave placeholder commands that do nothing.

---

# 15. Deliverables

Build and provide:

1. Complete working project source.
2. `api.py` FastAPI backend.
3. `ui.py` Streamlit interface.
4. Data ingestion and validation pipeline.
5. Feature-engineering pipeline.
6. Preventive-priority and care-gap engine.
7. Logistic Regression model.
8. Explainable Boosting Machine model.
9. Evaluation and calibration reports.
10. Subgroup diagnostics.
11. Explainability outputs.
12. README.md.
13. TECHNICAL_NOTES.md.
14. Tests.
15. A reproducible training workflow.

The README must explain:
- Project overview.
- Architecture.
- Installation.
- Dataset setup.
- Training.
- API execution.
- Streamlit execution.
- Demo workflow.

The technical notes must explain:
- Dataset provenance and synthetic nature.
- Actual CSV schemas.
- Feature engineering.
- Model target.
- Model evaluation.
- Preventive rules and their sources.
- Assumptions and limitations.
- The five challenge requirements and how the prototype addresses each.
- Distinction between screening support and diagnosis.

---

# 16. Development Workflow

Implement in the following order.

## Phase 1 — Repository and dataset inspection

- Inspect existing repository files.
- Inspect dataset ZIP and data dictionary.
- Map actual schemas.
- Validate relationships.
- Generate data profile.

Do not begin by writing model code against assumed column names.

## Phase 2 — Data pipeline

- Implement data loading.
- Implement validation.
- Implement individual-level joins.
- Implement feature engineering.
- Add tests.

## Phase 3 — Preventive engine

- Implement transparent rules.
- Implement care-gap logic.
- Implement pathway recommendations.
- Implement uncertainty and missing-data reporting.
- Add tests.

## Phase 4 — ML pipeline

- Verify the engagement target.
- Prevent target leakage.
- Train Logistic Regression.
- Train EBM.
- Evaluate both models.
- Generate calibration and subgroup reports.
- Save artifacts.

## Phase 5 — Service layer and API

- Implement shared service functions.
- Implement FastAPI endpoints.
- Test individual and population assessments.

## Phase 6 — Streamlit interface

- Implement individual assessment.
- Implement population dashboard.
- Implement model evaluation.
- Implement safeguards.
- Implement methodology and limitations.

## Phase 7 — Integration and quality assurance

- Run the entire pipeline from a clean environment.
- Train models from scratch.
- Start the API.
- Start the UI.
- Test an individual assessment.
- Test population summary.
- Verify explanations and missing-data behaviour.
- Fix errors.
- Update documentation.

Build a working vertical slice as early as possible. Do not wait until every module is complete before testing the application end-to-end.

---

# 17. Acceptance Criteria

The project is complete only when:

1. All six CSVs load successfully.
2. Actual source schemas are documented.
3. Relationships and joins are validated.
4. Data-quality checks work.
5. Feature engineering runs end-to-end.
6. The preventive-priority engine returns explainable results.
7. Potential care gaps are identified without unsupported overdue claims.
8. Pathway recommendations are generated.
9. Logistic Regression trains and saves successfully.
10. EBM trains and saves successfully, or its optional dependency limitation is documented.
11. Both models are evaluated on held-out data.
12. Calibration and subgroup diagnostics are generated.
13. Model explanations are available.
14. FastAPI starts and `/health` responds successfully.
15. Individual assessment endpoint works.
16. Population summary endpoint works.
17. Streamlit displays individual and population views.
18. Synthetic-data limitations are visible in the UI.
19. Tests cover the core data, rules, model and API logic.
20. README contains working execution instructions.

Do not claim tests have passed unless they were actually executed.

Do not fabricate model metrics, clinical references or evaluation results.

---

# 18. Non-Negotiable Safety and Methodological Constraints

- All supplied population records are synthetic.
- Engagement outcomes are simulated, not observed real-world outcomes.
- The engagement ML model is not a clinical risk model.
- Preventive prioritisation must remain independently explainable.
- Do not use post-invitation information as predictive input for pre-invitation decisions.
- Do not interpret missing screening history as proof of overdue care.
- Do not apply adult thresholds to children.
- Clinical rules must be traceable and configurable.
- Clearly identify assumptions and illustrative thresholds.
- Do not present the system as diagnosing or treating disease.
- Do not use engagement probability to deprioritise people with potential preventive needs.
- Suppress small subgroup counts.
- Do not claim fairness or clinical validity without evidence.
- Keep the human clinician as the final decision-maker.
- Do not send messages or book appointments automatically.

---

# 19. Engineering Priorities

Time is limited. Prioritise in this order:

**P0 — Essential**
- Dataset inspection and validation.
- Working data pipeline.
- Transparent preventive-priority engine.
- Logistic Regression.
- FastAPI assessment endpoint.
- Streamlit individual assessment.

**P1 — Important**
- EBM.
- Model comparison and calibration.
- Population dashboard.
- Subgroup safeguards.
- Personalised message generation.

**P2 — Polish**
- Better visualisations.
- More detailed explanations.
- Additional filters.
- Demo script and screenshots.

Do not spend time on elaborate UI design while core data and inference functionality is broken.

---

# 20. Final Instruction

Act as a pragmatic senior AI/ML engineer.

Inspect the repository and dataset before making assumptions. Build the smallest complete, testable implementation first. Preserve clean module boundaries and avoid unnecessary abstractions.

The finished product must demonstrate a complete flow:

**Synthetic population data → validated features → explainable preventive prioritisation → care-gap identification → personalised pathway → engagement prediction → explanation → API → Streamlit interface → population evaluation.**

Start by inspecting the repository and the actual dataset. Then report the existing state, identify any schema or methodology issues, and begin implementation.

Ask for clarification only when a decision genuinely blocks implementation. Otherwise, make conservative, documented assumptions and keep moving.