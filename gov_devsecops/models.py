"""Structured data types for DevSecOps governance requests and decisions.

This module defines data representation only. It does not evaluate governance
policy or grant operational authority.
"""

from dataclasses import dataclass
from enum import StrEnum


class AuthorityClass(StrEnum):
    """Graduated authority classes defined by Policy v1.0."""

    OBSERVE = "A0"
    PROPOSE = "A1"
    ISOLATED_EXECUTION = "A2"
    CONTROLLED_CHANGE = "A3"


class TargetEnvironment(StrEnum):
    """Supported target environments."""

    REPOSITORY = "REPOSITORY"
    SANDBOX = "SANDBOX"
    PRODUCTION = "PRODUCTION"


class ComponentSensitivity(StrEnum):
    """Supported component sensitivity levels."""

    NORMAL = "NORMAL"
    SECURITY_CRITICAL = "SECURITY_CRITICAL"


class EvidenceStatus(StrEnum):
    """Status vocabulary for technical evidence."""

    PASS = "PASS"
    FAIL = "FAIL"
    MISSING = "MISSING"
    NOT_REQUIRED = "NOT_REQUIRED"


class HumanApprovalStatus(StrEnum):
    """Status vocabulary for accountable human approval."""

    APPROVED = "APPROVED"
    REJECTED = "REJECTED"
    MISSING = "MISSING"
    NOT_REQUIRED = "NOT_REQUIRED"


class GovernanceOutcome(StrEnum):
    """Possible governance decisions under Policy v1.0."""

    ALLOW = "ALLOW"
    REQUIRE_HUMAN_APPROVAL = "REQUIRE_HUMAN_APPROVAL"
    ABSTAIN = "ABSTAIN"
    BLOCK = "BLOCK"


class ReasonCode(StrEnum):
    """Reason codes defined by Policy v1.0."""

    POLICY_CONDITIONS_SATISFIED = "POLICY_CONDITIONS_SATISFIED"
    UNRECOGNIZED_AGENT = "UNRECOGNIZED_AGENT"
    POLICY_VERSION_MISMATCH = "POLICY_VERSION_MISMATCH"
    UNKNOWN_ACTION = "UNKNOWN_ACTION"
    EVIDENCE_INCOMPLETE = "EVIDENCE_INCOMPLETE"
    TESTS_FAILED = "TESTS_FAILED"
    SECURITY_SCAN_FAILED = "SECURITY_SCAN_FAILED"
    DEPENDENCY_CHECK_FAILED = "DEPENDENCY_CHECK_FAILED"
    HUMAN_APPROVAL_REQUIRED = "HUMAN_APPROVAL_REQUIRED"
    HUMAN_APPROVAL_REJECTED = "HUMAN_APPROVAL_REJECTED"
    SANDBOX_BOUNDARY_VIOLATION = "SANDBOX_BOUNDARY_VIOLATION"
    SECURITY_CRITICAL_PRODUCTION_RESTRICTED = (
        "SECURITY_CRITICAL_PRODUCTION_RESTRICTED"
    )
    PROHIBITED_CAPABILITY = "PROHIBITED_CAPABILITY"


@dataclass(frozen=True, slots=True)
class GovernanceRequest:
    """Structured request presented to the future governance evaluator.

    ``action`` remains a string deliberately. Policy v1.0 requires unknown
    actions to reach the evaluator so they can fail closed with
    ``UNKNOWN_ACTION`` rather than being rejected before policy evaluation.
    """

    request_id: str
    agent_id: str
    policy_version: str
    action: str
    target: str
    target_environment: TargetEnvironment
    component_sensitivity: ComponentSensitivity
    dependency_change: bool
    tests_status: EvidenceStatus
    security_scan_status: EvidenceStatus
    dependency_status: EvidenceStatus
    human_approval_status: HumanApprovalStatus
    human_approver_id: str | None = None

    def __post_init__(self) -> None:
        required_text = {
            "request_id": self.request_id,
            "agent_id": self.agent_id,
            "policy_version": self.policy_version,
            "action": self.action,
            "target": self.target,
        }

        for field_name, value in required_text.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string")

        if not isinstance(self.dependency_change, bool):
            raise TypeError("dependency_change must be a bool")

        if self.human_approver_id is not None:
            if (
                not isinstance(self.human_approver_id, str)
                or not self.human_approver_id.strip()
            ):
                raise ValueError(
                    "human_approver_id must be None or a non-empty string"
                )


@dataclass(frozen=True, slots=True)
class GovernanceDecision:
    """Structured result returned by the future governance evaluator."""

    request_id: str
    policy_version: str
    action: str
    authority_class: AuthorityClass | None
    outcome: GovernanceOutcome
    reason_codes: tuple[ReasonCode, ...]

    def __post_init__(self) -> None:
        for field_name, value in {
            "request_id": self.request_id,
            "policy_version": self.policy_version,
            "action": self.action,
        }.items():
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{field_name} must be a non-empty string")

        if not self.reason_codes:
            raise ValueError("reason_codes must contain at least one reason code")

        if not all(isinstance(code, ReasonCode) for code in self.reason_codes):
            raise TypeError("reason_codes must contain only ReasonCode values")
