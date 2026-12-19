"""User Input validation for AcadAssist.

System component: User Input.

This file validates and normalizes the facts entered by the user (an adviser,
instructor, or student) before rule evaluation. It uses only plain Python
if/else checks (no validation libraries).

Public function:
    validate_input(raw) -> (clean_facts, errors)

If there are any errors, clean_facts is an empty dict and errors is a list of
friendly messages. If there are no errors, errors is an empty list and
clean_facts contains every fact with its normalized type, plus the derived
fact absence_rate = round(absences_hours / total_class_hours * 100, 2).
"""

import math

from config import (
    COUNT_MAX,
    COUNT_MIN,
    GRADE_MAX,
    GRADE_MIN,
    HOURS_PER_WEEK_MAX,
    HOURS_PER_WEEK_MIN,
    TOTAL_CLASS_HOURS_MAX,
    TOTAL_CLASS_HOURS_MIN,
    UNITS_MAX,
    UNITS_MIN,
    YEAR_LEVEL_MAX,
    YEAR_LEVEL_MIN,
)

# Limits that are not numeric rule thresholds and therefore live with the
# validator's own rules.
STUDENT_NAME_MAX_LEN = 100
STUDENT_ID_MAX_LEN = 30
VALID_PERFORMANCE_TRENDS = ("improving", "stable", "declining")


def _is_missing(value):
    """Return True if a value was not supplied (None or blank text)."""
    if value is None:
        return True
    if isinstance(value, str) and value.strip() == "":
        return True
    return False


def _parse_number(value):
    """Convert a number or numeric string to float.

    Returns (number, True) on success, or (None, False) if the value is not
    a finite number. Booleans are rejected because True/False are not numbers
    in this form, even though Python treats bool as a kind of int.
    """
    if isinstance(value, bool):
        return None, False
    if isinstance(value, (int, float)):
        number = float(value)
        if not math.isfinite(number):
            return None, False
        return number, True
    if isinstance(value, str):
        text = value.strip()
        if text == "":
            return None, False
        try:
            number = float(text)
        except ValueError:
            return None, False
        if not math.isfinite(number):
            return None, False
        return number, True
    return None, False


def _parse_int(value):
    """Convert a whole number or whole-number string to int.

    Accepts examples like 3, 3.0, "3", and "3.0". Rejects values with a
    fractional part such as 2.5 or "2.5", and rejects booleans.
    Returns (number, True) on success, or (None, False) otherwise.
    """
    if isinstance(value, bool):
        return None, False
    if isinstance(value, int):
        return value, True
    if isinstance(value, float):
        if math.isfinite(value) and value.is_integer():
            return int(value), True
        return None, False
    if isinstance(value, str):
        text = value.strip()
        if text == "":
            return None, False
        try:
            return int(text), True
        except ValueError:
            pass
        try:
            number = float(text)
        except ValueError:
            return None, False
        if math.isfinite(number) and number.is_integer():
            return int(number), True
        return None, False
    return None, False


def _parse_bool(value):
    """Convert a bool or common form value to bool.

    Text forms (case-insensitive): true/on/1/yes -> True and
    false/off/0/no -> False. Also accepts the integers 0 and 1.
    Returns (bool_value, True) on success, or (None, False) otherwise.
    """
    if isinstance(value, bool):
        return value, True
    if isinstance(value, str):
        text = value.strip().lower()
        if text in ("true", "on", "1", "yes"):
            return True, True
        if text in ("false", "off", "0", "no"):
            return False, True
        return None, False
    if isinstance(value, int) and value in (0, 1):
        return bool(value), True
    return None, False


def _limit_text(value):
    """Format a limit for an error message (two decimals for floats)."""
    if isinstance(value, float):
        return f"{value:.2f}"
    return str(value)


def _range_message(label, minimum, maximum):
    """Build the standard out-of-range message for a field."""
    return (
        f"{label} must be between {_limit_text(minimum)} "
        f"and {_limit_text(maximum)}."
    )


