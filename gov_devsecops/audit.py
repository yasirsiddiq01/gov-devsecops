"""Structured audit records for governance evaluations.

Audit records support reconstruction of prototype decisions. This module does
not provide immutable, tamper-resistant, or cryptographically verified logs.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from datetime import datetime, timezone
import json
from pathlib import Path

from gov_devsecops.models import GovernanceDecision, GovernanceRequest


@dataclass(frozen=True, slots=True)
class AuditRecord:
    """Serializable record of one governance evaluation."""

    evaluated_at: str
    request: dict[str, object]
    decision: dict[str, object]


def _utc_timestamp() -> str:
    """Return an ISO-8601 UTC timestamp."""

    return datetime.now(timezone.utc).isoformat()


def _request_to_dict(request: GovernanceRequest) -> dict[str, object]:
    """Convert a governance request to JSON-safe primitive values."""

    data = asdict(request)

    for key in (
        "target_environment",
        "component_sensitivity",
        "tests_status",
        "security_scan_status",
        "dependency_status",
        "human_approval_status",
    ):
        data[key] = data[key].value

    return data


def _decision_to_dict(
    decision: GovernanceDecision,
) -> dict[str, object]:
    """Convert a governance decision to JSON-safe primitive values."""

    return {
        "request_id": decision.request_id,
        "policy_version": decision.policy_version,
        "action": decision.action,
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


def create_audit_record(
    request: GovernanceRequest,
    decision: GovernanceDecision,
    *,
    evaluated_at: str | None = None,
) -> AuditRecord:
    """Create one audit record without writing it to disk."""

    if decision.request_id != request.request_id:
        raise ValueError(
            "decision request_id does not match governance request"
        )

    if decision.action != request.action:
        raise ValueError(
            "decision action does not match governance request"
        )

    timestamp = evaluated_at if evaluated_at is not None else _utc_timestamp()

    if not isinstance(timestamp, str) or not timestamp.strip():
        raise ValueError("evaluated_at must be a non-empty string")

    return AuditRecord(
        evaluated_at=timestamp,
        request=_request_to_dict(request),
        decision=_decision_to_dict(decision),
    )


def append_audit_record(
    path: str | Path,
    record: AuditRecord,
) -> None:
    """Append one JSON audit record as a single JSONL line."""

    output_path = Path(path)

    if output_path.parent != Path("."):
        output_path.parent.mkdir(parents=True, exist_ok=True)

    serialized = json.dumps(
        asdict(record),
        ensure_ascii=False,
        sort_keys=True,
        separators=(",", ":"),
    )

    with output_path.open(
        "a",
        encoding="utf-8",
        newline="\n",
    ) as handle:
        handle.write(serialized)
        handle.write("\n")
