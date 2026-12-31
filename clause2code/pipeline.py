"""Core 3-stage Clause2Code readiness audit pipeline.

Stage 1: Extract structured obligations, commencement status, and exception clauses from policy docs.
Stage 2: Trace source code evidence (file:line + verbatim snippet) against obligations & exceptions.
Stage 3: Persist typed entries, signals, and interactive graph export via @iqidis/blackboard-mcp.
"""

from __future__ import annotations

import json
import os
import time
from pathlib import Path
from typing import Any, Callable, TypeVar

from dotenv import load_dotenv
from google import genai
from pydantic import BaseModel

from .blackboard_client import BlackboardMCPClient
from .ingest import SourceFile, load_policy_documents, load_repo_files
from .models import (
    AuditOutput,
    BlackboardLinks,
    CodeAuditResult,
    ComplianceGap,
    Obligation,
    ObligationExtractionResult,
    TokenUsage,
)
from .verifier import _check_quote_exists, _resolve_policy_text, verify_gaps

T = TypeVar("T", bound=BaseModel)
DEFAULT_MODEL = "gemini-3.5-flash-lite"


def load_gemini_client(api_key: str | None = None) -> tuple[genai.Client, str]:
    load_dotenv()
    resolved_key = api_key or os.environ.get("GEMINI_API_KEY")
    if not resolved_key:
        raise RuntimeError(
            "GEMINI_API_KEY is not set. Add it to .env or export it in your environment."
        )
    model = os.environ.get("CLAUSE2CODE_MODEL", DEFAULT_MODEL)
    return genai.Client(api_key=resolved_key, http_options={"timeout": 90_000}), model


def _extract_usage(interaction: Any) -> TokenUsage:
    usage = getattr(interaction, "usage", None)
    if usage is None:
        return TokenUsage()
    return TokenUsage(
        input_tokens=int(getattr(usage, "total_input_tokens", 0) or 0),
        output_tokens=int(getattr(usage, "total_output_tokens", 0) or 0),
        thought_tokens=int(getattr(usage, "total_thought_tokens", 0) or 0),
        total_tokens=int(getattr(usage, "total_tokens", 0) or 0),
    )


def call_structured_llm(
    client: genai.Client,
    model: str,
    prompt: str,
    schema_model: type[T],
    max_retries: int = 4,
) -> tuple[T, TokenUsage]:
    last_err: Exception | None = None
    for attempt in range(max_retries):
        try:
            interaction = client.interactions.create(
                model=model,
                input=prompt,
                response_format={
                    "type": "text",
                    "mime_type": "application/json",
                    "schema": schema_model.model_json_schema(),
                },
            )
            raw_text = interaction.output_text or ""
            parsed = schema_model.model_validate_json(raw_text)
            return parsed, _extract_usage(interaction)
        except Exception as exc:
            last_err = exc
            msg = str(exc).lower()
            # Fail fast on exhausted daily quota instead of hanging in backoff retries.
            if "per day" in msg or "daily" in msg:
                raise
            is_transient = any(
                tok in msg for tok in ("429", "resource_exhausted", "503", "500", "timeout", "temporar")
            )
            if not is_transient or attempt == max_retries - 1:
                raise
            time.sleep(2.0 * (2**attempt))
    assert last_err is not None
    raise last_err


def _format_policies(policies: list[SourceFile]) -> str:
    blocks = []
    for doc in policies:
        blocks.append(f"=== POLICY DOCUMENT: {doc.name} ===\n{doc.text}")
    return "\n\n".join(blocks)


def _format_repo_numbered(repo_files: list[SourceFile]) -> str:
    blocks = []
    for f in repo_files:
        blocks.append(f"=== SOURCE FILE: {f.rel_path} ({len(f.lines)} lines) ===\n{f.numbered_text()}")
    return "\n\n".join(blocks)


