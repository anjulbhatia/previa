"""API contract tests against a temporary SQLite store."""

from __future__ import annotations

import pytest
from fastapi.testclient import TestClient

from core import config
from core.api.main import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DB_PATH", tmp_path / "test.sqlite")
    with TestClient(app) as test_client:
        yield test_client


def test_meta_and_model_endpoints(client: TestClient):
    assert client.get("/").status_code == 200
    health = client.get("/health").json()
    assert health["status"] == "ok"
    assert health["synthetic_data"] is True

    model = client.get("/model").json()
    assert model["active_model"]
    metrics = client.get("/metrics").json()
    assert "models" in metrics and model["active_model"] in metrics["models"]


def test_individual_and_assessment(client: TestClient):
    individual = client.get("/individual/P000001")
    assert individual.status_code == 200
    payload = individual.json()
    assert payload["person"]["person_id"] == "P000001"
    assert "assessment_summary" in payload

    assessed = client.post("/assess", json={"person_id": "P000001", "language": "en"})
    assert assessed.status_code == 200
    result = assessed.json()
    assert result["priority"]["band"] in {"low", "moderate", "high"}
    assert 0 <= result["engagement"]["probability"] <= 1

    assert client.get("/individual/NOPE").status_code == 404


def test_case_and_note_crud(client: TestClient):
    created = client.post(
        "/cases",
        json={
            "person_id": "P000002",
            "title": "API smoke test",
            "status": "open",
            "priority": "high",
            "summary": "test",
        },
    )
    assert created.status_code == 201
    case = created.json()
    assert case["id"] > 0
    assert case["person_id"] == "P000002"

    listed = client.get("/cases").json()
    assert any(item["id"] == case["id"] for item in listed)

    updated = client.patch(f"/cases/{case['id']}", json={"status": "scheduled"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "scheduled"

    note = client.post(
        f"/cases/{case['id']}/notes",
        json={"author": "Tester", "body": "Note body"},
    )
    assert note.status_code == 201
    assert note.json()["case_id"] == case["id"]
    assert len(client.get(f"/cases/{case['id']}/notes").json()) == 1

    assert client.delete(f"/cases/{case['id']}").status_code == 200
    assert client.get(f"/cases/{case['id']}").status_code == 404


def test_user_creation_and_conflict(client: TestClient):
    payload = {"name": "Test User", "email": "test@example.org", "role": "practitioner"}
    created = client.post("/users", json=payload)
    assert created.status_code == 201
    assert created.json()["role"] == "practitioner"
    assert client.post("/users", json=payload).status_code == 409
