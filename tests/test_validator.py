"""Tests for engine/validator.py (the User Input validation component).

Run from the acadassist project folder with:
    pytest
"""

import pytest

from engine.validator import validate_input

REQUIRED_FIELDS = [
    "year_level",
    "absences_hours",
    "total_class_hours",
    "current_grade",
    "failing_subjects",
    "missing_requirements",
    "inc_count",
    "units_enrolled",
    "study_hours_week",
    "is_working",
    "work_hours_week",
    "has_difficulty",
    "attended_consultation",
    "performance_trend",
]


def valid_raw():
    """Return a complete, valid set of raw student facts."""
    return {
        "student_name": "Juan Dela Cruz",
        "student_id": "2024-00123",
        "year_level": 2,
        "absences_hours": 6,
        "total_class_hours": 40,
        "current_grade": 2.5,
        "failing_subjects": 0,
        "missing_requirements": 2,
        "inc_count": 0,
        "previous_gwa": 2.25,
        "units_enrolled": 21,
        "study_hours_week": 8,
        "is_working": True,
        "work_hours_week": 12,
        "has_difficulty": False,
        "attended_consultation": True,
        "performance_trend": "stable",
    }


# ---------------------------------------------------------------------------
# Valid input
# ---------------------------------------------------------------------------


def test_valid_input_returns_clean_facts_and_no_errors():
    clean, errors = validate_input(valid_raw())

    assert errors == []
    assert clean["student_name"] == "Juan Dela Cruz"
    assert clean["student_id"] == "2024-00123"
    assert clean["year_level"] == 2
    assert clean["absences_hours"] == 6.0
    assert clean["total_class_hours"] == 40.0
    assert clean["absence_rate"] == 15.0  # 6 / 40 * 100
    assert clean["current_grade"] == 2.5
    assert clean["failing_subjects"] == 0
    assert clean["missing_requirements"] == 2
    assert clean["inc_count"] == 0
    assert clean["previous_gwa"] == 2.25
    assert clean["units_enrolled"] == 21
    assert clean["study_hours_week"] == 8.0
    assert clean["is_working"] is True
    assert clean["work_hours_week"] == 12.0
    assert clean["has_difficulty"] is False
    assert clean["attended_consultation"] is True
    assert clean["performance_trend"] == "stable"


def test_absence_rate_is_derived_and_ignores_any_supplied_value():
    raw = valid_raw()
    raw["absences_hours"] = 5
    raw["total_class_hours"] = 40
    raw["absence_rate"] = 99.0  # must be ignored; it is not user input

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["absence_rate"] == 12.5  # 5 / 40 * 100


def test_absence_rate_is_rounded_to_two_decimals():
    raw = valid_raw()
    raw["absences_hours"] = 1
    raw["total_class_hours"] = 3

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["absence_rate"] == 33.33


def test_absences_equal_to_total_class_hours_is_allowed():
    raw = valid_raw()
    raw["absences_hours"] = 40
    raw["total_class_hours"] = 40

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["absence_rate"] == 100.0


@pytest.mark.parametrize("field", ["student_name", "student_id"])
def test_optional_text_fields_default_to_blank_when_missing(field):
    raw = valid_raw()
    raw.pop(field)

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean[field] == ""


def test_optional_text_fields_are_trimmed():
    raw = valid_raw()
    raw["student_name"] = "  Maria Santos  "
    raw["student_id"] = "  2024-00999  "

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["student_name"] == "Maria Santos"
    assert clean["student_id"] == "2024-00999"


@pytest.mark.parametrize("blank_gwa", [None, "", "   "])
def test_previous_gwa_blank_is_stored_as_none(blank_gwa):
    raw = valid_raw()
    raw["previous_gwa"] = blank_gwa

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["previous_gwa"] is None


def test_previous_gwa_missing_is_stored_as_none():
    raw = valid_raw()
    raw.pop("previous_gwa")

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["previous_gwa"] is None


# ---------------------------------------------------------------------------
# String-to-number and string-to-boolean conversion
# ---------------------------------------------------------------------------


def test_numbers_sent_as_strings_are_converted():
    raw = {
        "student_name": "Maria Santos",
        "student_id": "2024-00456",
        "year_level": "3",
        "absences_hours": "4.5",
        "total_class_hours": "40",
        "current_grade": "3.5",
        "failing_subjects": "1",
        "missing_requirements": "2",
        "inc_count": "0",
        "previous_gwa": "2.0",
        "units_enrolled": "18",
        "study_hours_week": "6.5",
        "is_working": "true",
        "work_hours_week": "12",
        "has_difficulty": "false",
        "attended_consultation": "on",
        "performance_trend": "declining",
    }

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["year_level"] == 3
    assert isinstance(clean["year_level"], int)
    assert clean["absences_hours"] == 4.5
    assert clean["total_class_hours"] == 40.0
    assert clean["absence_rate"] == 11.25  # 4.5 / 40 * 100
    assert clean["current_grade"] == 3.5
    assert clean["failing_subjects"] == 1
    assert clean["missing_requirements"] == 2
    assert clean["inc_count"] == 0
    assert clean["previous_gwa"] == 2.0
    assert clean["units_enrolled"] == 18
    assert isinstance(clean["units_enrolled"], int)
    assert clean["study_hours_week"] == 6.5
    assert clean["is_working"] is True
    assert clean["work_hours_week"] == 12.0
    assert clean["has_difficulty"] is False
    assert clean["attended_consultation"] is True
    assert clean["performance_trend"] == "declining"


