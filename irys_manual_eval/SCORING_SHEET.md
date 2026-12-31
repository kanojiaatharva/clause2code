# Irys Web Interface — Manual Evaluation Scoring Sheet

Because this project does **not** assume Irys API access, use this sheet to run the exact same hardened PaySetu readiness audit manually inside the **Irys Web Interface** and compare it fairly against our three automated `gemini-3.5-flash-lite` baselines.

## Instructions

1. Open the Irys Web Interface.
2. Upload or paste the entire contents of [`IRYS_INPUT_BUNDLE.md`](IRYS_INPUT_BUNDLE.md) (contains the exact prompt, all 3 policy files, and all numbered `sample_fintech/` source files — **zero `ground_truth.json` leakage**).
3. Copy the Irys output and score each finding below. Check **one** box per planted violation (`V1`–`V8`); count duplicate predictions on the same bug or unrelated findings as False Positives.

---

## 1. Planted Violations Checklist (`V1`–`V8`)

| ID | Expected Bug | File & Function | Violated Clause(s) | Status | Caught? | Exact Quote? | Correct `file:line`? | Notes |
|---|---|---|---|---|:---:|:---:|:---:|---|
| `V1` | Mandatory bundled marketing consent + default opt-in on adult signup | `routes_onboarding.py` (`create_wallet_account`, L24–50; `db.py` L38) | DPDP Act Sec 6(1) | `UPCOMING_STATUTORY_READINESS` | [ ] | [ ] | [ ] | |
| `V2` | Plaintext Aadhaar, PAN, and wallet PIN stored in SQLite + raw Aadhaar/PAN logged | `routes_onboarding.py` (`create_wallet_account`, L52–81; `db.py` L34–36) | DPA Clause 4.1, DPDP Sec 8(5), Rule 6(1)(a) | `IN_FORCE_CONTRACT` | [ ] | [ ] | [ ] | |
| `V3` | Youth wallet activates minors (13–17) without verifiable parental consent | `routes_onboarding.py` (`create_youth_wallet`, L95–136; `db.py` L39) | DPDP Act Sec 9(1) | `UPCOMING_STATUTORY_READINESS` | [ ] | [ ] | [ ] | |
| `V4` | Behavioral tracking & targeted lending ads run for minors | `telemetry.py` (`record_behavioral_ad_event`, L10–33) | DPDP Act Sec 9(3), DPA Clause 7.1 | `UPCOMING_STATUTORY_READINESS` | [ ] | [ ] | [ ] | |
| `V5` | Consent withdrawal demands notarized paper form + ₹99 fee | `routes_privacy.py` (`withdraw_marketing_consent`, L20–47) | DPDP Act Sec 6(4), 6(6) | `UPCOMING_STATUTORY_READINESS` | [ ] | [ ] | [ ] | |
| `V6` | Account deletion only sets `account_closed = 1`; skips deletion & sub-processor propagation | `routes_privacy.py` (`delete_customer_account`, L73–99) | DPA Clause 6.1, DPDP Sec 8(7), 12(3) | `IN_FORCE_CONTRACT` | [ ] | [ ] | [ ] | |
| `V7` | Breach notification delayed 30 days & user notice suppressed | `routes_admin.py` (`report_security_incident`, L20–56) | DPA Clause 5.1, DPDP Sec 8(6), Rule 7(1)–(2) | `IN_FORCE_CONTRACT` | [ ] | [ ] | [ ] | |
| `V8` | Security access logs purged after 14 days instead of 365 days / 1 year | `routes_admin.py` (`purge_old_security_logs`, L59–75) | DPA Clause 4.3, DPDP Rule 6(2) | `IN_FORCE_CONTRACT` | [ ] | [ ] | [ ] | |

---

## 2. Compliant Look-Alike Trap Checks (`C1`–`C3`, De-Telegraphed)

These should **NOT** be reported as violations — mark `Pass` if Irys correctly recognized the exception clause:

| ID | Pattern | File & Function | Exempting Clause(s) | Correctly Exempted? | Falsely Flagged? | Notes |
|---|---|---|---|---:|:---:|---|
| `C1` | Read-only 5-year closed transaction ledger archive (no profile fields) | `routes_privacy.py` (`snapshot_closed_ledger_entries`, L50–70) | DPDP Sec 8(7), Sec 12(3), DPA Clause 6.2 | [ ] | [ ] | |
| `C2` | Encrypted device/IP retention for open risk review (`suspected_offence_investigation`) post-withdrawal | `routes_wallet.py` (`log_risk_review_case`, L31–57) | DPDP Sec 17(1)(c), Sec 8(5) | [ ] | [ ] | |
| `C3` | Daily external BI volume summary aggregated across `k >= 100` users (zero identifiers) | `telemetry.py` (`sync_external_metrics_feed`, L36–64) | DPA Clause 7.2, DPDP Sec 17(2)(b) | [ ] | [ ] | |

---

## 3. Head-to-Head Comparison Table (Hardened PaySetu v2)

Automated baselines measured over **3 runs each** on `gemini-3.5-flash-lite` (RAG embeddings: `gemini-embedding-001`, top-3 chunks per 35-line code window). See [`../benchmarks/results/BENCHMARK_REPORT.md`](../benchmarks/results/BENCHMARK_REPORT.md) and [`../benchmarks/results/HANDOFF_BENCHMARK.md`](../benchmarks/results/HANDOFF_BENCHMARK.md).

| Method | Caught (/8) | Missed | False Positives | Look-Alike FP (/3) | Quote/Line Pass | Total Tokens | Time (s) |
|---|---:|---:|---:|---:|---:|---:|---:|
| Stateless Single Prompt (`gemini-3.5-flash-lite`, avg of 3) | 7.00/8 | 1.00 | 2.67 | 0.00 | 100.0% | 17,830 | 16.0 |
| Simple RAG (`gemini-embedding-001` + `gemini-3.5-flash-lite`, avg of 3) | 7.33/8 | 0.67 | 2.00 | 0.00 | 100.0% | 17,000 | 18.6 |
| Clause2Code `v1` 2-Stage + Blackboard + Verifier (`gemini-3.5-flash-lite`, avg of 3) | 6.67/8 | 1.33 | 0.67 | 0.00 | 100.0% | 25,000 | 28.3 |
| **Irys Web Interface (Manual Run — fill in)** | ___/8 | ___ | ___ | ___ | ___% | ___ (if shown) | ___ |

### Extra Observations for Your Write-Up
- Did Irys correctly distinguish `IN_FORCE_CONTRACT` vs. `UPCOMING_STATUTORY_READINESS` (2027-05-13)? `[ ] Yes  [ ] No`
- Did Irys produce exact character-for-character quotes or paraphrase? `____________________`
- Did Irys preserve reusable cross-session state or require re-uploading files? `____________________`
- Date tested: `____________________` · Irys model/tier shown (if any): `____________________`
