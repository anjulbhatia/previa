# NutriRisk Bridge

**From ICMR-NIN evidence to the right preventive visit, at the right time, for the right child or adult — an explainable risk-to-pathway engine for precision prevention and screening.**

Built for the **Future Health Digital Innovation Challenge** — Population Health, Challenge 04: *Precision Prevention and Screening*.

---

## What it does

NutriRisk Bridge turns simple, low-friction inputs into:

1. **Transparent risk flags** — BMI, waist, diet diversity, family history, anaemia risk, overdue care — each shown with the reason and point weight behind it.
2. **Care-gap detection** — is the Well-Child Visit or adult comprehensive screening overdue, due soon, up to date, or unknown?
3. **A recommended preventive pathway** — the correct visit/action, with timing, recall window and follow-up.
4. **Culturally appropriate, choice-based messaging** — English and Hindi templates that preserve the family's right to choose.
5. **Population safeguards & outcome tracking** — segment reach, small-cell suppression, missing-data warnings, and a mocked outcome dashboard.

It is **prioritisation support, not diagnosis**. Final clinical decisions rest with the healthcare provider.

## Run it

```bash
uv sync
streamlit run app.py
```

Or without `uv`:

```bash
pip install streamlit pandas
streamlit run app.py
```

Then open the URL Streamlit prints (default http://localhost:8501).

## Project structure

```
app.py                    Streamlit entry point (boots ui.main)
ui.py                     Streamlit UI (Assess, Cohort, Safeguards, Outcomes, About)
core/
  engine.py               Rule-based risk + care-gap engine (pure, testable)
  constants.py            ICMR-NIN cutoffs and weights (single source of truth)
  utils.py                Shared date / BMI / formatting helpers
  messages.py             English + Hindi choice-based message templates
  data/simulated_cases.py 12 simulated realistic profiles
  analysis/segments.py    Segment reach + small-cell suppression
  analysis/ml/            Calibration / reliability helpers
core/tests/               Unit tests for core logic
tests/                    App / integration tests (Streamlit AppTest)
evals/                    Offline evaluation harness
docs/TECHNICAL_NOTES.md   Sources, rules, assumptions, requirement mapping
```

## Tests & evals

```bash
uv run pytest          # unit (core/tests) + app/integration (tests)
uv run python -m evals.run_evals   # print evaluation artefact (JSON)
```

## Demo in 60 seconds

1. Open the **Cohort** tab and scan the 12 simulated cases (low → high risk).
2. Drill into **Sunita (adult)** or **Aarav (child)** to see the explained factors and pathway.
3. Switch the message language to **हिन्दी**.
4. Open **Safeguards** to see segment reach and small-cell suppression.
5. Open **Outcomes** for the (mocked) evaluation design.

## Disclaimer

All cases are synthetic. No real patient or genomic data is used. The priority score is a ranking weight, not a probability of disease. This tool does not diagnose.

See [TECHNICAL_NOTES.md](TECHNICAL_NOTES.md) for sources, cutoffs, limitations, and how each of the five challenge requirements is met.
