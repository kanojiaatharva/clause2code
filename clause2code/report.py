"""Self-contained static HTML report generator for Clause2Code readiness audits."""

from __future__ import annotations

import html
import json
from pathlib import Path
from typing import Any

from .models import PROVENANCE_DISCLAIMER, AuditOutput


def _esc(val: object) -> str:
    return html.escape(str(val or ""), quote=True)


def _status_badge(status: str) -> str:
    if status == "IN_FORCE_CONTRACT":
        return '<span class="badge badge-danger">IN FORCE · CONTRACT</span>'
    if status == "IN_FORCE_STATUTORY":
        return '<span class="badge badge-warn">IN FORCE · STATUTORY</span>'
    return '<span class="badge badge-info">READINESS · 2027-05-13</span>'


def _severity_badge(sev: str) -> str:
    cls = {
        "critical": "sev-critical",
        "high": "sev-high",
        "medium": "sev-medium",
        "low": "sev-low",
    }.get(sev.lower(), "sev-medium")
    return f'<span class="badge {cls}">{_esc(sev.upper())}</span>'


def _verdict_badge(verdict: str) -> str:
    cls_map = {
        "violated": ("badge-fail", "VIOLATED"),
        "exempt": ("badge-pass", "EXEMPT"),
        "compliant": ("badge-pass", "COMPLIANT"),
        "not_applicable": ("badge-info", "N/A"),
    }
    cls, label = cls_map.get(verdict.lower(), ("badge-warn", verdict.upper()))
    return f'<span class="badge {cls}">{_esc(label)}</span>'


def _render_coverage_matrix(audit: AuditOutput) -> str:
    if not audit.obligation_verdicts:
        return ""
    ob_map = {ob.obligation_id: ob for ob in audit.obligations}
    counts = {"violated": 0, "exempt": 0, "compliant": 0, "not_applicable": 0}
    rows = []
    for v in audit.obligation_verdicts:
        counts[v.verdict] = counts.get(v.verdict, 0) + 1
        ob = ob_map.get(v.obligation_id)
        section = f"{ob.document} · {ob.section}" if ob else "—"
        status_html = _status_badge(ob.enforcement_status) if ob else "—"
        locs = ", ".join(f"<code>{_esc(loc)}</code>" for loc in v.locations) if v.locations else "—"
        rows.append(
            f"""
            <tr>
              <td><code>{_esc(v.obligation_id)}</code></td>
              <td>{_esc(section)}</td>
              <td>{status_html}</td>
              <td>{_verdict_badge(v.verdict)}</td>
              <td>{locs}</td>
              <td>{_esc(v.note)}</td>
            </tr>
            """
        )
    summary = (
        f"{len(audit.obligation_verdicts)} obligations evaluated · "
        f"{counts['violated']} violated · {counts['exempt']} exempt · "
        f"{counts['compliant']} compliant · {counts['not_applicable']} N/A"
    )
    return f"""
    <section class="card">
      <div class="section-head">
        <h2>Obligation Coverage Matrix</h2>
        <span class="sub">{_esc(summary)}</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>ID</th>
              <th>Policy Section</th>
              <th>Status</th>
              <th>Verdict</th>
              <th>Locations</th>
              <th>Note</th>
            </tr>
          </thead>
          <tbody>
            {''.join(rows)}
          </tbody>
        </table>
      </div>
    </section>
    """


