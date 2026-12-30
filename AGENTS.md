# AGENTS.md

## Rules
- One working gap end to end before adding anything else. Commit each step.
- Never invent results, citations or APIs. Never commit secrets.
- If an integration takes over an hour, use the simplest fallback and document it.
- Do not assume Irys API access.

## Confirmed Tooling & Schemas

### `irys-stateful-swarms` (`github.com/dl1683/irys-stateful-swarms`, branch `master`)
- `pyproject.toml` declares `requires-python = ">=3.12,<3.14"` (note: local machine runs Python `3.14.6`).
- Standalone Blackboard MCP package lives at `packages/blackboard-mcp` and is published on npm as `@iqidis/blackboard-mcp`.
- Repository `.mcp.json` runs `irys-state` (`python -m src.mcp_server`) and `blackboard` (stdio Node server).

### `@iqidis/blackboard-mcp` (v0.2.0)
- Invocation (stdio): `npx -y @iqidis/blackboard-mcp` (configured in `.agents/mcp_config.json`).
- Storage layout: plain JSON on disk at `.blackboard/<blackboard-id>/state.json` (plus `snapshots/` and `exports/`).
- Confirmed 14 tools:
  - Core workflow: `bb_create`, `bb_add_document`, `bb_add_entries`, `bb_add_signal`, `bb_iterate`
  - Inspection: `bb_list`, `bb_get_state`, `bb_search`, `bb_mark_read`
  - Synthesis: `bb_convergence`, `bb_synthesis`
  - Persistence & visualization: `bb_snapshot`, `bb_diagram`, `bb_export`
- Entry types: `observation`, `analysis`, `calculation`, `strategy`, `gap`.
- Entry statuses: `active`, `disputed`, `superseded`, `retracted`.
- Signal types: `question`, `convergence_gap`, `contradiction_resolution`, `source_gap` (statuses: `open`, `addressed`, `expired`).
- Resolving gaps: call `bb_add_entries` with `supersedes_entries` (marks prior entry `superseded`) and `addresses_signals` (marks open signal `addressed`).

### Gemini API (`google-genai` >= 3.8.0; installed `3.9.0`)
- Interactions API: `client = genai.Client()`, `client.interactions.create(model="gemini-helium", input=..., response_format={"type": "text", "mime_type": "application/json", "schema": ...})`.
- Usage fields on `interaction.usage`: `total_input_tokens`, `total_output_tokens`, `total_tokens` (plus optional `total_cached_tokens`, `total_thought_tokens`, `total_tool_use_tokens`).
- Secret handling: read `GEMINI_API_KEY` from environment or local `.env` (never commit `.env`).

### Input Isolation
- `ground_truth.json` must never be placed in or read by the audit pipeline's input directories. It is strictly for evaluation/benchmark scoring after an audit completes.
