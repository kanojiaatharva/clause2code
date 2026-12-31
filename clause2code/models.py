"""Pydantic data models for Clause2Code audit, verification, and reporting."""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, Field

EnforcementStatus = Literal[
    "IN_FORCE_CONTRACT",
    "IN_FORCE_STATUTORY",
    "UPCOMING_STATUTORY_READINESS",
]

Severity = Literal["critical", "high", "medium", "low"]

PROVENANCE_DISCLAIMER = (
    "Zero-LLM provenance verification confirms only that each quoted policy substring "
    "and referenced file:line code span physically exists in the provided input files. "
    "It does NOT verify legal interpretation, applicability, or legal correctness. "
    "This output is a technical readiness audit, not legal advice."
)


class PolicyException(BaseModel):
    clause_ref: str = Field(description="Clause or section number defining the exception.")
    verbatim_quote: str = Field(description="Exact verbatim exception quote copied from the policy document.")
    condition_summary: str = Field(description="Short summary of when this exception applies.")


class Obligation(BaseModel):
    obligation_id: str = Field(description="Stable identifier such as OB-1, OB-2.")
    document: str = Field(description="Exact policy filename, e.g. 01_dpdp_act_2023_excerpts.md.")
    section: str = Field(description="Section or clause reference, e.g. Section 6(1).")
    verbatim_quote: str = Field(description="Exact verbatim sentence or clause copied character-for-character from the policy document.")
    summary: str = Field(description="Concise engineering-actionable summary of the obligation.")
    enforcement_status: EnforcementStatus = Field(description="Whether the obligation is currently in force or upcoming readiness.")
    effective_date: str = Field(description="Effective date in YYYY-MM-DD format or brief date label from the document.")
    exceptions: list[PolicyException] = Field(default_factory=list, description="Any statutory or contractual exception clauses modifying this obligation.")


class ObligationExtractionResult(BaseModel):
    audit_type: str = Field(default="readiness_audit")
    obligations: list[Obligation] = Field(default_factory=list)


class CompliantObservation(BaseModel):
    observation_id: str = Field(description="Stable identifier such as OK-1.")
    title: str = Field(description="Short human-readable title of the compliant behavior.")
    file_path: str = Field(description="Relative repository file path using forward slashes.")
    start_line: int = Field(description="1-indexed start line number.")
    end_line: int = Field(description="1-indexed end line number (inclusive).")
    code_snippet: str = Field(description="Exact code lines copied verbatim from the referenced file.")
    related_section: str = Field(description="Relevant policy section/clause that was evaluated.")
    exception_applied: str = Field(description="Specific exception clause relied upon, or 'none' if directly compliant.")
    reasoning: str = Field(description="Concise explanation of why this code satisfies the clause or falls within an exception.")


class ComplianceGap(BaseModel):
    gap_id: str = Field(description="Stable identifier such as GAP-1.")
    title: str = Field(description="Short title of the compliance/readiness gap.")
    severity: Severity = Field(description="Severity level for engineering triage.")
    obligation_id: str = Field(description="ID of the violated obligation from Stage 1.")
    document: str = Field(description="Exact policy filename copied from the obligation.")
    section: str = Field(description="Exact section or clause reference copied from the obligation.")
    verbatim_quote: str = Field(description="Exact verbatim quote copied character-for-character from the policy file.")
    enforcement_status: EnforcementStatus = Field(description="Copied enforcement status from the obligation.")
    file_path: str = Field(description="Relative repository file path using forward slashes.")
    start_line: int = Field(description="1-indexed start line number.")
    end_line: int = Field(description="1-indexed end line number (inclusive).")
    code_snippet: str = Field(description="Exact verbatim code lines copied from the numbered source file.")
    why_violation: str = Field(description="Specific explanation of how the code violates the quoted obligation.")
    exception_analysis: str = Field(description="Why no statutory or contractual exception exempts this code.")
    remediation_steps: str = Field(description="Concrete code-level fix instructions so a coding agent can remediate without reopening policy files.")


class ObligationVerdict(BaseModel):
    obligation_id: str = Field(description="Exact obligation_id copied from the Stage 1 obligations list.")
    verdict: Literal["violated", "compliant", "exempt", "not_applicable"] = Field(
        description="Explicit evaluation outcome for this obligation across the entire repository."
    )
    locations: list[str] = Field(
        default_factory=list,
        description="Relevant file:line spans examined (e.g. 'routes_onboarding.py:25-79'), or empty if not applicable.",
    )
    note: str = Field(description="Concise one-line justification referencing concrete functions, fields, or conditions.")


class CodeAuditResult(BaseModel):
    obligation_verdicts: list[ObligationVerdict] = Field(
        default_factory=list,
        description="Exhaustive checklist with exactly one entry per Stage 1 obligation_id.",
    )
    gaps: list[ComplianceGap] = Field(default_factory=list)
    compliant_lookalikes: list[CompliantObservation] = Field(default_factory=list)


class VerificationItem(BaseModel):
    gap_id: str
    document: str
    section: str
    file_path: str
    start_line: int
    end_line: int
    quote_exists: bool
    quote_match_mode: Literal["exact", "normalized_whitespace", "missing"]
    file_exists: bool
    line_range_valid: bool
    snippet_matches: bool
    matched_line_span: str
    passed: bool
    issues: list[str] = Field(default_factory=list)


class VerificationReport(BaseModel):
    total_gaps: int
    passed_gaps: int
    failed_gaps: int
    pass_rate: float
    llm_calls_made: int = 0
    disclaimer: str = PROVENANCE_DISCLAIMER
    items: list[VerificationItem] = Field(default_factory=list)


class TokenUsage(BaseModel):
    input_tokens: int = 0
    output_tokens: int = 0
    thought_tokens: int = 0
    total_tokens: int = 0

    def add(self, other: TokenUsage) -> None:
        self.input_tokens += other.input_tokens
        self.output_tokens += other.output_tokens
        self.thought_tokens += other.thought_tokens
        self.total_tokens += other.total_tokens


class BlackboardLinks(BaseModel):
    blackboard_id: str = ""
    graph_export_path: str = ""
    gap_to_entry_id: dict[str, str] = Field(default_factory=dict)
    gap_to_signal_id: dict[str, str] = Field(default_factory=dict)
    convergence_ready: bool = False
    open_blockers: int = 0


class AuditOutput(BaseModel):
    audit_type: str = "readiness_audit"
    model: str
    policy_dir: str
    repo_dir: str
    obligations: list[Obligation] = Field(default_factory=list)
    obligation_verdicts: list[ObligationVerdict] = Field(default_factory=list)
    gaps: list[ComplianceGap] = Field(default_factory=list)
    compliant_lookalikes: list[CompliantObservation] = Field(default_factory=list)
    usage: TokenUsage = Field(default_factory=TokenUsage)
    elapsed_seconds: float = 0.0
    blackboard: BlackboardLinks = Field(default_factory=BlackboardLinks)
    verification: VerificationReport | None = None