def extract_obligations(
    policies: list[SourceFile],
    client: genai.Client,
    model: str,
) -> tuple[ObligationExtractionResult, TokenUsage]:
    prompt = (
        "You are extracting technical compliance and readiness obligations from policy documents.\n"
        "Treat this strictly as a READINESS AUDIT. Preserve the exact enforcement status stated in each section:\n"
        "- IN_FORCE_CONTRACT: currently binding contractual clauses (e.g. effective customer DPA)\n"
        "- IN_FORCE_STATUTORY: statutory provisions already notified into force\n"
        "- UPCOMING_STATUTORY_READINESS: provisions with future effective dates (e.g. 2027-05-13)\n\n"
        "Rules:\n"
        "1. Extract every distinct actionable engineering obligation (consent, withdrawal, security/encryption/logging, "
        "breach notice, retention/erasure, children/minors, sub-processors/external sharing).\n"
        "2. Copy `verbatim_quote` CHARACTER-FOR-CHARACTER from the document text without paraphrasing, ellipses, or adding brackets.\n"
        "3. Record exact `document` filename (e.g. `01_dpdp_act_2023_excerpts.md`) and `section` label.\n"
        "4. Populate `exceptions` with any statutory or contractual exception clauses that modify or carve out the obligation "
        "(copy each exception's `verbatim_quote` character-for-character).\n\n"
        f"{_format_policies(policies)}"
    )
    return call_structured_llm(client, model, prompt, ObligationExtractionResult)


def _ground_quotes_from_obligations(
    gaps: list[ComplianceGap],
    obligations: list[Obligation],
    policy_dir: Path,
) -> list[ComplianceGap]:
    """Deterministically restore exact Stage-1 quotes when Stage-2 drifts on copy.

    Zero LLM calls and zero fabrication: only hydrates from a Stage-1 obligation
    whose quote physically exists in the referenced policy document.
    """
    ob_map = {ob.obligation_id: ob for ob in obligations}
    policy_root = policy_dir.resolve()
    policy_cache: dict[str, str | None] = {}

    def get_policy(doc: str) -> str | None:
        if doc not in policy_cache:
            policy_cache[doc] = _resolve_policy_text(doc, policy_root)
        return policy_cache[doc]

    grounded: list[ComplianceGap] = []
    for gap in gaps:
        cur_text = get_policy(gap.document)
        cur_ok = cur_text is not None and _check_quote_exists(gap.verbatim_quote, cur_text)[0]
        if cur_ok:
            grounded.append(gap)
            continue

        ob = ob_map.get(gap.obligation_id)
        if ob is not None:
            ob_text = get_policy(ob.document)
            ob_ok = ob_text is not None and _check_quote_exists(ob.verbatim_quote, ob_text)[0]
            if ob_ok:
                grounded.append(
                    gap.model_copy(
                        update={
                            "document": ob.document,
                            "section": ob.section,
                            "verbatim_quote": ob.verbatim_quote,
                            "enforcement_status": ob.enforcement_status,
                        }
                    )
                )
                continue

        grounded.append(gap)
    return grounded


