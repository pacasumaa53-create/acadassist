"""Rule Evaluation Mechanism for AcadAssist.

System component: Rule Evaluation Mechanism.

This is the core inference engine. It evaluates validated student facts
against the 20 fixed IF-THEN rules (R01-R20) using only explicit, conventional
Python if / elif / else statements with and / or / not. No machine learning,
generative AI, or rule-engine library is involved.

Two rule groups are mutually exclusive chains, exactly as specified in
Appendix A:

    Attendance chain:  if R01 ... elif R02 ...
    Grade chain:       if R03 ... elif R04 ... elif R05 ...

Every other rule except the R20 default is an independent if statement,
because several of them can fire at once. R20 fires only when no rule with
severity LOW or higher has fired AND R19 did not fire.

When a rule fires, a record is added to fired_rules with the actual values
that satisfied each condition (the "evidence"). Every rule that does not fire
is recorded in not_fired_rules with a short reason (the first condition that
failed). The explanation facility uses both lists.

Public function:
    evaluate(facts) -> result dict
"""

from config import (
    ABSENCE_CRITICAL_PCT,
    ABSENCE_WARNING_PCT,
    BORDERLINE_GRADE,
    EXCELLENT_GRADE,
    FINAL_YEAR_LEVEL,
    GOOD_GRADE,
    MISSING_REQ_HIGH,
    MULTIPLE_FAILURES,
    OVERLOAD_UNITS,
    PASSING_GRADE,
    PROBATION_GWA,
    STUDY_HOURS_LOW,
    WORK_HOURS_HIGH,
)
from engine.knowledge_base import RULES, SEVERITY_ORDER, STATUS_LABELS, get_rule

# The index of LOW in SEVERITY_ORDER. A rule with a rank at or above this
# index (LOW, MODERATE, HIGH, CRITICAL) blocks the R20 default.
_LOW_RANK = SEVERITY_ORDER.index("LOW")


def _fmt(value):
    """Format a numeric fact compactly for evidence text (e.g., 25, 3.5)."""
    return f"{value:g}"


def _fmt_grade(value):
    """Format a grade with two decimals, matching the Philippine grade scale."""
    return f"{value:.2f}"


def _fmt_rate(value):
    """Format an absence rate as a percentage with two decimals."""
    return f"{value:.2f}%"


def _record_fired(fired_rules, rule_id, evidence):
    """Append a fired-rule record built from the knowledge base metadata."""
    rule = get_rule(rule_id)
    fired_rules.append(
        {
            "id": rule["id"],
            "name": rule["name"],
            "severity": rule["severity"],
            "conclusion": rule["then_text"],
            # Copy the list so callers cannot modify the knowledge base.
            "recommendation": list(rule["recommendation"]),
            "evidence": list(evidence),
        }
    )


def _record_not_fired(not_fired_rules, rule_id, reason):
    """Append a not-fired-rule record with the reason its condition failed."""
    rule = get_rule(rule_id)
    not_fired_rules.append(
        {
            "id": rule["id"],
            "name": rule["name"],
            "severity": rule["severity"],
            "reason": reason,
        }
    )


