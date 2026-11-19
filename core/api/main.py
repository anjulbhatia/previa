"""Previa ML FastAPI service.

Serves the ML engagement model, the explainable rule engine, population
summaries and CRUD over the operational SQLite store.

Run:
    uvicorn core.api.main:app --reload
    # or, from the repository root:
    uvicorn api:app --reload

Nothing is trained at startup. Run ``python -m core.train`` first.
"""

from __future__ import annotations

from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware

from core import config, db, service
from core import constants as C
from core.schemas import (
    AssessRequest,
    BatchAssessRequest,
    CaseCreate,
    CaseRead,
    CaseUpdate,
    NoteCreate,
    NoteRead,
    UserCreate,
    UserRead,
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    db.init_db()
    yield


app = FastAPI(
    title="Previa ML API",
    version="0.2.0",
    description=(
        "Explainable preventive prioritisation + simulated engagement prediction. "
        "All records and outcomes are synthetic. Not a diagnosis."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:8501",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def build_filters(
    age_band: str | None = None,
    sex: str | None = None,
    language: str | None = None,
    settlement: str | None = None,
    nationality: str | None = None,
    consent: str | None = None,
) -> dict:
    values = {
        "age_band": age_band,
        "sex": sex,
        "language": language,
        "settlement": settlement,
        "nationality": nationality,
        "consent": consent,
    }
    return {key: value for key, value in values.items() if value}


@app.get("/", tags=["meta"])
def root() -> dict:
    return {
        "name": "Previa ML API",
        "version": app.version,
        "docs": "/docs",
        "synthetic_data": C.SYNTHETIC_DATA,
        "disclaimer": C.SYNTHETIC_SCREENING_DISCLAIMER,
    }


@app.get("/health", tags=["meta"])
def health() -> dict:
    return service.health()


@app.get("/model", tags=["meta"])
def model() -> dict:
    return service.model_info()


@app.get("/metrics", tags=["meta"])
def metrics() -> dict:
    return service.model_metrics()


@app.get("/evals/latest", tags=["meta"])
def latest_evals() -> dict:
    report = service.latest_evals()
    if not report:
        raise HTTPException(status_code=404, detail="No eval report. Run python -m evals.ml_evals")
    return report


@app.get("/people", tags=["people"])
def people(
    query: str = "",
    limit: Annotated[int, Query(ge=1, le=200)] = 20,
) -> dict:
    return {"items": service.search_people(query=query, limit=limit), "count": min(limit, 200)}


@app.get("/individual/{person_id}", tags=["people"])
def individual(person_id: str) -> dict:
    assessment = service.assess_person(person_id)
    if assessment is None:
        raise _unknown_person(person_id)
    return {
        "person": assessment["person"],
        "measurements": assessment["measurements"],
        "screening_history": assessment["screening_history"],
        "assessment_summary": assessment["priority"],
        "synthetic_data": C.SYNTHETIC_DATA,
        "disclaimer": assessment["disclaimer"],
    }


@app.post("/assess", tags=["assessment"])
def assess(request: AssessRequest) -> dict:
    result = service.assess_person(request.person_id, language=request.language)
    if result is None:
        raise _unknown_person(request.person_id)
    if request.model_name and request.model_name != result["engagement"]["active_model"]:
        result["engagement"]["note"] = (
            f"Requested model '{request.model_name}' is not the active artifact; "
            f"served '{result['engagement']['active_model']}'. Retrain/select in reports/model_comparison.json."
        )
    return result


@app.post("/assess/batch", tags=["assessment"])
def assess_batch(request: BatchAssessRequest) -> dict:
    if request.person_ids:
        items = []
        for person_id in request.person_ids[: request.limit]:
            result = service.assess_person(person_id, language=request.language)
            if result is None:
                continue
            items.append(service.compact_assessment(result))
        bands = {}
        for item in items:
            bands[item["priority_band"]] = bands.get(item["priority_band"], 0) + 1
        return {
            "count": len(items),
            "priority_distribution": bands,
            "items": items,
            "synthetic_data": C.SYNTHETIC_DATA,
        }

    filters = request.filters or {}
    scan = service.scan_population(filters=filters, sample_size=request.limit, with_ml=True)
    summary = service.population_summary(filters=filters, sample_size=request.limit)
    return {
        "filters": filters,
        "summary": summary,
        "items": scan.drop(columns=["engagement_probability"], errors="ignore")
        .head(request.limit)
        .to_dict("records"),
        "synthetic_data": C.SYNTHETIC_DATA,
    }


@app.get("/population/summary", tags=["population"])
def population_summary(
    age_band: str | None = None,
    sex: str | None = None,
    language: str | None = None,
    settlement: str | None = None,
    nationality: str | None = None,
    consent: str | None = None,
    sample_size: Annotated[int, Query(ge=100, le=10000)] = config.DEFAULT_SAMPLE_SIZE,
) -> dict:
    filters = build_filters(age_band, sex, language, settlement, nationality, consent)
    return service.population_summary(filters=filters, sample_size=sample_size)


@app.get("/population/subgroups", tags=["population"])
def population_subgroups() -> dict:
    report = service.subgroup_report()
    if not report:
        raise HTTPException(status_code=404, detail="No subgroup report. Run python -m core.train")
    return report


@app.get("/population/people", tags=["population"])
def population_people(
    age_band: str | None = None,
    sex: str | None = None,
    language: str | None = None,
    settlement: str | None = None,
    limit: Annotated[int, Query(ge=1, le=1000)] = 50,
) -> dict:
    filters = build_filters(age_band, sex, language, settlement)
    frame = service.filter_people(filters).head(limit)
    items = [
        {
            "person_id": row.get("person_id"),
            "age_years": row.get("age_years"),
            "sex": row.get("sex"),
            "preferred_language": row.get("preferred_language"),
            "settlement_type": row.get("settlement_type_simulated"),
        }
        for _, row in frame.iterrows()
    ]
    return {"items": items, "count": len(items)}


def _unknown_person(person_id: str) -> HTTPException:
    return HTTPException(status_code=404, detail=f"Unknown synthetic person: {person_id}")


# --------------------------------------------------------------------------- #
# Operational store: users
# --------------------------------------------------------------------------- #
@app.get("/users", response_model=list[UserRead], tags=["db"])
def list_users() -> list[dict]:
    return db.list_users()


@app.post("/users", response_model=UserRead, status_code=201, tags=["db"])
def create_user(payload: UserCreate) -> dict:
    if db.get_user_by_email(payload.email):
        raise HTTPException(status_code=409, detail="A user with this email already exists")
    return db.create_user(payload.name, payload.email, payload.role)


@app.get("/users/{user_id}", response_model=UserRead, tags=["db"])
def get_user(user_id: int) -> dict:
    user = db.get_user(user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")
    return user


@app.delete("/users/{user_id}", tags=["db"])
def delete_user(user_id: int) -> dict:
    if not db.delete_user(user_id):
        raise HTTPException(status_code=404, detail="User not found")
    return {"deleted": user_id}


# --------------------------------------------------------------------------- #
# Operational store: cases and notes
# --------------------------------------------------------------------------- #
@app.get("/cases", response_model=list[CaseRead], tags=["db"])
def list_cases(status: str | None = None, owner_id: int | None = None) -> list[dict]:
    return db.list_cases(status=status, owner_id=owner_id)


@app.post("/cases", response_model=CaseRead, status_code=201, tags=["db"])
def create_case(payload: CaseCreate) -> dict:
    return db.create_case(
        person_id=payload.person_id,
        title=payload.title,
        status=payload.status,
        priority=payload.priority,
        pathway=payload.pathway,
        owner_id=payload.owner_id,
        summary=payload.summary,
    )


@app.get("/cases/{case_id}", response_model=CaseRead, tags=["db"])
def get_case(case_id: int) -> dict:
    case = db.get_case(case_id)
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@app.patch("/cases/{case_id}", response_model=CaseRead, tags=["db"])
def update_case(case_id: int, payload: CaseUpdate) -> dict:
    case = db.update_case(case_id, **payload.model_dump(exclude_none=True))
    if case is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return case


@app.delete("/cases/{case_id}", tags=["db"])
def delete_case(case_id: int) -> dict:
    if not db.delete_case(case_id):
        raise HTTPException(status_code=404, detail="Case not found")
    return {"deleted": case_id}


@app.get("/cases/{case_id}/notes", response_model=list[NoteRead], tags=["db"])
def list_notes(case_id: int) -> list[dict]:
    if db.get_case(case_id) is None:
        raise HTTPException(status_code=404, detail="Case not found")
    return db.list_notes(case_id)


@app.post("/cases/{case_id}/notes", response_model=NoteRead, status_code=201, tags=["db"])
def add_note(case_id: int, payload: NoteCreate) -> dict:
    try:
        return db.add_note(case_id, payload.author, payload.body)
    except LookupError:
        raise HTTPException(status_code=404, detail="Case not found")


@app.get("/db/stats", tags=["db"])
def db_stats() -> dict:
    return db.stats()


@app.post("/db/seed", tags=["db"])
def db_seed() -> dict:
    return db.seed_demo()

