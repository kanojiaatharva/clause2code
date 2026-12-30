"""Integration test proving cross-session gap remediation via blackboard MCP."""

from __future__ import annotations

import json
import re
from pathlib import Path

from clause2code.blackboard_client import BlackboardMCPClient


def _extract_id(res: object, pattern: str) -> str:
    if isinstance(res, dict):
        return str(res.get("blackboard_id") or res.get("id") or res.get("signal_id") or "")
    m = re.search(pattern, str(res))
    return m.group(1) if m else ""


def test_handoff_supersedes_gap_and_addresses_signal(tmp_path: Path) -> None:
    with BlackboardMCPClient(tmp_path) as bb:
        created = bb.call_tool("bb_create", {"task": "handoff demo test"})
        bb_id = _extract_id(created, r"Created blackboard\s+([A-Za-z0-9_-]+)")
        assert bb_id

        # Session 1 (auditor) writes a self-contained gap + open convergence_gap signal.
        bb.call_tool(
            "bb_add_entries",
            {
                "blackboard_id": bb_id,
                "worker_id": "clause2code_gap_auditor",
                "entries": [
                    {
                        "type": "gap",
                        "label": "GAP-1 14-day log purge",
                        "content": "FILE:LINE: routes_admin.py:62-69\nREMEDIATION: Retain logs 365 days.",
                        "confidence": 0.95,
                    }
                ],
            },
        )
        sig_res = bb.call_tool(
            "bb_add_signal",
            {
                "blackboard_id": bb_id,
                "signal_type": "convergence_gap",
                "priority": "high",
                "origin_entry": "e1",
                "content": "Remediate GAP-1 at routes_admin.py:62-69",
            },
        )
        sig_id = _extract_id(sig_res, r"│\s+(s\d+)\s+") or "s1"

    # Session 2 (new coding agent) connects fresh, resolves gap WITHOUT opening policies/.
    with BlackboardMCPClient(tmp_path) as bb2:
        bb2.call_tool("bb_list", {})
        bb2.call_tool(
            "bb_add_entries",
            {
                "blackboard_id": bb_id,
                "worker_id": "remediation_agent",
                "entries": [
                    {
                        "type": "analysis",
                        "label": "Fixed 365-day log retention",
                        "content": "Changed timedelta(days=14) to timedelta(days=365); pytest passed.",
                        "supersedes_entries": ["e1"],
                        "addresses_signals": [sig_id],
                        "confidence": 0.95,
                    }
                ],
            },
        )

    state = json.loads((tmp_path / ".blackboard" / bb_id / "state.json").read_text(encoding="utf-8"))
    e1 = next(e for e in state["entries"] if e["id"] == "e1")
    e2 = next(e for e in state["entries"] if e["id"] == "e2")
    s1 = next(s for s in state["signals"] if s["id"] == sig_id)
    assert e1["status"] == "superseded"
    assert e2["status"] == "active"
    assert s1["status"] == "addressed"
    assert s1["addressed_by"] == "e2"
