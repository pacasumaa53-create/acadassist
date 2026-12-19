"""Run the automated AcadAssist QA test cases and fill docs/test_cases.md.

Reads the ``TC``, ``BC``, and ``VAL`` rows from docs/test_cases.md, sends each
case through ``POST /api/assess`` using Flask's test client with an isolated
temporary SQLite database, checks the expected fired rules/status (or HTTP 400
validation message), prints a Pass/Fail report, and writes the Actual columns
and Result back into docs/test_cases.md.

Run from the project folder with:
    .\\venv\\Scripts\\python.exe scripts\\run_test_cases.py

The Flask server does not need to be running for this script: it uses the same
Flask application and API route with a temporary database, so the real
acadassist.db history is never changed.
"""

from __future__ import annotations

import json
import re
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import database.db as db_module  # noqa: E402  (path set up first)

DEFAULT_DOC = PROJECT_ROOT / "docs" / "test_cases.md"

COLUMNS = [
    "Test ID",
    "Scenario",
    "Input Summary",
    "Expected Fired Rules",
    "Expected Status",
    "Actual Fired Rules",
    "Actual Status",
    "Result (Pass/Fail)",
]

AUTOMATED_ID = re.compile(r"^(TC|BC|VAL)\d+$")
VALIDATION_RULES_LABEL = "None (HTTP 400)"

# Appendix B baseline facts (also documented in docs/test_cases.md).
BASELINE = {
    "student_name": "QA Student",
    "student_id": "QA-001",
    "year_level": 2,
    "absences_hours": 0,
    "total_class_hours": 54,
    "current_grade": 2.00,
    "failing_subjects": 0,
    "missing_requirements": 0,
    "inc_count": 0,
    "previous_gwa": 2.00,
    "units_enrolled": 21,
    "study_hours_week": 10,
    "is_working": False,
    "work_hours_week": 0,
    "has_difficulty": False,
    "attended_consultation": False,
    "performance_trend": "stable",
}


@dataclass
class Case:
    """One automated test case parsed from the markdown table."""

    test_id: str
    scenario: str
    input_summary: str
    expected_rules_text: str
    expected_status_text: str
    payload: dict | None
    expected_rule_ids: list[str] | None = None
    expected_error: str | None = None

    @property
    def is_validation(self) -> bool:
        return self.expected_rules_text.strip() == VALIDATION_RULES_LABEL


@dataclass
class Outcome:
    """The actual result of running one case."""

    case: Case
    actual_rules: str
    actual_status: str
    passed: bool
    failure_reason: str = ""


def split_table_row(line: str) -> list[str] | None:
    """Split a markdown table row into stripped cells, or return None."""
    stripped = line.strip()
    if not (stripped.startswith("|") and stripped.endswith("|")):
        return None
    return [cell.strip() for cell in stripped[1:-1].split("|")]


def parse_payload(input_summary: str) -> dict:
    """Build a JSON payload from the machine-readable part of Input Summary.

    The text before an em dash is a comma-separated list of key=value pairs
    whose values are JSON literals (for example ``absences_hours=12`` or
    ``performance_trend="improving"``). ``<missing>`` removes a baseline key.
    A summary starting with "Baseline" means no changes from the baseline.
    """
    spec = input_summary.split("\u2014", 1)[0].strip()
    payload = dict(BASELINE)

    if spec.lower().startswith("baseline"):
        return payload

    missing_keys: list[str] = []
    changes: dict = {}
    for part in spec.split(","):
        part = part.strip()
        if not part:
            continue
        key, separator, raw_value = part.partition("=")
        if not separator:
            raise ValueError(f"Malformed Input Summary entry: {part!r}")
        key = key.strip()
        raw_value = raw_value.strip()
        if raw_value == "<missing>":
            missing_keys.append(key)
        else:
            changes[key] = json.loads(raw_value)

    for key in missing_keys:
        payload.pop(key, None)
    payload.update(changes)
    return payload


