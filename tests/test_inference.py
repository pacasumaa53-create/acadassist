"""Tests for engine/inference.py (Rule Evaluation Mechanism).

Run from the acadassist project folder with:
    pytest tests/test_inference.py -v

Covers:
  * baseline_facts() firing only R20
  * one FIRES test and one DOES NOT FIRE test for every rule R01-R20
  * boundary tests for absences, grades, units, work hours, and study hours
  * chain exclusivity (R01/R02 and R03/R04/R05)
  * every Appendix B scenario (TC01-TC09)
"""

import pytest

from engine.inference import evaluate


@pytest.fixture
def baseline_facts():
    """A clean student who triggers no rule except R20 (Appendix B baseline)."""
    return {
        "student_name": "",
        "student_id": "",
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


def evaluate_with(baseline, **changes):
    """Return the inference result after applying changes to a copy of baseline."""
    facts = dict(baseline)
    facts.update(changes)
    return evaluate(facts)


def fired_ids(result):
    """Return the fired rule IDs in the order returned by the engine."""
    return [rule["id"] for rule in result["fired_rules"]]


def not_fired_ids(result):
    """Return the non-fired rule IDs in the order returned by the engine."""
    return [rule["id"] for rule in result["not_fired_rules"]]


# ---------------------------------------------------------------------------
# Baseline and result-shape tests
# ---------------------------------------------------------------------------


def test_baseline_fires_only_R20(baseline_facts):
    result = evaluate(baseline_facts)
    assert fired_ids(result) == ["R20"]
    assert result["overall_severity"] == "NONE"
    assert result["overall_status"] == "Good Standing"
    assert result["rules_evaluated"] == 20
    assert len(result["fired_rules"]) + len(result["not_fired_rules"]) == 20
    assert result["facts"]["absence_rate"] == 0.0


def test_evaluate_does_not_modify_input_facts(baseline_facts):
    original = dict(baseline_facts)
    evaluate(baseline_facts)
    assert baseline_facts == original
    assert "absence_rate" not in baseline_facts


def test_every_fired_rule_has_complete_record(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=12)
    for rule in result["fired_rules"]:
        assert set(rule) == {
            "id",
            "name",
            "severity",
            "conclusion",
            "recommendation",
            "evidence",
        }
        assert rule["name"]
        assert rule["severity"] in {"CRITICAL", "HIGH", "MODERATE", "LOW", "INFO", "NONE"}
        assert rule["conclusion"]
        assert isinstance(rule["recommendation"], list) and rule["recommendation"]
        assert isinstance(rule["evidence"], list) and rule["evidence"]
        assert all(isinstance(item, str) and item for item in rule["evidence"])


def test_every_not_fired_rule_has_a_reason(baseline_facts):
    result = evaluate(baseline_facts)
    for rule in result["not_fired_rules"]:
        assert rule["id"].startswith("R")
        assert rule["name"]
        assert rule["reason"]


# ---------------------------------------------------------------------------
# R01 - Excessive Absences
# ---------------------------------------------------------------------------


def test_R01_fires(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=12)  # 22.22%
    assert "R01" in fired_ids(result)
    assert "R02" not in fired_ids(result)


def test_R01_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=10)  # 18.52%
    assert "R01" not in fired_ids(result)
    assert "R02" in fired_ids(result)


# ---------------------------------------------------------------------------
# R02 - Attendance Warning
# ---------------------------------------------------------------------------


def test_R02_fires(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=7)  # 12.96%
    assert "R02" in fired_ids(result)
    assert "R01" not in fired_ids(result)


def test_R02_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=5)  # 9.26%
    assert "R02" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R03 - Failing with Backlog
# ---------------------------------------------------------------------------


def test_R03_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, current_grade=3.50, missing_requirements=4
    )
    ids = fired_ids(result)
    assert "R03" in ids
    assert "R04" not in ids
    assert "R05" not in ids


def test_R03_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, current_grade=3.50, missing_requirements=2
    )
    ids = fired_ids(result)
    assert "R03" not in ids
    assert "R04" in ids


# ---------------------------------------------------------------------------
# R04 - Failing Grade
# ---------------------------------------------------------------------------


def test_R04_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, current_grade=3.25, missing_requirements=1
    )
    ids = fired_ids(result)
    assert "R04" in ids
    assert "R03" not in ids
    assert "R05" not in ids


def test_R04_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, current_grade=3.00, missing_requirements=2
    )
    ids = fired_ids(result)
    assert "R04" not in ids
    assert "R05" in ids