def trace_code_evidence(
    obligations: list[Obligation],
    repo_files: list[SourceFile],
    client: genai.Client,
    model: str,
) -> tuple[CodeAuditResult, TokenUsage]:
    obligations_json = json.dumps([o.model_dump() for o in obligations], indent=2)
    prompt = (
        "You are tracing Python source code against extracted policy obligations and their exceptions.\n"
        "Follow a strict two-step checklist inside your JSON output:\n"
        "STEP A — Populate `obligation_verdicts` FIRST with EXACTLY ONE entry for EVERY `obligation_id` in the "
        "obligations JSON below (do not skip any obligation_id). For each obligation, scan EVERY source file, "
        "function, endpoint, schema column, and helper before choosing `verdict` from:\n"
        "- `violated`: at least one concrete code path fails the obligation and is not exempted by an exception.\n"
        "- `exempt`: a code path superficially touches the obligation but falls cleanly within a documented exception clause.\n"
        "- `compliant`: the code actively satisfies the obligation.\n"
        "- `not_applicable`: the repository has no feature or code path in scope of this obligation.\n\n"
        "STEP B — Populate `gaps` and `compliant_lookalikes` consistently with `obligation_verdicts`:\n"
        "- Every obligation marked `violated` MUST be represented by a `ComplianceGap` in `gaps`.\n"
        "- Every obligation marked `exempt` MUST be recorded in `compliant_lookalikes` instead of `gaps`.\n\n"
        "CRITICAL PROVENANCE RULES:\n"
        "1. For each gap, copy `obligation_id`, `document`, `section`, `enforcement_status`, and `verbatim_quote` EXACTLY "
        "character-for-character from the obligations JSON below.\n"
        "2. Copy `file_path` exactly from the `SOURCE FILE:` header.\n"
        "3. Give accurate 1-indexed `start_line` and `end_line` matching the numbered lines shown below.\n"
        "4. Copy `code_snippet` EXACTLY verbatim from those lines WITHOUT the leading line-number prefix (no '  12: ').\n"
        "5. Consolidate tightly related lines of the SAME root-cause bug (even when it violates overlapping obligations) "
        "into ONE gap. Pick the single strongest/most specific violated clause (preferring IN_FORCE_CONTRACT when both "
        "contract and upcoming statutory rules apply) and reference secondary obligation IDs, clauses, or schema lines in "
        "`why_violation` and `remediation_steps`. Do NOT drop a distinct violation in the same file simply because another "
        "violation was already reported in that file — each separate endpoint or distinct root-cause bug requires its own gap.\n"
        "6. Write concrete, self-contained `remediation_steps` so a coding agent can fix the bug and write tests "
        "without ever reopening the policy documents.\n"
        "7. If code falls cleanly under an exception clause (statutory retention, offence/fraud detection, anonymized aggregates), "
        "do NOT report it as a gap — put it in `compliant_lookalikes` instead.\n\n"
        f"=== EXTRACTED OBLIGATIONS & EXCEPTIONS ===\n{obligations_json}\n\n"
        f"=== NUMBERED REPOSITORY SOURCE FILES ===\n{_format_repo_numbered(repo_files)}"
    )
    return call_structured_llm(client, model, prompt, CodeAuditResult)


def _extract_bb_id(create_res: Any) -> str:
    if isinstance(create_res, dict):
        for key in ("blackboard_id", "id"):
            if key in create_res:
                return str(create_res[key])
    if isinstance(create_res, str):
        import re

        m = re.search(r"Created blackboard\s+([A-Za-z0-9_-]+)", create_res)
        if m:
            return m.group(1)
    raise RuntimeError(f"Could not extract blackboard_id from bb_create response: {create_res}")


def _extract_doc_id(doc_res: Any, fallback_name: str) -> str:
    if isinstance(doc_res, dict):
        for key in ("doc_id", "id", "document_id"):
            if key in doc_res:
                return str(doc_res[key])
    if isinstance(doc_res, str):
        import re

        m = re.search(r"Registered document\s+(doc_\d+|[A-Za-z0-9_-]+)", doc_res)
        if m:
            return m.group(1)
    return fallback_name


def _read_bb_state_json(project_dir: Path, bb_id: str) -> dict[str, Any]:
    state_path = project_dir / ".blackboard" / bb_id / "state.json"
    if state_path.is_file():
        return json.loads(state_path.read_text(encoding="utf-8"))
    return {}


def _format_gap_entry_content(gap: ComplianceGap, verified_status: str) -> str:
    return (
        f"GAP_ID: {gap.gap_id}\n"
        f"SEVERITY: {gap.severity}\n"
        f"PROVENANCE_CHECK: {verified_status}\n"
        f"ENFORCEMENT_STATUS: {gap.enforcement_status}\n"
        f"FILE:LINE: {gap.file_path}:{gap.start_line}-{gap.end_line}\n"
        f"CLAUSE_REF: {gap.document} | {gap.section}\n"
        f"VERBATIM_QUOTE: \"{gap.verbatim_quote}\"\n"
        f"CODE_SNIPPET:\n{gap.code_snippet}\n"
        f"WHY_VIOLATION: {gap.why_violation}\n"
        f"EXCEPTION_ANALYSIS: {gap.exception_analysis}\n"
        f"REMEDIATION: {gap.remediation_steps}"
    )


