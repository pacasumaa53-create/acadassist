"""Application configuration and thresholds for AcadAssist.

System component: Knowledge Base (shared configuration).

This file is the single place for:
  * the numeric thresholds used by the IF-THEN rules (R01-R20), and
  * the input validation limits used by engine/validator.py.

Grade direction reminder: AcadAssist uses the Philippine university grade
scale, where 1.00 is the best grade, 3.00 is the lowest passing grade, and
5.00 is failing. A numerically HIGHER grade is WORSE.
"""

# =============================================================================
# PLACEHOLDER VALUES – VERIFY AGAINST THE MSU STUDENT HANDBOOK / COLLEGE
# RETENTION POLICY AND CITE THE SOURCE IN THE DOCUMENTATION.
# =============================================================================

# --- Grade thresholds (remember: a numerically higher grade is worse) --------

# Grades numerically greater than 3.00 are failing (e.g., 3.01 to 5.00);
# a grade of exactly 3.00 is still passing.
PASSING_GRADE = 3.00

# A grade from 2.75 to 3.00 inclusive is borderline passing:
# BORDERLINE_GRADE <= grade <= PASSING_GRADE (2.75 <= grade <= 3.00).
BORDERLINE_GRADE = 2.75

# A grade at or below 1.75 is excellent:
# grade <= EXCELLENT_GRADE (grade <= 1.75).
EXCELLENT_GRADE = 1.75

# A grade at or below 2.25 is good (used in R16):
# grade <= GOOD_GRADE (grade <= 2.25).
GOOD_GRADE = 2.25

# --- Attendance thresholds ----------------------------------------------------

# An absence rate at or above 20.0% puts the student at risk of being dropped:
# absence_rate >= ABSENCE_CRITICAL_PCT.
ABSENCE_CRITICAL_PCT = 20.0

# An absence rate at or above 10.0% triggers an attendance warning:
# absence_rate >= ABSENCE_WARNING_PCT. (Below ABSENCE_CRITICAL_PCT, this is
# the warning band; at or above ABSENCE_CRITICAL_PCT the critical rule applies.)
ABSENCE_WARNING_PCT = 10.0

# --- Academic standing thresholds --------------------------------------------

# Having 3 or more missing requirements counts as a backlog:
# missing_requirements >= MISSING_REQ_HIGH.
MISSING_REQ_HIGH = 3

# A previous GWA numerically above 2.50 is a probation risk:
# previous_gwa > PROBATION_GWA. (Higher is worse, so 2.51 and above are worse
# than 2.50; a GWA of exactly 2.50 is not above the threshold.)
PROBATION_GWA = 2.50

# Having 2 or more failing subjects triggers an academic warning:
# failing_subjects >= MULTIPLE_FAILURES.
MULTIPLE_FAILURES = 2

# --- Workload and habits thresholds ------------------------------------------

# Working 20 or more hours per week counts as a heavy work load:
# work_hours_per_week >= WORK_HOURS_HIGH.
WORK_HOURS_HIGH = 20

# Studying fewer than 5 hours per week counts as insufficient study time:
# study_hours_per_week < STUDY_HOURS_LOW.
STUDY_HOURS_LOW = 5

# Enrolling in 24 or more units counts as a heavy academic load:
# units_enrolled >= OVERLOAD_UNITS.
OVERLOAD_UNITS = 24

# Year level 4 or higher counts as graduating / final year:
# year_level >= FINAL_YEAR_LEVEL. (This includes year level 5 for five-year
# programs.)
FINAL_YEAR_LEVEL = 4

# --- Input validation limits (used by engine/validator.py) -------------------
# All limits below are inclusive ranges: MIN <= value <= MAX.

# Student grades must be within 1.00 to 5.00 inclusive.
GRADE_MIN = 1.00
GRADE_MAX = 5.00

# Year level must be within 1 to 5 inclusive.
YEAR_LEVEL_MIN = 1
YEAR_LEVEL_MAX = 5

# Units enrolled must be within 1 to 35 inclusive.
UNITS_MIN = 1
UNITS_MAX = 35

# Hours per week (work hours and study hours) must be within 0 to 80 inclusive.
HOURS_PER_WEEK_MIN = 0
HOURS_PER_WEEK_MAX = 80

# Counts (e.g., failing subjects, missing requirements) must be within
# 0 to 20 inclusive.
COUNT_MIN = 0
COUNT_MAX = 20

# Total class hours must be within 1 to 500 inclusive.
TOTAL_CLASS_HOURS_MIN = 1
TOTAL_CLASS_HOURS_MAX = 500


class Config:
    """Basic Flask configuration for local development."""

    # Debug mode is turned on in app.py only when run directly with python app.py.
    DEBUG = False
    HOST = "127.0.0.1"
    PORT = 5000