def test_whole_number_strings_with_decimal_point_are_accepted():
    raw = valid_raw()
    raw["year_level"] = "3.0"
    raw["units_enrolled"] = "18.0"

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["year_level"] == 3
    assert clean["units_enrolled"] == 18


def test_boolean_text_forms_are_converted():
    raw = valid_raw()
    raw["is_working"] = "false"
    raw["work_hours_week"] = "30"
    raw["has_difficulty"] = "on"
    raw["attended_consultation"] = "off"

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["is_working"] is False
    assert clean["work_hours_week"] == 0  # not working, so forced to 0
    assert clean["has_difficulty"] is True
    assert clean["attended_consultation"] is False


def test_performance_trend_is_normalized_to_lowercase():
    raw = valid_raw()
    raw["performance_trend"] = "  Improving  "

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["performance_trend"] == "improving"


# ---------------------------------------------------------------------------
# Work hours reset
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("false_value", [False, "false"])
def test_work_hours_forced_to_zero_when_not_working(false_value):
    raw = valid_raw()
    raw["is_working"] = false_value
    raw["work_hours_week"] = 35

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["is_working"] is False
    assert clean["work_hours_week"] == 0


def test_work_hours_preserved_when_working():
    raw = valid_raw()
    raw["is_working"] = True
    raw["work_hours_week"] = 35

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["work_hours_week"] == 35.0


def test_work_hours_are_still_validated_before_being_forced_to_zero():
    raw = valid_raw()
    raw["is_working"] = False
    raw["work_hours_week"] = 81

    clean, errors = validate_input(raw)

    assert clean == {}
    assert "Work hours per week must be between 0 and 80." in errors


# ---------------------------------------------------------------------------
# Out-of-range and invalid field values
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "field, bad_value, expected_message",
    [
        ("year_level", 0, "Year level must be between 1 and 5."),
        ("year_level", 6, "Year level must be between 1 and 5."),
        (
            "year_level",
            2.5,
            "Year level must be a whole number between 1 and 5.",
        ),
        (
            "year_level",
            "3.5",
            "Year level must be a whole number between 1 and 5.",
        ),
        (
            "year_level",
            True,
            "Year level must be a whole number between 1 and 5.",
        ),
        ("absences_hours", -1, "Absences hours must be at least 0."),
        ("absences_hours", "many", "Absences hours must be a number."),
        (
            "total_class_hours",
            0,
            "Total class hours must be between 1 and 500.",
        ),
        (
            "total_class_hours",
            501,
            "Total class hours must be between 1 and 500.",
        ),
        (
            "current_grade",
            0.99,
            "Current grade must be between 1.00 and 5.00.",
        ),
        (
            "current_grade",
            5.01,
            "Current grade must be between 1.00 and 5.00.",
        ),
        (
            "current_grade",
            "abc",
            "Current grade must be a number between 1.00 and 5.00.",
        ),
        (
            "current_grade",
            True,
            "Current grade must be a number between 1.00 and 5.00.",
        ),
        (
            "previous_gwa",
            0.99,
            "Previous GWA must be between 1.00 and 5.00.",
        ),
        (
            "previous_gwa",
            5.01,
            "Previous GWA must be between 1.00 and 5.00.",
        ),
        (
            "previous_gwa",
            "abc",
            "Previous GWA must be a number between 1.00 and 5.00.",
        ),
        (
            "failing_subjects",
            -1,
            "Failing subjects must be between 0 and 20.",
        ),
        (
            "failing_subjects",
            21,
            "Failing subjects must be between 0 and 20.",
        ),
        (
            "failing_subjects",
            1.5,
            "Failing subjects must be a whole number between 0 and 20.",
        ),
        (
            "missing_requirements",
            -1,
            "Missing requirements must be between 0 and 20.",
        ),
        (
            "missing_requirements",
            21,
            "Missing requirements must be between 0 and 20.",
        ),
        (
            "inc_count",
            -1,
            "Incomplete grade count must be between 0 and 20.",
        ),
        (
            "inc_count",
            21,
            "Incomplete grade count must be between 0 and 20.",
        ),
        ("units_enrolled", 0, "Units enrolled must be between 1 and 35."),
        ("units_enrolled", 36, "Units enrolled must be between 1 and 35."),
        (
            "units_enrolled",
            12.5,
            "Units enrolled must be a whole number between 1 and 35.",
        ),
        (
            "study_hours_week",
            -1,
            "Study hours per week must be between 0 and 80.",
        ),
        (
            "study_hours_week",
            81,
            "Study hours per week must be between 0 and 80.",
        ),
        ("work_hours_week", -1, "Work hours per week must be between 0 and 80."),
        ("work_hours_week", 81, "Work hours per week must be between 0 and 80."),
        ("is_working", "maybe", "Is working must be true or false."),
        ("has_difficulty", "sometimes", "Has difficulty must be true or false."),
        (
            "attended_consultation",
            "not sure",
            "Attended consultation must be true or false.",
        ),
        (
            "performance_trend",
            "erratic",
            "Performance trend must be one of: improving, stable, declining.",
        ),
        (
            "student_name",
            "x" * 101,
            "Student name must be at most 100 characters.",
        ),
        ("student_name", 123, "Student name must be text."),
        (
            "student_id",
            "x" * 31,
            "Student ID must be at most 30 characters.",
        ),
        ("student_id", 123, "Student ID must be text."),
    ],
)
def test_out_of_range_or_invalid_field_is_reported(field, bad_value, expected_message):
    raw = valid_raw()
    raw[field] = bad_value

    clean, errors = validate_input(raw)

    assert clean == {}
    assert expected_message in errors


