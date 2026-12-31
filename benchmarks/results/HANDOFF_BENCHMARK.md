# Session-2 Handoff Amortization Benchmark

- **Model:** `gemini-3.5-flash-lite`
- **Blackboard ID reused:** `bda2a80b`
- **Runs per method:** 3
- **Task:** Produce concrete code fixes + pytest plans for 2 remediations (`routes_admin.py` log purge + `routes_onboarding.py` bundled marketing consent).

## Mean Across Runs

| Mode | Policy Files Read | Code Files Read | Avg Input Tok | Avg Output Tok | Avg Total Tok | Avg Time (s) |
|---|---:|---:|---:|---:|---:|---:|
| Stateless Handoff (re-reads everything) | 3 | 8 | 10,709 | 406 | 11,115 | 4.8 |
| **Blackboard MCP Handoff (Session 2)** | **0** | **2** | **4,772** | **403** | **5,175** | **9.0** |

- **Input token savings:** 5,937 tokens (55.4% reduction)
- **Total token savings:** 5,940 tokens (53.4% reduction)
