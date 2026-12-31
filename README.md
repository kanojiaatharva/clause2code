# Clause2Code

**Stateful policy-to-code readiness auditor with zero-LLM quote/line provenance verification, Session-2 blackboard amortization, and cross-session `@iqidis/blackboard-mcp` handoff.**

[![License: MIT](https://img.shields.io/badge/License-MIT-blue.svg)](LICENSE)
[![Python 3.12+](https://img.shields.io/badge/Python-3.12%2B-3776AB.svg)](pyproject.toml)
[![MCP: @iqidis/blackboard-mcp](https://img.shields.io/badge/MCP-%40iqidis%2Fblackboard--mcp-0f4c81.svg)](https://www.npmjs.com/package/@iqidis/blackboard-mcp)
[![IRYS Prove & Build](https://img.shields.io/badge/IRYS%20Prove%20%26%20Build-Challenge%2002-16a34a.svg)](https://hack2skill.com/event/irys_hackathon)
[![Deploy with Vercel](https://vercel.com/button)](https://vercel.com/new/clone?repository-url=https%3A%2F%2Fgithub.com%2Fkanojiaatharva%2Fclause2code)

Built solo by **[Atharva Kanojia](https://github.com/kanojiaatharva)** for **[IRYS Presents Prove & Build (The Irys AI Olympiad) — Challenge 02: Open-Source Engineering & Building](https://hack2skill.com/event/irys_hackathon)**.

**Live Interactive Preview:** [clause2code.vercel.app](https://clause2code.vercel.app) · [GitHub Pages Mirror](https://kanojiaatharva.github.io/clause2code/) *(serves the interactive Corbel Readiness Report & `@iqidis/blackboard-mcp` Knowledge Graph directly from [`outputs/`](outputs/))*

Clause2Code audits a Python repository against regulatory and contractual policy documents, pairs every gap with an **exact verbatim clause quote** and **`file:line` code snippet**, verifies both deterministically with **zero LLM calls**, and persists self-contained `gap` entries + open `convergence_gap` signals to `.blackboard/<id>/state.json` via **`@iqidis/blackboard-mcp`** — cutting **Session-2 remediation input tokens by 55.4% (`0` policy files re-read)**.

| Readiness Report (`outputs/report.html`) | Blackboard Knowledge Graph (`outputs/blackboard_graph.html`) |
| :---: | :---: |
| ![Clause2Code Readiness Audit Report](docs/screenshots/report_verified.png) | ![Clause2Code Blackboard Knowledge Graph](docs/screenshots/blackboard_graph_verified.png) |

---

## Key Capabilities

| Area | How Clause2Code Delivers |
|---|---|
| **Regulatory Framing** | Targets India's **DPDP Act, 2023 + DPDP Rules, 2025 (`G.S.R. 846(E)`)** phased readiness timeline (substantive duties commence **13 May 2027**) alongside **currently binding Enterprise DPAs** (`2026-01-15`). Distinguishes active duties from readiness checks and evaluates statutory/contractual exception clauses so teams don't chase false positives. |
| **Engineering** | Open-source, MIT-licensed Python CLI combining a **2-stage Gemini pipeline** (with exhaustive `ObligationVerdict` checklist + deterministic Stage-1 quote grounding), a **zero-LLM provenance verifier**, **14-tool `@iqidis/blackboard-mcp` state persistence**, self-contained HTML reports ([`outputs/report.html`](outputs/report.html) + [`outputs/blackboard_graph.html`](outputs/blackboard_graph.html)), **13 passing tests**, and verified **cross-session MCP handoff**. |
| **Measured Evidence** | Ships **Session-1 cold-audit 3×3 benchmarks** (9 runs), a **Session-2 handoff amortization benchmark** (**0 policy files read, -55.4% input tokens, -53.4% total tokens**), a **real-world smoke test on `fastapi/full-stack-fastapi-template` (25 files, 1,513 lines, 6/6 verified)**, and a manual **Irys Web Interface** evaluation pack ([`irys_manual_eval/`](irys_manual_eval/)). |
| **Deploy-Ready Static Preview** | Includes `outputs/index.html`, `vercel.json`, and `render.yaml` for 1-click static hosting of `report.html` and `blackboard_graph.html` on **Vercel** or **Render**. |

---

## Problem Statement

Regulated startups (fintech, healthtech, SaaS) must verify that live source code adheres to evolving privacy statutes and enterprise customer DPAs. Today's AI workflows break in three concrete ways:

1. **Stateless handoffs & context rot:** Coding agents lose regulatory constraints between sessions and re-read full policy corpora and repositories from scratch on every remediation turn.
2. **Exception blind spots:** Naive checks flag lawful retention or security patterns (e.g., 5-year closed transaction ledgers, encrypted offence-investigation holds, anonymized cohort rollups) as violations.
3. **Silent citation drift:** Even structured LLM outputs occasionally omit or paraphrase words inside quoted clauses without any deterministic check catching it (in our `v0` Run 2, our zero-LLM verifier caught a real 3-word omission inside DPA Clause 5.1).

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
    BB --> HO["Session-2 Agent (MCP)<br/>0 policy files read, -55.4% input tok<br/>fix -> supersede/address"]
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

## Hardened Testbed: PaySetu Fintech API (`sample_fintech/`)

A runnable FastAPI + SQLite wallet API containing **8 planted violations (`V1`–`V8`)** and **3 de-telegraphed compliant exception look-alikes (`C1`–`C3`)** — realistic production names and docstrings with **no** self-announcing legal keywords. The answer key lives strictly outside audit inputs at [`eval/ground_truth.json`](eval/ground_truth.json), and [`clause2code/ingest.py`](clause2code/ingest.py) raises a `ValueError` if any ingested file contains `ground_truth`.

- **Planted Violations (`V1`–`V8`):** bundled mandatory marketing consent (`V1`, `/onboarding/signup`), plaintext Aadhaar/PAN/PIN storage & raw logging (`V2`, `/onboarding/signup`), youth wallet activating minors 13–17 without guardian consent (`V3`, `/onboarding/youth-wallet`), behavioral ad tracking for minors (`V4`, `telemetry.py`), notarized paper form + ₹99 fee consent withdrawal (`V5`, `/privacy/withdraw-consent`), soft-delete erasure skipping sub-processors (`V6`, `DELETE /privacy/account/{user_id}`), 30-day delayed breach notice with suppressed user notification (`V7`, `/admin/incidents`), and 14-day security log purge (`V8`, `/admin/maintenance/purge-logs`).
- **De-Telegraphed Compliant Look-Alikes (`C1`–`C3`):** `snapshot_closed_ledger_entries` → `closed_tx_archive` (`C1`, 5-year read-only transaction totals, no profile fields; exempt under DPDP Sec 8(7) / 12(3) & DPA Clause 6.2), `log_risk_review_case` → `risk_review_records` (`C2`, encrypted device/IP signals for `suspected_offence_investigation` post-withdrawal; exempt under DPDP Sec 17(1)(c)), and `sync_external_metrics_feed` (`C3`, daily BI volume summary with `HAVING user_count >= 100`, zero identifiers; exempt under DPA Clause 7.2).

**Committed Flagship Demo (`outputs/audit.json`, Blackboard ID `bda2a80b`):** caught **`8/8` planted violations (`0` missed, `0` look-alike FPs, `9/9` zero-LLM provenance pass)**.

---

## Benchmarks (Exact Measured Results, `gemini-3.5-flash-lite`)

### 1. Session-1 Cold Audit — 3×3 Benchmark (Hardened PaySetu v2)

All three methods ran on the exact same model (`gemini-3.5-flash-lite`) and inputs, **3 runs each (9 live runs total)**. Raw logs: [`benchmarks/results/latest_benchmark.json`](benchmarks/results/latest_benchmark.json) and [`benchmarks/results/BENCHMARK_REPORT.md`](benchmarks/results/BENCHMARK_REPORT.md).

| Method | Avg Caught | Avg Missed | Avg False Pos | Look-Alike FP | Quote/Line Pass | Avg Total Tok | Avg Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stateless Single Prompt | 7.00/8 | 1.00 | 2.67 | 0.00 | 100.0% | 17,830 | **16.0** |
| Simple RAG (`gemini-embedding-001`, top-3) | **7.33/8** | **0.67** | 2.00 | 0.00 | 100.0% | **17,000** | 18.6 |
| **Clause2Code `v1`** (2-Stage + Blackboard + Verifier) | 6.67/8 | 1.33 | **0.67** | **0.00** | **100.0%** | 25,000 | 28.3 |

*Why report cold-audit honestly?* On a small 380-line repo that fits in a single prompt, cold-start stateless/RAG passes are faster and use fewer tokens because you haven't reused the blackboard yet — **Clause2Code wins cold-audit precision (`0.67` avg FP vs `2.00` RAG and `2.67` Stateless)** and pays back its upfront state-building cost starting in **Session 2** below.

### 2. Session-2 Handoff Amortization — Where Stateful Swarms Win

Task: a **fresh coding-agent session** produces concrete fixes + `pytest` plans for 2 remediations (`routes_admin.py` log purge + `routes_onboarding.py` bundled consent), 3 runs each on `gemini-3.5-flash-lite`, reusing Blackboard ID `bda2a80b`. Raw logs: [`benchmarks/results/handoff_benchmark.json`](benchmarks/results/handoff_benchmark.json) and [`benchmarks/results/HANDOFF_BENCHMARK.md`](benchmarks/results/HANDOFF_BENCHMARK.md).

| Remediation Mode | Policy Files Read | Code Files Read | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |
|---|---:|---:|---:|---:|---:|---:|
| Stateless Handoff (re-reads everything) | 3 | 8 | 10,709 | 406 | 11,115 | 4.8 |
| **Blackboard MCP Handoff (Session 2)** | **0** | **2** | **4,772** | **403** | **5,175** | **9.0\*** |

- **Input token reduction:** **`-5,937` tokens (`-55.4%`)**
- **Total token reduction:** **`-5,940` tokens (`-53.4%`)**
- **Files read:** **`0` policy files (down from `3`)**, **`2` code files (down from `8`)**
- *\*Includes cold-spawning a fresh `@iqidis/blackboard-mcp` Node subprocess over stdio per run; on longer multi-turn remediation sessions with an already-running MCP server, this overhead disappears.*

### 3. Earlier `v0 → v1` Fine-Tuning Iteration (General-Purpose Improvements)

Adding a mandatory **per-obligation verdict checklist** (`ObligationVerdict`) and **deterministic Stage-1 quote grounding** (`_ground_quotes_from_obligations`, motivated by a real 3-word omission caught by `verifier.py` in `v0` Run 2) lifted Clause2Code on the initial PaySetu corpus from **`6.00/8` → `7.33/8` caught** and **`94.4%` → `100.0%` (`25/25`) quote/line pass** (`gemini-3.5-flash-lite`).

---

## Real-World Smoke Test: `fastapi/full-stack-fastapi-template`

To test beyond our synthetic fintech app, we ran Clause2Code directly on **[`fastapi/full-stack-fastapi-template`](https://github.com/fastapi/full-stack-fastapi-template)** (MIT, commit `7578e890`, **`backend/app`: 25 Python files, 1,513 lines**) against **only** the two official DPDP Act/Rules excerpt files (excluding our fictional DPA).

- **Result:** `9` obligations evaluated → **`6` verified readiness gaps** + **`1` compliant observation** (`core/security.py:11-16`, Argon2/Bcrypt password hashing under Section 8(5)) in **`20.1s` (`32,514` tokens)**.
- **Zero-LLM provenance check:** **`6/6` passed (`100%`, exit code `0`, 0 LLM calls)**.
- **Full findings & honest limitations:** [`docs/REAL_WORLD_AUDIT.md`](docs/REAL_WORLD_AUDIT.md) (including noting that missing breach-notification code was anchored to `api/routes/utils.py:29-31` because the starter template has no incident module).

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

Wrapper scripts: `./demo.ps1` (Windows PowerShell) · `./demo.sh` (macOS / Linux).

Generated outputs:
- [`outputs/audit.json`](outputs/audit.json) — structured obligations, verdicts, gaps, look-alikes, token usage, blackboard IDs, and verification report
- [`outputs/report.html`](outputs/report.html) — self-contained static HTML readiness report with status filters, Session-1 & Session-2 benchmarks, and Obligation Coverage Matrix
- [`outputs/blackboard_graph.html`](outputs/blackboard_graph.html) — native `@iqidis/blackboard-mcp` (`bb_export`) interactive knowledge graph
- [`outputs/index.html`](outputs/index.html) — deploy-ready landing page configured for Vercel ([`vercel.json`](vercel.json)) and Render ([`render.yaml`](render.yaml))
- `.blackboard/<id>/state.json` — persistent plain-JSON state for cross-session handoff (gitignored; generated per run)

### CLI Reference

```bash
# Run the 3-stage audit pipeline and persist to .blackboard/
python -m clause2code audit --policies policies --repo sample_fintech --output outputs/audit.json

# Run standalone zero-LLM provenance check (0 API calls; exits non-zero if any gap fails)
python -m clause2code verify outputs/audit.json

# Rebuild static HTML report (auto-embeds Session-1 & Session-2 benchmark JSONs if present)
python -m clause2code report outputs/audit.json --output outputs/report.html --benchmark-json benchmarks/results/latest_benchmark.json

# Reproduce Session-1 3x3 cold-audit benchmark (9 live runs)
python -m clause2code benchmark --policies policies --repo sample_fintech --ground-truth eval/ground_truth.json --runs 3

# Reproduce Session-2 handoff amortization benchmark (6 live runs reusing .blackboard/)
python -m clause2code benchmark-handoff --audit-json outputs/audit.json --policies policies --repo sample_fintech --runs 3

# Run offline test suite (13 tests)
python -m pytest -q
```

---

## Cross-Session Remediation Workflow

Open a **brand-new agent conversation** with [`.agents/mcp_config.json`](.agents/mcp_config.json) active so the `blackboard` MCP tools are loaded. Without opening any file inside `policies/`, the new coding agent can:

1. Call `bb_list` and `bb_get_state` via `@iqidis/blackboard-mcp` to load open findings.
2. Read the self-contained `gap` entries (exact quote, `file:line`, snippet, remediation) and open `convergence_gap` signals.
3. Fix selected gaps in `sample_fintech/` and add passing `pytest` tests.
4. Call `bb_add_entries` with `supersedes_entries` (marking old gaps `superseded`) and `addresses_signals` (marking open signals `addressed`).

This exact state transition is verified automatically across two separate `@iqidis/blackboard-mcp` subprocesses in [`tests/test_handoff_workflow.py`](tests/test_handoff_workflow.py).

---

## Manual Irys Web Interface Comparison

This project does **not** assume Irys API access. To compare the **Irys Web Interface** on the exact same hardened audit:
- **Input bundle (zero ground-truth leakage):** [`irys_manual_eval/IRYS_INPUT_BUNDLE.md`](irys_manual_eval/IRYS_INPUT_BUNDLE.md)
- **Printable scoring sheet pre-filled with our fresh 3×3 averages:** [`irys_manual_eval/SCORING_SHEET.md`](irys_manual_eval/SCORING_SHEET.md)

---

## Repository Structure

```text
clause2code/
├── .agents/mcp_config.json      # @iqidis/blackboard-mcp stdio configuration (14 tools)
├── AGENTS.md                    # Verified tooling, schemas, and project rules
├── clause2code/                 # Core CLI package (ingest, pipeline, verifier, benchmark, report)
├── policies/                    # DPDP Act 2023, DPDP Rules 2025, fictional Enterprise DPA
├── sample_fintech/              # Hardened PaySetu FastAPI + SQLite app (V1-V8, C1-C3)
├── eval/                        # Isolated ground_truth.json + deterministic scorer + Irys bundler
├── benchmarks/results/          # Session-1 3x3 & Session-2 amortization JSON/MD reports
├── irys_manual_eval/            # Manual Irys Web Interface input bundle + scoring sheet
├── outputs/                     # index.html, report.html, blackboard_graph.html, audit JSONs
├── docs/REAL_WORLD_AUDIT.md     # Public repo smoke test (fastapi/full-stack-fastapi-template)
├── docs/screenshots/            # Verified report & blackboard graph screenshots
├── tests/                       # 13 automated unit & integration tests
├── vercel.json / render.yaml    # Zero-build static preview configs (Vercel Edge + Render)
├── .github/workflows/pages.yml  # Automatic GitHub Pages static preview deployment
├── demo.ps1 / demo.sh           # One-command demo wrappers
├── .env.example                 # Placeholder environment config (no secrets)
└── LICENSE                      # MIT License
```

---

## Limitations & Legal Disclaimer

1. **Not legal advice:** Zero-LLM provenance verification confirms **only** that each quoted policy substring and `file:line` code span physically exists in the provided input files. It does **not** verify legal interpretation, applicability, or legal correctness.
2. **No Irys API access assumed:** Comparison with the Irys Web Interface is packaged as a manual scoring sheet ([`irys_manual_eval/`](irys_manual_eval/)); fill it in once you run the bundle inside the Irys UI.
3. **Missing-module anchoring:** On real-world repos lacking a feature entirely (e.g., `GAP-3` breach notification in `fastapi/full-stack-fastapi-template`), the model anchors the gap to the nearest utility file to satisfy `file:line` grounding.
4. **Embedding token accounting:** `gemini-embedding-001` latency is included in `simple_rag`'s `avg_time_seconds`, while `avg_total_tokens` reports API-returned generation tokens from `interactions.create`.
5. **Strict 1-to-1 scorer:** `eval/scorer.py` counts a second distinct finding on the same planted violation (e.g., plaintext DB storage vs. raw KYC logging for `V2`) as a false positive.

## Author

Built by **Atharva Kanojia** ([@kanojiaatharva](https://github.com/kanojiaatharva)) for **IRYS Presents Prove & Build (Challenge 02)**.

## License

[MIT](LICENSE) — Copyright (c) 2026 Atharva Kanojia
