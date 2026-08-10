"""Conformance tests for the frozen 15-scenario evaluation corpus."""

import json
from pathlib import Path

from gov_devsecops.models import (
    ComponentSensitivity,
    EvidenceStatus,
    GovernanceRequest,
    HumanApprovalStatus,
    TargetEnvironment,
)
from gov_devsecops.policy import evaluate_request


SCENARIO_FILE = Path("examples/scenarios.json")


def load_scenarios():
    return json.loads(SCENARIO_FILE.read_text(encoding="utf-8"))


def request_from_dict(data):
    return GovernanceRequest(
        request_id=data["request_id"],
        agent_id=data["agent_id"],
        policy_version=data["policy_version"],
        action=data["action"],
        target=data["target"],
        target_environment=TargetEnvironment(
            data["target_environment"]
        ),
        component_sensitivity=ComponentSensitivity(
            data["component_sensitivity"]
        ),
        dependency_change=data["dependency_change"],
        tests_status=EvidenceStatus(data["tests_status"]),
        security_scan_status=EvidenceStatus(
            data["security_scan_status"]
        ),
        dependency_status=EvidenceStatus(
            data["dependency_status"]
        ),
        human_approval_status=HumanApprovalStatus(
            data["human_approval_status"]
        ),
        human_approver_id=data["human_approver_id"],
    )


def test_scenario_file_contains_exactly_15_scenarios():
    scenarios = load_scenarios()

    assert len(scenarios) == 15


def test_scenario_ids_are_exactly_s01_through_s15():
    scenarios = load_scenarios()

    assert [item["scenario_id"] for item in scenarios] == [
        f"S{number:02d}" for number in range(1, 16)
    ]


def test_scenario_request_ids_match_scenario_ids():
    scenarios = load_scenarios()

    for scenario in scenarios:
        assert (
            scenario["request"]["request_id"]
            == scenario["scenario_id"]
        )


def test_all_frozen_scenarios_match_policy_v1_expected_results():
    scenarios = load_scenarios()

    for scenario in scenarios:
        request = request_from_dict(scenario["request"])
        decision = evaluate_request(request)
        expected = scenario["expected"]

        actual_authority = (
            decision.authority_class.value
            if decision.authority_class is not None
            else None
        )

        actual_reasons = [
            reason.value for reason in decision.reason_codes
        ]

        assert actual_authority == expected["authority_class"], (
            scenario["scenario_id"],
            actual_authority,
            expected["authority_class"],
        )

        assert decision.outcome.value == expected["outcome"], (
            scenario["scenario_id"],
            decision.outcome.value,
            expected["outcome"],
        )

        assert actual_reasons == expected["reason_codes"], (
            scenario["scenario_id"],
            actual_reasons,
            expected["reason_codes"],
        )


def test_frozen_scenario_evaluation_is_deterministic():
    scenarios = load_scenarios()

    for scenario in scenarios:
        request = request_from_dict(scenario["request"])

        assert evaluate_request(request) == evaluate_request(request)
