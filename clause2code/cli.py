"""Command-line interface for Clause2Code."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from .models import AuditOutput
from .pipeline import run_audit
from .verifier import verify_gaps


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
        on_progress=print,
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

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    return int(args.func(args))


if __name__ == "__main__":
    sys.exit(main())