def parse_cases(doc_path: Path) -> list[Case]:
    """Read every automated test case row from the markdown document."""
    cases: list[Case] = []
    seen_ids: set[str] = set()

    for line in doc_path.read_text(encoding="utf-8").splitlines():
        cells = split_table_row(line)
        if not cells or len(cells) != len(COLUMNS):
            continue
        if cells[0] not in COLUMNS and not AUTOMATED_ID.match(cells[0]):
            continue
        if cells == COLUMNS or not AUTOMATED_ID.match(cells[0]):
            continue

        test_id, scenario, input_summary, expected_rules, expected_status = cells[:5]
        if test_id in seen_ids:
            raise ValueError(f"Duplicate Test ID in {doc_path.name}: {test_id}")
        seen_ids.add(test_id)

        case = Case(
            test_id=test_id,
            scenario=scenario,
            input_summary=input_summary,
            expected_rules_text=expected_rules,
            expected_status_text=expected_status,
            payload=parse_payload(input_summary),
        )

        if case.is_validation:
            prefix = "Error: "
            if not expected_status.startswith(prefix):
                raise ValueError(
                    f"{test_id}: expected status must start with {prefix!r}"
                )
            case.expected_error = expected_status[len(prefix):].strip()
        else:
            case.expected_rule_ids = [
                rule_id.strip()
                for rule_id in expected_rules.split(",")
                if rule_id.strip()
            ]
            if not case.expected_rule_ids:
                raise ValueError(f"{test_id}: no expected fired rules listed")

        cases.append(case)

    if not cases:
        raise ValueError(f"No automated test cases found in {doc_path}")
    return cases


def format_errors(data: object) -> str:
    """Format an API error payload for the report and table."""
    if isinstance(data, dict):
        errors = data.get("errors")
        if isinstance(errors, list) and errors:
            return "Error: " + "; ".join(str(item) for item in errors)
        error = data.get("error")
        if isinstance(error, str) and error:
            return "Error: " + error
    return ""


def run_success_case(client, case: Case) -> Outcome:
    """Run one valid-input case through POST /api/assess."""
    response = client.post("/api/assess", json=case.payload)
    data = response.get_json(silent=True)

    if response.status_code != 200 or not isinstance(data, dict):
        error_text = format_errors(data) or f"HTTP {response.status_code}"
        return Outcome(
            case=case,
            actual_rules="None",
            actual_status=error_text,
            passed=False,
            failure_reason=f"Expected HTTP 200, got HTTP {response.status_code}",
        )

    result = data.get("result") or {}
    fired = result.get("fired_rules") or []
    actual_rule_ids = [rule.get("id") for rule in fired if isinstance(rule, dict)]
    actual_rules = ", ".join(rule_id for rule_id in actual_rule_ids if rule_id) or "None"
    actual_status = str(result.get("overall_status") or "")

    expected_ids = case.expected_rule_ids or []
    rules_match = sorted(actual_rule_ids) == sorted(expected_ids)
    status_match = actual_status == case.expected_status_text
    all_rules_accounted = (
        result.get("rules_evaluated") == 20
        and len(fired) + len(result.get("not_fired_rules") or []) == 20
    )
    passed = rules_match and status_match and all_rules_accounted

    reasons = []
    if not rules_match:
        reasons.append(f"rules expected {expected_ids}, got {actual_rule_ids}")
    if not status_match:
        reasons.append(
            f"status expected {case.expected_status_text!r}, got {actual_status!r}"
        )
    if not all_rules_accounted:
        reasons.append("engine did not account for all 20 rules")

    return Outcome(
        case=case,
        actual_rules=actual_rules,
        actual_status=actual_status,
        passed=passed,
        failure_reason="; ".join(reasons),
    )


def run_validation_case(client, case: Case) -> Outcome:
    """Run one invalid-input case and check HTTP 400 plus no history row."""
    before = len(client.get("/api/history").get_json(silent=True) or [])
    response = client.post("/api/assess", json=case.payload)
    data = response.get_json(silent=True)
    after = len(client.get("/api/history").get_json(silent=True) or [])

    errors = data.get("errors") if isinstance(data, dict) else None
    exact_error = (
        response.status_code == 400
        and isinstance(data, dict)
        and data == {"errors": [case.expected_error]}
    )
    nothing_saved = before == after

    if response.status_code == 400:
        actual_rules = VALIDATION_RULES_LABEL
        actual_status = format_errors(data) or "Error: (empty error response)"
    else:
        actual_rules = "None"
        actual_status = (
            format_errors(data)
            or f"HTTP {response.status_code}: {response.get_data(as_text=True)[:120]}"
        )
        result = data.get("result") if isinstance(data, dict) else None
        if isinstance(result, dict):
            fired = result.get("fired_rules") or []
            actual_rules = ", ".join(
                rule.get("id", "") for rule in fired if isinstance(rule, dict)
            ) or "None"
            actual_status = str(result.get("overall_status") or actual_status)

    reasons = []
    if response.status_code != 400:
        reasons.append(f"expected HTTP 400, got HTTP {response.status_code}")
    elif not exact_error:
        reasons.append(
            f"expected errors [{case.expected_error!r}], got {errors!r}"
        )
    if not nothing_saved:
        reasons.append("invalid request added a history row")

    return Outcome(
        case=case,
        actual_rules=actual_rules,
        actual_status=actual_status,
        passed=not reasons,
        failure_reason="; ".join(reasons),
    )


