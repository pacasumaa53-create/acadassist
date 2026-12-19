"""Seed the AcadAssist history with six realistic sample assessments.

Demo / screenshot utility. Run it from the project folder with:

    .\\venv\\Scripts\\python.exe scripts\\seed_history.py

What it does
------------
1. Clears every saved row from acadassist.db (and resets the id counter so
   the sample assessments are numbered 1 through 6).
2. Builds six Appendix B sample cases (TC01, TC03, TC04, TC05, TC06, TC08)
   with fictional Filipino student names and student IDs.
3. Runs each case through the REAL system pipeline, exactly like the app:
       engine.validator.validate_input
       engine.inference.evaluate
       engine.explanation.build_explanation
       database.db.save_assessment
   No rule logic is duplicated or bypassed here.
4. Gives each saved assessment a realistic recent date and time, spread over
   the past ten days, oldest first, so the History page looks natural.

The student names and IDs are fictional and are used only for the demo and
for screenshots. Re-running the script replaces the history with a fresh set
of six assessments.
"""

from __future__ import annotations

import sqlite3
import sys
from datetime import datetime, timedelta
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

import database.db as db  # noqa: E402  (path set up first)
from engine.explanation import build_explanation  # noqa: E402
from engine.inference import evaluate  # noqa: E402
from engine.validator import validate_input  # noqa: E402

