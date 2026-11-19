"""Root-level app / integration tests using Streamlit's AppTest harness.

These verify the assembled application end-to-end (entry point -> UI -> core),
complementing the pure unit tests under `core/tests/`.
"""

from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str((Path(__file__).resolve().parents[1] / "app.py"))


def _boot() -> AppTest:
    at = AppTest.from_file(APP)
    at.run(timeout=60)
    return at


def test_app_boots_without_exception():
    at = _boot()
    assert not at.exception
    assert len(at.tabs) == 5


def test_assess_form_submit_renders_result():
    at = _boot()
    at.button[0].click().run(timeout=60)
    assert not at.exception
    subs = [s.value for s in at.subheader]
    assert any(s.startswith("Assessment:") for s in subs)


def test_child_intake_uses_well_child_pathway():
    at = _boot()
    at.number_input[0].set_value(8.0)
    at.button[0].click().run(timeout=60)
    assert not at.exception
    success = " ".join(s.value for s in at.success)
    assert "Well-Child" in success


def test_language_switch_to_hindi():
    at = _boot()
    at.button[0].click().run(timeout=60)
    at.radio[0].set_value("hi").run(timeout=60)
    assert not at.exception
    assert any("नमस्ते" in i.value for i in at.info)


def test_cohort_and_safeguards_render():
    at = _boot()
    # Tabs execute eagerly; presence of dataframes from cohort + safeguards.
    assert len(at.dataframe) >= 3
