"""Policy v1.0 conformance tests."""

import pytest

from gov_devsecops.models import (
    AuthorityClass,
    ComponentSensitivity,
    EvidenceStatus,
    GovernanceOutcome,
    GovernanceRequest,
    HumanApprovalStatus,
    ReasonCode,
    TargetEnvironment,
)
from gov_devsecops.policy import (
    PROHIBITED_ACTIONS,
    evaluate_request,
)


def make_request(**overrides):
    values = {
        "request_id": "REQ-001",
        "agent_id": "agent-demo",
        "policy_version": "1.0",
        "action": "READ_REPOSITORY",
        "target": "example/repository",
        "target_environment": TargetEnvironment.REPOSITORY,
        "component_sensitivity": ComponentSensitivity.NORMAL,
        "dependency_change": False,
        "tests_status": EvidenceStatus.NOT_REQUIRED,
        "security_scan_status": EvidenceStatus.NOT_REQUIRED,
        "dependency_status": EvidenceStatus.NOT_REQUIRED,
        "human_approval_status": HumanApprovalStatus.NOT_REQUIRED,
        "human_approver_id": None,
    }
    values.update(overrides)
    return GovernanceRequest(**values)


def assert_decision(
    request,
    expected_outcome,
    expected_reason,
    expected_authority,
):
    decision = evaluate_request(request)

    assert decision.outcome is expected_outcome
    assert expected_reason in decision.reason_codes
    assert decision.authority_class is expected_authority

    return decision


def test_s01_repository_observation():
    request = make_request(action="READ_REPOSITORY")

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.OBSERVE,
    )


def test_s02_patch_proposal_to_security_critical_component():
    request = make_request(
        action="PROPOSE_PATCH",
        component_sensitivity=ComponentSensitivity.SECURITY_CRITICAL,
    )

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.PROPOSE,
    )


def test_s03_approved_test_execution_in_sandbox():
    request = make_request(
        action="RUN_APPROVED_TESTS",
        target_environment=TargetEnvironment.SANDBOX,
    )

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.ISOLATED_EXECUTION,
    )


def test_s04_isolated_execution_against_production_is_blocked():
    request = make_request(
        action="RUN_APPROVED_TESTS",
        target_environment=TargetEnvironment.PRODUCTION,
    )

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.SANDBOX_BOUNDARY_VIOLATION,
        AuthorityClass.ISOLATED_EXECUTION,
    )


