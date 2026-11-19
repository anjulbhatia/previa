"""Convenience entry point so ``uvicorn api:app --reload`` works."""

from core.api.main import app

__all__ = ["app"]