def write_audit_to_blackboard(
    audit_output: AuditOutput,
    policies: list[SourceFile],
    repo_files: list[SourceFile],
    project_dir: Path,
    export_html_path: Path | None = None,
) -> BlackboardLinks:
    verification_map = {}
    if audit_output.verification is not None:
        verification_map = {item.gap_id: item for item in audit_output.verification.items}

    with BlackboardMCPClient(project_dir) as bb:
        create_res = bb.call_tool(
            "bb_create",
            {
                "task": (
                    f"Clause2Code Readiness Audit: {Path(audit_output.repo_dir).name} "
                    f"against {Path(audit_output.policy_dir).name}"
                ),
                "metadata": json.dumps(
                    {
                        "audit_type": audit_output.audit_type,
                        "model": audit_output.model,
                        "total_tokens": audit_output.usage.total_tokens,
                        "elapsed_seconds": round(audit_output.elapsed_seconds, 2),
                    }
                ),
            },
        )
        bb_id = _extract_bb_id(create_res)

        doc_ids: dict[str, str] = {}
        for doc in policies:
            res = bb.call_tool(
                "bb_add_document",
                {
                    "blackboard_id": bb_id,
                    "name": f"policies/{doc.name}",
                    "text": doc.text,
                    "sections": [ln.lstrip("# ").strip() for ln in doc.lines if ln.startswith("## ")],
                },
            )
            doc_id = _extract_doc_id(res, f"policies/{doc.name}")
            doc_ids[doc.name] = doc_id
            bb.call_tool("bb_mark_read", {"blackboard_id": bb_id, "doc_id": doc_id})

        for src in repo_files:
            res = bb.call_tool(
                "bb_add_document",
                {
                    "blackboard_id": bb_id,
                    "name": src.rel_path,
                    "text": src.numbered_text(),
                    "sections": ["full_file"],
                },
            )
            doc_id = _extract_doc_id(res, src.rel_path)
            doc_ids[src.rel_path] = doc_id
            bb.call_tool("bb_mark_read", {"blackboard_id": bb_id, "doc_id": doc_id})

        # Iteration 0: framing strategy entry.
        bb.call_tool(
            "bb_add_entries",
            {
                "blackboard_id": bb_id,
                "worker_id": "clause2code_planner",
                "entries": [
                    {
                        "type": "strategy",
                        "label": "Readiness audit framing",
                        "content": (
                            "Two-stage Clause2Code readiness audit. DPDP Act 2023 substantive rules "
                            "(G.S.R. 846(E) Rules 3, 5-16, 22, 23) take effect 2027-05-13 (readiness); "
                            "Rules 1, 2, 17-21 took effect 2025-11-13 and Rule 4 took effect 2026-11-13; "
                            "Enterprise DPA is binding in force since 2026-01-15. Zero-LLM provenance "
                            "verification confirms quote and file:line existence only, not legal correctness."
                        ),
                        "confidence": 1.0,
                        "tags": ["strategy", "readiness_audit"],
                    }
                ],
            },
        )

        # Iteration 1: extracted obligations as observations.
        bb.call_tool("bb_iterate", {"blackboard_id": bb_id, "expire_stale": False})
        ob_entries = []
        ob_entry_ids: dict[str, str] = {}
        for ob in audit_output.obligations:
            exc_note = ""
            if ob.exceptions:
                exc_note = " | Exceptions: " + "; ".join(
                    f"{e.clause_ref}: {e.condition_summary}" for e in ob.exceptions
                )
            ob_entries.append(
                {
                    "type": "observation",
                    "label": f"{ob.obligation_id} {ob.section}"[:48],
                    "content": (
                        f"[{ob.enforcement_status} | effective {ob.effective_date}] "
                        f"{ob.summary} — Quote: \"{ob.verbatim_quote}\"{exc_note}"
                    ),
                    "source": {
                        "document": doc_ids.get(ob.document, ob.document),
                        "section": ob.section,
                        "evidence": ob.verbatim_quote[:240],
                    },
                    "confidence": 0.9,
                    "tags": ["obligation", ob.enforcement_status, ob.obligation_id],
                }
            )
        if ob_entries:
            before_ob = {e["id"] for e in _read_bb_state_json(project_dir, bb_id).get("entries", [])}
            ob_res = bb.call_tool(
                "bb_add_entries",
                {
                    "blackboard_id": bb_id,
                    "worker_id": "clause2code_obligation_extractor",
                    "entries": ob_entries,
                },
            )
            after_ob = _read_bb_state_json(project_dir, bb_id).get("entries", [])
            created_ids = [e["id"] for e in after_ob if e["id"] not in before_ob]
            if not created_ids:
                created_ids = _extract_created_entry_ids(ob_res)
            for ob, eid in zip(audit_output.obligations, created_ids):
                ob_entry_ids[ob.obligation_id] = eid

        # Iteration 2: compliant look-alikes (analysis) + compliance gaps (gap + open signal).
        bb.call_tool("bb_iterate", {"blackboard_id": bb_id, "expire_stale": False})

        lookalike_entries = []
        for ok in audit_output.compliant_lookalikes:
            lookalike_entries.append(
                {
                    "type": "analysis",
                    "label": f"{ok.observation_id} {ok.title}"[:48],
                    "content": (
                        f"COMPLIANT / EXEMPT: {ok.title}\n"
                        f"FILE:LINE: {ok.file_path}:{ok.start_line}-{ok.end_line}\n"
                        f"RELATED_SECTION: {ok.related_section}\n"
                        f"EXCEPTION_APPLIED: {ok.exception_applied}\n"
                        f"REASONING: {ok.reasoning}\n"
                        f"CODE_SNIPPET:\n{ok.code_snippet}"
                    ),
                    "source": {
                        "document": doc_ids.get(ok.file_path, ok.file_path),
                        "section": f"lines {ok.start_line}-{ok.end_line}",
                        "evidence": ok.code_snippet[:240],
                    },
                    "confidence": 0.85,
                    "tags": ["compliant_lookalike", ok.observation_id],
                }
            )
        if lookalike_entries:
            bb.call_tool(
                "bb_add_entries",
                {
                    "blackboard_id": bb_id,
                    "worker_id": "clause2code_code_tracer",
                    "entries": lookalike_entries,
                },
            )

        gap_to_entry_id: dict[str, str] = {}
        gap_to_signal_id: dict[str, str] = {}
        gap_entries = []
        for gap in audit_output.gaps:
            v_item = verification_map.get(gap.gap_id)
            if v_item is None:
                v_status = "UNVERIFIED"
            elif v_item.passed:
                v_status = f"PASS (quote={v_item.quote_match_mode}, lines={v_item.matched_line_span})"
            else:
                v_status = f"FAIL ({'; '.join(v_item.issues)})"

            supports = [ob_entry_ids[gap.obligation_id]] if gap.obligation_id in ob_entry_ids else []
            gap_entries.append(
                {
                    "type": "gap",
                    "label": f"{gap.gap_id} {gap.title}"[:48],
                    "content": _format_gap_entry_content(gap, v_status),
                    "source": {
                        "document": doc_ids.get(gap.file_path, gap.file_path),
                        "section": f"{gap.section} | lines {gap.start_line}-{gap.end_line}",
                        "evidence": gap.code_snippet[:240],
                    },
                    "confidence": 0.95 if (v_item and v_item.passed) else 0.5,
                    "tags": [
                        "gap",
                        gap.gap_id,
                        gap.severity,
                        gap.enforcement_status,
                        "verified" if (v_item and v_item.passed) else "unverified",
                    ],
                    "supports_entries": supports,
                }
            )
        if gap_entries:
            before_gap = {e["id"] for e in _read_bb_state_json(project_dir, bb_id).get("entries", [])}
            gap_res = bb.call_tool(
                "bb_add_entries",
                {
                    "blackboard_id": bb_id,
                    "worker_id": "clause2code_gap_auditor",
                    "entries": gap_entries,
                },
            )
            after_gap = _read_bb_state_json(project_dir, bb_id).get("entries", [])
            created_gap_ids = [e["id"] for e in after_gap if e["id"] not in before_gap]
            if not created_gap_ids:
                created_gap_ids = _extract_created_entry_ids(gap_res)
            for gap, eid in zip(audit_output.gaps, created_gap_ids):
                gap_to_entry_id[gap.gap_id] = eid
                sig_priority = "critical" if gap.severity == "critical" else "high"
                before_sig = {s["id"] for s in _read_bb_state_json(project_dir, bb_id).get("signals", [])}
                sig_res = bb.call_tool(
                    "bb_add_signal",
                    {
                        "blackboard_id": bb_id,
                        "signal_type": "convergence_gap",
                        "priority": sig_priority,
                        "origin_entry": eid,
                        "content": (
                            f"Remediate {gap.gap_id} ({gap.title}) at "
                            f"{gap.file_path}:{gap.start_line}-{gap.end_line} "
                            f"[{gap.enforcement_status}]"
                        ),
                    },
                )
                after_sig = _read_bb_state_json(project_dir, bb_id).get("signals", [])
                new_sigs = [s["id"] for s in after_sig if s["id"] not in before_sig]
                sig_id = new_sigs[0] if new_sigs else _extract_signal_id(sig_res)
                if sig_id:
                    gap_to_signal_id[gap.gap_id] = sig_id

        bb.call_tool("bb_snapshot", {"blackboard_id": bb_id, "label": "initial-readiness-audit"})
        conv = bb.call_tool("bb_convergence", {"blackboard_id": bb_id})
        final_state = _read_bb_state_json(project_dir, bb_id)
        open_sigs = [s for s in final_state.get("signals", []) if s.get("status") == "open"]
        critical_open = [s for s in open_sigs if s.get("priority") == "critical"]
        disputed = [e for e in final_state.get("entries", []) if e.get("status") == "disputed"]
        unread_docs = [d for d in final_state.get("documents", []) if d.get("read_status") == "unread"]
        open_blockers = len(critical_open) + len(disputed) + len(unread_docs)
        conv_ready = open_blockers == 0
        if isinstance(conv, str) and "Not converged" in conv:
            conv_ready = False
        elif isinstance(conv, dict):
            conv_ready = bool(conv.get("ready", conv.get("converged", conv_ready)))

        export_str = ""
        if export_html_path is not None:
            export_html_path.parent.mkdir(parents=True, exist_ok=True)
            bb.call_tool(
                "bb_export",
                {"blackboard_id": bb_id, "path": str(export_html_path.resolve())},
            )
            export_str = str(export_html_path.resolve())

    return BlackboardLinks(
        blackboard_id=bb_id,
        graph_export_path=export_str,
        gap_to_entry_id=gap_to_entry_id,
        gap_to_signal_id=gap_to_signal_id,
        convergence_ready=conv_ready,
        open_blockers=open_blockers,
    )


