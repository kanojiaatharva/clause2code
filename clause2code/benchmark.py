"""3x3 benchmark: stateless prompt vs. simple RAG vs. Clause2Code pipeline.

Uses the exact same Gemini model and inputs for all 3 methods (3 runs each),
scores strictly against eval/ground_truth.json, and saves complete raw outputs.
"""

from __future__ import annotations

import json
import math
import shutil
import time
from pathlib import Path
from statistics import mean
from typing import Any, Callable

from google import genai

from pydantic import BaseModel, Field

from eval.scorer import score_gaps

from .blackboard_client import BlackboardMCPClient
from .ingest import SourceFile, load_policy_documents, load_repo_files
from .models import AuditOutput, CodeAuditResult, TokenUsage
from .pipeline import (
    _format_policies,
    _format_repo_numbered,
    call_structured_llm,
    load_gemini_client,
    run_audit,
)

EMBEDDING_MODEL = "gemini-embedding-001"


class RemediationPatch(BaseModel):
    target_file: str = Field(description="Relative Python source file to edit.")
    summary: str = Field(description="Short summary of the gap being remediated.")
    code_change_snippet: str = Field(description="Concrete Python snippet showing the fix.")
    test_case_idea: str = Field(description="Concrete pytest assertion verifying the fix.")


class RemediationPlan(BaseModel):
    fixes: list[RemediationPatch] = Field(default_factory=list)


def _common_audit_instructions() -> str:
    return (
        "Audit the Python repository below against the provided policy documents.\n"
        "Treat this as a READINESS AUDIT: preserve each section's enforcement_status "
        "(IN_FORCE_CONTRACT, IN_FORCE_STATUTORY, or UPCOMING_STATUTORY_READINESS).\n"
        "Return every real compliance/readiness GAP with:\n"
        "- exact `document` filename, `section`, `enforcement_status`, and character-for-character `verbatim_quote`\n"
        "- exact `file_path`, accurate 1-indexed `start_line` and `end_line`, and verbatim `code_snippet` (no line number prefixes)\n"
        "- `why_violation`, `exception_analysis`, and `remediation_steps`.\n"
        "Consolidate tightly related lines of the SAME root-cause bug into ONE gap.\n"
        "Check statutory/contractual exception clauses carefully; put compliant/exempt look-alike code "
        "in `compliant_lookalikes` instead of `gaps`.\n"
    )


def _chunk_policies(policies: list[SourceFile], max_chars: int = 750) -> list[dict[str, str]]:
    chunks: list[dict[str, str]] = []
    for doc in policies:
        paragraphs = [p.strip() for p in doc.text.split("\n\n") if p.strip()]
        buf = ""
        for para in paragraphs:
            if buf and len(buf) + len(para) + 2 > max_chars:
                chunks.append({"doc": doc.name, "text": buf})
                buf = para
            else:
                buf = f"{buf}\n\n{para}" if buf else para
        if buf:
            chunks.append({"doc": doc.name, "text": buf})
    return chunks


def _chunk_code(repo_files: list[SourceFile], window: int = 35, stride: int = 25) -> list[dict[str, str]]:
    chunks: list[dict[str, str]] = []
    for src in repo_files:
        n = len(src.lines)
        if n == 0:
            continue
        start = 0
        while start < n:
            end = min(n, start + window)
            numbered = "\n".join(f"{idx:4d}: {src.lines[idx - 1]}" for idx in range(start + 1, end + 1))
            chunks.append({"file": src.rel_path, "range": f"{start + 1}-{end}", "text": numbered})
            if end == n:
                break
            start += stride
    return chunks


def _cosine(a: list[float], b: list[float]) -> float:
    dot = sum(x * y for x, y in zip(a, b))
    na = math.sqrt(sum(x * x for x in a))
    nb = math.sqrt(sum(y * y for y in b))
    return dot / (na * nb) if (na > 0 and nb > 0) else 0.0


def _run_stateless(
    policies: list[SourceFile],
    repo_files: list[SourceFile],
    client: genai.Client,
    model: str,
) -> tuple[CodeAuditResult, TokenUsage, float]:
    t0 = time.perf_counter()
    prompt = (
        f"{_common_audit_instructions()}\n\n"
        f"{_format_policies(policies)}\n\n"
        f"{_format_repo_numbered(repo_files)}"
    )
    res, usage = call_structured_llm(client, model, prompt, CodeAuditResult)
    return res, usage, time.perf_counter() - t0


