"""Previa ML â€” FastMCP server.

Exposes the shared service layer as MCP tools so an agent can:

- inspect the model and metrics,
- assess a synthetic person (priority + engagement + explanation),
- search the synthetic population and summarise segments,
- read/write cases, notes and users in the local SQLite store.

Run (stdio transport, for an MCP client):
    python mcp/previa_mcp.py

Run with the FastMCP inspector/UI:
    fastmcp dev mcp/previa_mcp.py

Everything is synthetic. This server is a prototyping tool, not a clinical
decision system.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from fastmcp import FastMCP

from core import config, db, service
from core import constants as C

mcp = FastMCP(
    "Previa ML",
    instructions=(
        "Explainable preventive prioritisation and simulated engagement prediction. "
        "All records are synthetic. Priority is not a diagnosis. A low engagement "
        "probability must never be used to deprioritise preventive care."
    ),
)


# --------------------------------------------------------------------------- #
# Model and evaluation
# --------------------------------------------------------------------------- #
@mcp.tool
def health() -> dict:
    """Return API/data/model status and the active model name."""
    return service.health()


@mcp.tool
def model_info() -> dict:
    """Return active model name, version, target definition and feature-set version."""
    return service.model_info()


@mcp.tool
def model_metrics() -> dict:
    """Return validation/test metrics for Logistic Regression and EBM (synthetic)."""
    return service.model_metrics()


@mcp.tool
def latest_evals() -> dict:
    """Return the latest ML evaluation gate report (reports/ml_evals.json)."""
    report = service.latest_evals()
    return report or {"error": "No eval report. Run: python -m evals.ml_evals"}


# --------------------------------------------------------------------------- #
# Assessment
# --------------------------------------------------------------------------- #
@mcp.tool
def assess_person(person_id: str, language: str = "en") -> dict:
    """Assess one synthetic person.

    Returns preventive priority, factors, care gap, pathway, simulated engagement
    probability, local model explanation, a suggested (unsent) message and the
    disclaimer. ``language`` is 'en' or 'hi'.
    """
    result = service.assess_person(person_id, language=language)
    if result is None:
        return {"error": _unknown_person(person_id)}
    return result


@mcp.tool
def assess_batch(person_ids: list[str], language: str = "en", limit: int = 25) -> dict:
    """Assess a list of synthetic person ids and return compact summary rows."""
    items: list[dict] = []
    for person_id in person_ids[:limit]:
        result = service.assess_person(person_id, language=language)
        if result is None:
            continue
        items.append(service.compact_assessment(result))
    return {"count": len(items), "items": items, "synthetic_data": C.SYNTHETIC_DATA}


@mcp.tool
def search_people(query: str = "", limit: int = 20) -> dict:
    """Search synthetic people by person_id substring (e.g. 'P0001')."""
    return {"items": service.search_people(query=query, limit=limit)}


@mcp.tool
def population_summary(
    age_band: str | None = None,
    sex: str | None = None,
    language: str | None = None,
    settlement: str | None = None,
    sample_size: int = 2000,
) -> dict:
    """Summarise priorities, care gaps, pathways and engagement for a filtered sample."""
    filters = {
        key: value
        for key, value in {
            "age_band": age_band,
            "sex": sex,
            "language": language,
            "settlement": settlement,
        }.items()
        if value
    }
    return service.population_summary(filters=filters, sample_size=sample_size)


@mcp.tool
def subgroup_report() -> dict:
    """Return saved subgroup diagnostics with small-cell suppression."""
    report = service.subgroup_report()
    return report or {"error": "No subgroup report. Run: python -m core.train"}


def _unknown_person(person_id: str) -> str:
    return f"Unknown synthetic person: {person_id}"


# --------------------------------------------------------------------------- #
# Case CRUD
# --------------------------------------------------------------------------- #
@mcp.tool
def list_cases(status: str | None = None, owner_id: int | None = None) -> list[dict]:
    """List case-tracking records, optionally filtered by status or owner."""
    db.init_db()
    return db.list_cases(status=status, owner_id=owner_id)


@mcp.tool
def get_case(case_id: int) -> dict:
    """Fetch one case by id."""
    db.init_db()
    case = db.get_case(case_id)
    return case or {"error": f"Case {case_id} not found"}


@mcp.tool
def create_case(
    person_id: str,
    title: str,
    status: str = "open",
    priority: str = "moderate",
    pathway: str | None = None,
    owner_id: int | None = None,
    summary: str | None = None,
) -> dict:
    """Create a tracking case for a synthetic person."""
    db.init_db()
    try:
        return db.create_case(person_id, title, status, priority, pathway, owner_id, summary)
    except ValueError as exc:
        return {"error": str(exc)}


@mcp.tool
def update_case(
    case_id: int,
    title: str | None = None,
    status: str | None = None,
    priority: str | None = None,
    pathway: str | None = None,
    owner_id: int | None = None,
    summary: str | None = None,
) -> dict:
    """Update selected fields of a case."""
    db.init_db()
    try:
        case = db.update_case(
            case_id,
            title=title,
            status=status,
            priority=priority,
            pathway=pathway,
            owner_id=owner_id,
            summary=summary,
        )
    except ValueError as exc:
        return {"error": str(exc)}
    return case or {"error": f"Case {case_id} not found"}


@mcp.tool
def delete_case(case_id: int) -> dict:
    """Delete a case and its notes."""
    db.init_db()
    return {"deleted": case_id, "ok": db.delete_case(case_id)}


@mcp.tool
def list_notes(case_id: int) -> list[dict]:
    """List notes attached to a case."""
    db.init_db()
    return db.list_notes(case_id)


@mcp.tool
def add_case_note(case_id: int, author: str, body: str) -> dict:
    """Attach a note to a case."""
    db.init_db()
    try:
        return db.add_note(case_id, author, body)
    except (LookupError, ValueError) as exc:
        return {"error": str(exc)}


# --------------------------------------------------------------------------- #
# Users and seed
# --------------------------------------------------------------------------- #
@mcp.tool
def list_users() -> list[dict]:
    """List users in the operational SQLite store."""
    db.init_db()
    return db.list_users()


@mcp.tool
def create_user(name: str, email: str, role: str = "viewer") -> dict:
    """Create a user with role 'viewer', 'practitioner' or 'admin'."""
    db.init_db()
    if db.get_user_by_email(email):
        return {"error": "A user with this email already exists"}
    try:
        return db.create_user(name, email, role)
    except ValueError as exc:
        return {"error": str(exc)}


@mcp.tool
def db_stats() -> dict:
    """Return counts of users, cases and notes."""
    db.init_db()
    return db.stats()


@mcp.tool
def seed_demo() -> dict:
    """Seed demo users, cases and notes if the store is empty (idempotent)."""
    return db.seed_demo()


@mcp.resource("previa://model")
def model_resource() -> str:
    """Active model metadata as a JSON resource."""
    return json.dumps(service.model_info(), indent=2)


@mcp.resource("previa://eval/latest")
def eval_resource() -> str:
    """Latest evaluation report as a JSON resource."""
    return json.dumps(latest_evals(), indent=2)


def main() -> None:
    mcp.run()


if __name__ == "__main__":
    main()
