"""Tests for engine/explanation.py (Explanation Facility).

Run from the acadassist project folder with:
    pytest tests/test_explanation.py -v

Checks that:
  * the summary states the rule count, fired count, severity, and status;
  * every fired rule appears in the reasoning trace with its evidence, in
    severity order (highest first, then rule ID);
  * why_not covers every rule that did not fire, with a reason;
  * fired + not fired = 20 for every Appendix B scenario;
  * the recommendation plan is ordered by severity and de-duplicated.
"""

import pytest

from engine.explanation import build_explanation
from engine.inference import evaluate
from engine.knowledge_base import SEVERITY_ORDER, get_rule


def baseline_facts():
    """A clean student who triggers no rule except R20 (Appendix B baseline)."""
    return {
        "student_name": "Test Student",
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


def evaluate_case(**changes):
    facts = baseline_facts()
    facts.update(changes)
    return evaluate(facts)


# Appendix B scenarios (except TC10, which is rejected by validation).
SCENARIO_CHANGES = {
    "TC01": {"current_grade": 1.50},
    "TC02": {},
    "TC03": {"absences_hours": 12},
    "TC04": {
        "current_grade": 3.50,
        "missing_requirements": 4,
        "failing_subjects": 1,
        "absences_hours": 2,
        "study_hours_week": 3,
    },
    "TC05": {
        "current_grade": 3.25,
        "previous_gwa": 2.80,
        "failing_subjects": 2,
        "missing_requirements": 1,
        "units_enrolled": 24,
        "attended_consultation": True,
    },
    "TC06": {
        "current_grade": 2.90,
        "is_working": True,
        "work_hours_week": 25,
        "study_hours_week": 4,
        "has_difficulty": True,
        "performance_trend": "improving",
        "absences_hours": 3,
    },
    "TC07": {"year_level": 4, "current_grade": 2.25, "inc_count": 1},
    "TC08": {
        "current_grade": 2.25,
        "missing_requirements": 2,
        "performance_trend": "declining",
    },
    "TC09": {"current_grade": 1.75, "absences_hours": 7},
}


# ---------------------------------------------------------------------------
# Summary
# ---------------------------------------------------------------------------


def test_summary_for_multi_rule_case():
    result = evaluate_case(**SCENARIO_CHANGES["TC03"])
    explanation = build_explanation(result)
    assert explanation["summary"] == (
        "AcadAssist evaluated 20 rules. 3 rules were triggered. "
        "The highest severity is CRITICAL, so the overall status is "
        "'Immediate Intervention Required'."
    )


def test_summary_for_single_rule_case():
    result = evaluate_case(**SCENARIO_CHANGES["TC02"])
    explanation = build_explanation(result)
    assert explanation["summary"] == (
        "AcadAssist evaluated 20 rules. 1 rule was triggered. "
        "The highest severity is NONE, so the overall status is "
        "'Good Standing'."
    )


# ---------------------------------------------------------------------------
# Reasoning trace
# ---------------------------------------------------------------------------


def test_reasoning_trace_lists_fired_rules_by_severity_with_evidence():
    result = evaluate_case(**SCENARIO_CHANGES["TC03"])
    explanation = build_explanation(result)
    trace = explanation["reasoning_trace"]

    # R01 (CRITICAL), then R18 (HIGH), then R16 (MODERATE).
    assert [entry["rule"] for entry in trace] == [
        "R01 \u2013 Excessive Absences",
        "R18 \u2013 Mandatory Consultation",
        "R16 \u2013 Hidden Disengagement",
    ]

    fired_by_id = {rule["id"]: rule for rule in result["fired_rules"]}
    for entry, rule_id in zip(trace, ["R01", "R18", "R16"]):
        fired = fired_by_id[rule_id]
        catalog_rule = get_rule(rule_id)
        assert set(entry) == {
            "rule",
            "because",
            "therefore",
            "recommended_actions",
        }
        assert entry["rule"] == f"{rule_id} \u2013 {catalog_rule['name']}"
        assert entry["because"].startswith("IF ")
        assert entry["therefore"] == fired["conclusion"] == catalog_rule["then_text"]
        assert entry["recommended_actions"] == fired["recommendation"]
        assert entry["recommended_actions"] == catalog_rule["recommendation"]
        # Every evidence string for the fired rule appears in the IF part,
        # apart from the lowercasing of the first character.
        for evidence in fired["evidence"]:
            assert evidence[1:] in entry["because"]

    # Actual values appear in the BECAUSE text.
    assert "22.22%" in trace[0]["because"]
    assert "20.0%" in trace[0]["because"]
    assert "attended consultation: No" in trace[1]["because"]
    assert "2.00" in trace[2]["because"]


def test_reasoning_trace_for_all_scenarios_matches_fired_rules():
    severity_rank = {name: index for index, name in enumerate(SEVERITY_ORDER)}

    for case_id, changes in SCENARIO_CHANGES.items():
        result = evaluate_case(**changes)
        explanation = build_explanation(result)
        trace = explanation["reasoning_trace"]
        fired_ids = [rule["id"] for rule in result["fired_rules"]]

        # One trace entry per fired rule, and no extra entries.
        assert len(trace) == len(fired_ids), case_id
        trace_ids = [entry["rule"].split(" ")[0] for entry in trace]
        assert sorted(trace_ids) == sorted(fired_ids), case_id

        # Ordering: highest severity first, then rule ID.
        ordered = [
            (rule["severity"], rule["id"])
            for rule in result["fired_rules"]
        ]
        expected_order = sorted(
            ordered, key=lambda pair: (-severity_rank[pair[0]], pair[1])
        )
        assert [(entry["severity"], entry["id"]) for entry in explanation["fired_rules"]] == expected_order
        assert trace_ids == [rule_id for _, rule_id in expected_order], case_id


# ---------------------------------------------------------------------------
# Why not
# ---------------------------------------------------------------------------


def test_why_not_covers_all_non_fired_rules():
    result = evaluate_case(**SCENARIO_CHANGES["TC06"])
    explanation = build_explanation(result)

    assert len(result["fired_rules"]) == 5
    assert len(result["not_fired_rules"]) == 15
    assert len(explanation["why_not"]) == 15

    expected_why_not = [
        {
            "id": rule["id"],
            "name": rule["name"],
            "severity": rule["severity"],
            "reason": rule["reason"],
        }
        for rule in result["not_fired_rules"]
    ]
    assert explanation["why_not"] == expected_why_not
    assert explanation["not_fired_rules"] == explanation["why_not"]
    assert all(entry["reason"] for entry in explanation["why_not"])

    fired_ids = {rule["id"] for rule in result["fired_rules"]}
    why_not_ids = {entry["id"] for entry in explanation["why_not"]}
    assert fired_ids.isdisjoint(why_not_ids)
    assert fired_ids | why_not_ids == {f"R{number:02d}" for number in range(1, 21)}


@pytest.mark.parametrize("case_id", sorted(SCENARIO_CHANGES))
def test_fired_plus_not_fired_equals_20(case_id):
    result = evaluate_case(**SCENARIO_CHANGES[case_id])
    explanation = build_explanation(result)

    fired_count = len(explanation["reasoning_trace"])
    why_not_count = len(explanation["why_not"])
    assert fired_count == len(result["fired_rules"])
    assert why_not_count == len(result["not_fired_rules"])
    assert fired_count + why_not_count == 20
    assert result["rules_evaluated"] == 20


def test_why_not_reasons_explain_first_failed_condition():
    # Baseline: R07 has no GWA limit problem, R16 has too few absences, etc.
    result = evaluate_case()
    explanation = build_explanation(result)
    reasons = {entry["id"]: entry["reason"] for entry in explanation["why_not"]}

    assert reasons["R19"] == "Current grade 2.00 is above 1.75"
    assert reasons["R07"] == "Previous GWA 2.00 is not above 2.50"
    assert reasons["R08"] == "Incomplete grade count is 0, which is below 1"
    assert reasons["R01"] == "Absence rate 0.00% is below 20.0%"
    assert reasons["R02"] == "Absence rate 0.00% is below 10.0%"
    assert reasons["R10"] == "Student is not currently working"
    assert reasons["R11"] == "Study hours per week is 10, which is not below 5"
    assert reasons["R13"] == "No personal, health or financial difficulty reported"
    assert reasons["R14"] == "Performance trend is stable, not declining"
    assert reasons["R15"] == "Performance trend is stable, not improving"
    assert reasons["R17"] == "Year level is 2, which is below 4"
    assert reasons["R18"].startswith("No serious-risk condition met")
    # R20 fired in the baseline, so it is not in why_not.
    assert "R20" not in reasons
    # R19 did not fire, so R20 could fire.
    assert "R05" in reasons


# ---------------------------------------------------------------------------
# Recommendation plan
# ---------------------------------------------------------------------------


def test_recommendation_plan_ordered_by_severity_for_TC06():
    result = evaluate_case(**SCENARIO_CHANGES["TC06"])
    explanation = build_explanation(result)
    assert explanation["recommendation_plan"] == [
        "Review sessions before finals",
        "target weak topics",
        "Time-management counseling",
        "consider a lighter load or adjusted work hours",
        "Structured weekly study plan",
        "Refer to the Guidance Office",
        "check scholarship/financial aid options",
        "Continue current interventions",
        "acknowledge progress",
    ]


def test_recommendation_plan_for_TC03_orders_critical_high_moderate():
    result = evaluate_case(**SCENARIO_CHANGES["TC03"])
    explanation = build_explanation(result)
    assert explanation["recommendation_plan"] == [
        "Meet the instructor immediately",
        "submit excuse letters for valid absences",
        "refer to adviser",
        "Schedule a mandatory consultation",
        "Counseling check-in to find the cause of absences",
    ]


def test_recommendation_plan_deduplicates_actions():
    # Synthetic result: two rules at the same severity list one action with
    # different capitalization. It must appear only once.
    result = {
        "overall_severity": "MODERATE",
        "overall_status": "Needs Monitoring",
        "rules_evaluated": 20,
        "facts": {},
        "fired_rules": [
            {
                "id": "R05",
                "name": "Borderline Passing",
                "severity": "MODERATE",
                "conclusion": "Grade is borderline",
                "recommendation": ["Review sessions before finals", "Target weak topics"],
                "evidence": ["Current grade is 2.90"],
            },
            {
                "id": "R10",
                "name": "Work-Study Conflict",
                "severity": "MODERATE",
                "conclusion": "Work schedule is likely hurting performance",
                "recommendation": ["review sessions before finals", "Time management"],
                "evidence": ["Work hours per week is 25"],
            },
        ],
        "not_fired_rules": [],
    }
    explanation = build_explanation(result)
    assert explanation["recommendation_plan"] == [
        "Review sessions before finals",
        "Target weak topics",
        "Time management",
    ]


# ---------------------------------------------------------------------------
# Extra fields used when viewing saved assessments from history
# ---------------------------------------------------------------------------


def test_explanation_includes_fields_needed_to_render_saved_assessment():
    result = evaluate_case(**SCENARIO_CHANGES["TC04"])
    explanation = build_explanation(result)
    assert explanation["overall_severity"] == "HIGH"
    assert explanation["overall_status"] == "High Risk"
    assert sorted(rule["id"] for rule in explanation["fired_rules"]) == sorted(
        rule["id"] for rule in result["fired_rules"]
    )
    # Fired rules inside the explanation are ordered by severity, then ID.
    assert [rule["id"] for rule in explanation["fired_rules"]] == [
        "R03",
        "R18",
        "R11",
    ]
    assert explanation["facts_used"] == result["facts"]
    assert explanation["facts_used"]["absence_rate"] == round(2 / 54 * 100, 2)
    # Returned data is a copy, not the live engine lists.
    explanation["fired_rules"][0]["evidence"].append("mutated")
    assert "mutated" not in result["fired_rules"][0]["evidence"]