def _render_benchmark_section(bench_data: dict[str, Any] | None) -> str:
    if not bench_data:
        return """
        <section class="card muted-card">
          <h2>Benchmark Comparison (Pending)</h2>
          <p class="sub">Run <code>python -m clause2code benchmark</code> to populate the 3×3 comparison table (Stateless Prompt vs. Simple RAG vs. Clause2Code).</p>
        </section>
        """
    summary = bench_data.get("summary", {})
    rows = []
    labels = {
        "stateless_prompt": "Stateless Single Prompt",
        "simple_rag": "Simple RAG (Top-3 Embeddings)",
        "clause2code": "Clause2Code (2-Stage + Blackboard + Verifier)",
    }
    for key in ("stateless_prompt", "simple_rag", "clause2code"):
        m = summary.get(key)
        if not m:
            continue
        rows.append(
            f"""
            <tr>
              <td><strong>{_esc(labels.get(key, key))}</strong></td>
              <td>{m['avg_caught']:.2f} / {m['total_planted']}</td>
              <td>{m['avg_missed']:.2f}</td>
              <td>{m['avg_false_positives']:.2f}</td>
              <td>{m['avg_lookalike_fp']:.2f}</td>
              <td>{m['avg_verification_pass_rate'] * 100:.1f}%</td>
              <td>{m['avg_total_tokens']:,.0f}</td>
              <td>{m['avg_time_seconds']:.1f}s</td>
            </tr>
            """
        )
    return f"""
    <section class="card">
      <div class="section-head">
        <h2>3×3 Benchmark Results</h2>
        <span class="sub">Model: <code>{_esc(bench_data.get('model', ''))}</code> · Embedding: <code>{_esc(bench_data.get('embedding_model', 'gemini-embedding-001'))}</code> · {bench_data.get('runs_per_method', 3)} runs each</span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Method</th>
              <th>Avg Caught</th>
              <th>Avg Missed</th>
              <th>Avg False Pos</th>
              <th>Look-Alike FP</th>
              <th>Quote/Line Pass</th>
              <th>Avg Tokens</th>
              <th>Avg Time</th>
            </tr>
          </thead>
          <tbody>
            {''.join(rows)}
          </tbody>
        </table>
      </div>
      <p class="footnote">Manual Irys Web Interface test pack and scoring sheet are available in <code>irys_manual_eval/</code>.</p>
    </section>
    """


def _render_handoff_benchmark_section(handoff_data: dict[str, Any] | None) -> str:
    if not handoff_data:
        return ""
    s = handoff_data.get("summary", {})
    st = s.get("stateless_handoff")
    bb = s.get("blackboard_handoff")
    if not st or not bb:
        return ""
    in_pct = s.get("input_token_reduction_pct", 0.0)
    tot_pct = s.get("total_token_reduction_pct", 0.0)
    return f"""
    <section class="card">
      <div class="section-head">
        <h2>Session-2 Handoff Amortization Benchmark</h2>
        <span class="sub">Reusing Blackboard ID <code>{_esc(handoff_data.get('blackboard_id', ''))}</code> · {handoff_data.get('runs_per_method', 3)} runs each · <strong>{in_pct:.1f}% fewer input tokens</strong> / <strong>{tot_pct:.1f}% fewer total tokens</strong></span>
      </div>
      <div class="table-wrap">
        <table>
          <thead>
            <tr>
              <th>Remediation Mode</th>
              <th>Policy Files Read</th>
              <th>Code Files Read</th>
              <th>Avg Input Tok</th>
              <th>Avg Output Tok</th>
              <th>Avg Total Tok</th>
              <th>Avg Time</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td>Stateless Handoff (re-reads everything)</td>
              <td>{st['policy_files_read']}</td>
              <td>{st['code_files_read']}</td>
              <td>{st['avg_input_tokens']:,.0f}</td>
              <td>{st['avg_output_tokens']:,.0f}</td>
              <td>{st['avg_total_tokens']:,.0f}</td>
              <td>{st['avg_time_seconds']:.1f}s</td>
            </tr>
            <tr>
              <td><strong>Blackboard MCP Handoff (Session 2)</strong></td>
              <td><strong>{bb['policy_files_read']}</strong></td>
              <td><strong>{bb['code_files_read']}</strong></td>
              <td><strong>{bb['avg_input_tokens']:,.0f}</strong></td>
              <td><strong>{bb['avg_output_tokens']:,.0f}</strong></td>
              <td><strong>{bb['avg_total_tokens']:,.0f}</strong></td>
              <td><strong>{bb['avg_time_seconds']:.1f}s</strong></td>
            </tr>
          </tbody>
        </table>
      </div>
    </section>
    """