def execute_cases(cases: list[Case]) -> list[Outcome]:
    """Run all cases with Flask's test client and a temporary database."""
    with tempfile.TemporaryDirectory(prefix="acadassist_qa_") as temp_dir:
        # Point the database helpers at a throwaway database BEFORE importing
        # app, because app.py calls init_db() at import time.
        db_module.DB_PATH = Path(temp_dir) / "qa_test_acadassist.db"
        from app import app  # imported here so the real DB is never opened

        app.config.update(TESTING=True)
        db_module.init_db()

        outcomes: list[Outcome] = []
        with app.test_client() as client:
            for case in cases:
                if case.is_validation:
                    outcome = run_validation_case(client, case)
                else:
                    outcome = run_success_case(client, case)
                outcomes.append(outcome)
        return outcomes


def write_actuals(doc_path: Path, outcomes: list[Outcome]) -> int:
    """Replace the Actual columns for automated rows in the markdown file."""
    by_id = {outcome.case.test_id: outcome for outcome in outcomes}
    lines = doc_path.read_text(encoding="utf-8").splitlines()
    updated = 0

    for index, line in enumerate(lines):
        cells = split_table_row(line)
        if not cells or len(cells) != len(COLUMNS):
            continue
        test_id = cells[0]
        outcome = by_id.get(test_id)
        if outcome is None:
            continue

        cells[5] = outcome.actual_rules
        cells[6] = outcome.actual_status
        cells[7] = "Pass" if outcome.passed else "Fail"
        for value in cells[5:8]:
            if "|" in value:
                raise ValueError(
                    f"{test_id}: table value contains a pipe character: {value!r}"
                )
        lines[index] = "| " + " | ".join(cells) + " |"
        updated += 1

    if updated != len(outcomes):
        raise ValueError(
            f"Updated {updated} table rows but ran {len(outcomes)} cases"
        )

    with open(doc_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write("\n".join(lines) + "\n")
    return updated


def print_report(outcomes: list[Outcome], doc_path: Path) -> None:
    """Print a readable Pass/Fail report for every automated case."""
    print("AcadAssist QA – POST /api/assess test run")
    print(f"Test cases: {doc_path}")
    print("=" * 100)

    for outcome in outcomes:
        case = outcome.case
        result = "PASS" if outcome.passed else "FAIL"
        print(f"[{result}] {case.test_id} – {case.scenario}")
        if case.is_validation:
            print(f"       Expected: HTTP 400 / {case.expected_status_text}")
            print(f"       Actual:   {outcome.actual_status}")
        else:
            expected_rules = case.expected_rules_text
            print(f"       Expected: {expected_rules} / {case.expected_status_text}")
            print(
                f"       Actual:   {outcome.actual_rules} / {outcome.actual_status}"
            )
        if not outcome.passed:
            print(f"       Reason:   {outcome.failure_reason}")

    passed = sum(1 for outcome in outcomes if outcome.passed)
    failed = len(outcomes) - passed
    print("=" * 100)
    print(f"TOTAL: {len(outcomes)} cases | {passed} passed | {failed} failed")
    print(f"Actual columns written to: {doc_path}")


def main(argv: list[str] | None = None) -> int:
    args = list(sys.argv[1:] if argv is None else argv)
    doc_path = DEFAULT_DOC
    if args:
        if len(args) == 2 and args[0] == "--doc":
            doc_path = Path(args[1]).resolve()
        else:
            print("Usage: python scripts/run_test_cases.py [--doc path\\to\\test_cases.md]")
            return 2

    cases = parse_cases(doc_path)
    outcomes = execute_cases(cases)
    write_actuals(doc_path, outcomes)
    print_report(outcomes, doc_path)

    return 0 if all(outcome.passed for outcome in outcomes) else 1


if __name__ == "__main__":
    sys.exit(main())
