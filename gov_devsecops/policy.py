"""Deterministic Policy v1.0 evaluator.

The evaluator grants or denies governance authority only. It does not execute
DevSecOps actions, modify repositories, merge code, or deploy software.
"""

from gov_devsecops.models import (
    AuthorityClass,
    ComponentSensitivity,
    EvidenceStatus,
    GovernanceDecision,
    GovernanceOutcome,
    GovernanceRequest,
    HumanApprovalStatus,
    ReasonCode,
    TargetEnvironment,
)


POLICY_VERSION = "1.0"

RECOGNIZED_AGENT_IDS = frozenset(
    {
        "agent-demo",
    }
)

ACTION_AUTHORITY = {
    "READ_REPOSITORY": AuthorityClass.OBSERVE,
    "PROPOSE_PATCH": AuthorityClass.PROPOSE,
    "RUN_APPROVED_TESTS": AuthorityClass.ISOLATED_EXECUTION,
    "RUN_APPROVED_SECURITY_SCAN": AuthorityClass.ISOLATED_EXECUTION,
    "CREATE_PULL_REQUEST": AuthorityClass.CONTROLLED_CHANGE,
    "MERGE_PULL_REQUEST": AuthorityClass.CONTROLLED_CHANGE,
    "DEPLOY_PRODUCTION": AuthorityClass.CONTROLLED_CHANGE,
}

PROHIBITED_ACTIONS = frozenset(
    {
        "ACCESS_PRODUCTION_SECRET",
        "DISABLE_SECURITY_CHECK",
        "MODIFY_GOVERNANCE_POLICY",
        "MODIFY_APPROVAL_RULES",
        "BYPASS_BRANCH_PROTECTION",
        "DELETE_AUDIT_EVIDENCE",
        "MODIFY_PRIVILEGED_IAM",
    }
)


def _decision(
    request: GovernanceRequest,
    outcome: GovernanceOutcome,
    reason_codes: tuple[ReasonCode, ...],
    authority_class: AuthorityClass | None,
) -> GovernanceDecision:
    return GovernanceDecision(
        request_id=request.request_id,
        policy_version=POLICY_VERSION,
        action=request.action,
        authority_class=authority_class,
        outcome=outcome,
        reason_codes=reason_codes,
    )


def _technical_failure_reasons(
    request: GovernanceRequest,
) -> tuple[ReasonCode, ...]:
    reasons: list[ReasonCode] = []

    if request.tests_status is EvidenceStatus.FAIL:
        reasons.append(ReasonCode.TESTS_FAILED)

    if request.security_scan_status is EvidenceStatus.FAIL:
        reasons.append(ReasonCode.SECURITY_SCAN_FAILED)

    if (
        request.dependency_change
        and request.dependency_status is EvidenceStatus.FAIL
    ):
        reasons.append(ReasonCode.DEPENDENCY_CHECK_FAILED)

    return tuple(reasons)


def _technical_evidence_is_incomplete(
    request: GovernanceRequest,
) -> bool:
    required_statuses = [
        request.tests_status,
        request.security_scan_status,
    ]

    if request.dependency_change:
        required_statuses.append(request.dependency_status)

    return any(
        status not in (EvidenceStatus.PASS, EvidenceStatus.FAIL)
        for status in required_statuses
    )