# ---------------------------------------------------------------------------
# Absences greater than total class hours
# ---------------------------------------------------------------------------


def test_absences_greater_than_total_class_hours_is_reported():
    raw = valid_raw()
    raw["absences_hours"] = 41
    raw["total_class_hours"] = 40

    clean, errors = validate_input(raw)

    assert clean == {}
    assert errors == ["Absences hours cannot exceed total class hours."]


# ---------------------------------------------------------------------------
# Missing and blank required fields
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
def test_missing_required_field_is_reported(field):
    raw = valid_raw()
    raw.pop(field)

    clean, errors = validate_input(raw)

    assert clean == {}
    assert len(errors) == 1
    assert "required" in errors[0].lower()


@pytest.mark.parametrize("field", REQUIRED_FIELDS)
@pytest.mark.parametrize("blank_value", [None, "", "   "])
def test_blank_required_field_is_reported(field, blank_value):
    raw = valid_raw()
    raw[field] = blank_value

    clean, errors = validate_input(raw)

    assert clean == {}
    assert len(errors) == 1
    assert "required" in errors[0].lower()


def test_all_errors_are_reported_together():
    raw = valid_raw()
    raw["year_level"] = 9
    raw["current_grade"] = 9.0
    raw["units_enrolled"] = 0

    clean, errors = validate_input(raw)

    assert clean == {}
    assert len(errors) == 3
    assert "Year level must be between 1 and 5." in errors
    assert "Current grade must be between 1.00 and 5.00." in errors
    assert "Units enrolled must be between 1 and 35." in errors


def test_non_dictionary_input_is_rejected():
    clean, errors = validate_input(None)

    assert clean == {}
    assert errors == ["Input must be provided as a dictionary of student facts."]


# ---------------------------------------------------------------------------
# Boundary values that should be accepted
# ---------------------------------------------------------------------------


def test_lower_end_boundary_values_are_accepted():
    raw = valid_raw()
    raw.update(
        {
            "year_level": 1,
            "absences_hours": 0,
            "total_class_hours": 1,
            "current_grade": 1.0,
            "failing_subjects": 0,
            "missing_requirements": 0,
            "inc_count": 0,
            "previous_gwa": 5.0,
            "units_enrolled": 1,
            "study_hours_week": 0,
            "is_working": True,
            "work_hours_week": 80,
        }
    )

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["absence_rate"] == 0.0
    assert clean["current_grade"] == 1.0
    assert clean["work_hours_week"] == 80.0


def test_upper_end_boundary_values_are_accepted():
    raw = valid_raw()
    raw.update(
        {
            "year_level": 5,
            "absences_hours": 500,
            "total_class_hours": 500,
            "current_grade": 5.0,
            "failing_subjects": 20,
            "missing_requirements": 20,
            "inc_count": 20,
            "previous_gwa": 1.0,
            "units_enrolled": 35,
            "study_hours_week": 80,
            "is_working": True,
            "work_hours_week": 80,
        }
    )

    clean, errors = validate_input(raw)

    assert errors == []
    assert clean["absence_rate"] == 100.0
    assert clean["current_grade"] == 5.0
    assert clean["year_level"] == 5
    assert clean["units_enrolled"] == 35
