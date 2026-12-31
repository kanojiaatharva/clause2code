"""Command-line interface for Clause2Code."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .models import AuditOutput
from .pipeline import run_audit
from .report import generate_html_report
from .verifier import verify_gaps

DEFAULT_BENCHMARK_JSON = Path("benchmarks/results/latest_benchmark.json")


def _cmd_audit(args: argparse.Namespace) -> int:
    out_path = Path(args.output)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    graph_path = Path(args.graph_output) if args.graph_output else None

    result = run_audit(
        policy_dir=Path(args.policies),
        repo_dir=Path(args.repo),
        project_dir=Path(args.project_dir),
        use_blackboard=not args.no_blackboard,
        graph_export_path=graph_path,
        on_progress=lambda m: print(m, flush=True),
    )
    out_path.write_text(result.model_dump_json(indent=2), encoding="utf-8")
    print(f"Saved audit JSON to {out_path}")
    return 0


def _cmd_verify(args: argparse.Namespace) -> int:
    audit_path = Path(args.audit_json)
    audit = AuditOutput.model_validate_json(audit_path.read_text(encoding="utf-8"))
    policy_dir = Path(args.policies) if args.policies else Path(audit.policy_dir)
    repo_dir = Path(args.repo) if args.repo else Path(audit.repo_dir)
    report = verify_gaps(audit.gaps, policy_dir, repo_dir)
    print(json.dumps(report.model_dump(), indent=2))
    if args.output:
        Path(args.output).write_text(report.model_dump_json(indent=2), encoding="utf-8")
    return 0 if report.failed_gaps == 0 else 1


def _cmd_report(args: argparse.Namespace) -> int:
    audit_path = Path(args.audit_json)
    audit = AuditOutput.model_validate_json(audit_path.read_text(encoding="utf-8"))
    bench_path = Path(args.benchmark_json) if args.benchmark_json else DEFAULT_BENCHMARK_JSON
    out_path = generate_html_report(
        audit=audit,
        output_path=Path(args.output),
        benchmark_json_path=bench_path if bench_path.is_file() else None,
    )
    print(f"Generated static HTML report at {out_path}")
    return 0


def _cmd_benchmark(args: argparse.Namespace) -> int:
    from .benchmark import run_benchmark_suite

    run_benchmark_suite(
        policy_dir=Path(args.policies),
        repo_dir=Path(args.repo),
        ground_truth_path=Path(args.ground_truth),
        out_dir=Path(args.output_dir),
        runs_per_method=args.runs,
        on_progress=lambda m: print(m, flush=True),
    )
    return 0


def _cmd_benchmark_handoff(args: argparse.Namespace) -> int:
    from .benchmark import run_handoff_benchmark

    run_handoff_benchmark(
        audit_output_path=Path(args.audit_json),
        policy_dir=Path(args.policies),
        repo_dir=Path(args.repo),
        project_dir=Path(args.project_dir),
        out_dir=Path(args.output_dir),
        runs_per_method=args.runs,
        on_progress=lambda m: print(m, flush=True),
    )
    return 0


def _cmd_demo(args: argparse.Namespace) -> int:
    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    audit_json = out_dir / "audit.json"
    graph_html = out_dir / "blackboard_graph.html"
    report_html = out_dir / "report.html"

    result = run_audit(
        policy_dir=Path(args.policies),
        repo_dir=Path(args.repo),
        project_dir=Path(args.project_dir),
        use_blackboard=True,
        graph_export_path=graph_html,
        on_progress=lambda m: print(m, flush=True),
    )
    audit_json.write_text(result.model_dump_json(indent=2), encoding="utf-8")

    bench_path = Path(args.benchmark_json) if args.benchmark_json else DEFAULT_BENCHMARK_JSON
    generate_html_report(
        audit=result,
        output_path=report_html,
        benchmark_json_path=bench_path if bench_path.is_file() else None,
    )
    print(f"Demo complete:")
    print(f"  Audit JSON:       {audit_json}")
    print(f"  Static HTML:      {report_html}")
    print(f"  Blackboard Graph: {graph_html}")
    print(f"  Blackboard ID:    {result.blackboard.blackboard_id}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="clause2code",
        description="Stateful policy-to-code readiness auditor backed by Gemini and @iqidis/blackboard-mcp.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_audit = sub.add_parser("audit", help="Run the 3-stage audit pipeline and write gaps to the blackboard.")
    p_audit.add_argument("--policies", required=True, help="Directory of policy markdown/text files.")
    p_audit.add_argument("--repo", required=True, help="Directory of Python source files to audit.")
    p_audit.add_argument("--output", default="outputs/audit.json", help="Path to write audit JSON output.")
    p_audit.add_argument("--project-dir", default=".", help="Project root where .blackboard/ is stored.")
    p_audit.add_argument("--graph-output", default="outputs/blackboard_graph.html", help="Exported blackboard graph HTML path.")
    p_audit.add_argument("--no-blackboard", action="store_true", help="Skip writing to @iqidis/blackboard-mcp.")
    p_audit.set_defaults(func=_cmd_audit)

    p_verify = sub.add_parser("verify", help="Run zero-LLM provenance check on an audit JSON file.")
    p_verify.add_argument("audit_json", help="Path to audit JSON file produced by `clause2code audit`.")
    p_verify.add_argument("--policies", default=None, help="Override policy directory.")
    p_verify.add_argument("--repo", default=None, help="Override repository directory.")
    p_verify.add_argument("--output", default=None, help="Optional path to save verification JSON.")
    p_verify.set_defaults(func=_cmd_verify)

    p_report = sub.add_parser("report", help="Generate a self-contained static HTML report from audit JSON.")
    p_report.add_argument("audit_json", help="Path to audit JSON file.")
    p_report.add_argument("--output", default="outputs/report.html", help="Output HTML file path.")
    p_report.add_argument("--benchmark-json", default=None, help="Optional benchmark summary JSON.")
    p_report.set_defaults(func=_cmd_report)

    p_bench = sub.add_parser("benchmark", help="Run 3x3 benchmark: stateless vs simple RAG vs Clause2Code.")
    p_bench.add_argument("--policies", default="policies", help="Policy directory.")
    p_bench.add_argument("--repo", default="sample_fintech", help="Target repo directory.")
    p_bench.add_argument("--ground-truth", default="eval/ground_truth.json", help="Evaluation-only answer key.")
    p_bench.add_argument("--output-dir", default="benchmarks/results", help="Output directory for results.")
    p_bench.add_argument("--runs", type=int, default=3, help="Runs per method (default: 3).")
    p_bench.set_defaults(func=_cmd_benchmark)

    p_hb = sub.add_parser("benchmark-handoff", help="Benchmark Session-2 remediation: stateless re-read vs. blackboard MCP handoff.")
    p_hb.add_argument("--audit-json", default="outputs/audit.json", help="Existing audit JSON with blackboard_id.")
    p_hb.add_argument("--policies", default="policies", help="Policy directory.")
    p_hb.add_argument("--repo", default="sample_fintech", help="Target repo directory.")
    p_hb.add_argument("--project-dir", default=".", help="Project root containing .blackboard/.")
    p_hb.add_argument("--output-dir", default="benchmarks/results", help="Output directory for results.")
    p_hb.add_argument("--runs", type=int, default=3, help="Runs per method (default: 3).")
    p_hb.set_defaults(func=_cmd_benchmark_handoff)

    p_demo = sub.add_parser("demo", help="One-command end-to-end demo (audit + verify + blackboard + HTML).")
    p_demo.add_argument("--policies", default="policies", help="Policy directory.")
    p_demo.add_argument("--repo", default="sample_fintech", help="Target repo directory.")
    p_demo.add_argument("--output-dir", default="outputs", help="Output directory.")
    p_demo.add_argument("--project-dir", default=".", help="Project root where .blackboard/ is stored.")
    p_demo.add_argument("--benchmark-json", default=None, help="Optional benchmark summary JSON.")
    p_demo.set_defaults(func=_cmd_demo)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