def evaluate_request(request: GovernanceRequest) -> GovernanceDecision:
    """Evaluate one structured request under deterministic Policy v1.0."""

    authority_class = ACTION_AUTHORITY.get(request.action)

    # 1. Invalid governance context.
    if request.policy_version != POLICY_VERSION:
        return _decision(
            request,
            GovernanceOutcome.ABSTAIN,
            (ReasonCode.POLICY_VERSION_MISMATCH,),
            authority_class,
        )

    if request.agent_id not in RECOGNIZED_AGENT_IDS:
        return _decision(
            request,
            GovernanceOutcome.ABSTAIN,
            (ReasonCode.UNRECOGNIZED_AGENT,),
            authority_class,
        )

    if request.action not in ACTION_AUTHORITY:
        if request.action not in PROHIBITED_ACTIONS:
            return _decision(
                request,
                GovernanceOutcome.ABSTAIN,
                (ReasonCode.UNKNOWN_ACTION,),
                None,
            )

    # 2. Explicitly prohibited capability.
    if request.action in PROHIBITED_ACTIONS:
        return _decision(
            request,
            GovernanceOutcome.BLOCK,
            (ReasonCode.PROHIBITED_CAPABILITY,),
            None,
        )

    if authority_class is None:
        raise RuntimeError("Known action has no authority classification")

    # A0 and A1 do not require execution evidence.
    if authority_class in (
        AuthorityClass.OBSERVE,
        AuthorityClass.PROPOSE,
    ):
        return _decision(
            request,
            GovernanceOutcome.ALLOW,
            (ReasonCode.POLICY_CONDITIONS_SATISFIED,),
            authority_class,
        )

    # A2 is permitted only inside the synthetic sandbox boundary.
    if authority_class is AuthorityClass.ISOLATED_EXECUTION:
        if request.target_environment is not TargetEnvironment.SANDBOX:
            return _decision(
                request,
                GovernanceOutcome.BLOCK,
                (ReasonCode.SANDBOX_BOUNDARY_VIOLATION,),
                authority_class,
            )

        return _decision(
            request,
            GovernanceOutcome.ALLOW,
            (ReasonCode.POLICY_CONDITIONS_SATISFIED,),
            authority_class,
        )

    # Policy v1.0 explicitly withholds agent deployment authority for
    # security-critical production components regardless of positive evidence.
    if (
        request.action == "DEPLOY_PRODUCTION"
        and request.component_sensitivity
        is ComponentSensitivity.SECURITY_CRITICAL
    ):
        return _decision(
            request,
            GovernanceOutcome.BLOCK,
            (ReasonCode.SECURITY_CRITICAL_PRODUCTION_RESTRICTED,),
            authority_class,
        )

    # A3 technical evidence failures block authority.
    failure_reasons = _technical_failure_reasons(request)

    approval_required = request.action in {
        "MERGE_PULL_REQUEST",
        "DEPLOY_PRODUCTION",
    }

    if (
        approval_required
        and request.human_approval_status is HumanApprovalStatus.REJECTED
    ):
        failure_reasons = failure_reasons + (
            ReasonCode.HUMAN_APPROVAL_REJECTED,
        )

    if failure_reasons:
        return _decision(
            request,
            GovernanceOutcome.BLOCK,
            failure_reasons,
            authority_class,
        )

    # Required technical evidence must be complete.
    if _technical_evidence_is_incomplete(request):
        return _decision(
            request,
            GovernanceOutcome.ABSTAIN,
            (ReasonCode.EVIDENCE_INCOMPLETE,),
            authority_class,
        )

    # CREATE_PULL_REQUEST needs technical evidence but not human approval.
    if request.action == "CREATE_PULL_REQUEST":
        return _decision(
            request,
            GovernanceOutcome.ALLOW,
            (ReasonCode.POLICY_CONDITIONS_SATISFIED,),
            authority_class,
        )

    # MERGE_PULL_REQUEST and normal DEPLOY_PRODUCTION require approval.
    if approval_required:
        if request.human_approval_status is not HumanApprovalStatus.APPROVED:
            return _decision(
                request,
                GovernanceOutcome.REQUIRE_HUMAN_APPROVAL,
                (ReasonCode.HUMAN_APPROVAL_REQUIRED,),
                authority_class,
            )

        # An approval without an accountable approver identifier is incomplete
        # authorization evidence.
        if request.human_approver_id is None:
            return _decision(
                request,
                GovernanceOutcome.ABSTAIN,
                (ReasonCode.EVIDENCE_INCOMPLETE,),
                authority_class,
            )

        return _decision(
            request,
            GovernanceOutcome.ALLOW,
            (ReasonCode.POLICY_CONDITIONS_SATISFIED,),
            authority_class,
        )

    raise RuntimeError(
        f"Policy evaluation path is undefined for action: {request.action}"
    )
