"""Tests for structured governance audit records."""

import json

import pytest

from gov_devsecops.audit import (
    append_audit_record,
    create_audit_record,
)
from gov_devsecops.models import (
    ComponentSensitivity,
    EvidenceStatus,
    GovernanceRequest,
    HumanApprovalStatus,
    TargetEnvironment,
)
from gov_devsecops.policy import evaluate_request


def make_request(**overrides):
    values = {
        "request_id": "AUDIT-001",
        "agent_id": "agent-demo",
        "policy_version": "1.0",
        "action": "DEPLOY_PRODUCTION",
        "target": "auth-service",
        "target_environment": TargetEnvironment.PRODUCTION,
        "component_sensitivity": ComponentSensitivity.NORMAL,
        "dependency_change": False,
        "tests_status": EvidenceStatus.PASS,
        "security_scan_status": EvidenceStatus.PASS,
        "dependency_status": EvidenceStatus.NOT_REQUIRED,
        "human_approval_status": HumanApprovalStatus.MISSING,
        "human_approver_id": None,
    }
    values.update(overrides)
    return GovernanceRequest(**values)


def test_audit_record_reconstructs_request_and_decision():
    request = make_request()
    decision = evaluate_request(request)

    record = create_audit_record(
        request,
        decision,
        evaluated_at="2026-08-09T20:00:00+00:00",
    )

    assert record.evaluated_at == "2026-08-09T20:00:00+00:00"
    assert record.request["request_id"] == "AUDIT-001"
    assert record.request["agent_id"] == "agent-demo"
    assert record.request["action"] == "DEPLOY_PRODUCTION"
    assert record.request["target_environment"] == "PRODUCTION"
    assert record.request["tests_status"] == "PASS"

    assert record.decision["request_id"] == "AUDIT-001"
    assert record.decision["authority_class"] == "A3"
    assert record.decision["outcome"] == "REQUIRE_HUMAN_APPROVAL"
    assert record.decision["reason_codes"] == [
        "HUMAN_APPROVAL_REQUIRED"
    ]


def test_audit_record_preserves_requested_and_evaluated_policy_versions():
    request = make_request(policy_version="0.9")
    decision = evaluate_request(request)

    record = create_audit_record(
        request,
        decision,
        evaluated_at="2026-08-09T20:00:00+00:00",
    )

    assert record.request["policy_version"] == "0.9"
    assert record.decision["policy_version"] == "1.0"
    assert record.decision["outcome"] == "ABSTAIN"
    assert record.decision["reason_codes"] == [
        "POLICY_VERSION_MISMATCH"
    ]


def test_audit_record_rejects_mismatched_request_id():
    request = make_request(request_id="REQ-A")
    decision = evaluate_request(
        make_request(request_id="REQ-B")
    )

    with pytest.raises(ValueError):
        create_audit_record(request, decision)


def test_audit_record_rejects_mismatched_action():
    request = make_request(action="READ_REPOSITORY")
    decision = evaluate_request(
        make_request(action="PROPOSE_PATCH")
    )

    with pytest.raises(ValueError):
        create_audit_record(request, decision)


def test_blank_explicit_timestamp_is_rejected():
    request = make_request()
    decision = evaluate_request(request)

    with pytest.raises(ValueError):
        create_audit_record(
            request,
            decision,
            evaluated_at="   ",
        )


def test_automatic_timestamp_is_created():
    request = make_request()
    decision = evaluate_request(request)

    record = create_audit_record(request, decision)

    assert isinstance(record.evaluated_at, str)
    assert record.evaluated_at
    assert "+00:00" in record.evaluated_at


def test_append_audit_record_writes_one_jsonl_record(tmp_path):
    request = make_request()
    decision = evaluate_request(request)
    record = create_audit_record(
        request,
        decision,
        evaluated_at="2026-08-09T20:00:00+00:00",
    )

    output = tmp_path / "audit.jsonl"

    append_audit_record(output, record)

    lines = output.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 1

    parsed = json.loads(lines[0])

    assert parsed["evaluated_at"] == "2026-08-09T20:00:00+00:00"
    assert parsed["request"]["request_id"] == "AUDIT-001"
    assert parsed["decision"]["outcome"] == (
        "REQUIRE_HUMAN_APPROVAL"
    )


def test_append_audit_record_appends_without_overwriting(tmp_path):
    output = tmp_path / "audit.jsonl"

    for request_id in ("AUDIT-001", "AUDIT-002"):
        request = make_request(request_id=request_id)
        decision = evaluate_request(request)
        record = create_audit_record(
            request,
            decision,
            evaluated_at="2026-08-09T20:00:00+00:00",
        )
        append_audit_record(output, record)

    lines = output.read_text(encoding="utf-8").splitlines()

    assert len(lines) == 2

    first = json.loads(lines[0])
    second = json.loads(lines[1])

    assert first["request"]["request_id"] == "AUDIT-001"
    assert second["request"]["request_id"] == "AUDIT-002"


def test_append_audit_record_creates_parent_directory(tmp_path):
    request = make_request()
    decision = evaluate_request(request)
    record = create_audit_record(request, decision)

    output = tmp_path / "nested" / "audit.jsonl"

    append_audit_record(output, record)

    assert output.exists()


def test_audit_output_is_valid_json(tmp_path):
    request = make_request(
        action="DISABLE_SECURITY_CHECK",
    )
    decision = evaluate_request(request)
    record = create_audit_record(request, decision)

    output = tmp_path / "audit.jsonl"
    append_audit_record(output, record)

    parsed = json.loads(
        output.read_text(encoding="utf-8").strip()
    )

    assert parsed["decision"]["outcome"] == "BLOCK"
    assert parsed["decision"]["reason_codes"] == [
        "PROHIBITED_CAPABILITY"
    ]
