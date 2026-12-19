"""SQLite database helpers for AcadAssist.

Supporting component: assessment history storage (not decision-making).

The database only stores past assessments for viewing. All decisions are made
by the IF-THEN rules in the engine package.

Database file: acadassist.db in the project root (already gitignored).
Uses Python's built-in sqlite3 module, no ORM. Every function opens its own
connection, uses parameterized queries, and closes the connection when done.
"""

import json
import sqlite3
from datetime import datetime
from pathlib import Path

# Project root is the parent folder of the database/ package.
DB_PATH = Path(__file__).resolve().parent.parent / "acadassist.db"

_CREATE_TABLE_SQL = """
CREATE TABLE IF NOT EXISTS assessments (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    created_at TEXT,
    student_name TEXT,
    student_id TEXT,
    facts_json TEXT,
    overall_severity TEXT,
    overall_status TEXT,
    fired_rule_ids TEXT,
    explanation_json TEXT
)
"""


def _connect():
    """Open a new SQLite connection to the AcadAssist database."""
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def _format_fired_rule_ids(result):
    """Turn result["fired_rules"] into a comma-separated id string."""
    rule_ids = []
    for rule in result.get("fired_rules") or []:
        if isinstance(rule, dict):
            rule_id = rule.get("id")
        else:
            rule_id = rule
        if rule_id:
            rule_ids.append(str(rule_id))
    return ",".join(rule_ids)


def init_db():
    """Create the assessments table if it does not exist yet.

    Called once on application startup. Safe to call more than once because
    the table is only created when missing.
    """
    Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)

    connection = _connect()
    try:
        connection.execute(_CREATE_TABLE_SQL)
        connection.commit()
    finally:
        connection.close()


def save_assessment(facts, result, explanation):
    """Save one assessment and return its new integer id.

    facts       - validated input facts dict (saved as JSON)
    result      - inference engine result dict (overall_severity,
                  overall_status, and fired_rules are stored)
    explanation - full explanation dict/list (saved as JSON)
    """
    created_at = datetime.now().isoformat(timespec="seconds")
    student_name = facts.get("student_name")
    student_id = facts.get("student_id")
    facts_json = json.dumps(facts, ensure_ascii=False)
    overall_severity = result.get("overall_severity")
    overall_status = result.get("overall_status")
    fired_rule_ids = _format_fired_rule_ids(result)
    explanation_json = json.dumps(explanation, ensure_ascii=False)

    connection = _connect()
    try:
        cursor = connection.execute(
            """
            INSERT INTO assessments (
                created_at, student_name, student_id, facts_json,
                overall_severity, overall_status, fired_rule_ids,
                explanation_json
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                created_at,
                student_name,
                student_id,
                facts_json,
                overall_severity,
                overall_status,
                fired_rule_ids,
                explanation_json,
            ),
        )
        connection.commit()
        return cursor.lastrowid
    finally:
        connection.close()


def list_assessments(limit=50):
    """Return assessment summaries, newest first.

    Summary fields only: id, created_at, student_name, student_id,
    overall_severity, overall_status, fired_rule_ids.
    The JSON columns (facts_json, explanation_json) are not included.
    """
    connection = _connect()
    try:
        rows = connection.execute(
            """
            SELECT id, created_at, student_name, student_id,
                   overall_severity, overall_status, fired_rule_ids
            FROM assessments
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
        return [dict(row) for row in rows]
    finally:
        connection.close()


def get_assessment(assessment_id):
    """Return one full assessment record with its JSON columns parsed.

    Returns None if no assessment has that id. The stored facts_json and
    explanation_json columns are returned as parsed Python objects under the
    keys "facts" and "explanation".
    """
    connection = _connect()
    try:
        row = connection.execute(
            "SELECT * FROM assessments WHERE id = ?",
            (assessment_id,),
        ).fetchone()
    finally:
        connection.close()

    if row is None:
        return None

    record = dict(row)
    facts_json = record.pop("facts_json")
    explanation_json = record.pop("explanation_json")
    record["facts"] = json.loads(facts_json) if facts_json is not None else None
    record["explanation"] = (
        json.loads(explanation_json) if explanation_json is not None else None
    )
    return record


def delete_assessment(assessment_id):
    """Delete one assessment by id.

    Returns True if a row was deleted, False if no assessment had that id.
    """
    connection = _connect()
    try:
        cursor = connection.execute(
            "DELETE FROM assessments WHERE id = ?",
            (assessment_id,),
        )
        connection.commit()
        return cursor.rowcount > 0
    finally:
        connection.close()


def clear_all():
    """Delete every saved assessment and return how many rows were removed.

    The AUTOINCREMENT counter is left as is, so ids are not reused after a
    clear.
    """
    connection = _connect()
    try:
        cursor = connection.execute("DELETE FROM assessments")
        connection.commit()
        return cursor.rowcount
    finally:
        connection.close()
