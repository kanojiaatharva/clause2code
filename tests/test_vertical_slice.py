"""Milestone 1 vertical-slice tests: isolation, zero-LLM verifier, and blackboard MCP."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

from clause2code.blackboard_client import BlackboardMCPClient
from clause2code.ingest import load_policy_documents, load_repo_files
from clause2code.models import ComplianceGap
from clause2code.verifier import verify_gaps

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_ingest_rejects_ground_truth(tmp_path: Path) -> None:
    bad_dir = tmp_path / "policies"
    bad_dir.mkdir()
    (bad_dir / "ground_truth.json").write_text("{}", encoding="utf-8")
    with pytest.raises(ValueError, match="isolation violation"):
        load_policy_documents(bad_dir)


def test_verifier_imports_no_llm_sdk() -> None:
    src = (REPO_ROOT / "clause2code" / "verifier.py").read_text(encoding="utf-8")
    assert "google" not in src
    assert "genai" not in src
    assert "openai" not in src
    assert "anthropic" not in src


def test_verifier_accepts_exact_quote_and_snippet() -> None:
    gap = ComplianceGap(
        gap_id="GAP-1",
        title="Mandatory bundled marketing consent",
        severity="high",
        obligation_id="OB-1",
        document="01_dpdp_act_2023_excerpts.md",
        section="Section 6(1)",
        verbatim_quote="The consent given by the Data Principal shall be free, specific, informed, unconditional and unambiguous with a clear affirmative action",
        enforcement_status="UPCOMING_STATUTORY_READINESS",
        file_path="routes_onboarding.py",
        start_line=31,
        end_line=35,
        code_snippet=(
            "    if not payload.marketing_opt_in:\n"
            "        raise HTTPException(\n"
            "            status_code=400,\n"
            '            detail="Acceptance of third-party marketing and promotional messages is mandatory to open a wallet account.",\n'
            "        )"
        ),
        why_violation="Bundles marketing consent as mandatory for account opening.",
        exception_analysis="No exception applies.",
        remediation_steps="Remove the HTTP 400 check and default marketing_opt_in to False.",
    )
    report = verify_gaps([gap], REPO_ROOT / "policies", REPO_ROOT / "sample_fintech")
    assert report.llm_calls_made == 0
    assert report.passed_gaps == 1
    assert report.items[0].quote_exists is True
    assert report.items[0].snippet_matches is True
    assert "does NOT verify legal interpretation" in report.disclaimer


def test_blackboard_mcp_roundtrip(tmp_path: Path) -> None:
    import re

    with BlackboardMCPClient(tmp_path) as bb:
        tools = bb.list_tools()
        assert "bb_create" in tools
        assert "bb_add_entries" in tools
        created = bb.call_tool("bb_create", {"task": "pytest roundtrip"})
        if isinstance(created, dict):
            bb_id = created.get("blackboard_id") or created.get("id")
        else:
            m = re.search(r"Created blackboard\s+([A-Za-z0-9_-]+)", str(created))
            bb_id = m.group(1) if m else ""
        assert bb_id
        state_file = tmp_path / ".blackboard" / bb_id / "state.json"
        assert state_file.is_file()
        data = json.loads(state_file.read_text(encoding="utf-8"))
        assert data["task"] == "pytest roundtrip"
