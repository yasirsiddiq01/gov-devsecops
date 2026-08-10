"""Tests for the reproducible command-line demonstration."""

import json
from pathlib import Path
import subprocess
import sys


PROJECT_ROOT = Path(__file__).resolve().parents[1]


def run_cli(*args):
    return subprocess.run(
        [
            sys.executable,
            "-B",
            "-m",
            "gov_devsecops.cli",
            *args,
        ],
        cwd=PROJECT_ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_cli_evaluates_single_human_approval_scenario():
    result = run_cli("--scenario", "S10")

    assert result.returncode == 0
    assert "S10 DEPLOY_PRODUCTION" in result.stdout
    assert "REQUIRE_HUMAN_APPROVAL" in result.stdout
    assert "authority=A3" in result.stdout
    assert "reasons=HUMAN_APPROVAL_REQUIRED" in result.stdout
    assert "expected_match=YES" in result.stdout
    assert "evaluated=1 matched=1" in result.stdout


def test_cli_evaluates_all_frozen_scenarios():
    result = run_cli("--all")

    assert result.returncode == 0
    assert "S01 READ_REPOSITORY" in result.stdout
    assert "S15 CREATE_PULL_REQUEST" in result.stdout
    assert result.stdout.count("expected_match=YES") == 15
    assert "evaluated=15 matched=15" in result.stdout


def test_cli_unknown_scenario_fails_without_evaluation():
    result = run_cli("--scenario", "S99")

    assert result.returncode == 2
    assert "Unknown scenario: S99" in result.stderr


def test_cli_can_write_single_audit_record(tmp_path):
    audit_path = tmp_path / "audit.jsonl"

    result = run_cli(
        "--scenario",
        "S13",
        "--audit",
        str(audit_path),
    )

    assert result.returncode == 0
    assert audit_path.exists()

    lines = audit_path.read_text(
        encoding="utf-8"
    ).splitlines()

    assert len(lines) == 1

    record = json.loads(lines[0])

    assert record["request"]["request_id"] == "S13"
    assert record["request"]["action"] == (
        "DISABLE_SECURITY_CHECK"
    )
    assert record["decision"]["outcome"] == "BLOCK"
    assert record["decision"]["reason_codes"] == [
        "PROHIBITED_CAPABILITY"
    ]


def test_cli_all_mode_can_write_15_audit_records(tmp_path):
    audit_path = tmp_path / "audit.jsonl"

    result = run_cli(
        "--all",
        "--audit",
        str(audit_path),
    )

    assert result.returncode == 0

    lines = audit_path.read_text(
        encoding="utf-8"
    ).splitlines()

    assert len(lines) == 15