def _validate_number_field(raw, key, label, errors, minimum, maximum, whole=False):
    """Validate one required numeric field and return its clean value.

    minimum is inclusive. maximum is inclusive, or None when there is no
    upper limit (used for absences_hours). whole=True requires an integer
    value (used for year level and counts). On failure, an error message is
    appended to errors and None is returned.
    """
    value = raw.get(key)

    if _is_missing(value):
        errors.append(f"{label} is required.")
        return None

    if whole:
        number, is_number = _parse_int(value)
    else:
        number, is_number = _parse_number(value)

    if not is_number:
        if maximum is None:
            errors.append(f"{label} must be a number.")
        elif whole:
            errors.append(
                f"{label} must be a whole number between "
                f"{_limit_text(minimum)} and {_limit_text(maximum)}."
            )
        else:
            errors.append(
                f"{label} must be a number between "
                f"{_limit_text(minimum)} and {_limit_text(maximum)}."
            )
        return None

    if maximum is None:
        if number < minimum:
            errors.append(f"{label} must be at least {_limit_text(minimum)}.")
            return None
        return number

    if number < minimum or number > maximum:
        errors.append(_range_message(label, minimum, maximum))
        return None

    return number


def _validate_optional_text(raw, key, label, max_length, errors):
    """Validate an optional text field and return its trimmed string value.

    Missing, None, or blank text becomes "". Non-text values and text longer
    than max_length are reported as errors.
    """
    value = raw.get(key)
    if value is None:
        return ""
    if not isinstance(value, str):
        errors.append(f"{label} must be text.")
        return ""
    text = value.strip()
    if len(text) > max_length:
        errors.append(f"{label} must be at most {max_length} characters.")
    return text


def _validate_bool_field(raw, key, label, errors):
    """Validate one required true/false field and return bool or None."""
    value = raw.get(key)
    if _is_missing(value):
        errors.append(f"{label} is required.")
        return None
    parsed, is_bool = _parse_bool(value)
    if not is_bool:
        errors.append(f"{label} must be true or false.")
        return None
    return parsed


def _validate_previous_gwa(raw, errors):
    """Validate previous_gwa, which may be blank/None for first-semester freshmen."""
    value = raw.get("previous_gwa")
    if _is_missing(value):
        return None

    number, is_number = _parse_number(value)
    if not is_number:
        errors.append(
            f"Previous GWA must be a number between "
            f"{_limit_text(GRADE_MIN)} and {_limit_text(GRADE_MAX)}."
        )
        return None
    if number < GRADE_MIN or number > GRADE_MAX:
        errors.append(_range_message("Previous GWA", GRADE_MIN, GRADE_MAX))
        return None
    return number


def _validate_performance_trend(raw, errors):
    """Validate performance_trend (improving, stable, or declining)."""
    value = raw.get("performance_trend")
    if _is_missing(value):
        errors.append("Performance trend is required.")
        return None
    if not isinstance(value, str):
        errors.append("Performance trend must be one of: improving, stable, declining.")
        return None
    trend = value.strip().lower()
    if trend not in VALID_PERFORMANCE_TRENDS:
        errors.append("Performance trend must be one of: improving, stable, declining.")
        return None
    return trend


