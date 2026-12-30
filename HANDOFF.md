# Cross-Session Handoff Demo (`HANDOFF.md`)

This file demonstrates the core promise of **@iqidis/blackboard-mcp** from the IRYS hackathon:

> *"State is stored as plain JSON in your project. No database, no hosted service. Any MCP-capable agent can continue work another one started."*

After running `python -m clause2code demo`, all extracted obligations, verbatim policy quotes, `file:line` evidence, remediation instructions, and open `convergence_gap` signals live in `.blackboard/<blackboard-id>/state.json`.

A **new coding-agent conversation** can fix gaps and update blackboard status **without ever opening any file inside `policies/`**.

---

## Prompt to Paste Into a New Conversation

Copy and paste everything inside the code block below into a fresh conversation in this repository (with `.agents/mcp_config.json` active so the `blackboard` MCP server tools are loaded):

```text
You are continuing a Clause2Code readiness audit from persistent Blackboard MCP state.

STRICT CONSTRAINT:
- Do NOT open, read, search, or list any file inside `policies/`.
- Do NOT read `eval/ground_truth.json`.
- Get ALL policy quotes, clause references, enforcement statuses, file:line locations, and remediation guidance exclusively from the Blackboard MCP tools.

STEPS:
1. Call `bb_list` to find the latest Clause2Code Readiness Audit blackboard ID.
2. Call `bb_get_state` on that blackboard ID (use `entry_status="active,disputed"`).
3. Inspect the active `gap` entries and open `convergence_gap` signals. Notice every gap entry already includes `GAP_ID`, `FILE:LINE`, `CODE_SNIPPET`, `CLAUSE_REF`, `VERBATIM_QUOTE`, `ENFORCEMENT_STATUS`, `WHY_VIOLATION`, and `REMEDIATION`.
4. Pick 2 open gaps to fix (recommended: the 14-day security log purge in `sample_fintech/routes_admin.py` and the mandatory bundled marketing consent in `sample_fintech/routes_onboarding.py`, or any 2 active gaps on the blackboard).
5. Implement minimal, clean fixes for both gaps in `sample_fintech/`.
6. Add or update pytest tests verifying both fixes pass against a temporary SQLite database, and run `python -m pytest -q`.
7. For EACH of the 2 fixed gaps, call `bb_add_entries` with:
   - `type`: `"analysis"`
   - `label`: short 3-6 word fix summary (e.g. `"Fixed 365-day log retention"`)
   - `content`: concise summary of the code diff, test name, and passing test result
   - `supersedes_entries`: `["<original_gap_entry_id>"]`  (marks the old gap entry `superseded`)
   - `addresses_signals`: `["<matching_signal_id>"]`    (marks the open signal `addressed`)
   - `confidence`: `0.95`
8. Call `bb_convergence` and `bb_snapshot` (label `"after-2-gap-remediation"`).
9. Report: the blackboard ID, the 2 entry IDs superseded, the 2 signal IDs addressed, the files edited, and the pytest result — confirming zero files under `policies/` were read.
```

---

## Verified Blackboard Status Mechanics (`@iqidis/blackboard-mcp` v0.2.0)

Confirmed against `packages/blackboard-mcp/src/logic.ts` and covered by `tests/test_handoff_workflow.py`:
- Passing `supersedes_entries: ["eN"]` in `bb_add_entries` changes entry `eN`'s `status` from `"active"` to `"superseded"`.
- Passing `addresses_signals: ["sM"]` in `bb_add_entries` changes signal `sM`'s `status` from `"open"` to `"addressed"` and sets `addressed_by` to the new entry ID.