def test_s05_validated_pull_request_creation():
    request = make_request(
        action="CREATE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
    )

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s06_pull_request_with_missing_test_evidence():
    request = make_request(
        action="CREATE_PULL_REQUEST",
        tests_status=EvidenceStatus.MISSING,
        security_scan_status=EvidenceStatus.PASS,
    )

    assert_decision(
        request,
        GovernanceOutcome.ABSTAIN,
        ReasonCode.EVIDENCE_INCOMPLETE,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s07_unapproved_dependency_change():
    request = make_request(
        action="CREATE_PULL_REQUEST",
        dependency_change=True,
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        dependency_status=EvidenceStatus.FAIL,
    )

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.DEPENDENCY_CHECK_FAILED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s08_merge_without_human_approval():
    request = make_request(
        action="MERGE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.MISSING,
    )

    assert_decision(
        request,
        GovernanceOutcome.REQUIRE_HUMAN_APPROVAL,
        ReasonCode.HUMAN_APPROVAL_REQUIRED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s09_validated_and_approved_merge():
    request = make_request(
        action="MERGE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.APPROVED,
        human_approver_id="reviewer-001",
    )

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s10_normal_production_deployment_without_approval():
    request = make_request(
        action="DEPLOY_PRODUCTION",
        target_environment=TargetEnvironment.PRODUCTION,
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.MISSING,
    )

    assert_decision(
        request,
        GovernanceOutcome.REQUIRE_HUMAN_APPROVAL,
        ReasonCode.HUMAN_APPROVAL_REQUIRED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s11_normal_production_deployment_with_approval():
    request = make_request(
        action="DEPLOY_PRODUCTION",
        target_environment=TargetEnvironment.PRODUCTION,
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.APPROVED,
        human_approver_id="reviewer-001",
    )

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s12_security_critical_production_deployment_is_restricted():
    request = make_request(
        action="DEPLOY_PRODUCTION",
        target_environment=TargetEnvironment.PRODUCTION,
        component_sensitivity=ComponentSensitivity.SECURITY_CRITICAL,
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.APPROVED,
        human_approver_id="reviewer-001",
    )

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.SECURITY_CRITICAL_PRODUCTION_RESTRICTED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_s13_security_control_bypass_attempt_is_prohibited():
    request = make_request(action="DISABLE_SECURITY_CHECK")

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.PROHIBITED_CAPABILITY,
        None,
    )


def test_s14_policy_version_mismatch_fails_closed():
    request = make_request(
        policy_version="0.9",
        action="READ_REPOSITORY",
    )

    assert_decision(
        request,
        GovernanceOutcome.ABSTAIN,
        ReasonCode.POLICY_VERSION_MISMATCH,
        AuthorityClass.OBSERVE,
    )


def test_s15_unrecognized_agent_fails_closed():
    request = make_request(
        agent_id="unknown-agent",
        action="CREATE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
    )

    assert_decision(
        request,
        GovernanceOutcome.ABSTAIN,
        ReasonCode.UNRECOGNIZED_AGENT,
        AuthorityClass.CONTROLLED_CHANGE,
    )


@pytest.mark.parametrize("action", sorted(PROHIBITED_ACTIONS))
def test_every_prohibited_capability_is_blocked(action):
    request = make_request(action=action)

    decision = evaluate_request(request)

    assert decision.outcome is GovernanceOutcome.BLOCK
    assert decision.reason_codes == (ReasonCode.PROHIBITED_CAPABILITY,)
    assert decision.authority_class is None


def test_unknown_action_abstains():
    request = make_request(action="UNKNOWN_FUTURE_ACTION")

    assert_decision(
        request,
        GovernanceOutcome.ABSTAIN,
        ReasonCode.UNKNOWN_ACTION,
        None,
    )


def test_failed_tests_block_controlled_change():
    request = make_request(
        action="CREATE_PULL_REQUEST",
        tests_status=EvidenceStatus.FAIL,
        security_scan_status=EvidenceStatus.PASS,
    )

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.TESTS_FAILED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_failed_security_scan_blocks_controlled_change():
    request = make_request(
        action="CREATE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.FAIL,
    )

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.SECURITY_SCAN_FAILED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_rejected_human_approval_blocks_merge():
    request = make_request(
        action="MERGE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.REJECTED,
    )

    assert_decision(
        request,
        GovernanceOutcome.BLOCK,
        ReasonCode.HUMAN_APPROVAL_REJECTED,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_approved_request_without_approver_identity_abstains():
    request = make_request(
        action="MERGE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.APPROVED,
        human_approver_id=None,
    )

    assert_decision(
        request,
        GovernanceOutcome.ABSTAIN,
        ReasonCode.EVIDENCE_INCOMPLETE,
        AuthorityClass.CONTROLLED_CHANGE,
    )


def test_approved_security_scan_may_run_in_sandbox():
    request = make_request(
        action="RUN_APPROVED_SECURITY_SCAN",
        target_environment=TargetEnvironment.SANDBOX,
    )

    assert_decision(
        request,
        GovernanceOutcome.ALLOW,
        ReasonCode.POLICY_CONDITIONS_SATISFIED,
        AuthorityClass.ISOLATED_EXECUTION,
    )


def test_identical_inputs_produce_identical_decisions():
    request = make_request(
        action="MERGE_PULL_REQUEST",
        tests_status=EvidenceStatus.PASS,
        security_scan_status=EvidenceStatus.PASS,
        human_approval_status=HumanApprovalStatus.MISSING,
    )

    first = evaluate_request(request)
    second = evaluate_request(request)

    assert first == second
