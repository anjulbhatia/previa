"""Pydantic request/response schemas for the FastAPI service and MCP tools."""

from __future__ import annotations

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

Role = Literal["admin", "practitioner", "viewer"]
CaseStatus = Literal["open", "in_review", "scheduled", "closed"]
Priority = Literal["low", "moderate", "high"]


class UserCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    email: str = Field(min_length=3, max_length=200)
    role: Role = "viewer"


class UserRead(UserCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    created_at: str


class CaseCreate(BaseModel):
    person_id: str = Field(min_length=1, max_length=40)
    title: str = Field(min_length=1, max_length=160)
    status: CaseStatus = "open"
    priority: Priority = "moderate"
    pathway: str | None = None
    owner_id: int | None = None
    summary: str | None = None


class CaseUpdate(BaseModel):
    person_id: str | None = None
    title: str | None = None
    status: CaseStatus | None = None
    priority: Priority | None = None
    pathway: str | None = None
    owner_id: int | None = None
    summary: str | None = None


class CaseRead(CaseCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    owner_name: str | None = None
    note_count: int = 0
    created_at: str
    updated_at: str


class NoteCreate(BaseModel):
    author: str = Field(min_length=1, max_length=120)
    body: str = Field(min_length=1, max_length=4000)


class NoteRead(NoteCreate):
    model_config = ConfigDict(from_attributes=True)

    id: int
    case_id: int
    created_at: str


class AssessRequest(BaseModel):
    person_id: str = Field(min_length=1, max_length=40)
    language: Literal["en", "hi"] = "en"
    model_name: str | None = None


class BatchAssessRequest(BaseModel):
    person_ids: list[str] | None = None
    filters: dict[str, Any] | None = None
    limit: int = Field(default=25, ge=1, le=500)
    language: Literal["en", "hi"] = "en"


class SummaryFilters(BaseModel):
    age_band: str | None = None
    sex: str | None = None
    language: str | None = None
    settlement: str | None = None
    nationality: str | None = None
    consent: str | None = None


class FlexibleResponse(BaseModel):
    """Permissive envelope for rich, nested service payloads."""

    model_config = ConfigDict(extra="allow")