def generate_html_report(
    audit: AuditOutput,
    output_path: Path,
    benchmark_json_path: Path | None = None,
    handoff_benchmark_json_path: Path | None = None,
) -> Path:
    verification = audit.verification
    v_map = {item.gap_id: item for item in (verification.items if verification else [])}

    in_force_count = sum(1 for g in audit.gaps if g.enforcement_status != "UPCOMING_STATUTORY_READINESS")
    upcoming_count = sum(1 for g in audit.gaps if g.enforcement_status == "UPCOMING_STATUTORY_READINESS")
    pass_count = verification.passed_gaps if verification else 0
    total_gaps = len(audit.gaps)
    pass_pct = (verification.pass_rate * 100) if verification else 0.0

    bench_data: dict[str, Any] | None = None
    if benchmark_json_path and benchmark_json_path.is_file():
        bench_data = json.loads(benchmark_json_path.read_text(encoding="utf-8"))

    handoff_data: dict[str, Any] | None = None
    hb_path = handoff_benchmark_json_path
    if hb_path is None and benchmark_json_path is not None:
        candidate = benchmark_json_path.parent / "handoff_benchmark.json"
        if candidate.is_file():
            hb_path = candidate
    if hb_path and hb_path.is_file():
        handoff_data = json.loads(hb_path.read_text(encoding="utf-8"))

    gap_cards = []
    for g in audit.gaps:
        vi = v_map.get(g.gap_id)
        if vi and vi.passed:
            ver_badge = f'<span class="badge badge-pass">PROVENANCE PASS · quote={_esc(vi.quote_match_mode)} · lines={_esc(vi.matched_line_span)}</span>'
        elif vi:
            ver_badge = f'<span class="badge badge-fail">PROVENANCE FAIL · {_esc("; ".join(vi.issues))}</span>'
        else:
            ver_badge = '<span class="badge badge-warn">UNVERIFIED</span>'

        eid = audit.blackboard.gap_to_entry_id.get(g.gap_id, "—")
        sid = audit.blackboard.gap_to_signal_id.get(g.gap_id, "—")

        gap_cards.append(
            f"""
            <article class="gap-card" data-status="{_esc(g.enforcement_status)}" data-severity="{_esc(g.severity)}">
              <div class="gap-header">
                <div>
                  <span class="gap-id">{_esc(g.gap_id)}</span>
                  <h3>{_esc(g.title)}</h3>
                </div>
                <div class="badge-row">
                  {_severity_badge(g.severity)}
                  {_status_badge(g.enforcement_status)}
                  {ver_badge}
                </div>
              </div>
              <div class="meta-line">
                <span><strong>Policy:</strong> {_esc(g.document)} · {_esc(g.section)}</span>
                <span><strong>Code:</strong> <code>{_esc(g.file_path)}:{g.start_line}-{g.end_line}</code></span>
                <span><strong>Blackboard:</strong> entry <code>{_esc(eid)}</code> · signal <code>{_esc(sid)}</code></span>
              </div>
              <blockquote class="quote">"{_esc(g.verbatim_quote)}"</blockquote>
              <pre class="code"><code>{_esc(g.code_snippet)}</code></pre>
              <div class="details-grid">
                <div>
                  <h4>Why it violates</h4>
                  <p>{_esc(g.why_violation)}</p>
                </div>
                <div>
                  <h4>Exception check</h4>
                  <p>{_esc(g.exception_analysis)}</p>
                </div>
              </div>
              <div class="remediation">
                <h4>Agent-ready remediation</h4>
                <p>{_esc(g.remediation_steps)}</p>
              </div>
            </article>
            """
        )

    lookalike_cards = []
    for ok in audit.compliant_lookalikes:
        lookalike_cards.append(
            f"""
            <article class="ok-card">
              <div class="gap-header">
                <div>
                  <span class="ok-id">{_esc(ok.observation_id)}</span>
                  <h3>{_esc(ok.title)}</h3>
                </div>
                <span class="badge badge-pass">EXEMPT / COMPLIANT</span>
              </div>
              <div class="meta-line">
                <span><strong>Code:</strong> <code>{_esc(ok.file_path)}:{ok.start_line}-{ok.end_line}</code></span>
                <span><strong>Clause:</strong> {_esc(ok.related_section)}</span>
                <span><strong>Exception:</strong> {_esc(ok.exception_applied)}</span>
              </div>
              <pre class="code"><code>{_esc(ok.code_snippet)}</code></pre>
              <p>{_esc(ok.reasoning)}</p>
            </article>
            """
        )

    graph_link = ""
    if audit.blackboard.graph_export_path:
        graph_name = Path(audit.blackboard.graph_export_path).name
        graph_link = f'<a class="btn-link" href="{_esc(graph_name)}">Open Blackboard Graph</a>'

    disclaimer = verification.disclaimer if verification else PROVENANCE_DISCLAIMER
    bb_id_display = audit.blackboard.blackboard_id or "none"

    html_doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Clause2Code Readiness Audit Report</title>
