"""Knowledge Base for AcadAssist.

System component: Knowledge Base.

This module is the documentation side of the knowledge base: the fixed,
human-readable catalog of the 20 IF-THEN rules (R01-R20) from Appendix A of
the project guide. The actual decision logic lives in engine/inference.py as
plain Python if/elif/else statements; this file stores only rule metadata for
display, explanation, documentation, and tests.

Each rule dict has exactly these keys:
    id              Rule ID, "R01" through "R20"
    name            Short rule name
    category        One of the categories in CATEGORIES
    if_text         Plain-English IF condition, as written in Appendix A
    then_text       Plain-English THEN conclusion
    recommendation  List of recommended actions (the part after the arrow)
    severity        CRITICAL, HIGH, MODERATE, LOW, INFO, or NONE

No machine learning, generative AI, or rule-engine library is used anywhere.
"""

# Overall status labels keyed by the highest fired severity.
STATUS_LABELS = {
    "CRITICAL": "Immediate Intervention Required",
    "HIGH": "High Risk",
    "MODERATE": "Needs Monitoring",
    "LOW": "Low Risk",
    "INFO": "Good Standing",
    "NONE": "Good Standing",
}

# Severity order from lowest to highest. The overall status always comes from
# the highest severity among the rules that fired.
SEVERITY_ORDER = ["NONE", "INFO", "LOW", "MODERATE", "HIGH", "CRITICAL"]

# Categories a rule may belong to (the seven categories listed in Prompt 2).
CATEGORIES = [
    "Attendance",
    "Grades",
    "Academic Standing",
    "Workload & Habits",
    "Support",
    "Progress",
    "Default",
]

