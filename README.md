# Clause2Code

**Stateful policy-to-code readiness auditor** backed by **Gemini** and **[@iqidis/blackboard-mcp](https://www.npmjs.com/package/@iqidis/blackboard-mcp)** — built for the **IRYS "Prove & Build" AI Olympiad (Challenge 02: Open-Source Engineering & Building)**.

Clause2Code audits a Python repository against regulatory and contractual policy documents, pairs every gap with an **exact verbatim clause quote** and **`file:line` code snippet**, verifies both with **zero LLM calls**, and writes self-contained `gap` entries + open `convergence_gap` signals into `.blackboard/<id>/state.json` so a fresh coding agent can remediate them **without ever reopening the policy documents**.

![Clause2Code Readiness Audit Report](docs/screenshots/report_verified.png)

---

## Architecture

```mermaid
flowchart LR
    P["policies/<br/>DPDP Act 2023 + Rules 2025<br/>+ Enterprise DPA"] --> S1["Stage 1: Extract Obligations<br/>(enforcement status + exceptions)"]
    R["sample_fintech/<br/>PaySetu FastAPI + SQLite<br/>(8 violations, 3 look-alikes)"] --> S2["Stage 2: Trace Code Evidence<br/>(gaps + exempt look-alikes)"]
    S1 --> S2
    S2 --> V["Zero-LLM Verifier<br/>(exact/normalized quote &<br/>file:line check, 0 API calls)"]
    V --> BB["Stage 3: @iqidis/blackboard-mcp<br/>.blackboard/<id>/state.json<br/>(14 MCP tools, plain JSON)"]
    BB --> HTML["outputs/report.html &<br/>outputs/blackboard_graph.html"]
    BB --> HO["New Agent Session (HANDOFF.md)<br/>bb_list -> fix -> supersede/address<br/>(never opens policies/)"]
    GT["eval/ground_truth.json<br/>(STRICTLY ISOLATED)"] -.-> SC["eval/scorer.py<br/>3x3 Benchmark Only"]
    S2 -.-> SC
```

---

## Readiness Audit & DPDP Phased Enforcement

This tool performs a **technical readiness audit** (not legal advice). India's **Digital Personal Data Protection Act, 2023 (No. 22 of 2023)** and **DPDP Rules, 2025 (`G.S.R. 846(E)`, published 13 November 2025)** have staggered commencement dates, so Clause2Code separates active duties from upcoming statutory obligations:

| Instrument | Provisions | Effective Date | Audit Label |
|---|---|---|---|
| DPDP Act, 2023 (Enabling) & DPDP Rules, 2025 | Sec 1(2); Rules 1, 2, 17–21 (definitions, DPBI setup) | 2025-11-13 | `IN_FORCE_STATUTORY` |
| DPDP Rules, 2025 (Consent Managers) | Rule 4 & Sec 6(9) | 2026-11-13 | `IN_FORCE_STATUTORY` |
| DPDP Act & Rules (Substantive Fiduciary Duties) | Sec 6(1)–(6), 8, 9, 12, 17; Rules 6 & 7 | **2027-05-13** | `UPCOMING_STATUTORY_READINESS` |
| Acme–PaySetu Enterprise DPA *(fictional)* | Clauses 4.1, 4.3, 5.1, 6.1–6.2, 7.1–7.2 | 2026-01-15 | `IN_FORCE_CONTRACT` |

---

## One-Command Quickstart

### Prerequisites
- Python `3.12+` (tested on `3.14.6`)
- Node.js + `npx` (for `@iqidis/blackboard-mcp`)
- A Gemini API key (`GEMINI_API_KEY`)

### Run the Demo

```bash
git clone <YOUR_REPO_URL>
cd IRYS
pip install -e . --no-deps
cp .env.example .env   # set GEMINI_API_KEY=...
python -m clause2code demo
```

Or use the wrapper scripts:
- **Windows PowerShell:** `./demo.ps1`
- **macOS / Linux:** `./demo.sh`

Outputs generated:
- `outputs/audit.json` — structured obligations, gaps, look-alikes, token usage, blackboard IDs, and provenance report
- `outputs/report.html` — self-contained static HTML readiness report with interactive status filters
- `outputs/blackboard_graph.html` — native `@iqidis/blackboard-mcp` (`bb_export`) interactive knowledge graph
- `.blackboard/<id>/state.json` — persistent plain-JSON state for cross-session agent handoff

### Other CLI Commands

```bash
# Audit only
python -m clause2code audit --policies policies --repo sample_fintech --output outputs/audit.json

# Zero-LLM provenance verifier (standalone, 0 API calls)
python -m clause2code verify outputs/audit.json

# Rebuild static HTML report from existing audit JSON
python -m clause2code report outputs/audit.json --output outputs/report.html

# Reproduce the 3x3 benchmark (9 live runs)
python -m clause2code benchmark --policies policies --repo sample_fintech --ground-truth eval/ground_truth.json --runs 3

# Run offline tests (includes zero-LLM verifier, FastAPI app, ground-truth integrity, and MCP handoff)
python -m pytest -q
```

---

## Honest 3×3 Benchmark Results

All three approaches ran on the **exact same model** (`gemini-3.5-flash-lite`) and inputs (`policies/` + `sample_fintech/`), **3 runs each (9 live runs total)**, scored strictly against the isolated `eval/ground_truth.json` (8 planted violations `V1`–`V8`, 3 compliant exception look-alikes `C1`–`C3`). Raw per-run logs are in [`benchmarks/results/latest_benchmark.json`](benchmarks/results/latest_benchmark.json) and [`benchmarks/results/BENCHMARK_REPORT.md`](benchmarks/results/BENCHMARK_REPORT.md).

*(Note: `gemini-helium` hit the Free Tier 20 requests/day limit after our initial Milestone 1–3 runs; switching to `gemini-3.5-flash-lite` enabled the complete 9-run suite. For transparency, the earlier single `gemini-helium` demo run caught **8/8** violations, exempted **3/3** look-alikes, and passed **9/9** provenance checks.)*

### Mean Across 3 Runs (`gemini-3.5-flash-lite`)

| Method | Avg Caught | Avg Missed | Avg False Pos | Look-Alike FP | Quote/Line Pass | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stateless Single Prompt | **7.67/8** | **0.33** | 2.67 | 0.00 | 100.0% | 10,200 | 7,792 | 17,992 | **18.3** |
| Simple RAG (`gemini-embedding-001`, top-3) | 7.33/8 | 0.67 | 1.67 | 0.00 | 100.0% | 9,759 | 5,830 | **15,589** | 44.9 |
| Clause2Code (2-Stage + Blackboard + Verifier) | 7.33/8 | 0.67 | **1.00** | 0.00 | **100.0%** | 15,552 | 10,334 | 25,886 | 48.4 |

### Fine-Tuning Iteration (`v0` → `v1`, measured on `gemini-3.5-flash-lite`)

Two **general-purpose** improvements (zero domain/repo-specific hardcoding) lifted Clause2Code substantially on the exact same model and corpus:
1. **Per-Obligation Verdict Checklist (`ObligationVerdict`)** — Stage 2 must explicitly evaluate every Stage-1 `obligation_id` (`violated` / `compliant` / `exempt` / `not_applicable`) before emitting gaps (also rendered as an **Obligation Coverage Matrix** in `outputs/report.html`).
2. **Deterministic Stage-1 Quote Grounding (`_ground_quotes_from_obligations`)** — Zero-LLM post-step that restores the exact Stage-1 quote/metadata if Stage 2 drops words while copying (never fabricates text if Stage 1 is unverified).

| Metric | Clause2Code `v0` | Clause2Code `v1` | Delta |
|---|---:|---:|---:|
| Avg Caught (/8) | 6.00/8 | **7.33/8** (`7`, `7`, `8`) | **+1.33** |
| Zero-LLM Quote/Line Pass | 94.4% | **100.0%** (`25/25`) | **+5.6 pp** |
| Look-Alike False Positives | 0.00 | **0.00** | 0 |
| Avg False Positives | 0.00 | 1.00 (`0`, `0`, `3`) | +1.00 |

### Key Honest Takeaways
- **Recall winner:** **Stateless Single Prompt (`7.67/8`)** caught the most planted violations on `gemini-3.5-flash-lite`, followed by **Simple RAG (`7.33/8`)** and **Clause2Code (`7.33/8`)**.
- **Speed & token winner:** **Stateless Single Prompt** was fastest (`18.3s`); **Simple RAG** used the fewest reported generation tokens (`15,589`, excluding embedding input tokens which aren't returned on `embed_content`).
- **Precision winner:** **Clause2Code (`1.00` avg FP — `0`, `0`, `3`)** produced the fewest duplicate/extra findings vs. **Simple RAG (`1.67`)** and **Stateless (`2.67`)**, while keeping persistent typed state in `@iqidis/blackboard-mcp` for cross-session remediation handoff.
- **Exception handling:** **All 3 methods scored `0.00` look-alike false positives across all 9 runs**, properly exempting `C1` (5-year PMLA ledger), `C2` (Sec 17(1)(c) encrypted fraud investigation), and `C3` (`k >= 100` cohort rollups).
- **Zero-LLM verifier value:** In `v0` Run 2 (`5/6` passed), the verifier caught a silent **3-word omission** in DPA Clause 5.1 (`"within 24 hours of [becoming aware of] any..."`), which motivated our deterministic Stage-1 quote-grounding step that raised `v1` to **`100.0%` (`25/25`)**.

---

## Manual Irys Web Interface Evaluation

This project does **not** assume Irys API access. To compare the **Irys Web Interface** fairly on the exact same audit:
- Input bundle (no `ground_truth.json`): [`irys_manual_eval/IRYS_INPUT_BUNDLE.md`](irys_manual_eval/IRYS_INPUT_BUNDLE.md)
- Printable scoring sheet pre-filled with our 3×3 averages: [`irys_manual_eval/SCORING_SHEET.md`](irys_manual_eval/SCORING_SHEET.md)

---

## Cross-Session Handoff Demo

See [`HANDOFF.md`](HANDOFF.md) for a copy-pasteable prompt to open a **brand-new conversation** with `.agents/mcp_config.json` active, read open gaps directly from `.blackboard/<id>/state.json` via MCP, fix 2 gaps with passing `pytest` tests, and mark the old entries `superseded` and open signals `addressed` — **without opening any file under `policies/`**.

Tested automatically via `tests/test_handoff_workflow.py`.

---

## Deliverables Index

- **Interactive Report:** [`outputs/report.html`](outputs/report.html)
- **Blackboard Graph (`bb_export`):** [`outputs/blackboard_graph.html`](outputs/blackboard_graph.html)
- **Handoff Prompt:** [`HANDOFF.md`](HANDOFF.md)
- **Video Script, LinkedIn Post, X Thread & Submission Text:** [`docs/SUBMISSION_KIT.md`](docs/SUBMISSION_KIT.md)
- **Honest Walkthrough (what works / what doesn't / next steps):** [`docs/WALKTHROUGH.md`](docs/WALKTHROUGH.md)
- **Manual Irys Pack:** [`irys_manual_eval/`](irys_manual_eval/)

---

## Limitations & Disclaimers

1. **Not legal advice:** Zero-LLM provenance verification checks **only** that each quoted policy substring and `file:line` code span physically exists in the input files. It does **not** verify legal interpretation, applicability, or legal correctness.
2. **Synthetic testbed:** `sample_fintech/` (PaySetu) is a small, fictional FastAPI + SQLite application (~380 lines across 8 files). Larger production repositories require AST/module chunking and cross-file taint tracking beyond numbered full-file prompts.
3. **No Irys API integration assumed:** Comparison against the Irys Web Interface is packaged as a manual scoring sheet (`irys_manual_eval/`).
4. **Free-tier Gemini limits:** `gemini-helium` enforces 20 requests/day on the Free Tier; the benchmark defaults to `gemini-3.5-flash-lite` (configurable via `CLAUSE2CODE_MODEL` in `.env`).
5. **Embedding token accounting:** `gemini-embedding-001` latency is included in `simple_rag`'s `avg_time_seconds`, while `avg_total_tokens` reports API-returned generation tokens from `interactions.create`.
6. **Scorer strictness:** The 1-to-1 greedy matcher in `eval/scorer.py` counts a second distinct finding on the same planted violation (e.g., plaintext DB storage vs. raw KYC logging for `V2`) as a false positive.

## License

[MIT](LICENSE)
