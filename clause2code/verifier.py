"""Zero-LLM deterministic provenance verifier for Clause2Code audit gaps.

IMPORTANT: This module must never import any LLM SDK or make network/API calls.
It verifies only physical existence of verbatim policy quotes and file:line code spans.
It does NOT prove legal correctness or legal applicability.
"""

from __future__ import annotations

import re
from pathlib import Path

from .models import (
    PROVENANCE_DISCLAIMER,
    ComplianceGap,
    VerificationItem,
    VerificationReport,
)


def _normalize_ws(text: str) -> str:
    return re.sub(r"\s+", " ", text).strip()


def _normalize_quote_for_fallback(text: str) -> str:
    # Normalize whitespace and typographic quotes only (still deterministic, zero LLM).
    text = text.replace("\u201c", '"').replace("\u201d", '"').replace("\u2018", "'").replace("\u2019", "'")
    text = text.replace("\u2013", "-").replace("\u2014", "-")
    return _normalize_ws(text)


def _check_quote_exists(quote: str, policy_text: str) -> tuple[bool, str]:
    q = quote.strip()
    if not q:
        return False, "missing"
    if q in policy_text:
        return True, "exact"
    norm_q = _normalize_quote_for_fallback(q)
    norm_doc = _normalize_quote_for_fallback(policy_text)
    if norm_q and norm_q in norm_doc:
        return True, "normalized_whitespace"
    return False, "missing"


def _strip_line_prefix(line: str) -> str:
    # Strip accidental "  12: " prefixes copied from numbered listings.
    return re.sub(r"^\s*\d+\s*:\s?", "", line)


def _check_snippet_in_lines(
    snippet: str,
    file_lines: list[str],
    start_line: int,
    end_line: int,
    tolerance: int = 2,
) -> tuple[bool, str]:
    if not file_lines or start_line < 1 or end_line < start_line or end_line > len(file_lines):
        return False, ""
    win_start = max(1, start_line - tolerance)
    win_end = min(len(file_lines), end_line + tolerance)
    window_text = _normalize_ws("\n".join(file_lines[win_start - 1 : win_end]))

    raw_snippet_lines = [_strip_line_prefix(l) for l in snippet.splitlines()]
    non_empty_lines = [l.strip() for l in raw_snippet_lines if l.strip()]
    if not non_empty_lines:
        return False, ""

    # Exact substring match in the target line window (whitespace-normalized).
    norm_snippet = _normalize_ws("\n".join(raw_snippet_lines))
    if norm_snippet and norm_snippet in window_text:
        return True, f"{start_line}-{end_line}"

    # Line-overlap fallback: require >= 80% of non-empty snippet lines to appear in window.
    matched = sum(1 for l in non_empty_lines if _normalize_ws(l) in window_text)
    if matched / len(non_empty_lines) >= 0.8:
        return True, f"{win_start}-{win_end} (window)"

    return False, ""


def _resolve_policy_text(document: str, policy_dir: Path) -> str | None:
    direct = policy_dir / document
    if direct.is_file():
        return direct.read_text(encoding="utf-8")
    target_name = Path(document).name
    for candidate in sorted(policy_dir.rglob("*")):
        if candidate.is_file() and candidate.name == target_name:
            return candidate.read_text(encoding="utf-8")
    return None


def verify_gaps(
    gaps: list[ComplianceGap],
    policy_dir: Path,
    repo_dir: Path,
) -> VerificationReport:
    policy_root = policy_dir.resolve()
    repo_root = repo_dir.resolve()
    policy_cache: dict[str, str | None] = {}

    items: list[VerificationItem] = []
    passed_count = 0

    for gap in gaps:
        issues: list[str] = []

        # 1. Verify policy quote exists verbatim (or whitespace-normalized).
        if gap.document not in policy_cache:
            policy_cache[gap.document] = _resolve_policy_text(gap.document, policy_root)
        policy_text = policy_cache[gap.document]
        if policy_text is None:
            quote_exists, quote_mode = False, "missing"
            issues.append(f"Policy document not found: {gap.document}")
        else:
            quote_exists, quote_mode = _check_quote_exists(gap.verbatim_quote, policy_text)
            if not quote_exists:
                issues.append(f"Verbatim quote not found in {gap.document}")

        # 2. Verify repo file exists safely under repo_root.
        rel_norm = gap.file_path.replace("\\", "/").lstrip("./")
        candidate_path = (repo_root / rel_norm).resolve()
        try:
            candidate_path.relative_to(repo_root)
            in_bounds = True
        except ValueError:
            in_bounds = False

        if not in_bounds or not candidate_path.is_file():
            file_exists = False
            line_range_valid = False
            snippet_matches = False
            matched_span = ""
            issues.append(f"Source file not found: {gap.file_path}")
        else:
            file_exists = True
            file_lines = candidate_path.read_text(encoding="utf-8").splitlines()
            line_range_valid = 1 <= gap.start_line <= gap.end_line <= len(file_lines)
            if not line_range_valid:
                snippet_matches = False
                matched_span = ""
                issues.append(
                    f"Invalid line range {gap.start_line}-{gap.end_line} (file has {len(file_lines)} lines)"
                )
            else:
                snippet_matches, matched_span = _check_snippet_in_lines(
                    gap.code_snippet, file_lines, gap.start_line, gap.end_line
                )
                if not snippet_matches:
                    issues.append(
                        f"Code snippet not found near {gap.file_path}:{gap.start_line}-{gap.end_line}"
                    )

        passed = quote_exists and file_exists and line_range_valid and snippet_matches
        if passed:
            passed_count += 1

        items.append(
            VerificationItem(
                gap_id=gap.gap_id,
                document=gap.document,
                section=gap.section,
                file_path=rel_norm,
                start_line=gap.start_line,
                end_line=gap.end_line,
                quote_exists=quote_exists,
                quote_match_mode=quote_mode,  # type: ignore[arg-type]
                file_exists=file_exists,
                line_range_valid=line_range_valid,
                snippet_matches=snippet_matches,
                matched_line_span=matched_span,
                passed=passed,
                issues=issues,
            )
        )

    total = len(gaps)
    failed = total - passed_count
    rate = (passed_count / total) if total > 0 else 1.0
    return VerificationReport(
        total_gaps=total,
        passed_gaps=passed_count,
        failed_gaps=failed,
        pass_rate=round(rate, 4),
        llm_calls_made=0,
        disclaimer=PROVENANCE_DISCLAIMER,
        items=items,
    )