def evaluate(facts: dict) -> dict:
    """Evaluate validated student facts against rules R01-R20.

    facts must contain the cleaned facts produced by engine.validator. The
    derived fact absence_rate is computed here too if a caller (for example a
    unit test) passes facts without it. The input dict is not modified.

    Returns a dict with:
        overall_severity  Highest severity among fired rules (e.g., "HIGH")
        overall_status    Status label for that severity (e.g., "High Risk")
        fired_rules       Rules that fired, in rule-ID order
        not_fired_rules   Rules that did not fire, in rule-ID order
        facts             Copy of the facts including absence_rate
        rules_evaluated   Always 20
    """
    # Work on a copy so the caller's facts dictionary is never changed.
    facts = dict(facts)

    # Derived fact: absence rate as a percentage, rounded to two decimals.
    if facts.get("absence_rate") is None:
        facts["absence_rate"] = round(
            facts["absences_hours"] / facts["total_class_hours"] * 100, 2
        )

    # Unpack the facts used by the rules (higher grade = worse).
    year_level = facts["year_level"]
    absence_rate = facts["absence_rate"]
    current_grade = facts["current_grade"]
    failing_subjects = facts["failing_subjects"]
    missing_requirements = facts["missing_requirements"]
    inc_count = facts["inc_count"]
    previous_gwa = facts["previous_gwa"]
    units_enrolled = facts["units_enrolled"]
    study_hours_week = facts["study_hours_week"]
    is_working = facts["is_working"]
    work_hours_week = facts["work_hours_week"]
    has_difficulty = facts["has_difficulty"]
    attended_consultation = facts["attended_consultation"]
    performance_trend = facts["performance_trend"]

    fired_rules = []
    not_fired_rules = []

    # =======================================================================
    # Attendance chain (mutually exclusive): R01 if ..., elif R02 ...
    # =======================================================================

    # R01 - Excessive Absences
    # IF absence_rate >= 20% THEN the student is at risk of being dropped for
    # excessive absences (CRITICAL).
    # R02 - Attendance Warning
    # ELSE IF absence_rate >= 10% (and < 20%) THEN attendance is a concern
    # (MODERATE).
    if absence_rate >= ABSENCE_CRITICAL_PCT:
        _record_fired(
            fired_rules,
            "R01",
            [
                f"Absence rate is {_fmt_rate(absence_rate)} "
                f"(\u2265 {ABSENCE_CRITICAL_PCT:.1f}%, at or above the critical limit)"
            ],
        )
        _record_not_fired(
            not_fired_rules,
            "R02",
            f"R01 already fired: absence rate {_fmt_rate(absence_rate)} is at or "
            f"above {ABSENCE_CRITICAL_PCT:.1f}%",
        )
    elif absence_rate >= ABSENCE_WARNING_PCT:
        _record_not_fired(
            not_fired_rules,
            "R01",
            f"Absence rate {_fmt_rate(absence_rate)} is below "
            f"{ABSENCE_CRITICAL_PCT:.1f}%",
        )
        _record_fired(
            fired_rules,
            "R02",
            [
                f"Absence rate is {_fmt_rate(absence_rate)} "
                f"(\u2265 {ABSENCE_WARNING_PCT:.1f}% and < {ABSENCE_CRITICAL_PCT:.1f}%)"
            ],
        )
    else:
        _record_not_fired(
            not_fired_rules,
            "R01",
            f"Absence rate {_fmt_rate(absence_rate)} is below "
            f"{ABSENCE_CRITICAL_PCT:.1f}%",
        )
        _record_not_fired(
            not_fired_rules,
            "R02",
            f"Absence rate {_fmt_rate(absence_rate)} is below "
            f"{ABSENCE_WARNING_PCT:.1f}%",
        )

    # =======================================================================
    # Grade chain (mutually exclusive): R03 if ..., elif R04 ..., elif R05 ...
    # Remember: a numerically higher grade is worse; exactly 3.00 is passing.
    # =======================================================================

    # R03 - Failing with Backlog
    # IF current_grade > 3.00 AND missing_requirements >= 3 THEN there is a
    # high risk of failing because of unsubmitted work (HIGH).
    # R04 - Failing Grade
    # ELSE IF current_grade > 3.00 (missing_requirements < 3) THEN the student
    # is currently failing despite submitting work, suggesting learning gaps
    # (HIGH).
    # R05 - Borderline Passing
    # ELSE IF 2.75 <= current_grade <= 3.00 THEN the grade is borderline
    # (MODERATE).
    if current_grade > PASSING_GRADE and missing_requirements >= MISSING_REQ_HIGH:
        _record_fired(
            fired_rules,
            "R03",
            [
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(> {PASSING_GRADE:.2f}, failing)",
                f"Missing requirements is {missing_requirements} "
                f"(\u2265 {MISSING_REQ_HIGH})",
            ],
        )
        _record_not_fired(
            not_fired_rules,
            "R04",
            "Not reached because R03 already fired in the grade chain",
        )
        _record_not_fired(
            not_fired_rules,
            "R05",
            "Not reached because R03 already fired in the grade chain",
        )
    elif current_grade > PASSING_GRADE and missing_requirements < MISSING_REQ_HIGH:
        _record_not_fired(
            not_fired_rules,
            "R03",
            f"Missing requirements is {missing_requirements}, which is below "
            f"{MISSING_REQ_HIGH}",
        )
        _record_fired(
            fired_rules,
            "R04",
            [
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(> {PASSING_GRADE:.2f}, failing)",
                f"Missing requirements is {missing_requirements} "
                f"(< {MISSING_REQ_HIGH})",
            ],
        )
        _record_not_fired(
            not_fired_rules,
            "R05",
            "Not reached because R04 already fired in the grade chain",
        )
    elif BORDERLINE_GRADE <= current_grade <= PASSING_GRADE:
        _record_not_fired(
            not_fired_rules,
            "R03",
            f"Current grade {_fmt_grade(current_grade)} is not above "
            f"{PASSING_GRADE:.2f} (not failing)",
        )
        _record_not_fired(
            not_fired_rules,
            "R04",
            f"Current grade {_fmt_grade(current_grade)} is not above "
            f"{PASSING_GRADE:.2f} (not failing)",
        )
        _record_fired(
            fired_rules,
            "R05",
            [
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(between {BORDERLINE_GRADE:.2f} and {PASSING_GRADE:.2f}, borderline passing)"
            ],
        )
    else:
        _record_not_fired(
            not_fired_rules,
            "R03",
            f"Current grade {_fmt_grade(current_grade)} is not above "
            f"{PASSING_GRADE:.2f} (not failing)",
        )
        _record_not_fired(
            not_fired_rules,
            "R04",
            f"Current grade {_fmt_grade(current_grade)} is not above "
            f"{PASSING_GRADE:.2f} (not failing)",
        )
        _record_not_fired(
            not_fired_rules,
            "R05",
            f"Current grade {_fmt_grade(current_grade)} is below the borderline "
            f"range {BORDERLINE_GRADE:.2f}\u2013{PASSING_GRADE:.2f}",
        )

    # =======================================================================
    # Independent rules R06-R19 (several may fire together)
    # =======================================================================

    # R06 - Multiple Failing Subjects
    # IF failing_subjects >= 2 THEN academic warning (HIGH).
    if failing_subjects >= MULTIPLE_FAILURES:
        _record_fired(
            fired_rules,
            "R06",
            [
                f"Failing subjects is {failing_subjects} "
                f"(\u2265 {MULTIPLE_FAILURES})"
            ],
        )
    else:
        _record_not_fired(
            not_fired_rules,
            "R06",
            f"Failing subjects is {failing_subjects}, which is below "
            f"{MULTIPLE_FAILURES}",
        )

    # R07 - Probation Risk
    # IF previous_gwa is given AND previous_gwa > 2.50 AND
    # failing_subjects >= 1 THEN risk of academic probation (CRITICAL).
    if (
        previous_gwa is not None
        and previous_gwa > PROBATION_GWA
        and failing_subjects >= 1
    ):
        _record_fired(
            fired_rules,
            "R07",
            [
                f"Previous GWA is {_fmt_grade(previous_gwa)} "
                f"(> {PROBATION_GWA:.2f})",
                f"Failing subjects is {failing_subjects} (\u2265 1)",
            ],
        )
    else:
        # Report the first condition that failed.
        if previous_gwa is None:
            reason = "No previous GWA on record"
        elif not (previous_gwa > PROBATION_GWA):
            reason = (
                f"Previous GWA {_fmt_grade(previous_gwa)} is not above "
                f"{PROBATION_GWA:.2f}"
            )
        else:
            reason = (
                f"Failing subjects is {failing_subjects}, which is below 1"
            )
        _record_not_fired(not_fired_rules, "R07", reason)

    # R08 - Incomplete Grades
    # IF inc_count >= 1 THEN the student has unresolved INC grades (MODERATE).
    if inc_count >= 1:
        _record_fired(
            fired_rules,
            "R08",
            [f"Incomplete grade count is {inc_count} (\u2265 1)"],
        )
    else:
        _record_not_fired(
            not_fired_rules,
            "R08",
            f"Incomplete grade count is {inc_count}, which is below 1",
        )

    # R09 - Pending Requirements
    # IF 1 <= missing_requirements < 3 AND current_grade <= 3.00 THEN there is
    # a minor backlog while still passing (LOW).
    if 1 <= missing_requirements < MISSING_REQ_HIGH and current_grade <= PASSING_GRADE:
        _record_fired(
            fired_rules,
            "R09",
            [
                f"Missing requirements is {missing_requirements} "
                f"(between 1 and {MISSING_REQ_HIGH - 1})",
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2264 {PASSING_GRADE:.2f}, passing)",
            ],
        )
    else:
        # Report the first condition that failed.
        if missing_requirements < 1:
            reason = "No missing requirements on record"
        elif missing_requirements >= MISSING_REQ_HIGH:
            reason = (
                f"Missing requirements is {missing_requirements}, which is at "
                f"or above {MISSING_REQ_HIGH}"
            )
        else:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is above "
                f"{PASSING_GRADE:.2f} (failing)"
            )
        _record_not_fired(not_fired_rules, "R09", reason)

    # R10 - Work-Study Conflict
    # IF is_working AND work_hours_week >= 20 AND current_grade >= 2.75 THEN
    # the work schedule is likely hurting performance (MODERATE).
    if (
        is_working
        and work_hours_week >= WORK_HOURS_HIGH
        and current_grade >= BORDERLINE_GRADE
    ):
        _record_fired(
            fired_rules,
            "R10",
            [
                "Currently working: Yes",
                f"Work hours per week is {_fmt(work_hours_week)} "
                f"(\u2265 {WORK_HOURS_HIGH})",
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2265 {BORDERLINE_GRADE:.2f})",
            ],
        )
    else:
        # Report the first condition that failed.
        if not is_working:
            reason = "Student is not currently working"
        elif work_hours_week < WORK_HOURS_HIGH:
            reason = (
                f"Work hours per week is {_fmt(work_hours_week)}, which is "
                f"below {WORK_HOURS_HIGH}"
            )
        else:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is below "
                f"{BORDERLINE_GRADE:.2f}"
            )
        _record_not_fired(not_fired_rules, "R10", reason)

    # R11 - Insufficient Study Time
    # IF study_hours_week < 5 AND current_grade >= 2.75 THEN study effort is
    # too low for the current standing (MODERATE).
    if study_hours_week < STUDY_HOURS_LOW and current_grade >= BORDERLINE_GRADE:
        _record_fired(
            fired_rules,
            "R11",
            [
                f"Study hours per week is {_fmt(study_hours_week)} "
                f"(< {STUDY_HOURS_LOW})",
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2265 {BORDERLINE_GRADE:.2f})",
            ],
        )
    else:
        # Report the first condition that failed.
        if study_hours_week >= STUDY_HOURS_LOW:
            reason = (
                f"Study hours per week is {_fmt(study_hours_week)}, which is "
                f"not below {STUDY_HOURS_LOW}"
            )
        else:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is below "
                f"{BORDERLINE_GRADE:.2f}"
            )
        _record_not_fired(not_fired_rules, "R11", reason)

    # R12 - Academic Overload
    # IF units_enrolled >= 24 AND failing_subjects >= 1 THEN the heavy load is
    # contributing to failure (MODERATE).
    if units_enrolled >= OVERLOAD_UNITS and failing_subjects >= 1:
        _record_fired(
            fired_rules,
            "R12",
            [
                f"Units enrolled is {units_enrolled} "
                f"(\u2265 {OVERLOAD_UNITS})",
                f"Failing subjects is {failing_subjects} (\u2265 1)",
            ],
        )
    else:
        # Report the first condition that failed.
        if units_enrolled < OVERLOAD_UNITS:
            reason = (
                f"Units enrolled is {units_enrolled}, which is below "
                f"{OVERLOAD_UNITS}"
            )
        else:
            reason = (
                f"Failing subjects is {failing_subjects}, which is below 1"
            )
        _record_not_fired(not_fired_rules, "R12", reason)

    # Derived helper fact (not entered by the user), used by R13:
    # at_risk = current_grade >= 2.75 OR failing_subjects >= 1 OR
    # absence_rate >= 10%.
    at_risk = (
        current_grade >= BORDERLINE_GRADE
        or failing_subjects >= 1
        or absence_rate >= ABSENCE_WARNING_PCT
    )

    # R13 - Needs Support Services
    # IF has_difficulty AND at_risk THEN non-academic factors are affecting
    # performance (MODERATE).
    if has_difficulty and at_risk:
        # Include every at-risk condition that is actually true.
        evidence = ["Reported personal, health or financial difficulty: Yes"]
        if current_grade >= BORDERLINE_GRADE:
            evidence.append(
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2265 {BORDERLINE_GRADE:.2f}, at-risk indicator)"
            )
        if failing_subjects >= 1:
            evidence.append(
                f"Failing subjects is {failing_subjects} "
                f"(\u2265 1, at-risk indicator)"
            )
        if absence_rate >= ABSENCE_WARNING_PCT:
            evidence.append(
                f"Absence rate is {_fmt_rate(absence_rate)} "
                f"(\u2265 {ABSENCE_WARNING_PCT:.1f}%, at-risk indicator)"
            )
        _record_fired(fired_rules, "R13", evidence)
    else:
        # Report the first condition that failed.
        if not has_difficulty:
            reason = "No personal, health or financial difficulty reported"
        else:
            reason = (
                f"At-risk indicator is false: current grade "
                f"{_fmt_grade(current_grade)} is below {BORDERLINE_GRADE:.2f}, "
                f"failing subjects is {failing_subjects}, and absence rate "
                f"{_fmt_rate(absence_rate)} is below {ABSENCE_WARNING_PCT:.1f}%"
            )
        _record_not_fired(not_fired_rules, "R13", reason)

    # R14 - Early Decline
    # IF performance_trend = declining AND current_grade < 2.75 THEN the
    # student is still passing but slipping (LOW).
    if performance_trend == "declining" and current_grade < BORDERLINE_GRADE:
        _record_fired(
            fired_rules,
            "R14",
            [
                "Performance trend is declining",
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(< {BORDERLINE_GRADE:.2f})",
            ],
        )
    else:
        # Report the first condition that failed.
        if performance_trend != "declining":
            reason = (
                f"Performance trend is {performance_trend}, not declining"
            )
        else:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is not below "
                f"{BORDERLINE_GRADE:.2f}"
            )
        _record_not_fired(not_fired_rules, "R14", reason)

    # R15 - Positive Recovery
    # IF performance_trend = improving AND current_grade >= 2.75 THEN the
    # student is responding to effort (INFO).
    if performance_trend == "improving" and current_grade >= BORDERLINE_GRADE:
        _record_fired(
            fired_rules,
            "R15",
            [
                "Performance trend is improving",
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2265 {BORDERLINE_GRADE:.2f})",
            ],
        )
    else:
        # Report the first condition that failed.
        if performance_trend != "improving":
            reason = (
                f"Performance trend is {performance_trend}, not improving"
            )
        else:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is below "
                f"{BORDERLINE_GRADE:.2f}"
            )
        _record_not_fired(not_fired_rules, "R15", reason)

    # R16 - Hidden Disengagement
    # IF current_grade <= 2.25 AND absence_rate >= 10% THEN the student has
    # good grades but is disengaging (MODERATE).
    if current_grade <= GOOD_GRADE and absence_rate >= ABSENCE_WARNING_PCT:
        _record_fired(
            fired_rules,
            "R16",
            [
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2264 {GOOD_GRADE:.2f})",
                f"Absence rate is {_fmt_rate(absence_rate)} "
                f"(\u2265 {ABSENCE_WARNING_PCT:.1f}%)",
            ],
        )
    else:
        # Report the first condition that failed.
        if current_grade > GOOD_GRADE:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is above "
                f"{GOOD_GRADE:.2f}"
            )
        else:
            reason = (
                f"Absence rate {_fmt_rate(absence_rate)} is below "
                f"{ABSENCE_WARNING_PCT:.1f}%"
            )
        _record_not_fired(not_fired_rules, "R16", reason)

    # R17 - Graduation Delay Risk
    # IF year_level >= 4 AND (failing_subjects >= 1 OR inc_count >= 1) THEN
    # graduation may be delayed (HIGH).
    if year_level >= FINAL_YEAR_LEVEL and (failing_subjects >= 1 or inc_count >= 1):
        evidence = [f"Year level is {year_level} (\u2265 {FINAL_YEAR_LEVEL})"]
        if failing_subjects >= 1:
            evidence.append(f"Failing subjects is {failing_subjects} (\u2265 1)")
        if inc_count >= 1:
            evidence.append(f"Incomplete grade count is {inc_count} (\u2265 1)")
        _record_fired(fired_rules, "R17", evidence)
    else:
        # Report the first condition that failed.
        if year_level < FINAL_YEAR_LEVEL:
            reason = (
                f"Year level is {year_level}, which is below {FINAL_YEAR_LEVEL}"
            )
        else:
            reason = "No failing subjects and no incomplete grades on record"
        _record_not_fired(not_fired_rules, "R17", reason)

    # R18 - Mandatory Consultation
    # IF NOT attended_consultation AND (current_grade > 3.00 OR
    # failing_subjects >= 2 OR absence_rate >= 20%) THEN there is serious risk
    # with no consultation yet (HIGH).
    if (not attended_consultation) and (
        current_grade > PASSING_GRADE
        or failing_subjects >= MULTIPLE_FAILURES
        or absence_rate >= ABSENCE_CRITICAL_PCT
    ):
        evidence = ["Attended consultation: No"]
        if current_grade > PASSING_GRADE:
            evidence.append(
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(> {PASSING_GRADE:.2f}, failing)"
            )
        if failing_subjects >= MULTIPLE_FAILURES:
            evidence.append(
                f"Failing subjects is {failing_subjects} "
                f"(\u2265 {MULTIPLE_FAILURES})"
            )
        if absence_rate >= ABSENCE_CRITICAL_PCT:
            evidence.append(
                f"Absence rate is {_fmt_rate(absence_rate)} "
                f"(\u2265 {ABSENCE_CRITICAL_PCT:.1f}%)"
            )
        _record_fired(fired_rules, "R18", evidence)
    else:
        # Report the first condition that failed.
        if attended_consultation:
            reason = "Consultation already attended this term"
        else:
            reason = (
                f"No serious-risk condition met: current grade "
                f"{_fmt_grade(current_grade)} is not above {PASSING_GRADE:.2f}, "
                f"failing subjects is {failing_subjects} (below "
                f"{MULTIPLE_FAILURES}), and absence rate "
                f"{_fmt_rate(absence_rate)} is below {ABSENCE_CRITICAL_PCT:.1f}%"
            )
        _record_not_fired(not_fired_rules, "R18", reason)

    # R19 - Excellent Standing
    # IF current_grade <= 1.75 AND absence_rate < 10% AND
    # missing_requirements = 0 AND failing_subjects = 0 AND inc_count = 0 THEN
    # excellent standing (NONE).
    if (
        current_grade <= EXCELLENT_GRADE
        and absence_rate < ABSENCE_WARNING_PCT
        and missing_requirements == 0
        and failing_subjects == 0
        and inc_count == 0
    ):
        _record_fired(
            fired_rules,
            "R19",
            [
                f"Current grade is {_fmt_grade(current_grade)} "
                f"(\u2264 {EXCELLENT_GRADE:.2f})",
                f"Absence rate is {_fmt_rate(absence_rate)} "
                f"(< {ABSENCE_WARNING_PCT:.1f}%)",
                "Missing requirements is 0",
                "Failing subjects is 0",
                "Incomplete grade count is 0",
            ],
        )
    else:
        # Report the first condition that failed.
        if current_grade > EXCELLENT_GRADE:
            reason = (
                f"Current grade {_fmt_grade(current_grade)} is above "
                f"{EXCELLENT_GRADE:.2f}"
            )
        elif absence_rate >= ABSENCE_WARNING_PCT:
            reason = (
                f"Absence rate {_fmt_rate(absence_rate)} is at or above "
                f"{ABSENCE_WARNING_PCT:.1f}%"
            )
        elif missing_requirements != 0:
            reason = (
                f"Missing requirements is {missing_requirements}, not 0"
            )
        elif failing_subjects != 0:
            reason = f"Failing subjects is {failing_subjects}, not 0"
        else:
            reason = f"Incomplete grade count is {inc_count}, not 0"
        _record_not_fired(not_fired_rules, "R19", reason)

    # =======================================================================
    # R20 - Good Standing (default)
    # ELSE: no rule with severity >= LOW fired AND R19 did not fire.
    # =======================================================================
    low_or_higher_fired = [
        rule
        for rule in fired_rules
        if SEVERITY_ORDER.index(rule["severity"]) >= _LOW_RANK
    ]
    r19_fired = any(rule["id"] == "R19" for rule in fired_rules)

    if not low_or_higher_fired and not r19_fired:
        _record_fired(
            fired_rules,
            "R20",
            [
                "No triggered rule has severity LOW or higher",
                "R19 (Excellent Standing) did not fire",
            ],
        )
    else:
        blockers = []
        if low_or_higher_fired:
            blocker_ids = ", ".join(rule["id"] for rule in low_or_higher_fired)
            blockers.append(
                f"rule(s) with severity LOW or higher fired ({blocker_ids})"
            )
        if r19_fired:
            blockers.append("R19 (Excellent Standing) fired")
        _record_not_fired(
            not_fired_rules,
            "R20",
            "Default not used because " + " and ".join(blockers),
        )

    # Keep both lists in rule-ID order (evaluation order).
    fired_rules.sort(key=lambda rule: rule["id"])
    not_fired_rules.sort(key=lambda rule: rule["id"])

    # Overall severity = highest severity among fired rules.
    overall_severity = max(
        (rule["severity"] for rule in fired_rules),
        key=SEVERITY_ORDER.index,
        default="NONE",
    )
    overall_status = STATUS_LABELS[overall_severity]

    return {
        "overall_severity": overall_severity,
        "overall_status": overall_status,
        "fired_rules": fired_rules,
        "not_fired_rules": not_fired_rules,
        "facts": facts,
        "rules_evaluated": len(RULES),
    }
