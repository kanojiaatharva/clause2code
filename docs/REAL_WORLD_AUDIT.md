# Real-World Readiness Smoke Test: `fastapi/full-stack-fastapi-template`

To validate Clause2Code outside our synthetic `sample_fintech/` testbed, we ran the exact same `clause2code audit` + `clause2code verify` pipeline against the official FastAPI full-stack starter repository.

> **Disclaimer:** `fastapi/full-stack-fastapi-template` is a general-purpose MIT-licensed starter template, **not** an Indian fintech production app. Only the two official statutory excerpt files (`01_dpdp_act_2023_excerpts.md` and `02_dpdp_rules_2025_excerpts.md`, **UPCOMING_STATUTORY_READINESS** effective **2027-05-13**) were passed as inputs — our fictional Acme Enterprise DPA was excluded. Zero-LLM provenance verification confirms quote and `file:line` existence only, **not** legal correctness.

## Run Metadata

| Field | Value |
|---|---|
| Upstream Repository | [`fastapi/full-stack-fastapi-template`](https://github.com/fastapi/full-stack-fastapi-template) (MIT License) |
| Commit Audited | `7578e890e346fad139e34ce8900fd6b72ef7ccb1` |
| Directory Audited | `backend/app` (**25 Python files**, **1,513 lines**) |
| Policies Passed | `01_dpdp_act_2023_excerpts.md` + `02_dpdp_rules_2025_excerpts.md` |
| Model | `gemini-3.5-flash-lite` |
| Obligations / Verdicts | `9` extracted / `9` evaluated |
| Gaps / Compliant Observations | `6` gaps / `1` compliant observation |
| Zero-LLM Provenance Check | **`6/6` passed (`100%`, 0 LLM calls, exit code `0`)** |
| Total Tokens | `32,514` (`5,072` Stage 1 + `27,442` Stage 2) |
| Runtime | `20.1s` (audit stages) |
| Raw Outputs | [`outputs/real_world_fastapi_audit.json`](../outputs/real_world_fastapi_audit.json) · [`outputs/real_world_fastapi_verify.json`](../outputs/real_world_fastapi_verify.json) |

## Verified Readiness Findings (`6/6` Quote & `file:line` Pass)

| Gap ID | Severity | Clause | Location | Finding |
|---|---|---|---|---|
| `GAP-1` | `high` | DPDP Act `Section 6(1)` | `api/routes/users.py:146-159` | User registration creates accounts without capturing explicit affirmative, informed consent. |
| `GAP-2` | `medium` | DPDP Act `Section 6(4) & 6(6)` | `api/routes/users.py:132-143` | No standalone consent-withdrawal route; withdrawal is conflated with full `DELETE /me` account deletion. |
| `GAP-3` | `critical` | DPDP Act `Section 8(6)` | `api/routes/utils.py:29-31` | No personal data breach detection or DPBI/user intimation logic exists anywhere in the template. |
| `GAP-4` | `high` | DPDP Act `Section 8(7)` | `api/routes/users.py:214-231` | User deletion cascades local items but has no retention-exception check or external processor erasure hook. |
| `GAP-5` | `high` | DPDP Act `Section 9(1), 9(2) & 9(3)` | `api/routes/private.py:23-36` | Private/public user creation performs no age gate or verifiable parental/guardian consent check. |
| `GAP-6` | `high` | DPDP Rules `Rule 6(1)(a), (c) & 6(2)` | `core/config.py:33-40` | Configuration sets database URL schemes without application-level encryption-at-rest, masking, or 1-year log retention controls. |

## Compliant Observation Identified

- **`OK-1` (`core/security.py:11-16`, `Section 8(5)`):** Recognized **Argon2 + Bcrypt password hashing** as satisfying reasonable credential safeguards rather than flagging it as a security violation.

## Honest Assessment of Real-World Signal vs. Noise

- **Strong signal:** Correctly surfaced `core/security.py` Argon2/Bcrypt as compliant and flagged real readiness omissions (`users.py` registration consent, deletion processor sync, missing age gate, and missing 1-year access-log / encryption controls) across 1,513 lines of unfamiliar code with **zero hallucinated quotes or bad line numbers**.
- **Known limitation (missing-feature anchoring):** Because `Section 8(6)` breach notification simply does not exist in a generic starter template, the model anchored `GAP-3` to `api/routes/utils.py:29-31` (an unrelated utility route) to satisfy `file:line` grounding. A future improvement is allowing a dedicated `location_type: "missing_module"` state for absent capabilities instead of forcing a file anchor.