# ---------------------------------------------------------------------------
# R05 - Borderline Passing
# ---------------------------------------------------------------------------


def test_R05_fires(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=2.90)
    assert "R05" in fired_ids(result)


def test_R05_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=2.74)
    assert "R05" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R06 - Multiple Failing Subjects
# ---------------------------------------------------------------------------


def test_R06_fires(baseline_facts):
    result = evaluate_with(baseline_facts, failing_subjects=2)
    assert "R06" in fired_ids(result)


def test_R06_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, failing_subjects=1)
    assert "R06" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R07 - Probation Risk
# ---------------------------------------------------------------------------


def test_R07_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, previous_gwa=2.80, failing_subjects=1
    )
    assert "R07" in fired_ids(result)


def test_R07_does_not_fire(baseline_facts):
    # Just outside the boundary: exactly 2.50 is not above 2.50.
    result = evaluate_with(
        baseline_facts, previous_gwa=2.50, failing_subjects=1
    )
    assert "R07" not in fired_ids(result)


def test_R07_does_not_fire_without_previous_gwa(baseline_facts):
    result = evaluate_with(
        baseline_facts, previous_gwa=None, failing_subjects=2
    )
    assert "R07" not in fired_ids(result)
    reasons = {rule["id"]: rule["reason"] for rule in result["not_fired_rules"]}
    assert reasons["R07"] == "No previous GWA on record"


# ---------------------------------------------------------------------------
# R08 - Incomplete Grades
# ---------------------------------------------------------------------------


def test_R08_fires(baseline_facts):
    result = evaluate_with(baseline_facts, inc_count=1)
    assert "R08" in fired_ids(result)


def test_R08_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, inc_count=0)
    assert "R08" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R09 - Pending Requirements
# ---------------------------------------------------------------------------


def test_R09_fires(baseline_facts):
    result = evaluate_with(baseline_facts, missing_requirements=2)
    assert "R09" in fired_ids(result)


def test_R09_does_not_fire(baseline_facts):
    # 3 missing requirements is a backlog, not a minor pending requirement.
    result = evaluate_with(baseline_facts, missing_requirements=3)
    assert "R09" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R10 - Work-Study Conflict
# ---------------------------------------------------------------------------


def test_R10_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts,
        is_working=True,
        work_hours_week=25,
        current_grade=2.90,
    )
    assert "R10" in fired_ids(result)


def test_R10_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts,
        is_working=True,
        work_hours_week=19.9,
        current_grade=2.90,
    )
    assert "R10" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R11 - Insufficient Study Time
# ---------------------------------------------------------------------------


def test_R11_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, study_hours_week=4, current_grade=2.90
    )
    assert "R11" in fired_ids(result)


def test_R11_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, study_hours_week=5, current_grade=2.90
    )
    assert "R11" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R12 - Academic Overload
# ---------------------------------------------------------------------------


def test_R12_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, units_enrolled=24, failing_subjects=1
    )
    assert "R12" in fired_ids(result)


def test_R12_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, units_enrolled=23, failing_subjects=1
    )
    assert "R12" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R13 - Needs Support Services
# ---------------------------------------------------------------------------


def test_R13_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, has_difficulty=True, current_grade=2.80
    )
    assert "R13" in fired_ids(result)


def test_R13_does_not_fire(baseline_facts):
    # Difficulty reported, but none of the at-risk conditions is true.
    result = evaluate_with(baseline_facts, has_difficulty=True)
    assert "R13" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R14 - Early Decline
# ---------------------------------------------------------------------------


def test_R14_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, performance_trend="declining", current_grade=2.25
    )
    assert "R14" in fired_ids(result)


def test_R14_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, performance_trend="declining", current_grade=2.75
    )
    assert "R14" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R15 - Positive Recovery
# ---------------------------------------------------------------------------


def test_R15_fires(baseline_facts):
    result = evaluate_with(
        baseline_facts, performance_trend="improving", current_grade=2.90
    )
    assert "R15" in fired_ids(result)


def test_R15_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, performance_trend="improving", current_grade=2.74
    )
    assert "R15" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R16 - Hidden Disengagement
# ---------------------------------------------------------------------------


def test_R16_fires(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=7, current_grade=2.00)
    assert "R16" in fired_ids(result)


def test_R16_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, absences_hours=7, current_grade=2.26)
    assert "R16" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R17 - Graduation Delay Risk
# ---------------------------------------------------------------------------


def test_R17_fires(baseline_facts):
    result = evaluate_with(baseline_facts, year_level=4, inc_count=1)
    assert "R17" in fired_ids(result)


