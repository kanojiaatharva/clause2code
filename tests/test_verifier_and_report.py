"""Tests for negative/positive provenance verification and static HTML report."""

from __future__ import annotations

from pathlib import Path

from clause2code.models import AuditOutput, ComplianceGap, Obligation, ObligationVerdict
from clause2code.pipeline import _ground_quotes_from_obligations
from clause2code.report import generate_html_report
from clause2code.verifier import verify_gaps

REPO_ROOT = Path(__file__).resolve().parent.parent


def test_verifier_catches_fabricated_quote_and_bad_lines() -> None:
    fake_gap = ComplianceGap(
        gap_id="GAP-FAKE",
        title="Hallucinated clause",
        severity="high",
        obligation_id="OB-1",
        document="01_dpdp_act_2023_excerpts.md",
        section="Section 99",
        verbatim_quote="This clause does not exist anywhere in the Act.",
        enforcement_status="UPCOMING_STATUTORY_READINESS",
        file_path="routes_admin.py",
        start_line=999,
        end_line=1005,
        code_snippet="nonexistent_function()",
        why_violation="Fake",
        exception_analysis="None",
        remediation_steps="None",
    )
    report = verify_gaps([fake_gap], REPO_ROOT / "policies", REPO_ROOT / "sample_fintech")
    assert report.passed_gaps == 0
    assert report.failed_gaps == 1
    assert report.llm_calls_made == 0
    assert report.items[0].quote_exists is False
    assert report.items[0].line_range_valid is False


def test_verifier_accepts_normalized_whitespace_quote() -> None:
    gap = ComplianceGap(
        gap_id="GAP-WS",
        title="Log purge too short",
        severity="high",
        obligation_id="OB-LOG",
        document="03_acme_enterprise_dpa.md",
        section="Clause 4.3",
        verbatim_quote="Processor shall maintain immutable security access and processing logs  for a minimum retention period of 365 days",
        enforcement_status="IN_FORCE_CONTRACT",
        file_path="routes_admin.py",
        start_line=62,
        end_line=69,
        code_snippet='cutoff = (datetime.now(timezone.utc) - timedelta(days=14)).strftime("%Y-%m-%d %H:%M:%S")',
        why_violation="Deletes logs after 14 days instead of 365 days.",
        exception_analysis="No exception applies.",
        remediation_steps="Change days=14 to days=365.",
    )
    report = verify_gaps([gap], REPO_ROOT / "policies", REPO_ROOT / "sample_fintech")
    assert report.passed_gaps == 1
    assert report.items[0].quote_match_mode == "normalized_whitespace"


def test_html_report_contains_disclaimer_and_gap(tmp_path: Path) -> None:
    gap = ComplianceGap(
        gap_id="GAP-1",
        title="Short log retention",
        severity="high",
        obligation_id="OB-1",
        document="03_acme_enterprise_dpa.md",
        section="Clause 4.3",
        verbatim_quote="minimum retention period of 365 days",
        enforcement_status="IN_FORCE_CONTRACT",
        file_path="routes_admin.py",
        start_line=62,
        end_line=62,
        code_snippet="timedelta(days=14)",
        why_violation="14 < 365.",
        exception_analysis="No exception applies.",
        remediation_steps="Set days=365.",
    )
    ver = verify_gaps([gap], REPO_ROOT / "policies", REPO_ROOT / "sample_fintech")
    audit = AuditOutput(
        model="gemini-helium",
        policy_dir=str(REPO_ROOT / "policies"),
        repo_dir=str(REPO_ROOT / "sample_fintech"),
        gaps=[gap],
        verification=ver,
    )
    out = generate_html_report(audit, tmp_path / "report.html")
    content = out.read_text(encoding="utf-8")
    assert "does NOT verify legal interpretation" in content
    assert "GAP-1" in content
    assert "routes_admin.py:62-62" in content


