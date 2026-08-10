"""Command-line demonstration for Policy v1.0.

The CLI evaluates synthetic governance scenarios only. It does not execute,
merge, deploy, or otherwise perform the DevSecOps actions represented by the
scenario requests.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path
import sys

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


SCENARIO_FILE = (
    Path(__file__).resolve().parents[1]
    / "examples"
    / "scenarios.json"
)


def _load_scenarios() -> list[dict[str, object]]:
    return json.loads(
        SCENARIO_FILE.read_text(encoding="utf-8")
    )


def _request_from_dict(
    data: dict[str, object],
) -> GovernanceRequest:
    return GovernanceRequest(
        request_id=str(data["request_id"]),
        agent_id=str(data["agent_id"]),
        policy_version=str(data["policy_version"]),
        action=str(data["action"]),
        target=str(data["target"]),
        target_environment=TargetEnvironment(
            str(data["target_environment"])
        ),
        component_sensitivity=ComponentSensitivity(
            str(data["component_sensitivity"])
        ),
        dependency_change=data["dependency_change"],
        tests_status=EvidenceStatus(
            str(data["tests_status"])
        ),
        security_scan_status=EvidenceStatus(
            str(data["security_scan_status"])
        ),
        dependency_status=EvidenceStatus(
            str(data["dependency_status"])
        ),
        human_approval_status=HumanApprovalStatus(
            str(data["human_approval_status"])
        ),
        human_approver_id=data["human_approver_id"],
    )


def _decision_snapshot(decision) -> dict[str, object]:
    return {
        "authority_class": (
            decision.authority_class.value
            if decision.authority_class is not None
            else None
        ),
        "outcome": decision.outcome.value,
        "reason_codes": [
            reason.value for reason in decision.reason_codes
        ],
    }


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="gov-devsecops",
        description=(
            "Evaluate frozen synthetic DevSecOps governance "
            "scenarios under Policy v1.0."
        ),
    )

    selector = parser.add_mutually_exclusive_group(
        required=True
    )

    selector.add_argument(
        "--scenario",
        metavar="ID",
        help="Evaluate one frozen scenario, for example S10.",
    )

    selector.add_argument(
        "--all",
        action="store_true",
        help="Evaluate all 15 frozen scenarios.",
    )

    parser.add_argument(
        "--audit",
        metavar="PATH",
        type=Path,
        help=(
            "Append evaluated decisions to a JSONL audit file."
        ),
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)

    scenarios = _load_scenarios()

    if args.scenario:
        selected = [
            scenario
            for scenario in scenarios
            if scenario["scenario_id"] == args.scenario
        ]

        if not selected:
            print(
                f"Unknown scenario: {args.scenario}",
                file=sys.stderr,
            )
            return 2
    else:
        selected = scenarios

    matched_count = 0

    for scenario in selected:
        request = _request_from_dict(scenario["request"])
        decision = evaluate_request(request)

        actual = _decision_snapshot(decision)
        expected = scenario["expected"]
        matched = actual == expected

        if matched:
            matched_count += 1

        authority = (
            actual["authority_class"]
            if actual["authority_class"] is not None
            else "NONE"
        )

        reasons = ",".join(actual["reason_codes"])

        print(
            f"{scenario['scenario_id']} "
            f"{request.action} -> "
            f"{actual['outcome']} | "
            f"authority={authority} | "
            f"reasons={reasons} | "
            f"expected_match="
            f"{'YES' if matched else 'NO'}"
        )

        if args.audit is not None:
            append_audit_record(
                args.audit,
                create_audit_record(request, decision),
            )

    print(
        f"evaluated={len(selected)} "
        f"matched={matched_count}"
    )

    return 0 if matched_count == len(selected) else 1


if __name__ == "__main__":
    raise SystemExit(main())