def test_R17_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, year_level=3, inc_count=1)
    assert "R17" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R18 - Mandatory Consultation
# ---------------------------------------------------------------------------


def test_R18_fires(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=3.25)
    assert "R18" in fired_ids(result)


def test_R18_does_not_fire(baseline_facts):
    result = evaluate_with(
        baseline_facts, current_grade=3.25, attended_consultation=True
    )
    assert "R18" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R19 - Excellent Standing
# ---------------------------------------------------------------------------


def test_R19_fires(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=1.50)
    ids = fired_ids(result)
    assert "R19" in ids
    assert "R20" not in ids


def test_R19_does_not_fire(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=1.76)
    assert "R19" not in fired_ids(result)


# ---------------------------------------------------------------------------
# R20 - Good Standing (default)
# ---------------------------------------------------------------------------


def test_R20_fires(baseline_facts):
    result = evaluate(baseline_facts)
    assert fired_ids(result) == ["R20"]


def test_R20_does_not_fire(baseline_facts):
    # R09 (LOW) fires, so the default R20 must not fire.
    result = evaluate_with(baseline_facts, missing_requirements=2)
    assert "R09" in fired_ids(result)
    assert "R20" not in fired_ids(result)


# ---------------------------------------------------------------------------
# Boundary tests (Appendix A / Prompt 9)
# ---------------------------------------------------------------------------


def test_boundary_absence_rate_exactly_20_percent_fires_R01_not_R02(baseline_facts):
    result = evaluate_with(
        baseline_facts, absences_hours=12, total_class_hours=60
    )
    assert result["facts"]["absence_rate"] == 20.0
    ids = fired_ids(result)
    assert "R01" in ids
    assert "R02" not in ids


def test_boundary_absence_rate_exactly_10_percent_fires_R02(baseline_facts):
    result = evaluate_with(
        baseline_facts, absences_hours=6, total_class_hours=60
    )
    assert result["facts"]["absence_rate"] == 10.0
    ids = fired_ids(result)
    assert "R02" in ids
    assert "R01" not in ids


def test_boundary_absence_rate_just_below_10_percent_fires_neither(baseline_facts):
    result = evaluate_with(
        baseline_facts, absences_hours=5.99, total_class_hours=60
    )
    ids = fired_ids(result)
    assert "R01" not in ids
    assert "R02" not in ids
    assert "R16" not in ids


def test_boundary_grade_exactly_3_00_fires_R05_not_R04(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=3.00)
    ids = fired_ids(result)
    assert "R05" in ids
    assert "R04" not in ids
    assert "R03" not in ids


def test_boundary_grade_exactly_2_75_fires_R05(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=2.75)
    ids = fired_ids(result)
    assert "R05" in ids
    assert "R04" not in ids
    assert "R03" not in ids


def test_boundary_grade_3_01_with_3_missing_fires_R03(baseline_facts):
    result = evaluate_with(
        baseline_facts, current_grade=3.01, missing_requirements=3
    )
    ids = fired_ids(result)
    assert "R03" in ids
    assert "R04" not in ids
    assert "R05" not in ids
    # R18 also fires: failing grade with no consultation yet.
    assert ids == ["R03", "R18"]


def test_boundary_units_exactly_24_triggers_R12(baseline_facts):
    result = evaluate_with(
        baseline_facts, units_enrolled=24, failing_subjects=1
    )
    assert "R12" in fired_ids(result)


def test_boundary_units_23_does_not_trigger_R12(baseline_facts):
    result = evaluate_with(
        baseline_facts, units_enrolled=23, failing_subjects=1
    )
    assert "R12" not in fired_ids(result)


def test_boundary_work_hours_exactly_20_triggers_R10(baseline_facts):
    result = evaluate_with(
        baseline_facts,
        is_working=True,
        work_hours_week=20,
        current_grade=2.90,
    )
    assert "R10" in fired_ids(result)


def test_boundary_study_hours_exactly_5_does_not_trigger_R11(baseline_facts):
    result = evaluate_with(
        baseline_facts, study_hours_week=5, current_grade=2.90
    )
    assert "R11" not in fired_ids(result)


def test_boundary_study_hours_just_below_5_triggers_R11(baseline_facts):
    result = evaluate_with(
        baseline_facts, study_hours_week=4.99, current_grade=2.90
    )
    assert "R11" in fired_ids(result)


def test_boundary_grade_exactly_1_75_qualifies_for_R19(baseline_facts):
    result = evaluate_with(baseline_facts, current_grade=1.75)
    assert fired_ids(result) == ["R19"]