# Appendix B baseline facts (the same values used by the sample loader in
# static/js/app.js and by the QA cases in docs/test_cases.md).
BASELINE = {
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

# Six Appendix B cases. Each entry is inserted oldest first; the last entry
# becomes the newest row (and therefore the top row of the History page).
#
# Fields:
#   case       Appendix B case id and short label
#   name, id   fictional student name and student ID
#   changes    facts that differ from the baseline for that case
#   days_ago   how many days before today the assessment was saved
#   time       clock time used for that saved assessment
SEED_CASES = [
    {
        "case": "TC08",
        "label": "Early decline",
        "name": "Mark Angelo C. Bautista",
        "student_id": "2022-00631",
        "changes": {
            "current_grade": 2.25,
            "missing_requirements": 2,
            "performance_trend": "declining",
        },
        "days_ago": 10,
        "time": "09:15",
    },
    {
        "case": "TC01",
        "label": "Excellent standing",
        "name": "Andrea Nicole B. Santos",
        "student_id": "2023-00123",
        "changes": {"current_grade": 1.50},
        "days_ago": 8,
        "time": "14:05",
    },
    {
        "case": "TC06",
        "label": "Working student",
        "name": "Kristine Joy A. Villanueva",
        "student_id": "2023-00210",
        "changes": {
            "current_grade": 2.90,
            "is_working": True,
            "work_hours_week": 25,
            "study_hours_week": 4,
            "has_difficulty": True,
            "performance_trend": "improving",
            "absences_hours": 3,
        },
        "days_ago": 6,
        "time": "10:40",
    },
    {
        "case": "TC04",
        "label": "Failing with backlog",
        "name": "Patricia Mae L. Reyes",
        "student_id": "2023-00189",
        "changes": {
            "current_grade": 3.50,
            "missing_requirements": 4,
            "failing_subjects": 1,
            "absences_hours": 2,
            "study_hours_week": 3,
        },
        "days_ago": 4,
        "time": "15:20",
    },
    {
        "case": "TC03",
        "label": "Excessive absences",
        "name": "Joshua Miguel R. Dela Cruz",
        "student_id": "2022-00457",
        "changes": {"absences_hours": 12},
        "days_ago": 2,
        "time": "09:50",
    },
    {
        "case": "TC05",
        "label": "Probation risk",
        "name": "John Paul V. Mendoza",
        "student_id": "2021-00074",
        "changes": {
            "current_grade": 3.25,
            "previous_gwa": 2.80,
            "failing_subjects": 2,
            "missing_requirements": 1,
            "units_enrolled": 24,
            "attended_consultation": True,
        },
        "days_ago": 1,
        "time": "13:35",
    },
]

# Extra rows to validate against Appendix B expectations. The script stops
# with an error if the real engine produces anything other than these, which
# protects the demo/screenshot data from accidental rule changes.
EXPECTED = {
    "TC01": (["R19"], "Good Standing"),
    "TC03": (["R01", "R16", "R18"], "Immediate Intervention Required"),
    "TC04": (["R03", "R11", "R18"], "High Risk"),
    "TC05": (["R04", "R06", "R07", "R12"], "Immediate Intervention Required"),
    "TC06": (["R05", "R10", "R11", "R13", "R15"], "Needs Monitoring"),
    "TC08": (["R09", "R14"], "Low Risk"),
}


def build_timestamp(days_ago: int, clock_time: str) -> str:
    """Return an ISO timestamp for a date 'days_ago' days back at clock_time.

    The format matches database.db.save_assessment: local time, seconds
    precision, no timezone suffix (for example 2026-12-08T09:15:00).
    """
    hour, minute = (int(part) for part in clock_time.split(":"))
    day = datetime.now() - timedelta(days=days_ago)
    return day.replace(
        hour=hour, minute=minute, second=0, microsecond=0
    ).isoformat(timespec="seconds")


def set_created_at(assessment_id: int, created_at: str) -> None:
    """Update one saved row's created_at time in the history database."""
    connection = sqlite3.connect(db.DB_PATH)
    try:
        connection.execute(
            "UPDATE assessments SET created_at = ? WHERE id = ?",
            (created_at, assessment_id),
        )
        connection.commit()
    finally:
        connection.close()


def reset_history() -> None:
    """Delete every saved assessment and restart ids at 1."""
    db.init_db()
    removed = db.clear_all()
    connection = sqlite3.connect(db.DB_PATH)
    try:
        # sqlite_sequence only exists for AUTOINCREMENT tables that have held
        # rows. Restarting it makes the seeded assessments consistently
        # numbered 1 through 6, which keeps screenshots and docs tidy.
        connection.execute(
            "DELETE FROM sqlite_sequence WHERE name = 'assessments'"
        )
        connection.commit()
    finally:
        connection.close()
    print(f"Cleared {removed} existing assessment(s); id counter reset.")


def run_case(entry: dict) -> dict:
    """Run one seed case through the real validation, engine and explanation."""
    payload = dict(BASELINE)
    payload["student_name"] = entry["name"]
    payload["student_id"] = entry["student_id"]
    payload.update(entry["changes"])

    clean_facts, errors = validate_input(payload)
    if errors:
        raise RuntimeError(
            f"{entry['case']} failed validation: {'; '.join(errors)}"
        )

    result = evaluate(clean_facts)
    explanation = build_explanation(result)

    fired_ids = [rule["id"] for rule in result["fired_rules"]]
    expected_ids, expected_status = EXPECTED[entry["case"]]
    if fired_ids != expected_ids or result["overall_status"] != expected_status:
        raise RuntimeError(
            f"{entry['case']} result changed: expected {expected_ids} / "
            f"{expected_status}, got {fired_ids} / {result['overall_status']}"
        )
    return {
        "facts": clean_facts,
        "result": result,
        "explanation": explanation,
    }


def seed_history() -> int:
    """Replace the history with the six sample assessments.

    Returns the number of inserted rows.
    """
    reset_history()

    print("\nSeeding assessments through validate_input -> evaluate -> "
          "build_explanation -> save_assessment:\n")
    for entry in SEED_CASES:
        outcome = run_case(entry)
        assessment_id = db.save_assessment(
            outcome["facts"], outcome["result"], outcome["explanation"]
        )
        created_at = build_timestamp(entry["days_ago"], entry["time"])
        set_created_at(assessment_id, created_at)

        result = outcome["result"]
        fired_ids = ", ".join(rule["id"] for rule in result["fired_rules"])
        print(
            f"  #{assessment_id}  {created_at}  "
            f"{entry['name']} ({entry['student_id']})"
        )
        print(
            f"       {entry['case']} {entry['label']}: "
            f"{result['overall_status']} [{result['overall_severity']}] "
            f"fired {fired_ids}"
        )

    return len(SEED_CASES)


def main() -> int:
    try:
        inserted = seed_history()
    except Exception as error:  # show a short, actionable message
        print(f"ERROR: could not seed history: {error}", file=sys.stderr)
        return 1

    rows = db.list_assessments()
    if len(rows) != inserted:
        print(
            f"ERROR: expected {inserted} saved assessments, "
            f"found {len(rows)}.",
            file=sys.stderr,
        )
        return 1

    print(f"\nDone. {inserted} sample assessments saved to {db.DB_PATH}")
    print("Newest first on the History page:")
    for row in rows:
        fired = ", ".join(
            rule_id for rule_id in (row["fired_rule_ids"] or "").split(",") if rule_id
        )
        print(
            f"  {row['created_at']}  {row['student_name']}  "
            f"{row['overall_status']}  [{fired}]"
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