def _extract_created_entry_ids(res: Any) -> list[str]:
    if isinstance(res, dict):
        if isinstance(res.get("entry_ids"), list):
            return [str(x) for x in res["entry_ids"]]
        if isinstance(res.get("entries"), list):
            out = []
            for item in res["entries"]:
                if isinstance(item, dict) and "id" in item:
                    out.append(str(item["id"]))
                elif isinstance(item, str):
                    out.append(item)
            if out:
                return out
        if isinstance(res.get("created_ids"), list):
            return [str(x) for x in res["created_ids"]]
    if isinstance(res, str):
        import re

        return re.findall(r"│\s+(e\d+)\s+\[(?:OBS|ANL|CAL|STR|GAP)\]", res)
    return []


def _extract_signal_id(res: Any) -> str:
    if isinstance(res, dict):
        for key in ("signal_id", "id"):
            if key in res and res[key]:
                return str(res[key])
        sig = res.get("signal")
        if isinstance(sig, dict) and "id" in sig:
            return str(sig["id"])
    if isinstance(res, str):
        import re

        m = re.search(r"│\s+(s\d+)\s+", res)
        if m:
            return m.group(1)
    return ""


def run_audit(
    policy_dir: Path,
    repo_dir: Path,
    project_dir: Path | None = None,
    use_blackboard: bool = True,
    graph_export_path: Path | None = None,
    client: genai.Client | None = None,
    model: str | None = None,
    on_progress: Callable[[str], None] | None = None,
) -> AuditOutput:
    def log(msg: str) -> None:
        if on_progress:
            on_progress(msg)

    t0 = time.perf_counter()
    policies = load_policy_documents(policy_dir)
    repo_files = load_repo_files(repo_dir)
    log(f"Loaded {len(policies)} policy docs and {len(repo_files)} source files.")

    if client is None or model is None:
        client, resolved_model = load_gemini_client()
        model = model or resolved_model

    total_usage = TokenUsage()

    log(f"Stage 1/3: Extracting obligations with {model}...")
    ob_result, u1 = extract_obligations(policies, client, model)
    total_usage.add(u1)
    log(f"  Extracted {len(ob_result.obligations)} obligations ({u1.total_tokens} tokens).")

    log(f"Stage 2/3: Tracing code evidence with {model}...")
    code_result, u2 = trace_code_evidence(ob_result.obligations, repo_files, client, model)
    total_usage.add(u2)
    grounded_gaps = _ground_quotes_from_obligations(
        code_result.gaps, ob_result.obligations, policy_dir
    )
    log(
        f"  Evaluated {len(code_result.obligation_verdicts)} obligation verdicts; "
        f"found {len(grounded_gaps)} gaps and {len(code_result.compliant_lookalikes)} "
        f"compliant look-alikes ({u2.total_tokens} tokens)."
    )

    elapsed = time.perf_counter() - t0
    verification = verify_gaps(grounded_gaps, policy_dir, repo_dir)
    log(
        f"Zero-LLM verifier: {verification.passed_gaps}/{verification.total_gaps} gaps passed "
        f"({verification.pass_rate:.0%}, 0 LLM calls)."
    )

    audit_output = AuditOutput(
        audit_type=ob_result.audit_type or "readiness_audit",
        model=model,
        policy_dir=str(policy_dir.resolve()),
        repo_dir=str(repo_dir.resolve()),
        obligations=ob_result.obligations,
        obligation_verdicts=code_result.obligation_verdicts,
        gaps=grounded_gaps,
        compliant_lookalikes=code_result.compliant_lookalikes,
        usage=total_usage,
        elapsed_seconds=round(elapsed, 3),
        verification=verification,
    )

    if use_blackboard:
        log("Stage 3/3: Persisting state to @iqidis/blackboard-mcp...")
        bb_dir = (project_dir or Path.cwd()).resolve()
        links = write_audit_to_blackboard(
            audit_output,
            policies=policies,
            repo_files=repo_files,
            project_dir=bb_dir,
            export_html_path=graph_export_path,
        )
        audit_output.blackboard = links
        audit_output.elapsed_seconds = round(time.perf_counter() - t0, 3)
        log(f"  Blackboard ID: {links.blackboard_id} ({len(links.gap_to_signal_id)} open signals).")

    return audit_output