<style>
  :root {{
    --bg: #f6f7f9;
    --surface: #ffffff;
    --ink: #111827;
    --muted: #5b6472;
    --line: #e2e6ec;
    --accent: #0f4c81;
    --pass-bg: #e7f6ee; --pass-ink: #0f5132;
    --fail-bg: #fdecec; --fail-ink: #842029;
    --warn-bg: #fff5e1; --warn-ink: #7a4f01;
    --info-bg: #e8f1fb; --info-ink: #0f4c81;
    --code-bg: #0f172a; --code-ink: #e2e8f0;
  }}
  * {{ box-sizing: border-box; }}
  body {{
    margin: 0; font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    background: var(--bg); color: var(--ink); line-height: 1.5;
  }}
  .wrap {{ max-width: 1120px; margin: 0 auto; padding: 28px 20px 60px; }}
  header.hero {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
    padding: 24px 28px; margin-bottom: 18px;
    display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap;
  }}
  .eyebrow {{ font-size: 12px; letter-spacing: 0.08em; text-transform: uppercase; color: var(--accent); font-weight: 700; margin-bottom: 6px; }}
  h1 {{ margin: 0 0 6px; font-size: 28px; line-height: 1.2; }}
  .sub {{ color: var(--muted); font-size: 14px; margin: 0; }}
  .btn-link {{
    display: inline-block; padding: 9px 14px; background: var(--accent); color: #fff;
    text-decoration: none; border-radius: 8px; font-size: 14px; font-weight: 600;
  }}
  .disclaimer {{
    background: #fffbeb; border: 1px solid #f6d57a; color: #713f12;
    border-radius: 10px; padding: 12px 16px; font-size: 13.5px; margin-bottom: 18px;
  }}
  .kpi-grid {{
    display: grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
    gap: 12px; margin-bottom: 18px;
  }}
  .kpi {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 10px; padding: 16px;
  }}
  .kpi .label {{ font-size: 12px; color: var(--muted); text-transform: uppercase; letter-spacing: 0.04em; }}
  .kpi .value {{ font-size: 26px; font-weight: 700; margin-top: 4px; }}
  .card {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
    padding: 20px 24px; margin-bottom: 18px;
  }}
  .section-head {{ display: flex; justify-content: space-between; align-items: baseline; flex-wrap: wrap; gap: 8px; margin-bottom: 12px; }}
  h2 {{ margin: 0 0 12px; font-size: 20px; }}
  .table-wrap {{ overflow-x: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: 14px; }}
  th, td {{ text-align: left; padding: 10px 12px; border-bottom: 1px solid var(--line); }}
  th {{ font-size: 12px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); background: #fafbfc; }}
  .filter-bar {{ display: flex; gap: 8px; flex-wrap: wrap; margin-bottom: 14px; }}
  .filter-btn {{
    border: 1px solid var(--line); background: var(--surface); color: var(--ink);
    padding: 6px 12px; border-radius: 999px; cursor: pointer; font-size: 13px; font-weight: 600;
  }}
  .filter-btn.active {{ background: var(--accent); color: #fff; border-color: var(--accent); }}
  .gap-card, .ok-card {{
    background: var(--surface); border: 1px solid var(--line); border-radius: 12px;
    padding: 18px 22px; margin-bottom: 14px;
  }}
  .ok-card {{ border-left: 4px solid #16a34a; }}
  .gap-card {{ border-left: 4px solid var(--accent); }}
  .gap-header {{ display: flex; justify-content: space-between; align-items: flex-start; gap: 12px; flex-wrap: wrap; }}
  .gap-header h3 {{ margin: 2px 0 0; font-size: 17px; }}
  .gap-id, .ok-id {{ font-size: 12px; font-weight: 700; color: var(--accent); font-family: ui-monospace, Consolas, monospace; }}
  .ok-id {{ color: #15803d; }}
  .badge-row {{ display: flex; gap: 6px; flex-wrap: wrap; }}
  .badge {{
    display: inline-block; padding: 3px 8px; border-radius: 999px;
    font-size: 11px; font-weight: 700; letter-spacing: 0.02em;
  }}
  .badge-pass {{ background: var(--pass-bg); color: var(--pass-ink); }}
  .badge-fail {{ background: var(--fail-bg); color: var(--fail-ink); }}
  .badge-danger {{ background: var(--fail-bg); color: var(--fail-ink); }}
  .badge-warn {{ background: var(--warn-bg); color: var(--warn-ink); }}
  .badge-info {{ background: var(--info-bg); color: var(--info-ink); }}
  .sev-critical {{ background: #7f1d1d; color: #fff; }}
  .sev-high {{ background: #fee2e2; color: #991b1b; }}
  .sev-medium {{ background: #fef3c7; color: #92400e; }}
  .sev-low {{ background: #e5e7eb; color: #374151; }}
  .meta-line {{
    display: flex; flex-wrap: wrap; gap: 14px; font-size: 13px; color: var(--muted);
    margin: 10px 0;
  }}
  blockquote.quote {{
    margin: 10px 0; padding: 10px 14px; background: #f8fafc;
    border-left: 3px solid var(--accent); font-size: 13.5px; color: #1e293b;
  }}
  pre.code {{
    margin: 10px 0; padding: 12px 14px; background: var(--code-bg); color: var(--code-ink);
    border-radius: 8px; overflow-x: auto; font-size: 12.5px; line-height: 1.45;
  }}
  .details-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 14px; margin-top: 10px; }}
  .details-grid h4, .remediation h4 {{ margin: 0 0 4px; font-size: 13px; text-transform: uppercase; letter-spacing: 0.04em; color: var(--muted); }}
  .details-grid p, .remediation p {{ margin: 0; font-size: 13.5px; }}
  .remediation {{ margin-top: 10px; padding: 10px 14px; background: #f0f9ff; border: 1px solid #bae6fd; border-radius: 8px; }}
  .footnote {{ font-size: 12.5px; color: var(--muted); margin: 10px 0 0; }}
  code {{ font-family: ui-monospace, SFMono-Regular, Consolas, monospace; font-size: 0.92em; }}
</style>
</head>
<body>
<div class="wrap">
  <header class="hero">
    <div>
      <div class="eyebrow">Clause2Code · Policy-to-Code Readiness Audit</div>
      <h1>PaySetu Fintech API — DPDP &amp; Enterprise DPA Report</h1>
      <p class="sub">Model: <code>{_esc(audit.model)}</code> · Blackboard ID: <code>{_esc(bb_id_display)}</code> · Tokens: <strong>{audit.usage.total_tokens:,}</strong> · Time: <strong>{audit.elapsed_seconds:.1f}s</strong></p>
    </div>
    <div>{graph_link}</div>
  </header>

  <div class="disclaimer">
    <strong>Provenance &amp; Legal Disclaimer:</strong> {_esc(disclaimer)}
  </div>

  <section class="kpi-grid">
    <div class="kpi"><div class="label">Total Gaps Reported</div><div class="value">{total_gaps}</div></div>
    <div class="kpi"><div class="label">In-Force (Contract / Active)</div><div class="value">{in_force_count}</div></div>
    <div class="kpi"><div class="label">DPDP Readiness (2027-05-13)</div><div class="value">{upcoming_count}</div></div>
    <div class="kpi"><div class="label">Zero-LLM Provenance Pass</div><div class="value">{pass_count}/{total_gaps} ({pass_pct:.0f}%)</div></div>
    <div class="kpi"><div class="label">Compliant Look-Alikes</div><div class="value">{len(audit.compliant_lookalikes)}</div></div>
    <div class="kpi"><div class="label">Obligations Extracted</div><div class="value">{len(audit.obligations)}</div></div>
  </section>

  <section class="card">
    <h2>In-Force Status &amp; Readiness Framing</h2>
    <div class="table-wrap">
      <table>
        <thead>
          <tr><th>Instrument</th><th>Provisions</th><th>Effective Date</th><th>Audit Status</th></tr>
        </thead>
        <tbody>
          <tr><td>DPDP Act, 2023 (Enabling) &amp; DPDP Rules, 2025</td><td>Sec 1(2); Rules 1, 2, 17–21 (DPBI setup)</td><td>2025-11-13</td><td>{_status_badge("IN_FORCE_STATUTORY")}</td></tr>
          <tr><td>DPDP Rules, 2025 (Consent Managers)</td><td>Rule 4 &amp; Sec 6(9)</td><td>2026-11-13</td><td>{_status_badge("IN_FORCE_STATUTORY")}</td></tr>
          <tr><td>DPDP Act &amp; Rules (Substantive Fiduciary Duties)</td><td>Sec 6(1)–(6), 8, 9, 12, 17; Rules 6 &amp; 7</td><td>2027-05-13</td><td>{_status_badge("UPCOMING_STATUTORY_READINESS")}</td></tr>
          <tr><td>Acme–PaySetu Enterprise DPA (Fictional)</td><td>Clauses 4.1, 4.3, 5.1, 6.1–6.2, 7.1–7.2</td><td>2026-01-15</td><td>{_status_badge("IN_FORCE_CONTRACT")}</td></tr>
        </tbody>
      </table>
    </div>
  </section>

  {_render_benchmark_section(bench_data)}

  {_render_handoff_benchmark_section(handoff_data)}

  {_render_coverage_matrix(audit)}

  <section class="card">
    <div class="section-head">
      <h2>Detected Compliance &amp; Readiness Gaps ({total_gaps})</h2>
      <div class="filter-bar">
        <button class="filter-btn active" onclick="filterGaps('ALL', this)">All ({total_gaps})</button>
        <button class="filter-btn" onclick="filterGaps('IN_FORCE_CONTRACT', this)">In-Force Contract ({in_force_count})</button>
        <button class="filter-btn" onclick="filterGaps('UPCOMING_STATUTORY_READINESS', this)">DPDP Readiness ({upcoming_count})</button>
      </div>
    </div>
    <div id="gaps-container">
      {''.join(gap_cards) if gap_cards else '<p class="sub">No compliance gaps reported.</p>'}
    </div>
  </section>

  <section class="card">
    <h2>Compliant Look-Alikes &amp; Exception Evaluations ({len(audit.compliant_lookalikes)})</h2>
    <p class="sub" style="margin-bottom:12px;">Code patterns intentionally checked against statutory/contractual exception clauses to avoid false positives.</p>
    {''.join(lookalike_cards) if lookalike_cards else '<p class="sub">None recorded.</p>'}
  </section>
</div>
<script>
function filterGaps(status, btn) {{
  document.querySelectorAll('.filter-btn').forEach(b => b.classList.remove('active'));
  btn.classList.add('active');
  document.querySelectorAll('#gaps-container .gap-card').forEach(card => {{
    if (status === 'ALL' || card.dataset.status === status) {{
      card.style.display = 'block';
    }} else {{
      card.style.display = 'none';
    }}
  }});
}}
</script>
</body>
</html>
"""
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(html_doc, encoding="utf-8")
    return output_path
