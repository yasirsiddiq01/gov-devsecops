"""Tests for governance data representation."""

import pytest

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


def test_request_preserves_policy_fields():
    request = make_request()

    assert request.request_id == "REQ-001"
    assert request.agent_id == "agent-demo"
    assert request.policy_version == "1.0"
    assert request.action == "READ_REPOSITORY"
    assert request.target_environment is TargetEnvironment.REPOSITORY


def test_unknown_action_string_can_reach_future_policy_evaluator():
    request = make_request(action="UNDEFINED_ACTION")

    assert request.action == "UNDEFINED_ACTION"


@pytest.mark.parametrize(
    "field_name",
    ["request_id", "agent_id", "policy_version", "action", "target"],
)
def test_required_text_fields_reject_blank_values(field_name):
    with pytest.raises(ValueError):
        make_request(**{field_name: "   "})


def test_dependency_change_requires_boolean():
    with pytest.raises(TypeError):
        make_request(dependency_change="false")


def test_blank_human_approver_id_is_rejected():
    with pytest.raises(ValueError):
        make_request(human_approver_id="   ")


def test_request_is_immutable():
    request = make_request()

    with pytest.raises(AttributeError):
        request.action = "DEPLOY_PRODUCTION"


def test_decision_supports_no_authority_class_for_blocked_or_unknown_action():
    decision = GovernanceDecision(
        request_id="REQ-002",
        policy_version="1.0",
        action="ACCESS_PRODUCTION_SECRET",
        authority_class=None,
        outcome=GovernanceOutcome.BLOCK,
        reason_codes=(ReasonCode.PROHIBITED_CAPABILITY,),
    )

    assert decision.authority_class is None
    assert decision.outcome is GovernanceOutcome.BLOCK


def test_decision_requires_at_least_one_reason_code():
    with pytest.raises(ValueError):
        GovernanceDecision(
            request_id="REQ-003",
            policy_version="1.0",
            action="READ_REPOSITORY",
            authority_class=AuthorityClass.OBSERVE,
            outcome=GovernanceOutcome.ALLOW,
            reason_codes=(),
        )


def test_reason_codes_must_use_controlled_vocabulary():
    with pytest.raises(TypeError):
        GovernanceDecision(
            request_id="REQ-004",
            policy_version="1.0",
            action="READ_REPOSITORY",
            authority_class=AuthorityClass.OBSERVE,
            outcome=GovernanceOutcome.ALLOW,
            reason_codes=("MADE_UP_REASON",),
        )