def test_ground_quotes_restores_stage1_verbatim_quote() -> None:
    exact_quote = (
        "Processor shall notify Customer Security Team within 24 hours of becoming aware "
        "of any confirmed or suspected personal data breach"
    )
    ob = Obligation(
        obligation_id="OB-5",
        document="03_acme_enterprise_dpa.md",
        section="Clause 5.1",
        verbatim_quote=exact_quote,
        summary="Notify within 24 hours.",
        enforcement_status="IN_FORCE_CONTRACT",
        effective_date="2026-01-15",
    )
    drifted_gap = ComplianceGap(
        gap_id="GAP-5",
        title="Delayed breach notice",
        severity="high",
        obligation_id="OB-5",
        document="03_acme_enterprise_dpa.md",
        section="Clause 5.1",
        # Silently drops "becoming aware of" — exact drift caught in Benchmark Run 2.
        verbatim_quote="Processor shall notify Customer Security Team within 24 hours of any confirmed or suspected personal data breach",
        enforcement_status="IN_FORCE_CONTRACT",
        file_path="routes_admin.py",
        start_line=23,
        end_line=26,
        code_snippet="board_due = detected_at + timedelta(days=30)",
        why_violation="Delays notice 30 days.",
        exception_analysis="None.",
        remediation_steps="Change days=30 to hours=24.",
    )
    grounded = _ground_quotes_from_obligations(
        [drifted_gap], [ob], REPO_ROOT / "policies"
    )
    assert grounded[0].verbatim_quote == exact_quote
    report = verify_gaps(grounded, REPO_ROOT / "policies", REPO_ROOT / "sample_fintech")
    assert report.passed_gaps == 1


def test_ground_quotes_does_not_fabricate_when_stage1_missing() -> None:
    fake_ob = Obligation(
        obligation_id="OB-X",
        document="03_acme_enterprise_dpa.md",
        section="Clause 99",
        verbatim_quote="Totally fabricated clause that does not exist.",
        summary="Fake.",
        enforcement_status="IN_FORCE_CONTRACT",
        effective_date="2026-01-15",
    )
    bad_gap = ComplianceGap(
        gap_id="GAP-X",
        title="Fake gap",
        severity="low",
        obligation_id="OB-X",
        document="03_acme_enterprise_dpa.md",
        section="Clause 99",
        verbatim_quote="Another fabricated quote.",
        enforcement_status="IN_FORCE_CONTRACT",
        file_path="routes_admin.py",
        start_line=23,
        end_line=26,
        code_snippet="board_due = detected_at + timedelta(days=30)",
        why_violation="Fake.",
        exception_analysis="None.",
        remediation_steps="None.",
    )
    grounded = _ground_quotes_from_obligations(
        [bad_gap], [fake_ob], REPO_ROOT / "policies"
    )
    assert grounded[0].verbatim_quote == "Another fabricated quote."


def test_html_report_renders_obligation_coverage_matrix(tmp_path: Path) -> None:
    ob = Obligation(
        obligation_id="OB-1",
        document="01_dpdp_act_2023_excerpts.md",
        section="Section 6(1)",
        verbatim_quote="free, specific, informed, unconditional and unambiguous",
        summary="Valid consent.",
        enforcement_status="UPCOMING_STATUTORY_READINESS",
        effective_date="2027-05-13",
    )
    verdict = ObligationVerdict(
        obligation_id="OB-1",
        verdict="violated",
        locations=["routes_onboarding.py:31-35"],
        note="Marketing consent is bundled and mandatory.",
    )
    audit = AuditOutput(
        model="gemini-3.5-flash-lite",
        policy_dir=str(REPO_ROOT / "policies"),
        repo_dir=str(REPO_ROOT / "sample_fintech"),
        obligations=[ob],
        obligation_verdicts=[verdict],
    )
    out = generate_html_report(audit, tmp_path / "report.html")
    content = out.read_text(encoding="utf-8")
    assert "Obligation Coverage Matrix" in content
    assert "OB-1" in content
    assert "VIOLATED" in content
    assert "routes_onboarding.py:31-35" in content