# The 20 fixed rules from Appendix A. Text is taken word for word from the
# rule table; an en dash in a rule name follows the source table.
RULES = [
    {
        "id": "R01",
        "name": "Excessive Absences",
        "category": "Attendance",
        "if_text": "absence_rate \u2265 20%",
        "then_text": "Student is at risk of being dropped for excessive absences",
        "recommendation": [
            "Meet the instructor immediately",
            "submit excuse letters for valid absences",
            "refer to adviser",
        ],
        "severity": "CRITICAL",
    },
    {
        "id": "R02",
        "name": "Attendance Warning",
        "category": "Attendance",
        "if_text": "ELSE IF absence_rate \u2265 10% (and < 20%)",
        "then_text": "Attendance is a concern",
        "recommendation": [
            "Attendance monitoring",
            "remind the student of the absence limit",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R03",
        "name": "Failing with Backlog",
        "category": "Grades",
        "if_text": "current_grade > 3.00 AND missing_requirements \u2265 3",
        "then_text": "High risk of failing because of unsubmitted work",
        "recommendation": [
            "Create a catch-up plan with deadlines",
            "consultation within the week",
        ],
        "severity": "HIGH",
    },
    {
        "id": "R04",
        "name": "Failing Grade",
        "category": "Grades",
        "if_text": "ELSE IF current_grade > 3.00 (missing_requirements < 3)",
        "then_text": "Currently failing despite submitting work, which suggests learning gaps",
        "recommendation": [
            "Tutoring or peer tutoring",
            "remedial sessions",
        ],
        "severity": "HIGH",
    },
    {
        "id": "R05",
        "name": "Borderline Passing",
        "category": "Grades",
        "if_text": "ELSE IF 2.75 \u2264 current_grade \u2264 3.00",
        "then_text": "Grade is borderline",
        "recommendation": [
            "Review sessions before finals",
            "target weak topics",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R06",
        "name": "Multiple Failing Subjects",
        "category": "Academic Standing",
        "if_text": "failing_subjects \u2265 2",
        "then_text": "Academic warning",
        "recommendation": [
            "Meet the academic adviser",
            "plan a reduced load next term",
        ],
        "severity": "HIGH",
    },
    {
        "id": "R07",
        "name": "Probation Risk",
        "category": "Academic Standing",
        "if_text": "previous_gwa is given AND previous_gwa > 2.50 AND failing_subjects \u2265 1",
        "then_text": "Risk of academic probation",
        "recommendation": [
            "Probation advisory with the adviser/college",
            "written improvement plan",
        ],
        "severity": "CRITICAL",
    },
    {
        "id": "R08",
        "name": "Incomplete Grades",
        "category": "Academic Standing",
        "if_text": "inc_count \u2265 1",
        "then_text": "Has unresolved INC grades",
        "recommendation": [
            "Complete the requirements before the completion deadline",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R09",
        "name": "Pending Requirements",
        "category": "Grades",
        "if_text": "1 \u2264 missing_requirements < 3 AND current_grade \u2264 3.00",
        "then_text": "Minor backlog while still passing",
        "recommendation": [
            "Reminder to submit missing work soon",
        ],
        "severity": "LOW",
    },
    {
        "id": "R10",
        "name": "Work\u2013Study Conflict",
        "category": "Workload & Habits",
        "if_text": "is_working AND work_hours_week \u2265 20 AND current_grade \u2265 2.75",
        "then_text": "Work schedule is likely hurting performance",
        "recommendation": [
            "Time-management counseling",
            "consider a lighter load or adjusted work hours",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R11",
        "name": "Insufficient Study Time",
        "category": "Workload & Habits",
        "if_text": "study_hours_week < 5 AND current_grade \u2265 2.75",
        "then_text": "Study effort is too low for the current standing",
        "recommendation": [
            "Structured weekly study plan",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R12",
        "name": "Academic Overload",
        "category": "Workload & Habits",
        "if_text": "units_enrolled \u2265 24 AND failing_subjects \u2265 1",
        "then_text": "Heavy load is contributing to failure",
        "recommendation": [
            "Consider load reduction next term",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R13",
        "name": "Needs Support Services",
        "category": "Support",
        "if_text": "has_difficulty AND at_risk",
        "then_text": "Non-academic factors are affecting performance",
        "recommendation": [
            "Refer to the Guidance Office",
            "check scholarship/financial aid options",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R14",
        "name": "Early Decline",
        "category": "Progress",
        "if_text": "performance_trend = declining AND current_grade < 2.75",
        "then_text": "Still passing but slipping",
        "recommendation": [
            "Early monitoring",
            "check in with the instructor",
        ],
        "severity": "LOW",
    },
    {
        "id": "R15",
        "name": "Positive Recovery",
        "category": "Progress",
        "if_text": "performance_trend = improving AND current_grade \u2265 2.75",
        "then_text": "Student is responding to effort",
        "recommendation": [
            "Continue current interventions",
            "acknowledge progress",
        ],
        "severity": "INFO",
    },
    {
        "id": "R16",
        "name": "Hidden Disengagement",
        "category": "Progress",
        "if_text": "current_grade \u2264 2.25 AND absence_rate \u2265 10%",
        "then_text": "Good grades but disengaging",
        "recommendation": [
            "Counseling check-in to find the cause of absences",
        ],
        "severity": "MODERATE",
    },
    {
        "id": "R17",
        "name": "Graduation Delay Risk",
        "category": "Academic Standing",
        "if_text": "year_level \u2265 4 AND (failing_subjects \u2265 1 OR inc_count \u2265 1)",
        "then_text": "Graduation may be delayed",
        "recommendation": [
            "Evaluate graduation requirements with the adviser/registrar",
        ],
        "severity": "HIGH",
    },
    {
        "id": "R18",
        "name": "Mandatory Consultation",
        "category": "Support",
        "if_text": (
            "NOT attended_consultation AND (current_grade > 3.00 OR "
            "failing_subjects \u2265 2 OR absence_rate \u2265 20%)"
        ),
        "then_text": "Serious risk with no consultation yet",
        "recommendation": [
            "Schedule a mandatory consultation",
        ],
        "severity": "HIGH",
    },
    {
        "id": "R19",
        "name": "Excellent Standing",
        "category": "Academic Standing",
        "if_text": (
            "current_grade \u2264 1.75 AND absence_rate < 10% AND "
            "missing_requirements = 0 AND failing_subjects = 0 AND inc_count = 0"
        ),
        "then_text": "Excellent standing",
        "recommendation": [
            "Encourage Dean's List application",
            "invite to be a peer tutor",
        ],
        "severity": "NONE",
    },
    {
        "id": "R20",
        "name": "Good Standing",
        "category": "Default",
        "if_text": "ELSE: no rule with severity \u2265 LOW fired AND R19 did not fire",
        "then_text": "No intervention needed",
        "recommendation": [
            "Keep up current study habits",
        ],
        "severity": "NONE",
    },
]

# ---------------------------------------------------------------------------
# Knowledge base integrity check
# ---------------------------------------------------------------------------
# Fail loudly at import time if the catalog is ever edited into an invalid
# state: there must be exactly 20 rules, with unique IDs R01 through R20.
_EXPECTED_IDS = [f"R{number:02d}" for number in range(1, 21)]

if len(RULES) != 20:
    raise RuntimeError(
        f"Knowledge base error: expected exactly 20 rules, found {len(RULES)}."
    )

_RULE_IDS = [rule["id"] for rule in RULES]
if len(set(_RULE_IDS)) != len(_RULE_IDS):
    raise RuntimeError("Knowledge base error: duplicate rule IDs were found.")

if _RULE_IDS != _EXPECTED_IDS:
    raise RuntimeError(
        "Knowledge base error: rule IDs must be exactly R01 through R20 in order."
    )


def get_rule(rule_id):
    """Return the rule dict for rule_id (for example, "R01").

    Raises KeyError if no rule has that ID.
    """
    for rule in RULES:
        if rule["id"] == rule_id:
            return rule
    raise KeyError(f"Unknown rule ID: {rule_id}")