def _run_simple_rag(
    policies: list[SourceFile],
    repo_files: list[SourceFile],
    client: genai.Client,
    model: str,
    top_k: int = 3,
) -> tuple[CodeAuditResult, TokenUsage, float]:
    t0 = time.perf_counter()
    p_chunks = _chunk_policies(policies)
    c_chunks = _chunk_code(repo_files)

    p_texts = [f"{c['doc']}\n{c['text']}" for c in p_chunks]
    c_texts = [f"{c['file']}:{c['range']}\n{c['text']}" for c in c_chunks]

    # Embed all policy and code chunks with gemini-embedding-001.
    all_texts = p_texts + c_texts
    emb_resp = client.models.embed_content(model=EMBEDDING_MODEL, contents=all_texts)
    vecs = [list(e.values) for e in emb_resp.embeddings]
    p_vecs = vecs[: len(p_chunks)]
    c_vecs = vecs[len(p_chunks) :]

    # Retrieve top-k policy chunks per code window and preserve order without duplicates.
    selected_indices: list[int] = []
    seen: set[int] = set()
    for cv in c_vecs:
        ranked = sorted(
            range(len(p_vecs)),
            key=lambda idx: _cosine(cv, p_vecs[idx]),
            reverse=True,
        )[:top_k]
        for idx in ranked:
            if idx not in seen:
                seen.add(idx)
                selected_indices.append(idx)

    selected_indices.sort()
    retrieved_policy_blocks = [
        f"=== RETRIEVED POLICY CHUNK ({p_chunks[idx]['doc']}) ===\n{p_chunks[idx]['text']}"
        for idx in selected_indices
    ]

    prompt = (
        f"{_common_audit_instructions()}\n\n"
        f"Note: Below are the top-{top_k} policy chunks retrieved per code window using {EMBEDDING_MODEL} cosine similarity "
        f"({len(selected_indices)} of {len(p_chunks)} total policy chunks).\n\n"
        + "\n\n".join(retrieved_policy_blocks)
        + "\n\n"
        + _format_repo_numbered(repo_files)
    )
    res, usage = call_structured_llm(client, model, prompt, CodeAuditResult)
    return res, usage, time.perf_counter() - t0


def _summarize_runs(runs: list[dict[str, Any]]) -> dict[str, Any]:
    return {
        "runs": len(runs),
        "total_planted": runs[0]["score"]["total_planted"] if runs else 0,
        "avg_caught": round(mean(r["score"]["caught"] for r in runs), 2),
        "avg_missed": round(mean(r["score"]["missed"] for r in runs), 2),
        "avg_false_positives": round(mean(r["score"]["false_positives"] for r in runs), 2),
        "avg_lookalike_fp": round(mean(r["score"]["lookalike_false_positives"] for r in runs), 2),
        "avg_verification_pass_rate": round(mean(r["score"]["verification_pass_rate"] for r in runs), 4),
        "avg_input_tokens": round(mean(r["usage"]["input_tokens"] for r in runs), 1),
        "avg_output_tokens": round(mean(r["usage"]["output_tokens"] for r in runs), 1),
        "avg_thought_tokens": round(mean(r["usage"]["thought_tokens"] for r in runs), 1),
        "avg_total_tokens": round(mean(r["usage"]["total_tokens"] for r in runs), 1),
        "avg_time_seconds": round(mean(r["elapsed_seconds"] for r in runs), 2),
    }


