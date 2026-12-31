# Clause2Code — Honest Walkthrough

## 1. What Works (Verified)

- **One-command end-to-end demo (`python -m clause2code demo` / `./demo.ps1` / `./demo.sh`):**
  Ingests `policies/` + `sample_fintech/`, extracts structured obligations and exception clauses via Gemini (`gemini-3.5-flash-lite`), traces `file:line` gaps and compliant look-alikes, runs the zero-LLM verifier, persists typed state + open `convergence_gap` signals via `@iqidis/blackboard-mcp` (`bb_create`, `bb_add_document`, `bb_mark_read`, `bb_add_entries`, `bb_add_signal`, `bb_iterate`, `bb_snapshot`, `bb_convergence`, `bb_export`), and generates `outputs/report.html` + `outputs/blackboard_graph.html`.
- **Zero-LLM provenance verifier (`clause2code/verifier.py`):**
  Imports zero LLM SDKs (`tests/test_vertical_slice.py` asserts this). Caught a real silent 3-word omission in `03_acme_enterprise_dpa.md` Clause 5.1 during Benchmark Run 2 (`5/6` passed).
- **Fictional PaySetu app + isolated ground truth:**
  8 planted violations (`V1`–`V8`) and 3 compliant look-alikes (`C1`–`C3`). `eval/ground_truth.json` lives strictly outside `policies/` and `sample_fintech/`, and `clause2code/ingest.py` refuses any file containing `ground_truth`.
- **Readiness audit framing:**
  Explicitly distinguishes `IN_FORCE_STATUTORY` (Rules 1, 2, 17–21 from 2025-11-13; Rule 4 from 2026-11-13), `IN_FORCE_CONTRACT` (fictional Enterprise DPA from 2026-01-15), and `UPCOMING_STATUTORY_READINESS` (DPDP substantive duties from 2027-05-13).
- **3×3 live benchmark (`benchmarks/results/BENCHMARK_REPORT.md`):**
  Completed all 9 live `v1` runs on `gemini-3.5-flash-lite` (after fine-tuning `ObligationVerdict` checklist + deterministic Stage-1 quote grounding): Clause2Code jumped from **`6.00/8` → `7.33/8` caught**, **`94.4%` → `100.0%` quote/line pass**, and achieved the **lowest avg FP (`1.00`)** vs. Simple RAG (`1.67`) and Stateless (`2.67`).
- **Offline `pytest` suite:**
  All **13 tests** pass (`test_vertical_slice.py`, `test_fintech_app.py`, `test_verifier_and_report.py`, `test_handoff_workflow.py`), including unit tests for deterministic quote grounding and the HTML Obligation Coverage Matrix.
- **Clean-clone verified:**
  Tested in an isolated temporary clone with `.env` absent, zero secret hits, full `pytest` pass, and live `demo` run.

---

## 2. What Doesn't / Known Limitations

- **Provenance ≠ Legal Correctness:**
  `verifier.py` only confirms text and line spans exist; it cannot verify legal interpretation, applicability, or statutory nuance.
- **Remaining `V3` miss variance on `gemini-3.5-flash-lite`:**
  Even after `v1` fine-tuning lifted Clause2Code from `6.00/8` → `7.33/8`, it still missed `V3` (minor onboarding parental consent) in 2 of 3 benchmark runs and in the latest single demo run (`7/8` caught). On `gemini-helium` it caught `8/8`.
- **No automated Irys API run:**
  Because no Irys API credentials were assumed or provided, the Irys comparison is delivered as a manual pack (`irys_manual_eval/IRYS_INPUT_BUNDLE.md` + `SCORING_SHEET.md`).
- **Single-repo / small-corpus scale:**
  `sample_fintech/` is ~380 lines of Python across 8 files. Larger production repos would need AST/module sharding so prompts stay within context budgets.
- **`gemini-helium` Free Tier daily limit:**
  Hit `429` (`20 requests per day on Free Tier`) during initial benchmarking; default model was switched to `gemini-3.5-flash-lite`.
- **Third-party dependency warnings:**
  `sample_fintech/app.py` was upgraded to FastAPI's modern `lifespan` handler; remaining warnings come from Starlette/FastAPI internals and `pytest-asyncio` under Python 3.14.

---

## 3. What You Must Do Next

1. **Rotate / Revoke the Gemini API Key You Pasted in Chat:**
   Even though `.env` is gitignored and verified absent from every commit, treat any key pasted in chat as exposed and regenerate it in Google AI Studio.
2. **Run the Manual Irys Web Interface Test:**
   Upload/paste [`irys_manual_eval/IRYS_INPUT_BUNDLE.md`](../irys_manual_eval/IRYS_INPUT_BUNDLE.md) into the Irys Web Interface and fill in the bottom row of [`irys_manual_eval/SCORING_SHEET.md`](../irys_manual_eval/SCORING_SHEET.md).
3. **Optional Live Handoff Video Take:**
   Open a fresh conversation in this repo, paste the prompt inside [`HANDOFF.md`](../HANDOFF.md), and record the agent fixing 2 gaps using only `@iqidis/blackboard-mcp` without opening `policies/`.
4. **Push to GitHub (Public Repo):**
   Create a GitHub repository, push `master`, and replace `<YOUR_GITHUB_URL>` in [`docs/SUBMISSION_KIT.md`](SUBMISSION_KIT.md).
5. **Record the 2-Minute Demo Video & Submit:**
   Follow the timestamped script in [`docs/SUBMISSION_KIT.md`](SUBMISSION_KIT.md), publish the LinkedIn post / X thread (GTM counts heavily in IRYS judging!), and paste the submission text on Hack2skill.
