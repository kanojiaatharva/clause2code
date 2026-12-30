"""Helper script to build irys_manual_eval/ bundle with zero ground-truth leakage."""

from __future__ import annotations

from pathlib import Path

from clause2code.ingest import load_policy_documents, load_repo_files


def main() -> None:
    root = Path(__file__).resolve().parent.parent
    out_dir = root / "irys_manual_eval"
    out_dir.mkdir(parents=True, exist_ok=True)

    policies = load_policy_documents(root / "policies")
    repo_files = load_repo_files(root / "sample_fintech")

    parts = [
        "# Irys Web Interface — Manual Readiness Audit Input Bundle",
        "",
        "Copy or upload this file into the **Irys Web Interface** and ask it to return the audit findings using the instructions below. "
        "This bundle contains the exact same policy documents and numbered source files given to our automated benchmarks — **no `ground_truth.json` is included**.",
        "",
        "## Prompt to Paste",
        "",
        "```text",
        "Perform a technical READINESS AUDIT of the numbered Python repository files against the policy documents below.",
        "1. Preserve each clause's enforcement status: IN_FORCE_CONTRACT, IN_FORCE_STATUTORY, or UPCOMING_STATUTORY_READINESS (note DPDP substantive rules start 2027-05-13).",
        "2. For every real compliance/readiness gap, report: Gap ID, Title, Policy Document, Section, Exact Verbatim Quote, File Path + Line Numbers, Exact Code Snippet, Why It Violates, Exception Analysis, and Concrete Remediation Steps.",
        "3. Consolidate tightly related lines of the same root-cause bug into one gap.",
        "4. Evaluate statutory/contractual exception clauses carefully. List compliant/exempt look-alike code separately instead of flagging it as a violation.",
        "```",
        "",
        "---",
        "",
        "## Policy Documents",
        "",
    ]
    for doc in policies:
        parts.append(f"### POLICY DOCUMENT: `{doc.name}`\n\n{doc.text}\n")

    parts.extend(["---", "", "## Numbered Source Files (`sample_fintech/`)", ""])
    for src in repo_files:
        parts.append(f"### SOURCE FILE: `{src.rel_path}` ({len(src.lines)} lines)\n\n```python\n{src.numbered_text()}\n```\n")

    (out_dir / "IRYS_INPUT_BUNDLE.md").write_text("\n".join(parts), encoding="utf-8")
    print(f"Wrote {out_dir / 'IRYS_INPUT_BUNDLE.md'}")


if __name__ == "__main__":
    main()