def _render_markdown_report(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    lines = [
        "# Clause2Code 3×3 Benchmark Results",
        "",
        f"- **Model:** `{payload['model']}`",
        f"- **RAG Embedding Model:** `{payload['embedding_model']}` (top-3 policy chunks per 35-line code window)",
        f"- **Runs per method:** {payload['runs_per_method']} (9 live runs total)",
        "- **Inputs:** `policies/` (DPDP Act 2023 + DPDP Rules 2025 + Fictional Enterprise DPA) & `sample_fintech/` (8 planted violations + 3 compliant look-alikes)",
        "- **Answer key:** `eval/ground_truth.json` (never exposed to any method)",
        "- **Note on embedding tokens:** `gemini-embedding-001` calls are included in `avg_time_seconds`; `avg_total_tokens` reflects API-reported generation `usage` tokens from `interactions.create`.",
        "",
        "## Mean Across 3 Runs",
        "",
        "| Method | Avg Caught | Avg Missed | Avg False Pos | Look-Alike FP | Quote/Line Pass | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|",
    ]
    labels = {
        "stateless_prompt": "Stateless Single Prompt",
        "simple_rag": "Simple RAG (Embeddings)",
        "clause2code": "Clause2Code (2-Stage + Blackboard + Verifier)",
    }
    for key in ("stateless_prompt", "simple_rag", "clause2code"):
        m = s[key]
        lines.append(
            f"| {labels[key]} | {m['avg_caught']:.2f}/{m['total_planted']} | {m['avg_missed']:.2f} "
            f"| {m['avg_false_positives']:.2f} | {m['avg_lookalike_fp']:.2f} "
            f"| {m['avg_verification_pass_rate']*100:.1f}% | {m['avg_input_tokens']:,.0f} "
            f"| {m['avg_output_tokens']:,.0f} | {m['avg_total_tokens']:,.0f} | {m['avg_time_seconds']:.1f} |"
        )
    lines.extend(["", "## Per-Run Breakdown", "", "| Method | Run | Caught | Missed | FP | Look-Alike FP | Verified | Total Tokens | Time (s) | Missed IDs |", "|---|---:|---:|---:|---:|---:|---:|---:|---:|---|"])
    for key in ("stateless_prompt", "simple_rag", "clause2code"):
        for r in payload["runs"][key]:
            sc = r["score"]
            lines.append(
                f"| {key} | {r['run']} | {sc['caught']}/{sc['total_planted']} | {sc['missed']} "
                f"| {sc['false_positives']} | {sc['lookalike_false_positives']} "
                f"| {sc['verified_gaps']}/{sc['total_predicted']} | {r['usage']['total_tokens']:,} "
                f"| {r['elapsed_seconds']:.1f} | {', '.join(sc['missed_ids']) or 'none'} |"
            )
    return "\n".join(lines) + "\n"


def run_benchmark_suite(
    policy_dir: Path,
    repo_dir: Path,
    ground_truth_path: Path,
    out_dir: Path,
    runs_per_method: int = 3,
    on_progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    def log(msg: str) -> None:
        if on_progress:
            on_progress(msg)

    out_dir.mkdir(parents=True, exist_ok=True)
    json_path = out_dir / "latest_benchmark.json"
    md_path = out_dir / "BENCHMARK_REPORT.md"
    client, model = load_gemini_client()
    policies = load_policy_documents(policy_dir)
    repo_files = load_repo_files(repo_dir)

    all_runs: dict[str, list[dict[str, Any]]] = {
        "stateless_prompt": [],
        "simple_rag": [],
        "clause2code": [],
    }

    for run_idx in range(1, runs_per_method + 1):
        # 1. Stateless single prompt
        log(f"[Run {run_idx}/{runs_per_method}] stateless_prompt...")
        res_s, usage_s, elapsed_s = _run_stateless(policies, repo_files, client, model)
        score_s = score_gaps(res_s.gaps, policy_dir, repo_dir, ground_truth_path)
        all_runs["stateless_prompt"].append({
            "run": run_idx,
            "score": score_s,
            "usage": usage_s.model_dump(),
            "elapsed_seconds": round(elapsed_s, 2),
            "predicted_gaps": [g.model_dump() for g in res_s.gaps],
        })
        log(f"  caught={score_s['caught']}/{score_s['total_planted']} fp={score_s['false_positives']} lookalike_fp={score_s['lookalike_false_positives']} verified={score_s['verified_gaps']}/{score_s['total_predicted']} tok={usage_s.total_tokens} t={elapsed_s:.1f}s")
        time.sleep(1.5)

        # 2. Simple RAG
        log(f"[Run {run_idx}/{runs_per_method}] simple_rag...")
        res_r, usage_r, elapsed_r = _run_simple_rag(policies, repo_files, client, model)
        score_r = score_gaps(res_r.gaps, policy_dir, repo_dir, ground_truth_path)
        all_runs["simple_rag"].append({
            "run": run_idx,
            "score": score_r,
            "usage": usage_r.model_dump(),
            "elapsed_seconds": round(elapsed_r, 2),
            "predicted_gaps": [g.model_dump() for g in res_r.gaps],
        })
        log(f"  caught={score_r['caught']}/{score_r['total_planted']} fp={score_r['false_positives']} lookalike_fp={score_r['lookalike_false_positives']} verified={score_r['verified_gaps']}/{score_r['total_predicted']} tok={usage_r.total_tokens} t={elapsed_r:.1f}s")
        time.sleep(1.5)

        # 3. Clause2Code full pipeline (2-stage + blackboard + zero-LLM verifier)
        log(f"[Run {run_idx}/{runs_per_method}] clause2code...")
        bb_proj = out_dir / f"_bench_bb_run_{run_idx}"
        if bb_proj.exists():
            shutil.rmtree(bb_proj, ignore_errors=True)
        audit_c = run_audit(
            policy_dir=policy_dir,
            repo_dir=repo_dir,
            project_dir=bb_proj,
            use_blackboard=True,
            graph_export_path=None,
            client=client,
            model=model,
        )
        score_c = score_gaps(audit_c.gaps, policy_dir, repo_dir, ground_truth_path)
        all_runs["clause2code"].append({
            "run": run_idx,
            "score": score_c,
            "usage": audit_c.usage.model_dump(),
            "elapsed_seconds": round(audit_c.elapsed_seconds, 2),
            "blackboard_id": audit_c.blackboard.blackboard_id,
            "predicted_gaps": [g.model_dump() for g in audit_c.gaps],
        })
        shutil.rmtree(bb_proj, ignore_errors=True)
        log(f"  caught={score_c['caught']}/{score_c['total_planted']} fp={score_c['false_positives']} lookalike_fp={score_c['lookalike_false_positives']} verified={score_c['verified_gaps']}/{score_c['total_predicted']} tok={audit_c.usage.total_tokens} t={audit_c.elapsed_seconds:.1f}s")

        # Incremental checkpoint after each completed run index.
        checkpoint = {
            "model": model,
            "embedding_model": EMBEDDING_MODEL,
            "runs_per_method": run_idx,
            "summary": {k: _summarize_runs(v) for k, v in all_runs.items()},
            "runs": all_runs,
        }
        json_path.write_text(json.dumps(checkpoint, indent=2), encoding="utf-8")
        md_path.write_text(_render_markdown_report(checkpoint), encoding="utf-8")
        if run_idx < runs_per_method:
            time.sleep(1.5)

    payload = {
        "model": model,
        "embedding_model": EMBEDDING_MODEL,
        "runs_per_method": runs_per_method,
        "summary": {k: _summarize_runs(v) for k, v in all_runs.items()},
        "runs": all_runs,
    }
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_path.write_text(_render_markdown_report(payload), encoding="utf-8")
    log(f"Saved benchmark JSON to {json_path}")
    log(f"Saved benchmark report to {md_path}")
    return payload


def _render_handoff_markdown(payload: dict[str, Any]) -> str:
    s = payload["summary"]
    st = s["stateless_handoff"]
    bb = s["blackboard_handoff"]
    tok_delta = st["avg_total_tokens"] - bb["avg_total_tokens"]
    tok_pct = (tok_delta / st["avg_total_tokens"] * 100.0) if st["avg_total_tokens"] > 0 else 0.0
    in_delta = st["avg_input_tokens"] - bb["avg_input_tokens"]
    in_pct = (in_delta / st["avg_input_tokens"] * 100.0) if st["avg_input_tokens"] > 0 else 0.0
    lines = [
        "# Session-2 Handoff Amortization Benchmark",
        "",
        f"- **Model:** `{payload['model']}`",
        f"- **Blackboard ID reused:** `{payload['blackboard_id']}`",
        f"- **Runs per method:** {payload['runs_per_method']}",
        "- **Task:** Produce concrete code fixes + pytest plans for 2 remediations (`routes_admin.py` log purge + `routes_onboarding.py` bundled marketing consent).",
        "",
        "## Mean Across Runs",
        "",
        "| Mode | Policy Files Read | Code Files Read | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |",
        "|---|---:|---:|---:|---:|---:|---:|",
        f"| Stateless Handoff (re-reads everything) | {st['policy_files_read']} | {st['code_files_read']} | {st['avg_input_tokens']:,.0f} | {st['avg_output_tokens']:,.0f} | {st['avg_total_tokens']:,.0f} | {st['avg_time_seconds']:.1f} |",
        f"| **Blackboard MCP Handoff (Session 2)** | **{bb['policy_files_read']}** | **{bb['code_files_read']}** | **{bb['avg_input_tokens']:,.0f}** | **{bb['avg_output_tokens']:,.0f}** | **{bb['avg_total_tokens']:,.0f}** | **{bb['avg_time_seconds']:.1f}** |",
        "",
        f"- **Input token savings:** {in_delta:,.0f} tokens ({in_pct:.1f}% reduction)",
        f"- **Total token savings:** {tok_delta:,.0f} tokens ({tok_pct:.1f}% reduction)",
    ]
    return "\n".join(lines) + "\n"


def run_handoff_benchmark(
    audit_output_path: Path,
    policy_dir: Path,
    repo_dir: Path,
    project_dir: Path,
    out_dir: Path,
    runs_per_method: int = 3,
    target_files: tuple[str, ...] = ("routes_admin.py", "routes_onboarding.py"),
    on_progress: Callable[[str], None] | None = None,
) -> dict[str, Any]:
    """Compare Session-2 remediation: stateless re-read vs. zero-policy-read blackboard MCP handoff."""
    def log(msg: str) -> None:
        if on_progress:
            on_progress(msg)

    out_dir.mkdir(parents=True, exist_ok=True)
    audit = AuditOutput.model_validate_json(audit_output_path.read_text(encoding="utf-8"))
    bb_id = audit.blackboard.blackboard_id
    if not bb_id:
        raise RuntimeError(f"Audit JSON '{audit_output_path}' has no blackboard_id. Run `clause2code demo` first.")

    client, model = load_gemini_client()
    policies = load_policy_documents(policy_dir)
    repo_files = load_repo_files(repo_dir)
    target_set = set(target_files)
    target_repo_files = [f for f in repo_files if f.rel_path in target_set]
    if not target_repo_files:
        raise RuntimeError(f"Target files {target_files} not found in {repo_dir}")

    task_instruction = (
        "You are a coding agent fixing two compliance/readiness gaps in this repository:\n"
        "1. Security access log retention purge (`routes_admin.py`).\n"
        "2. Mandatory bundled marketing consent on adult wallet signup (`routes_onboarding.py`).\n"
        "Return a `RemediationPlan` with exactly 2 concrete `RemediationPatch` items "
        "(target_file, summary, code_change_snippet, test_case_idea)."
    )

    runs: dict[str, list[dict[str, Any]]] = {
        "stateless_handoff": [],
        "blackboard_handoff": [],
    }

    for run_idx in range(1, runs_per_method + 1):
        # 1. Stateless handoff: re-reads ALL policy docs + ALL repo source files.
        log(f"[Handoff Run {run_idx}/{runs_per_method}] stateless_handoff (reads {len(policies)} policies + {len(repo_files)} code files)...")
        t0 = time.perf_counter()
        stateless_prompt = (
            f"{task_instruction}\n\n"
            f"{_format_policies(policies)}\n\n"
            f"{_format_repo_numbered(repo_files)}"
        )
        res_st, usage_st = call_structured_llm(client, model, stateless_prompt, RemediationPlan)
        elapsed_st = time.perf_counter() - t0
        runs["stateless_handoff"].append({
            "run": run_idx,
            "policy_files_read": len(policies),
            "code_files_read": len(repo_files),
            "fixes_returned": len(res_st.fixes),
            "usage": usage_st.model_dump(),
            "elapsed_seconds": round(elapsed_st, 2),
        })
        log(f"  fixes={len(res_st.fixes)} in={usage_st.input_tokens} out={usage_st.output_tokens} tot={usage_st.total_tokens} t={elapsed_st:.1f}s")
        time.sleep(1.5)

        # 2. Blackboard MCP handoff: reads 0 policy files, fetches persisted gaps via MCP + ONLY target code files.
        log(f"[Handoff Run {run_idx}/{runs_per_method}] blackboard_handoff (reads 0 policies + {len(target_repo_files)} code files)...")
        t1 = time.perf_counter()
        with BlackboardMCPClient(project_dir) as bb:
            bb_state_text = str(bb.call_tool("bb_get_state", {"blackboard_id": bb_id, "entry_status": "active,disputed"}))
        # Also pull ONLY the concise active gap entries from the persisted JSON written by MCP.
        state_json_path = project_dir.resolve() / ".blackboard" / bb_id / "state.json"
        if state_json_path.is_file():
            raw_state = json.loads(state_json_path.read_text(encoding="utf-8"))
            gap_entries = [
                e for e in raw_state.get("entries", [])
                if e.get("type") == "gap" and e.get("status") == "active"
                and any(tf in e.get("content", "") for tf in target_files)
            ]
            bb_context = json.dumps(
                [{"id": e["id"], "label": e.get("label", ""), "content": e.get("content", "")} for e in gap_entries],
                indent=2,
            )
        else:
            bb_context = bb_state_text

        bb_prompt = (
            f"{task_instruction}\n\n"
            "Use ONLY the persisted Blackboard MCP gap entries and the target source files below "
            "(zero policy files opened):\n\n"
            f"=== PERSISTED BLACKBOARD GAP ENTRIES (bb_id={bb_id}) ===\n{bb_context}\n\n"
            f"=== TARGET SOURCE FILES ONLY ===\n{_format_repo_numbered(target_repo_files)}"
        )
        res_bb, usage_bb = call_structured_llm(client, model, bb_prompt, RemediationPlan)
        elapsed_bb = time.perf_counter() - t1
        runs["blackboard_handoff"].append({
            "run": run_idx,
            "policy_files_read": 0,
            "code_files_read": len(target_repo_files),
            "fixes_returned": len(res_bb.fixes),
            "usage": usage_bb.model_dump(),
            "elapsed_seconds": round(elapsed_bb, 2),
        })
        log(f"  fixes={len(res_bb.fixes)} in={usage_bb.input_tokens} out={usage_bb.output_tokens} tot={usage_bb.total_tokens} t={elapsed_bb:.1f}s")
        if run_idx < runs_per_method:
            time.sleep(1.5)

    def agg(items: list[dict[str, Any]], p_reads: int, c_reads: int) -> dict[str, Any]:
        return {
            "runs": len(items),
            "policy_files_read": p_reads,
            "code_files_read": c_reads,
            "avg_input_tokens": round(mean(r["usage"]["input_tokens"] for r in items), 1),
            "avg_output_tokens": round(mean(r["usage"]["output_tokens"] for r in items), 1),
            "avg_total_tokens": round(mean(r["usage"]["total_tokens"] for r in items), 1),
            "avg_time_seconds": round(mean(r["elapsed_seconds"] for r in items), 2),
        }

    st_sum = agg(runs["stateless_handoff"], len(policies), len(repo_files))
    bb_sum = agg(runs["blackboard_handoff"], 0, len(target_repo_files))
    tok_pct = round((st_sum["avg_total_tokens"] - bb_sum["avg_total_tokens"]) / st_sum["avg_total_tokens"] * 100.0, 1) if st_sum["avg_total_tokens"] > 0 else 0.0
    in_pct = round((st_sum["avg_input_tokens"] - bb_sum["avg_input_tokens"]) / st_sum["avg_input_tokens"] * 100.0, 1) if st_sum["avg_input_tokens"] > 0 else 0.0

    payload = {
        "model": model,
        "blackboard_id": bb_id,
        "runs_per_method": runs_per_method,
        "summary": {
            "stateless_handoff": st_sum,
            "blackboard_handoff": bb_sum,
            "input_token_reduction_pct": in_pct,
            "total_token_reduction_pct": tok_pct,
        },
        "runs": runs,
    }
    json_path = out_dir / "handoff_benchmark.json"
    md_path = out_dir / "HANDOFF_BENCHMARK.md"
    json_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    md_path.write_text(_render_handoff_markdown(payload), encoding="utf-8")
    log(f"Saved handoff benchmark JSON to {json_path}")
    log(f"Saved handoff benchmark report to {md_path}")
    return payload
