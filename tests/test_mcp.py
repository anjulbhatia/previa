"""Smoke tests for the FastMCP server (loaded by file path to avoid the folder name)."""

from __future__ import annotations

import asyncio
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load_server():
    path = ROOT / "mcp" / "previa_mcp.py"
    spec = importlib.util.spec_from_file_location("previa_mcp", path)
    module = importlib.util.module_from_spec(spec)
    assert spec and spec.loader
    spec.loader.exec_module(module)
    return module


def test_server_registers_tools():
    module = load_server()
    tools = asyncio.run(module.mcp.list_tools())
    names = {tool.name for tool in tools}
    assert "assess_person" in names
    assert "population_summary" in names
    assert "create_case" in names
    assert len(tools) >= 15


def test_health_and_assess_tools():
    module = load_server()
    assert module.health()["status"] == "ok"
    result = module.assess_person("P000001")
    assert result["person"]["person_id"] == "P000001"
    assert result["priority"]["band"] in {"low", "moderate", "high"}
