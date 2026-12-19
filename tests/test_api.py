"""API tests for AcadAssist (Flask routes and assessment history).

Run from the acadassist project folder with:
    pytest tests/test_api.py -v

Each test uses a temporary SQLite database so the real acadassist.db history
is never changed by the test suite.
"""

import pytest

import database.db as db_module
from app import app
from engine.knowledge_base import CATEGORIES, STATUS_LABELS


def baseline_payload():
    """Appendix B baseline facts as a JSON-ready dict."""
    return {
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


@pytest.fixture
def client(tmp_path, monkeypatch):
    """Flask test client backed by a fresh temporary history database."""
    monkeypatch.setattr(db_module, "DB_PATH", tmp_path / "test_acadassist.db")
    db_module.init_db()
    app.config.update(TESTING=True)
    with app.test_client() as test_client:
        yield test_client


# ---------------------------------------------------------------------------
# GET /api/rules
# ---------------------------------------------------------------------------


def test_api_rules_returns_all_20_rules(client):
    response = client.get("/api/rules")
    assert response.status_code == 200
    rules = response.get_json()
    assert isinstance(rules, list)
    assert len(rules) == 20
    assert [rule["id"] for rule in rules] == [f"R{n:02d}" for n in range(1, 21)]

    expected_keys = {
        "id",
        "name",
        "category",
        "if_text",
        "then_text",
        "recommendation",
        "severity",
    }
    for rule in rules:
        assert set(rule) == expected_keys
        assert rule["category"] in CATEGORIES
        assert rule["severity"] in STATUS_LABELS
        assert isinstance(rule["recommendation"], list)
        assert rule["recommendation"]
        assert all(isinstance(action, str) and action for action in rule["recommendation"])
        assert rule["if_text"]
        assert rule["then_text"]


def test_api_rules_r01_matches_appendix_a(client):
    rules = {rule["id"]: rule for rule in client.get("/api/rules").get_json()}
    r01 = rules["R01"]
    assert r01["name"] == "Excessive Absences"
    assert r01["category"] == "Attendance"
    assert r01["if_text"] == "absence_rate \u2265 20%"
    assert r01["then_text"] == (
        "Student is at risk of being dropped for excessive absences"
    )
    assert r01["recommendation"] == [
        "Meet the instructor immediately",
        "submit excuse letters for valid absences",
        "refer to adviser",
    ]
    assert r01["severity"] == "CRITICAL"


# ---------------------------------------------------------------------------
# POST /api/assess - valid scenarios and history saving
# ---------------------------------------------------------------------------


def test_api_assess_returns_result_explanation_and_saves_history(client):
    payload = baseline_payload()
    payload.update(
        {"student_name": "Ana Reyes", "student_id": "2026-00303", "absences_hours": 12}
    )

    response = client.post("/api/assess", json=payload)
    assert response.status_code == 200
    data = response.get_json()

    assert set(data) == {"assessment_id", "facts", "result", "explanation"}
    assert isinstance(data["assessment_id"], int)
    assert data["facts"]["absence_rate"] == 22.22
    assert data["result"]["overall_severity"] == "CRITICAL"
    assert data["result"]["overall_status"] == "Immediate Intervention Required"
    assert [rule["id"] for rule in data["result"]["fired_rules"]] == [
        "R01",
        "R16",
        "R18",
    ]
    assert len(data["result"]["not_fired_rules"]) == 17
    assert data["result"]["rules_evaluated"] == 20

    explanation = data["explanation"]
    assert explanation["summary"] == (
        "AcadAssist evaluated 20 rules. 3 rules were triggered. "
        "The highest severity is CRITICAL, so the overall status is "
        "'Immediate Intervention Required'."
    )
    assert len(explanation["reasoning_trace"]) == 3
    assert len(explanation["why_not"]) == 17
    assert explanation["recommendation_plan"][0] == "Meet the instructor immediately"
    assert [rule["id"] for rule in explanation["fired_rules"]] == ["R01", "R18", "R16"]

    # The assessment was saved to the history database.
    history = client.get("/api/history").get_json()
    assert len(history) == 1
    summary = history[0]
    assert summary["id"] == data["assessment_id"]
    assert summary["student_name"] == "Ana Reyes"
    assert summary["student_id"] == "2026-00303"
    assert summary["overall_severity"] == "CRITICAL"
    assert summary["overall_status"] == "Immediate Intervention Required"
    assert summary["fired_rule_ids"] == "R01,R16,R18"
    assert "facts_json" not in summary and "explanation_json" not in summary

    # The detail endpoint returns the parsed facts and explanation.
    detail_response = client.get(f"/api/history/{data['assessment_id']}")
    assert detail_response.status_code == 200
    detail = detail_response.get_json()
    assert detail["id"] == data["assessment_id"]
    assert detail["facts"]["absence_rate"] == 22.22
    assert detail["facts"]["student_name"] == "Ana Reyes"
    assert detail["explanation"]["summary"] == explanation["summary"]
    assert len(detail["explanation"]["fired_rules"]) == 3
    assert len(detail["explanation"]["why_not"]) == 17


def test_api_assess_good_standing_case(client):
    payload = baseline_payload()
    payload.update({"year_level": 4, "current_grade": 2.25, "inc_count": 1})

    data = client.post("/api/assess", json=payload).get_json()
    assert data["result"]["overall_status"] == "High Risk"
    # result.fired_rules is in rule-ID order; explanation lists rules (and
    # their recommended actions) by severity first: R17 (HIGH), then R08 (MODERATE).
    assert [rule["id"] for rule in data["result"]["fired_rules"]] == ["R08", "R17"]
    assert [rule["id"] for rule in data["explanation"]["fired_rules"]] == ["R17", "R08"]
    assert data["explanation"]["recommendation_plan"] == [
        "Evaluate graduation requirements with the adviser/registrar",
        "Complete the requirements before the completion deadline",
    ]


def test_api_assess_tc02_saves_good_standing_default(client):
    response = client.post("/api/assess", json=baseline_payload())
    assert response.status_code == 200
    data = response.get_json()
    assert [rule["id"] for rule in data["result"]["fired_rules"]] == ["R20"]
    assert data["result"]["overall_status"] == "Good Standing"
    assert data["explanation"]["summary"].endswith(
        "The highest severity is NONE, so the overall status is 'Good Standing'."
    )


# ---------------------------------------------------------------------------
# POST /api/assess - validation errors (HTTP 400, nothing saved)
# ---------------------------------------------------------------------------

VALIDATION_CASES = [
    (
        "grade_6",
        {"current_grade": 6.00},
        ["Current grade must be between 1.00 and 5.00."],
    ),
    (
        "negative_absences",
        {"absences_hours": -1},
        ["Absences hours must be at least 0."],
    ),
    (
        "absences_exceed_total",
        {"absences_hours": 60, "total_class_hours": 54},
        ["Absences hours cannot exceed total class hours."],
    ),
    (
        "missing_year_level",
        {"year_level": None},
        ["Year level is required."],
    ),
    (
        "letters_in_grade",
        {"current_grade": "abc"},
        ["Current grade must be a number between 1.00 and 5.00."],
    ),
    (
        "letters_in_whole_number_field",
        {"missing_requirements": "two"},
        [
            "Missing requirements must be a whole number between "
            "0 and 20."
        ],
    ),
]


@pytest.mark.parametrize(
    "case_id, changes, expected_errors",
    VALIDATION_CASES,
    ids=[case[0] for case in VALIDATION_CASES],
)
def test_api_assess_rejects_invalid_input(
    client, case_id, changes, expected_errors
):
    payload = baseline_payload()
    for key, value in changes.items():
        if key == "year_level" and value is None:
            payload.pop(key, None)
        else:
            payload[key] = value

    response = client.post("/api/assess", json=payload)
    assert response.status_code == 400
    data = response.get_json()
    assert data == {"errors": expected_errors}
    assert "result" not in data and "assessment_id" not in data

    # Invalid input must not be saved to history.
    assert client.get("/api/history").get_json() == []


def test_api_assess_rejects_invalid_json(client):
    response = client.post(
        "/api/assess",
        data="{this is not json",
        content_type="application/json",
    )
    assert response.status_code == 400
    assert response.get_json() == {
        "errors": ["Request body must be valid JSON."]
    }


def test_api_assess_reports_all_errors_at_once(client):
    payload = baseline_payload()
    payload.update(
        {
            "year_level": None,
            "absences_hours": -5,
            "current_grade": 9.00,
        }
    )
    payload.pop("performance_trend")

    response = client.post("/api/assess", json=payload)
    assert response.status_code == 400
    errors = response.get_json()["errors"]
    assert "Year level is required." in errors
    assert "Absences hours must be at least 0." in errors
    assert "Current grade must be between 1.00 and 5.00." in errors
    assert "Performance trend is required." in errors


# ---------------------------------------------------------------------------
# History CRUD API
# ---------------------------------------------------------------------------


def test_api_history_delete_and_clear(client):
    first_id = client.post("/api/assess", json=baseline_payload()).get_json()[
        "assessment_id"
    ]
    payload = baseline_payload()
    payload["student_name"] = "Second Student"
    second_id = client.post("/api/assess", json=payload).get_json()[
        "assessment_id"
    ]
    assert second_id > first_id

    # Newest first.
    history = client.get("/api/history").get_json()
    assert [row["id"] for row in history] == [second_id, first_id]

    # Delete one assessment.
    delete_response = client.delete(f"/api/history/{first_id}")
    assert delete_response.status_code == 200
    assert delete_response.get_json() == {
        "deleted": True,
        "assessment_id": first_id,
    }
    assert client.get(f"/api/history/{first_id}").status_code == 404
    assert [row["id"] for row in client.get("/api/history").get_json()] == [
        second_id
    ]

    # Deleting a missing assessment is a JSON 404.
    missing_response = client.delete(f"/api/history/{first_id}")
    assert missing_response.status_code == 404
    assert missing_response.is_json
    assert missing_response.get_json() == {"error": "Assessment not found."}

    # Clear all remaining history.
    clear_response = client.delete("/api/history")
    assert clear_response.status_code == 200
    assert clear_response.get_json() == {"deleted_count": 1}
    assert client.get("/api/history").get_json() == []

    clear_again = client.delete("/api/history")
    assert clear_again.status_code == 200
    assert clear_again.get_json() == {"deleted_count": 0}


def test_api_missing_history_detail_returns_json_404(client):
    response = client.get("/api/history/9999")
    assert response.status_code == 404
    assert response.is_json
    assert response.get_json() == {"error": "Assessment not found."}


def test_api_unknown_route_and_wrong_method_return_json(client):
    not_found = client.get("/api/does-not-exist")
    assert not_found.status_code == 404
    assert not_found.is_json
    assert not_found.get_json() == {"error": "API endpoint not found."}

    wrong_method = client.get("/api/assess")
    assert wrong_method.status_code == 405
    assert wrong_method.is_json
    assert wrong_method.get_json() == {
        "error": "Method not allowed for this API endpoint."
    }


# ---------------------------------------------------------------------------
# Pages still render
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "path, expected_text",
    [
        ("/", "Student Assessment"),
        ("/rules", "Knowledge Base"),
        ("/history", "Assessment History"),
        ("/about", "About AcadAssist"),
    ],
)
def test_pages_render(client, path, expected_text):
    response = client.get(path)
    assert response.status_code == 200
    assert expected_text in response.get_data(as_text=True)


def test_history_page_has_table_detail_and_empty_state(client):
    html = client.get("/history").get_data(as_text=True)
    assert 'id="history-tbody"' in html
    assert 'id="history-empty"' in html
    assert "No assessments yet. Run your first evaluation on the Assess page." in html
    assert 'id="history-clear"' in html
    assert 'id="history-detail"' in html