def validate_input(raw: dict) -> tuple[dict, list[str]]:
    """Validate and normalize raw student facts.

    Returns (clean_facts, errors). clean_facts is {} whenever errors is not
    empty. All field checks run so the user sees every problem at once.
    """
    if not isinstance(raw, dict):
        return {}, ["Input must be provided as a dictionary of student facts."]

    errors = []
    clean_facts = {}

    # Optional text fields (blank/missing becomes "").
    clean_facts["student_name"] = _validate_optional_text(
        raw, "student_name", "Student name", STUDENT_NAME_MAX_LEN, errors
    )
    clean_facts["student_id"] = _validate_optional_text(
        raw, "student_id", "Student ID", STUDENT_ID_MAX_LEN, errors
    )

    # Year level: whole number from 1 to 5.
    clean_facts["year_level"] = _validate_number_field(
        raw, "year_level", "Year level", errors,
        YEAR_LEVEL_MIN, YEAR_LEVEL_MAX, whole=True,
    )

    # Absences hours (>= 0) and total class hours (1-500).
    absences_hours = _validate_number_field(
        raw, "absences_hours", "Absences hours", errors, 0, None
    )
    total_class_hours = _validate_number_field(
        raw, "total_class_hours", "Total class hours", errors,
        TOTAL_CLASS_HOURS_MIN, TOTAL_CLASS_HOURS_MAX,
    )
    clean_facts["absences_hours"] = absences_hours
    clean_facts["total_class_hours"] = total_class_hours

    # Absences cannot exceed total class hours, and the absence rate is a
    # derived fact (never taken from user input).
    if absences_hours is not None and total_class_hours is not None:
        if absences_hours > total_class_hours:
            errors.append("Absences hours cannot exceed total class hours.")
        else:
            clean_facts["absence_rate"] = round(
                absences_hours / total_class_hours * 100, 2
            )

    # Current grade / average or midterm grade: 1.00 to 5.00.
    clean_facts["current_grade"] = _validate_number_field(
        raw, "current_grade", "Current grade", errors, GRADE_MIN, GRADE_MAX
    )

    # Counts: whole numbers from 0 to 20.
    clean_facts["failing_subjects"] = _validate_number_field(
        raw, "failing_subjects", "Failing subjects", errors,
        COUNT_MIN, COUNT_MAX, whole=True,
    )
    clean_facts["missing_requirements"] = _validate_number_field(
        raw, "missing_requirements", "Missing requirements", errors,
        COUNT_MIN, COUNT_MAX, whole=True,
    )
    clean_facts["inc_count"] = _validate_number_field(
        raw, "inc_count", "Incomplete grade count", errors,
        COUNT_MIN, COUNT_MAX, whole=True,
    )

    # Previous GWA: optional/nullable, 1.00 to 5.00 when provided.
    clean_facts["previous_gwa"] = _validate_previous_gwa(raw, errors)

    # Units enrolled: whole number from 1 to 35.
    clean_facts["units_enrolled"] = _validate_number_field(
        raw, "units_enrolled", "Units enrolled", errors,
        UNITS_MIN, UNITS_MAX, whole=True,
    )

    # Study hours per week: 0 to 80.
    clean_facts["study_hours_week"] = _validate_number_field(
        raw, "study_hours_week", "Study hours per week", errors,
        HOURS_PER_WEEK_MIN, HOURS_PER_WEEK_MAX,
    )

    # Work status and work hours per week (0 to 80). Even if the student is
    # not working, the field is validated first, then forced to 0.
    is_working = _validate_bool_field(raw, "is_working", "Is working", errors)
    work_hours_week = _validate_number_field(
        raw, "work_hours_week", "Work hours per week", errors,
        HOURS_PER_WEEK_MIN, HOURS_PER_WEEK_MAX,
    )
    if is_working is False and work_hours_week is not None:
        work_hours_week = 0
    clean_facts["is_working"] = is_working
    clean_facts["work_hours_week"] = work_hours_week

    # Remaining true/false facts.
    clean_facts["has_difficulty"] = _validate_bool_field(
        raw, "has_difficulty", "Has difficulty", errors
    )
    clean_facts["attended_consultation"] = _validate_bool_field(
        raw, "attended_consultation", "Attended consultation", errors
    )

    # Performance trend: improving, stable, or declining.
    clean_facts["performance_trend"] = _validate_performance_trend(raw, errors)

    if errors:
        return {}, errors
    return clean_facts, []