def test_boundary_grade_exactly_2_25_with_absence_9_99_does_not_fire_R16(
    baseline_facts,
):
    result = evaluate_with(
        baseline_facts,
        current_grade=2.25,
        absences_hours=9.99,
        total_class_hours=100,
    )
    assert "R16" not in fired_ids(result)


# ---------------------------------------------------------------------------
# Chain exclusivity tests
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "absences_hours", [0, 9.99, 10, 19.99, 20, 25, 100]
)
def test_attendance_chain_R01_and_R02_never_fire_together(
    baseline_facts, absences_hours
):
    result = evaluate_with(
        baseline_facts, absences_hours=absences_hours, total_class_hours=100
    )
    ids = fired_ids(result)
    assert not ("R01" in ids and "R02" in ids)


@pytest.mark.parametrize(
    "current_grade, missing_requirements",
    [
        (1.00, 0),
        (1.75, 0),
        (2.74, 0),
        (2.75, 0),
        (2.75, 2),
        (3.00, 0),
        (3.00, 3),
        (3.01, 0),
        (3.01, 2),
        (3.01, 3),
        (3.50, 4),
        (5.00, 5),
    ],
)
def test_grade_chain_fires_at_most_one_of_R03_R04_R05(
    baseline_facts, current_grade, missing_requirements
):
    result = evaluate_with(
        baseline_facts,
        current_grade=current_grade,
        missing_requirements=missing_requirements,
    )
    ids = fired_ids(result)
    assert len({"R03", "R04", "R05"} & set(ids)) <= 1


# ---------------------------------------------------------------------------
# Appendix B scenario tests (TC01-TC09)
# ---------------------------------------------------------------------------

APPENDIX_B_SCENARIOS = [
    (
        "TC01",
        {"current_grade": 1.50},
        ["R19"],
        "Good Standing",
    ),
    (
        "TC02",
        {},
        ["R20"],
        "Good Standing",
    ),
    (
        "TC03",
        {"absences_hours": 12},
        ["R01", "R16", "R18"],
        "Immediate Intervention Required",
    ),
    (
        "TC04",
        {
            "current_grade": 3.50,
            "missing_requirements": 4,
            "failing_subjects": 1,
            "absences_hours": 2,
            "study_hours_week": 3,
        },
        ["R03", "R11", "R18"],
        "High Risk",
    ),
    (
        "TC05",
        {
            "current_grade": 3.25,
            "previous_gwa": 2.80,
            "failing_subjects": 2,
            "missing_requirements": 1,
            "units_enrolled": 24,
            "attended_consultation": True,
        },
        ["R04", "R06", "R07", "R12"],
        "Immediate Intervention Required",
    ),
    (
        "TC06",
        {
            "current_grade": 2.90,
            "is_working": True,
            "work_hours_week": 25,
            "study_hours_week": 4,
            "has_difficulty": True,
            "performance_trend": "improving",
            "absences_hours": 3,
        },
        ["R05", "R10", "R11", "R13", "R15"],
        "Needs Monitoring",
    ),
    (
        "TC07",
        {"year_level": 4, "current_grade": 2.25, "inc_count": 1},
        ["R08", "R17"],
        "High Risk",
    ),
    (
        "TC08",
        {
            "current_grade": 2.25,
            "missing_requirements": 2,
            "performance_trend": "declining",
        },
        ["R09", "R14"],
        "Low Risk",
    ),
    (
        "TC09",
        {"current_grade": 1.75, "absences_hours": 7},
        ["R02", "R16"],
        "Needs Monitoring",
    ),
]


@pytest.mark.parametrize(
    "case_id, changes, expected_rules, expected_status",
    APPENDIX_B_SCENARIOS,
    ids=[scenario[0] for scenario in APPENDIX_B_SCENARIOS],
)
def test_appendix_b_scenario(
    baseline_facts, case_id, changes, expected_rules, expected_status
):
    result = evaluate_with(baseline_facts, **changes)
    actual_rules = fired_ids(result)
    assert len(actual_rules) == len(set(actual_rules))
    assert set(actual_rules) == set(expected_rules)
    assert actual_rules == sorted(expected_rules)
    assert result["overall_status"] == expected_status
    assert result["rules_evaluated"] == 20
    assert len(result["fired_rules"]) + len(result["not_fired_rules"]) == 20
    # Every rule is accounted for exactly once.
    all_ids = actual_rules + not_fired_ids(result)
    assert sorted(all_ids) == [f"R{number:02d}" for number in range(1, 21)]
