"""Cached data access helpers for the Streamlit dashboard.

All heavy logic lives in `core.service`; this module only wraps it with
Streamlit caching and JSON-friendly signatures.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from core import config
from core import service

ROOT = Path(__file__).resolve().parents[1]


@st.cache_data(ttl=300)
def health() -> dict:
    return service.health()


@st.cache_data(ttl=300)
def model_info() -> dict:
    return service.model_info()


@st.cache_data(ttl=300)
def model_metrics() -> dict:
    return service.model_metrics()


@st.cache_data(ttl=300)
def feature_importance(model_name: str | None = None) -> dict:
    return service.feature_importance(model_name)


@st.cache_data(ttl=300)
def subgroup_report() -> dict:
    path = config.REPORTS_DIR / "subgroup_evaluation.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


@st.cache_data(ttl=300)
def ml_evals() -> dict:
    path = config.REPORTS_DIR / "ml_evals.json"
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return {}


@st.cache_data(ttl=300)
def data_profile_markdown() -> str:
    path = config.REPORTS_DIR / "data_profile.md"
    try:
        return path.read_text(encoding="utf-8")
    except Exception:
        return "_Run `python -m core.data` to generate the data profile._"


@st.cache_data(ttl=300)
def population(filters_key: str, sample_size: int) -> dict:
    filters = json.loads(filters_key) if filters_key else {}
    return service.population_summary(filters=filters, sample_size=sample_size)


@st.cache_data(ttl=300)
def scan(filters_key: str, sample_size: int) -> pd.DataFrame:
    filters = json.loads(filters_key) if filters_key else {}
    return service.scan_population(filters=filters, sample_size=sample_size)


@st.cache_data(ttl=300)
def filter_options() -> dict[str, list[str]]:
    frame = service.filter_people()
    columns = {
        "age_band": "age_band",
        "sex": "sex",
        "language": "preferred_language",
        "settlement": "settlement_type_simulated",
        "nationality": "nationality_group_simulated",
        "consent": "outreach_consent_status",
    }
    options: dict[str, list[str]] = {}
    for key, column in columns.items():
        if column in frame.columns:
            options[key] = sorted(str(v) for v in frame[column].dropna().unique())
    return options


@st.cache_data(ttl=300)
def assess(person_id: str, language: str = "en") -> dict | None:
    return service.assess_person(person_id, language=language)


@st.cache_data(ttl=300)
def search(query: str, limit: int = 25) -> list[dict]:
    return service.search_people(query=query, limit=limit)


@st.cache_data(ttl=300)
def validation_checks() -> list[dict]:
    return service.get_state().checks


@st.cache_data(ttl=300)
def cases() -> list[dict]:
    from core import db

    db.init_db()
    return db.list_cases()


@st.cache_data(ttl=300)
def users() -> list[dict]:
    from core import db

    db.init_db()
    return db.list_users()


def clear_caches() -> None:
    st.cache_data.clear()


def report_paths() -> dict[str, str]:
    return {
        "evals": str(config.REPORTS_DIR / "ml_evals.md"),
        "metrics": str(config.REPORTS_DIR / "model_comparison.json"),
        "subgroups": str(config.REPORTS_DIR / "subgroup_evaluation.json"),
        "importance": str(config.REPORTS_DIR / "feature_importance.json"),
    }
