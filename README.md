# Clause2Code

**Stateful policy-to-code readiness auditor with zero-LLM quote/line provenance verification and cross-session `@iqidis/blackboard-mcp` remediation handoff.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](pyproject.toml)
[![MCP: @iqidis/blackboard-mcp](https://img.shields.io/badge/MCP-%40iqidis%2Fblackboard--mcp-0f4c81.svg)](https://www.npmjs.com/package/@iqidis/blackboard-mcp)
[![IRYS Prove & Build](https://img.shields.io/badge/IRYS%20Prove%20%26%20Build-Challenge%2002-16a34a.svg)](https://hack2skill.com/event/irys_hackathon)

Built solo for **[IRYS Presents Prove & Build (The Irys AI Olympiad) — Challenge 02: Open-Source Engineering & Building](https://hack2skill.com/event/irys_hackathon)**.

Clause2Code audits a Python repository against regulatory and contractual policy documents, pairs every gap with an **exact verbatim clause quote** and **`file:line` code snippet**, verifies both deterministically with **zero LLM calls**, and persists self-contained `gap` entries + open `convergence_gap` signals to `.blackboard/<id>/state.json` via **`@iqidis/blackboard-mcp`** — so a fresh coding agent can fix violations with tests **without ever reopening the policy documents**.

![Clause2Code Readiness Audit Report](docs/screenshots/report_verified.png)

---

## Why Clause2Code? (Hack2skill Judging Alignment)

| Judging Pillar | How Clause2Code Delivers |
|---|---|
| **Product Sense** | Targets India's urgent **DPDP Act, 2023 + DPDP Rules, 2025 (`G.S.R. 846(E)`)** readiness crunch (substantive duties commence **13 May 2027**) alongside **currently binding Enterprise DPAs** (`2026-01-15`). Distinguishes active duties from readiness checks and evaluates statutory/contractual exception clauses so teams don't chase false positives. |
| **Engineering** | Open-source, MIT-licensed Python CLI combining a **2-stage Gemini pipeline** (with exhaustive `ObligationVerdict` checklist + deterministic Stage-1 quote grounding), a **zero-LLM provenance verifier**, **14-tool `@iqidis/blackboard-mcp` state persistence**, self-contained HTML reports (`outputs/report.html` + `bb_export` knowledge graph), **13 passing tests**, and verified **cross-session MCP handoff** (`HANDOFF.md`). |
| **Go-To-Market & Compare** | Ships an **honest 3×3 live benchmark** (9 runs on `gemini-3.5-flash-lite`) comparing **Stateless Single Prompt vs. Simple RAG vs. Clause2Code**, a documented **`v0 → v1` fine-tuning jump**, a manual **Irys Web Interface** evaluation pack (`irys_manual_eval/`), plus a complete video script, LinkedIn post, X thread, and Hack2skill submission copy in [`docs/SUBMISSION_KIT.md`](docs/SUBMISSION_KIT.md). |

---

## Problem Statement

Regulated startups (fintech, healthtech, SaaS) must verify that live source code adheres to evolving privacy statutes and enterprise customer DPAs. Today's AI workflows break in three concrete ways:

1. **Stateless handoffs & context rot:** Coding agents lose regulatory constraints between sessions and re-read policies from scratch every turn.
2. **Exception blind spots:** Naive checks flag lawful retention or security patterns (e.g., 5-year PMLA financial ledgers, offence-investigation holds, anonymized cohort rollups) as violations.
3. **Silent citation drift:** Even structured LLM outputs occasionally omit or paraphrase words inside quoted clauses without any deterministic check catching it (in our `v0` Benchmark Run 2, our zero-LLM verifier caught a real 3-word omission inside DPA Clause 5.1).

---

## Architecture

```mermaid
flowchart LR
    P["policies/<br/>DPDP Act 2023 + Rules 2025<br/>+ Enterprise DPA"] --> S1["Stage 1: Extract Obligations<br/>(enforcement status + exceptions)"]
    R["sample_fintech/<br/>PaySetu FastAPI + SQLite<br/>(8 violations, 3 look-alikes)"] --> S2["Stage 2: Trace Code Evidence<br/>(ObligationVerdict checklist<br/>+ gaps + exempt look-alikes)"]
    S1 --> S2
    S2 --> G["Deterministic Quote Grounding<br/>(0 LLM calls, restores exact Stage-1 text)"]
    G --> V["Zero-LLM Verifier<br/>(quote & file:line existence check,<br/>0 API calls)"]
    V --> BB["Stage 3: @iqidis/blackboard-mcp<br/>.blackboard/&lt;id&gt;/state.json<br/>(14 MCP tools, plain JSON)"]
    BB --> HTML["outputs/report.html &amp;<br/>outputs/blackboard_graph.html"]
    BB --> HO["New Agent Session (HANDOFF.md)<br/>bb_list -> fix -> supersede/address<br/>(never opens policies/)"]
    GT["eval/ground_truth.json<br/>(STRICTLY ISOLATED)"] -.-> SC["eval/scorer.py<br/>3x3 Benchmark Only"]
    G -.-> SC
```

---

## Readiness Audit & DPDP Phased Enforcement

This tool produces a **technical readiness audit**, not legal advice. India's **Digital Personal Data Protection Act, 2023 (No. 22 of 2023)** and **DPDP Rules, 2025 (`G.S.R. 846(E)`, published 13 November 2025)** commence in phases:

| Instrument | Provisions | Effective Date | Audit Label |
|---|---|---|---|
| DPDP Act, 2023 (Enabling) & DPDP Rules, 2025 | Sec 1(2); Rules 1, 2, 17–21 (definitions, DPBI setup) | 2025-11-13 | `IN_FORCE_STATUTORY` |
| DPDP Rules, 2025 (Consent Managers) | Rule 4 & Sec 6(9) | 2026-11-13 | `IN_FORCE_STATUTORY` |
| DPDP Act & Rules (Substantive Fiduciary Duties) | Sec 6(1)–(6), 8, 9, 12, 17; Rules 6 & 7 | **2027-05-13** | `UPCOMING_STATUTORY_READINESS` |
| Acme–PaySetu Enterprise DPA *(fictional)* | Clauses 4.1, 4.3, 5.1, 6.1–6.2, 7.1–7.2 | 2026-01-15 | `IN_FORCE_CONTRACT` |

---

## Testbed: Fictional PaySetu Fintech API (`sample_fintech/`)

A runnable FastAPI + SQLite wallet API containing **8 planted violations (`V1`–`V8`)** and **3 compliant exception look-alikes (`C1`–`C3`)**. The answer key lives strictly outside all audit inputs at [`eval/ground_truth.json`](eval/ground_truth.json), and [`clause2code/ingest.py`](clause2code/ingest.py) raises a `ValueError` if any ingested file contains `ground_truth`.

- **Planted Violations (`V1`–`V8`):** mandatory bundled marketing consent (`V1`), plaintext Aadhaar/PAN/PIN storage & raw logging (`V2`), minor onboarding without verifiable parental consent (`V3`), behavioral ad tracking for minors (`V4`), notarized paper form + ₹99 fee consent withdrawal (`V5`), soft-delete erasure skipping sub-processors (`V6`), 30-day delayed breach notice with suppressed user notification (`V7`), and 14-day security log purge (`V8`).
- **Compliant Look-Alike Traps (`C1`–`C3`):** read-only 5-year PMLA/RBI statutory financial ledger archive (`C1`, exempt under DPDP Sec 8(7) / 12(3) & DPA Clause 6.2), encrypted fraud-indicator retention during active offence investigation post-withdrawal (`C2`, exempt under DPDP Sec 17(1)(c) while preserving Sec 8(5)), and irreversibly aggregated daily cohort rollups with `k >= 100` (`C3`, exempt under DPA Clause 7.2 & DPDP Sec 17(2)(b)).

---

## Honest 3×3 Benchmark Results (`gemini-3.5-flash-lite`)

All three methods ran on the **exact same model** (`gemini-3.5-flash-lite`) and inputs (`policies/` + `sample_fintech/`), **3 runs each (9 live runs total)**, scored deterministically against the isolated `eval/ground_truth.json`. Full per-run logs are in [`benchmarks/results/latest_benchmark.json`](benchmarks/results/latest_benchmark.json) and [`benchmarks/results/BENCHMARK_REPORT.md`](benchmarks/results/BENCHMARK_REPORT.md).

### Mean Across 3 Runs

| Method | Avg Caught | Avg Missed | Avg False Pos | Look-Alike FP | Quote/Line Pass | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Stateless Single Prompt | **7.67/8** | **0.33** | 2.67 | 0.00 | 100.0% | 10,200 | 7,792 | 17,992 | **18.3** |
| Simple RAG (`gemini-embedding-001`, top-3) | 7.33/8 | 0.67 | 1.67 | 0.00 | 100.0% | 9,759 | 5,830 | **15,589** | 44.9 |
| **Clause2Code `v1`** (2-Stage + Blackboard + Verifier) | 7.33/8 | 0.67 | **1.00** | **0.00** | **100.0%** | 15,552 | 10,334 | 25,886 | 48.4 |

### Fine-Tuning Iteration (`v0` → `v1`, same model & corpus)

Two **general-purpose** improvements (zero PaySetu- or clause-specific hardcoding) lifted Clause2Code on the exact same `gemini-3.5-flash-lite` model:

1. **Per-Obligation Verdict Checklist (`ObligationVerdict`)** — Stage 2 must explicitly evaluate every Stage-1 `obligation_id` (`violated` / `compliant` / `exempt` / `not_applicable`) before emitting gaps (rendered as an **Obligation Coverage Matrix** in `outputs/report.html`).
2. **Deterministic Stage-1 Quote Grounding (`_ground_quotes_from_obligations`)** — Zero-LLM post-step that restores the exact Stage-1 quote/metadata if Stage 2 drops words while copying (never fabricates text if Stage 1 is unverified).

| Metric | Clause2Code `v0` | Clause2Code `v1` | Delta |
|---|---:|---:|---:|
| Avg Caught (/8) | 6.00/8 | **7.33/8** (`7`, `7`, `8`) | **+1.33** |
| Zero-LLM Quote/Line Pass | 94.4% | **100.0%** (`25/25`) | **+5.6 pp** |
| Look-Alike False Positives | 0.00 | **0.00** | 0 |
| Avg False Positives | 0.00 | 1.00 (`0`, `0`, `3`) | +1.00 |

### Honest Takeaways
- **Recall winner:** **Stateless Single Prompt (`7.67/8`)** caught the most violations on `gemini-3.5-flash-lite`, ahead of **Simple RAG (`7.33/8`)** and **Clause2Code (`7.33/8`)**.
- **Speed & token winner:** **Stateless Single Prompt** was fastest (`18.3s`); **Simple RAG** used the fewest reported generation tokens (`15,589`, excluding embedding input tokens not returned by `embed_content`).
- **Precision & statefulness winner:** **Clause2Code (`1.00` avg FP — `0`, `0`, `3`)** produced the fewest duplicate/extra findings vs. **Simple RAG (`1.67`)** and **Stateless (`2.67`)**, and is the **only** method that persists typed state + open signals for cross-session agent handoff.
- **Exception handling:** **All 3 methods scored `0.00` look-alike false positives across all 9 runs**, properly exempting `C1`, `C2`, and `C3`.
- **Why the zero-LLM verifier matters:** In `v0` Run 2 (`5/6` passed), the verifier caught a silent **3-word omission** in DPA Clause 5.1 (`"within 24 hours of [becoming aware of] any..."`), motivating the deterministic quote-grounding step that brought `v1` to **`100.0%` (`25/25`)**.
- **Model note:** An earlier single run on `gemini-helium` caught **8/8 violations** (`9/9` verified), before `gemini-helium` hit the Free Tier 20 requests/day cap.

---

## One-Command Quickstart

### Prerequisites
- Python `3.12+` (tested on `3.14.6`)
- Node.js + `npx` (for `@iqidis/blackboard-mcp`)
- A Gemini API key (`GEMINI_API_KEY`)

### Run the Demo

```bash
git clone https://github.com/kanojiaatharva/clause2code.git
cd clause2code
pip install -e . --no-deps
cp .env.example .env   # set GEMINI_API_KEY=...
python -m clause2code demo
```

Wrapper scripts:
- **Windows PowerShell:** `./demo.ps1`
- **macOS / Linux:** `./demo.sh`

Generated outputs:
- `outputs/audit.json` — structured obligations, verdicts, gaps, look-alikes, token usage, blackboard IDs, and verification report
- `outputs/report.html` — self-contained static HTML readiness report with status filters, Obligation Coverage Matrix, and benchmark table
- `outputs/blackboard_graph.html` — native `@iqidis/blackboard-mcp` (`bb_export`) interactive knowledge graph
- `.blackboard/<id>/state.json` — persistent plain-JSON state for cross-session handoff (gitignored; generated per run)

### CLI Reference

```bash
# Run the 3-stage audit pipeline and persist to .blackboard/
python -m clause2code audit --policies policies --repo sample_fintech --output outputs/audit.json

# Run standalone zero-LLM provenance check (0 API calls; exits non-zero if any gap fails)
python -m clause2code verify outputs/audit.json

# Rebuild static HTML report from existing audit JSON
python -m clause2code report outputs/audit.json --output outputs/report.html

# Reproduce the 3x3 live benchmark (9 runs)
python -m clause2code benchmark --policies policies --repo sample_fintech --ground-truth eval/ground_truth.json --runs 3

# Run offline test suite (13 tests: verifier, grounding, report, FastAPI app, ground truth, MCP handoff)
python -m pytest -q
```

---

## Cross-Session Handoff Demo (`HANDOFF.md`)

Open a **brand-new conversation** with [`.agents/mcp_config.json`](.agents/mcp_config.json) active and paste the prompt inside [`HANDOFF.md`](HANDOFF.md). The new coding agent will:

1. Call `bb_list` and `bb_get_state` via `@iqidis/blackboard-mcp` (never opening any file under `policies/`).
2. Read the self-contained `gap` entries (exact quote, `file:line`, snippet, remediation) and open `convergence_gap` signals.
3. Fix 2 gaps in `sample_fintech/` and add passing `pytest` tests.
4. Call `bb_add_entries` with `supersedes_entries` (marking old gaps `superseded`) and `addresses_signals` (marking open signals `addressed`).

This exact transition is verified automatically across two separate `@iqidis/blackboard-mcp` subprocesses in [`tests/test_handoff_workflow.py`](tests/test_handoff_workflow.py).

---

## Manual Irys Web Interface Comparison

This project does **not** assume Irys API access. To compare the **Irys Web Interface** on the exact same audit:
- **Input bundle (zero ground-truth leakage):** [`irys_manual_eval/IRYS_INPUT_BUNDLE.md`](irys_manual_eval/IRYS_INPUT_BUNDLE.md)
- **Printable scoring sheet pre-filled with our 3×3 averages:** [`irys_manual_eval/SCORING_SHEET.md`](irys_manual_eval/SCORING_SHEET.md)

---

## Repository Structure

```text
clause2code/
├── .agents/mcp_config.json      # @iqidis/blackboard-mcp stdio configuration (14 tools)
├── AGENTS.md                    # Verified tooling, schemas, and project rules
├── HANDOFF.md                   # Cross-session remediation prompt (zero policy reads)
├── clause2code/                 # Core CLI package
│   ├── blackboard_client.py     # Persistent stdio JSON-RPC client for @iqidis/blackboard-mcp
│   ├── benchmark.py             # 3x3 harness: stateless vs simple RAG vs Clause2Code
│   ├── cli.py                   # audit, verify, report, benchmark, demo commands
│   ├── ingest.py                # Policy/code loader with ground-truth isolation guard
│   ├── models.py                # Pydantic schemas (ObligationVerdict, ComplianceGap, etc.)
│   ├── pipeline.py              # 2-stage Gemini pipeline + deterministic quote grounding + BB write
│   ├── report.py                # Self-contained static HTML report + Obligation Coverage Matrix
│   └── verifier.py              # Zero-LLM deterministic quote & file:line provenance checker
├── policies/                    # DPDP Act 2023, DPDP Rules 2025, fictional Enterprise DPA
├── sample_fintech/              # Fictional PaySetu FastAPI + SQLite app (V1-V8, C1-C3)
├── eval/                        # Isolated ground_truth.json + deterministic scorer + Irys bundler
├── benchmarks/results/          # Raw 3x3 JSON logs and BENCHMARK_REPORT.md
├── irys_manual_eval/            # Manual Irys Web Interface input bundle + scoring sheet
├── outputs/                     # Generated audit.json, report.html, blackboard_graph.html
├── docs/                        # SUBMISSION_KIT.md, WALKTHROUGH.md, verified report screenshot
├── tests/                       # 13 automated unit & integration tests
├── demo.ps1 / demo.sh           # One-command demo wrappers
├── .env.example                 # Placeholder environment config (no secrets)
└── LICENSE                      # MIT License
```

---

## Verification Summary

- **Automated tests:** `python -m pytest -q` → **13/13 passed** (including zero-LLM SDK import guard, ground-truth isolation, deterministic quote grounding, Obligation Coverage Matrix rendering, FastAPI endpoint tests, and cross-session MCP handoff).
- **Browser check:** Verified both `outputs/report.html` (Blackboard ID `e859df6e`, `8` gaps, `8/8` provenance pass, `3` compliant look-alikes, `27`-row Obligation Coverage Matrix, updated 3×3 benchmark table) and `outputs/blackboard_graph.html` with **zero console errors**.
- **Clean-clone proof:** Verified from an isolated `git clone` with `.env` absent, zero secret matches, and passing `pytest` suite (plus live `demo` generation).

---

## Limitations & Legal Disclaimer

1. **Not legal advice:** Zero-LLM provenance verification confirms **only** that each quoted policy substring and `file:line` code span physically exists in the provided input files. It does **not** verify legal interpretation, applicability, or legal correctness.
2. **Synthetic testbed:** `sample_fintech/` (PaySetu) is a small fictional FastAPI + SQLite app (~380 lines across 8 files). Larger production repositories require AST/module sharding and cross-file taint tracking.
3. **No Irys API access assumed:** Comparison with the Irys Web Interface is packaged as a manual scoring sheet ([`irys_manual_eval/`](irys_manual_eval/)).
4. **Remaining recall variance on lighter models:** Even after `v1` fine-tuning (`7.33/8`), Clause2Code missed `V3` (minor parental consent) in 2 of 3 benchmark runs and the latest demo run (`7/8`) on `gemini-3.5-flash-lite`, whereas `gemini-helium` caught `8/8`.
5. **Embedding token accounting:** `gemini-embedding-001` latency is included in `simple_rag`'s `avg_time_seconds`, while `avg_total_tokens` reports API-returned generation tokens from `interactions.create`.
6. **Strict 1-to-1 scorer:** `eval/scorer.py` counts a second distinct finding on the same planted violation (e.g., plaintext DB storage vs. raw KYC logging for `V2`) as a false positive.

---

## Hackathon Deliverables

- **Submission Copy, 2-Min Video Script, LinkedIn Post & X Thread:** [`docs/SUBMISSION_KIT.md`](docs/SUBMISSION_KIT.md)
- **Honest Walkthrough (what works / what doesn't / next steps):** [`docs/WALKTHROUGH.md`](docs/WALKTHROUGH.md)
- **Cross-Session Handoff Prompt:** [`HANDOFF.md`](HANDOFF.md)
- **Interactive HTML Report:** [`outputs/report.html`](outputs/report.html)
- **Blackboard Knowledge Graph:** [`outputs/blackboard_graph.html`](outputs/blackboard_graph.html)

## License

[MIT](LICENSE)
