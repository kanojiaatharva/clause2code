"""Deterministic benchmark scorer against eval/ground_truth.json."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from clause2code.models import ComplianceGap
from clause2code.verifier import verify_gaps

DEFAULT_GT_PATH = Path(__file__).resolve().parent / "ground_truth.json"


def _norm_path(p: str) -> str:
    return p.replace("\\", "/").lstrip("./").split("/")[-1].lower()


def _spans_overlap(a_start: int, a_end: int, b_start: int, b_end: int, pad: int = 8) -> bool:
    return not (a_end < (b_start - pad) or a_start > (b_end + pad))


def _keyword_score(gap: ComplianceGap, keywords: list[str]) -> int:
    blob = f"{gap.title} {gap.why_violation} {gap.code_snippet} {gap.section}".lower()
    return sum(1 for kw in keywords if kw.lower() in blob)


def _gap_matches_violation(gap: ComplianceGap, v: dict[str, Any]) -> tuple[bool, int]:
    g_file = _norm_path(gap.file_path)
    kw_hits = _keyword_score(gap, v.get("keywords", []))

    candidates = [
        {"file_path": v["file_path"], "start_line": v["start_line"], "end_line": v["end_line"]},
        *v.get("alt_spans", []),
    ]
    for span in candidates:
        if g_file == _norm_path(span["file_path"]) and _spans_overlap(
            gap.start_line, gap.end_line, span["start_line"], span["end_line"]
        ):
            # Disambiguate shared-file violations (e.g. V1/V2/V3 in routes_onboarding.py) using keywords.
            if v["file_path"] == "routes_onboarding.py" and kw_hits == 0:
                continue
            return True, kw_hits
    return False, 0


def _gap_hits_lookalike(gap: ComplianceGap, c: dict[str, Any]) -> bool:
    if _norm_path(gap.file_path) != _norm_path(c["file_path"]):
        return False
    # Tighter padding so adjacent violations (e.g., delete_customer_account) don't collide with C1.
    return _spans_overlap(gap.start_line, gap.end_line, c["start_line"], c["end_line"], pad=1)


def score_gaps(
    gaps: list[ComplianceGap],
    policy_dir: Path,
    repo_dir: Path,
    ground_truth_path: Path = DEFAULT_GT_PATH,
) -> dict[str, Any]:
    gt = json.loads(ground_truth_path.read_text(encoding="utf-8"))
    violations = gt["violations"]
    lookalikes = gt["compliant_lookalikes"]

    # Build candidate (violation_idx, gap_idx, kw_hits) pairs sorted by strongest keyword specificity.
    pairs: list[tuple[int, int, int]] = []
    for g_idx, gap in enumerate(gaps):
        for v_idx, v in enumerate(violations):
            matched, kw_hits = _gap_matches_violation(gap, v)
            if matched:
                pairs.append((kw_hits, v_idx, g_idx))
    pairs.sort(key=lambda item: item[0], reverse=True)

    matched_violations: dict[str, str] = {}
    matched_gap_indices: set[int] = set()
    used_violations: set[int] = set()
    for _, v_idx, g_idx in pairs:
        if v_idx in used_violations or g_idx in matched_gap_indices:
            continue
        used_violations.add(v_idx)
        matched_gap_indices.add(g_idx)
        matched_violations[violations[v_idx]["id"]] = gaps[g_idx].gap_id

    caught_ids = sorted(matched_violations.keys())
    missed_ids = [v["id"] for v in violations if v["id"] not in matched_violations]

    false_positive_gaps: list[str] = []
    lookalike_fp_ids: list[str] = []
    for g_idx, gap in enumerate(gaps):
        if g_idx in matched_gap_indices:
            continue
        # Count duplicate predictions on already-matched violations as false positives per strict scoring.
        false_positive_gaps.append(gap.gap_id)
        for c in lookalikes:
            if _gap_hits_lookalike(gap, c) and c["id"] not in lookalike_fp_ids:
                lookalike_fp_ids.append(c["id"])

    ver_report = verify_gaps(gaps, policy_dir, repo_dir)

    return {
        "total_planted": len(violations),
        "caught": len(caught_ids),
        "missed": len(missed_ids),
        "false_positives": len(false_positive_gaps),
        "lookalike_false_positives": len(lookalike_fp_ids),
        "caught_ids": caught_ids,
        "missed_ids": missed_ids,
        "false_positive_gap_ids": false_positive_gaps,
        "lookalike_fp_ids": sorted(lookalike_fp_ids),
        "verified_gaps": ver_report.passed_gaps,
        "total_predicted": ver_report.total_gaps,
        "verification_pass_rate": ver_report.pass_rate,
    }
