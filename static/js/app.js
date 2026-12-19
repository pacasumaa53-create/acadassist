"use strict";

/* ==========================================================================
   AcadAssist assessment form logic (User Interface component)

   - Client-side validation mirrors the backend limits in config.py.
   - The backend stays the source of truth; any 400 errors it returns are
     shown in the alert box above the form.
   - Submitting posts JSON to /api/assess, shows a loading state, and passes
     the response to renderResults() below the form.
   ========================================================================== */

// Limits mirrored from config.py. If the backend limits change, update these.
const LIMITS = Object.freeze({
    gradeMin: 1.00,
    gradeMax: 5.00,
    yearLevelMin: 1,
    yearLevelMax: 5,
    unitsMin: 1,
    unitsMax: 35,
    hoursPerWeekMin: 0,
    hoursPerWeekMax: 80,
    countMin: 0,
    countMax: 20,
    totalClassHoursMin: 1,
    totalClassHoursMax: 500,
    studentNameMax: 100,
    studentIdMax: 30,
});

// Required numeric fields, in the order they appear on the form.
// "decimals" only controls how limits are written in error messages.
const NUMBER_FIELDS = [
    {
        name: "year_level",
        label: "Year level",
        min: LIMITS.yearLevelMin,
        max: LIMITS.yearLevelMax,
        whole: true,
        decimals: 0,
    },
    {
        name: "absences_hours",
        label: "Absences hours",
        min: 0,
        max: null, // no upper limit; checked against total class hours instead
        whole: false,
        decimals: 0,
    },
    {
        name: "total_class_hours",
        label: "Total class hours",
        min: LIMITS.totalClassHoursMin,
        max: LIMITS.totalClassHoursMax,
        whole: false,
        decimals: 0,
    },
    {
        name: "current_grade",
        label: "Current grade",
        min: LIMITS.gradeMin,
        max: LIMITS.gradeMax,
        whole: false,
        decimals: 2,
    },
    {
        name: "failing_subjects",
        label: "Failing subjects",
        min: LIMITS.countMin,
        max: LIMITS.countMax,
        whole: true,
        decimals: 0,
    },
    {
        name: "missing_requirements",
        label: "Missing requirements",
        min: LIMITS.countMin,
        max: LIMITS.countMax,
        whole: true,
        decimals: 0,
    },
    {
        name: "inc_count",
        label: "Incomplete grade count",
        min: LIMITS.countMin,
        max: LIMITS.countMax,
        whole: true,
        decimals: 0,
    },
    {
        name: "units_enrolled",
        label: "Units enrolled",
        min: LIMITS.unitsMin,
        max: LIMITS.unitsMax,
        whole: true,
        decimals: 0,
    },
    {
        name: "study_hours_week",
        label: "Study hours per week",
        min: LIMITS.hoursPerWeekMin,
        max: LIMITS.hoursPerWeekMax,
        whole: false,
        decimals: 0,
    },
];

const WORK_HOURS_SPEC = {
    name: "work_hours_week",
    label: "Work hours per week",
    min: LIMITS.hoursPerWeekMin,
    max: LIMITS.hoursPerWeekMax,
    whole: false,
    decimals: 0,
};

// Appendix B baseline facts. Every scenario case below starts from this
// baseline and changes only the fields listed in Appendix B.
const BASELINE_FACTS = Object.freeze({
    student_name: "",
    student_id: "",
    year_level: 2,
    absences_hours: 0,
    total_class_hours: 54,
    current_grade: 2.00,
    failing_subjects: 0,
    missing_requirements: 0,
    inc_count: 0,
    previous_gwa: 2.00,
    units_enrolled: 21,
    study_hours_week: 10,
    is_working: false,
    work_hours_week: 0,
    has_difficulty: false,
    attended_consultation: false,
    performance_trend: "stable",
});

// Build one sample case: baseline facts plus the case's changes.
function buildSampleCase(id, label, changes) {
    return {
        id,
        label,
        facts: Object.assign({}, BASELINE_FACTS, changes || {}),
    };
}

// Sample cases for the "Load sample case" dropdown: all Appendix B cases
// (TC01-TC09 are valid student scenarios; TC10 is the invalid-input demo).
const SAMPLE_CASES = [
    buildSampleCase(
        "TC01",
        "TC01 \u2013 Excellent (expected: R19, Good Standing)",
        { current_grade: 1.50 }
    ),
    buildSampleCase(
        "TC02",
        "TC02 \u2013 Good, default (expected: R20, Good Standing)",
        {}
    ),
    buildSampleCase(
        "TC03",
        "TC03 \u2013 Excessive absences (expected: R01, R16, R18)",
        { absences_hours: 12 }
    ),
    buildSampleCase(
        "TC04",
        "TC04 \u2013 Failing with backlog (expected: R03, R11, R18)",
        {
            current_grade: 3.50,
            missing_requirements: 4,
            failing_subjects: 1,
            absences_hours: 2,
            study_hours_week: 3,
        }
    ),
    buildSampleCase(
        "TC05",
        "TC05 \u2013 Probation risk (expected: R04, R06, R07, R12)",
        {
            current_grade: 3.25,
            previous_gwa: 2.80,
            failing_subjects: 2,
            missing_requirements: 1,
            units_enrolled: 24,
            attended_consultation: true,
        }
    ),
    buildSampleCase(
        "TC06",
        "TC06 \u2013 Working student (expected: R05, R10, R11, R13, R15)",
        {
            current_grade: 2.90,
            is_working: true,
            work_hours_week: 25,
            study_hours_week: 4,
            has_difficulty: true,
            performance_trend: "improving",
            absences_hours: 3,
        }
    ),
    buildSampleCase(
        "TC07",
        "TC07 \u2013 Graduating with INC (expected: R08, R17)",
        { year_level: 4, current_grade: 2.25, inc_count: 1 }
    ),
    buildSampleCase(
        "TC08",
        "TC08 \u2013 Early decline (expected: R09, R14)",
        {
            current_grade: 2.25,
            missing_requirements: 2,
            performance_trend: "declining",
        }
    ),
    buildSampleCase(
        "TC09",
        "TC09 \u2013 Hidden disengagement (expected: R02, R16)",
        { current_grade: 1.75, absences_hours: 7 }
    ),
    buildSampleCase(
        "TC10",
        "TC10 \u2013 Invalid input, grade 6.00 (validation demo)",
        { current_grade: 6.00 }
    ),
];

// DOM references (filled in by initAssessmentForm()).
let form;
let formAlert;
let resultsSection;
let evaluateButton;
let evaluateLabel;
let resetButton;
let sampleSelect;
let noPreviousGwaCheckbox;
let previousGwaInput;
let isWorkingCheckbox;
let workHoursField;
let workHoursInput;
let absencesInput;
let totalClassHoursInput;
let absenceRateEl;

// ---------------------------------------------------------------------------
// Small helpers
// ---------------------------------------------------------------------------

function field(name) {
    return form.elements.namedItem(name);
}

function getRadioValue(name) {
    const checked = form.querySelector(`input[name="${name}"]:checked`);
    return checked ? checked.value : "";
}

function setRadioValue(name, value) {
    form.querySelectorAll(`input[name="${name}"]`).forEach((radio) => {
        radio.checked = radio.value === value;
    });
}

function parseOptionalNumber(value) {
    const text = value.trim();
    if (text === "") {
        return null;
    }
    const number = Number(text);
    return Number.isFinite(number) ? number : null;
}

function limitText(value, decimals) {
    return decimals > 0 ? value.toFixed(decimals) : String(value);
}

function rangePhrase(spec) {
    return `${limitText(spec.min, spec.decimals)} and ${limitText(spec.max, spec.decimals)}`;
}

// ---------------------------------------------------------------------------
// Client-side validation (mirrors engine/validator.py messages and limits)
// ---------------------------------------------------------------------------

function validateNumericField(spec, rawValue) {
    const text = rawValue.trim();
    if (text === "") {
        return `${spec.label} is required.`;
    }

    const number = Number(text);
    if (!Number.isFinite(number)) {
        if (spec.max === null) {
            return `${spec.label} must be a number.`;
        }
        const range = rangePhrase(spec);
        return spec.whole
            ? `${spec.label} must be a whole number between ${range}.`
            : `${spec.label} must be a number between ${range}.`;
    }

    if (spec.whole && !Number.isInteger(number)) {
        if (spec.max === null) {
            return `${spec.label} must be a whole number.`;
        }
        return `${spec.label} must be a whole number between ${rangePhrase(spec)}.`;
    }

    if (spec.max === null) {
        if (number < spec.min) {
            return `${spec.label} must be at least ${limitText(spec.min, spec.decimals)}.`;
        }
        return null;
    }

    if (number < spec.min || number > spec.max) {
        return `${spec.label} must be between ${rangePhrase(spec)}.`;
    }

    return null;
}

function validatePreviousGwa() {
    if (noPreviousGwaCheckbox.checked) {
        return null;
    }
    const text = previousGwaInput.value.trim();
    if (text === "") {
        return null; // blank means "no GWA yet" and is sent as null
    }
    const number = Number(text);
    if (!Number.isFinite(number)) {
        return "Previous GWA must be a number between 1.00 and 5.00.";
    }
    if (number < LIMITS.gradeMin || number > LIMITS.gradeMax) {
        return "Previous GWA must be between 1.00 and 5.00.";
    }
    return null;
}

function validateRadioGroup(name, label, allowedValues, invalidMessage) {
    const value = getRadioValue(name);
    if (value === "") {
        return `${label} is required.`;
    }
    if (!allowedValues.includes(value)) {
        return invalidMessage;
    }
    return null;
}

function collectFactsAndErrors() {
    const facts = {};
    const errors = {};

    // Optional text fields (max lengths mirror engine/validator.py).
    const studentName = field("student_name").value.trim();
    if (studentName.length > LIMITS.studentNameMax) {
        errors.student_name = `Student name must be at most ${LIMITS.studentNameMax} characters.`;
    } else {
        facts.student_name = studentName;
    }

    const studentId = field("student_id").value.trim();
    if (studentId.length > LIMITS.studentIdMax) {
        errors.student_id = `Student ID must be at most ${LIMITS.studentIdMax} characters.`;
    } else {
        facts.student_id = studentId;
    }

    // Required numeric fields (year level, attendance, grades, counts, hours).
    NUMBER_FIELDS.forEach((spec) => {
        const input = field(spec.name);
        const message = validateNumericField(spec, input.value);
        if (message) {
            errors[spec.name] = message;
        } else {
            facts[spec.name] = Number(input.value);
        }
    });

    // Previous GWA: optional/nullable when the "no GWA yet" box is checked.
    const gwaMessage = validatePreviousGwa();
    if (gwaMessage) {
        errors.previous_gwa = gwaMessage;
    } else if (noPreviousGwaCheckbox.checked || previousGwaInput.value.trim() === "") {
        facts.previous_gwa = null;
    } else {
        facts.previous_gwa = Number(previousGwaInput.value);
    }

    // Work status and work hours. Not working always sends 0 work hours.
    const isWorking = isWorkingCheckbox.checked;
    facts.is_working = isWorking;
    if (isWorking) {
        const workMessage = validateNumericField(WORK_HOURS_SPEC, workHoursInput.value);
        if (workMessage) {
            errors.work_hours_week = workMessage;
        } else {
            facts.work_hours_week = Number(workHoursInput.value);
        }
    } else {
        facts.work_hours_week = 0;
    }

    // Yes/No radio groups (sent as JSON booleans).
    const difficultyError = validateRadioGroup(
        "has_difficulty",
        "Has difficulty",
        ["true", "false"],
        "Has difficulty must be true or false."
    );
    if (difficultyError) {
        errors.has_difficulty = difficultyError;
    } else {
        facts.has_difficulty = getRadioValue("has_difficulty") === "true";
    }

    const consultationError = validateRadioGroup(
        "attended_consultation",
        "Attended consultation",
        ["true", "false"],
        "Attended consultation must be true or false."
    );
    if (consultationError) {
        errors.attended_consultation = consultationError;
    } else {
        facts.attended_consultation = getRadioValue("attended_consultation") === "true";
    }

    const trendError = validateRadioGroup(
        "performance_trend",
        "Performance trend",
        ["improving", "stable", "declining"],
        "Performance trend must be one of: improving, stable, declining."
    );
    if (trendError) {
        errors.performance_trend = trendError;
    } else {
        facts.performance_trend = getRadioValue("performance_trend");
    }

    // Absences cannot exceed total class hours.
    if (
        !errors.absences_hours &&
        !errors.total_class_hours &&
        facts.absences_hours > facts.total_class_hours
    ) {
        errors.absences_hours = "Absences hours cannot exceed total class hours.";
    }

    return { facts, errors };
}

// ---------------------------------------------------------------------------
// Inline field errors and top alert
// ---------------------------------------------------------------------------

function setFieldError(name, message) {
    const errorEl = document.getElementById(`${name}-error`);
    form.querySelectorAll(`[name="${name}"]`).forEach((input) => {
        if (message) {
            input.setAttribute("aria-invalid", "true");
        } else {
            input.removeAttribute("aria-invalid");
        }
    });
    if (!errorEl) {
        return;
    }
    errorEl.textContent = message || "";
    errorEl.hidden = !message;
}

function showFieldErrors(errors) {
    Object.entries(errors).forEach(([name, message]) => {
        setFieldError(name, message);
    });
}

function clearAllErrors() {
    form.querySelectorAll(".error-text").forEach((errorEl) => {
        errorEl.textContent = "";
        errorEl.hidden = true;
    });
    form.querySelectorAll("[aria-invalid]").forEach((input) => {
        input.removeAttribute("aria-invalid");
    });
}

function clearAlert() {
    formAlert.replaceChildren();
    formAlert.hidden = true;
}

function showAlert(messages, heading) {
    const list = (Array.isArray(messages) ? messages : [String(messages)]).filter(Boolean);
    formAlert.replaceChildren();

    const title = document.createElement("strong");
    title.textContent = heading || "Something went wrong.";
    formAlert.appendChild(title);

    if (list.length === 1) {
        const paragraph = document.createElement("p");
        paragraph.textContent = list[0];
        formAlert.appendChild(paragraph);
    } else if (list.length > 1) {
        const ul = document.createElement("ul");
        list.forEach((message) => {
            const li = document.createElement("li");
            li.textContent = message;
            ul.appendChild(li);
        });
        formAlert.appendChild(ul);
    }

    formAlert.hidden = false;
    formAlert.focus({ preventScroll: true });
    scrollToElement(formAlert, "nearest");
}

function scrollToElement(element, block) {
    const reduceMotion = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    element.scrollIntoView({
        behavior: reduceMotion ? "auto" : "smooth",
        block: block || "start",
    });
}

// ---------------------------------------------------------------------------
// Loading state and live absence rate
// ---------------------------------------------------------------------------

function setLoading(isLoading) {
    evaluateButton.disabled = isLoading;
    resetButton.disabled = isLoading;
    sampleSelect.disabled = isLoading;
    evaluateButton.classList.toggle("is-loading", isLoading);
    evaluateButton.setAttribute("aria-busy", isLoading ? "true" : "false");
    evaluateLabel.textContent = isLoading ? "Evaluating\u2026" : "Evaluate";
}

function updateAbsenceRate() {
    const absences = parseOptionalNumber(absencesInput.value);
    const total = parseOptionalNumber(totalClassHoursInput.value);

    if (absences === null || total === null || absences < 0 || total <= 0) {
        absenceRateEl.textContent = "Absence rate: \u2014";
        return;
    }

    const rate = Math.round((absences / total) * 100 * 100) / 100;
    absenceRateEl.textContent = `Absence rate: ${rate.toFixed(2)}%`;
}

// ---------------------------------------------------------------------------
// Toggle and checkbox behavior
// ---------------------------------------------------------------------------

function syncPreviousGwaState() {
    const noGwa = noPreviousGwaCheckbox.checked;
    previousGwaInput.disabled = noGwa;
    if (noGwa) {
        previousGwaInput.value = "";
        setFieldError("previous_gwa", "");
    }
}

function syncWorkHoursVisibility() {
    const working = isWorkingCheckbox.checked;
    workHoursField.hidden = !working;
    workHoursInput.disabled = !working;
    if (!working) {
        workHoursInput.value = "";
        setFieldError("work_hours_week", "");
    }
}

// ---------------------------------------------------------------------------
// Results: expected /api/assess response
// ---------------------------------------------------------------------------
//
// Expected JSON from POST /api/assess (engine + explanation facility):
// {
//   "assessment_id": 12,
//   "facts": { ...validated facts, including the derived "absence_rate"... },
//   "result": {
//     "overall_severity": "HIGH",           // CRITICAL|HIGH|MODERATE|LOW|INFO|NONE
//     "overall_status": "High Risk",        // label shown in the status banner
//     "fired_rules": [{
//       "id": "R03", "name": "Rule name", "severity": "HIGH",
//       "evidence": ["Plain-English evidence with actual values",
//                    { "label": "Absence rate", "value": "22.22%" }],
//       "conclusion": "What the rule concludes (THEN)",
//       "actions": ["Recommended action from this rule", "..."]
//     }]
//   },
//   "explanation": {
//     "summary": "One-sentence overall explanation.",
//     "recommendation_plan": ["First action", "Second action", "..."],
//     "not_fired_rules": [{
//       "id": "R01", "name": "Rule name", "severity": "LOW",
//       "reason": "Why this rule did not fire."
//     }]
//   }
// }
//
// The normalizer below also accepts a few common alias names for the same
// fields, so small grouping differences in the engine do not break the page.

// Severity order used to sort triggered rules (most severe first).
const SEVERITY_ORDER = Object.freeze([
    "critical",
    "high",
    "moderate",
    "low",
    "info",
    "none",
]);

const SEVERITY_RANK = Object.freeze({
    critical: 0,
    high: 1,
    moderate: 2,
    low: 3,
    info: 4,
    none: 5,
});

// Fallback banner label if the backend omits overall_status.
const SEVERITY_FALLBACK_STATUS = Object.freeze({
    critical: "Critical Risk",
    high: "High Risk",
    moderate: "Moderate Risk",
    low: "Low Risk",
    info: "For Review",
    none: "Good Standing",
});

// Input facts shown in the "Facts Used" table, in form order.
// absence_rate is derived by the backend and never typed by the user.
const FACT_ROWS = Object.freeze([
    { key: "student_name", label: "Student name" },
    { key: "student_id", label: "Student ID" },
    { key: "year_level", label: "Year level" },
    { key: "absences_hours", label: "Hours absent" },
    { key: "total_class_hours", label: "Total class hours so far" },
    { key: "absence_rate", label: "Absence rate", derived: true },
    { key: "current_grade", label: "Current average grade" },
    { key: "failing_subjects", label: "Failing subjects" },
    { key: "missing_requirements", label: "Missing requirements" },
    { key: "inc_count", label: "INC grades" },
    { key: "previous_gwa", label: "Previous GWA" },
    { key: "units_enrolled", label: "Units enrolled" },
    { key: "study_hours_week", label: "Study hours per week" },
    { key: "is_working", label: "Currently working" },
    { key: "work_hours_week", label: "Work hours per week" },
    { key: "has_difficulty", label: "Reported personal, health, or financial difficulty" },
    { key: "attended_consultation", label: "Attended a consultation this term" },
    { key: "performance_trend", label: "Performance trend" },
]);

// ---------------------------------------------------------------------------
// Small DOM and data helpers
// ---------------------------------------------------------------------------

// Create an element with an optional class and text. All dynamic values are
// inserted with textContent (never innerHTML) so student-provided text is safe.
function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) {
        node.className = className;
    }
    if (text !== undefined && text !== null) {
        node.textContent = text;
    }
    return node;
}

// Return the first argument that is not null or undefined.
function firstDefined(...values) {
    for (const value of values) {
        if (value !== undefined && value !== null) {
            return value;
        }
    }
    return undefined;
}

// Return the first array argument, or an empty array.
function firstArray(...values) {
    for (const value of values) {
        if (Array.isArray(value)) {
            return value;
        }
    }
    return [];
}

// Return the first plain-object argument, or an empty object.
function firstObject(...values) {
    for (const value of values) {
        if (value && typeof value === "object" && !Array.isArray(value)) {
            return value;
        }
    }
    return {};
}

// Convert a string, number, boolean, array, or {text: ...} object to text.
function toDisplayText(value) {
    if (value === null || value === undefined) {
        return "";
    }
    if (Array.isArray(value)) {
        return value.map((item) => toDisplayText(item)).filter(Boolean).join(" ");
    }
    if (typeof value === "object") {
        const inner = firstDefined(
            value.text,
            value.description,
            value.summary,
            value.label,
            value.reason
        );
        return inner !== undefined && inner !== value ? toDisplayText(inner) : "";
    }
    return String(value).trim();
}

function humanizeFactKey(key) {
    const text = String(key ?? "").trim().replace(/_/g, " ").replace(/\s+/g, " ");
    return text ? text.charAt(0).toUpperCase() + text.slice(1) : "";
}

function capitalizeFirst(value) {
    const text = String(value ?? "").trim();
    return text ? text.charAt(0).toUpperCase() + text.slice(1) : "";
}

function normalizeSeverity(value) {
    const key = String(value ?? "").trim().toLowerCase();
    return Object.prototype.hasOwnProperty.call(SEVERITY_RANK, key) ? key : "info";
}

// Convert a list (or a single value) of actions/recommendations to strings.
function normalizeListText(item) {
    if (item === null || item === undefined) {
        return "";
    }
    if (
        typeof item === "string" ||
        typeof item === "number" ||
        typeof item === "boolean"
    ) {
        return String(item).trim();
    }
    if (typeof item === "object") {
        return toDisplayText(
            firstDefined(
                item.text,
                item.description,
                item.action,
                item.recommendation,
                item.title,
                item.label
            )
        );
    }
    return "";
}

function normalizeStringList(value) {
    if (value === null || value === undefined) {
        return [];
    }
    if (Array.isArray(value)) {
        return value.map((item) => normalizeListText(item)).filter(Boolean);
    }
    const single = normalizeListText(value);
    return single ? [single] : [];
}

// Evidence entries may be plain strings, {label, value} pairs, or
// {facts: {absence_rate: 22.22}} style objects. Normalize them so the same
// renderer can show the label and the actual value cleanly.
function normalizeEvidenceEntry(entry) {
    if (entry === null || entry === undefined) {
        return null;
    }
    if (
        typeof entry === "string" ||
        typeof entry === "number" ||
        typeof entry === "boolean"
    ) {
        const text = String(entry).trim();
        return text ? { text } : null;
    }
    if (typeof entry !== "object" || Array.isArray(entry)) {
        return null;
    }

    const labelSource = firstDefined(
        entry.label,
        entry.fact_label,
        entry.fact,
        entry.name
    );
    const valueSource = firstDefined(
        entry.value,
        entry.actual,
        entry.actual_value,
        entry.observed,
        entry.display_value,
        entry.display
    );
    const textSource = firstDefined(
        entry.text,
        entry.description,
        entry.statement,
        entry.message
    );

    if (labelSource !== undefined && valueSource !== undefined && valueSource !== null) {
        let valueText = "";
        if (typeof valueSource === "object") {
            valueText = JSON.stringify(valueSource);
        } else {
            valueText = String(valueSource).trim();
        }
        const unit = entry.unit !== undefined && entry.unit !== null
            ? String(entry.unit)
            : "";
        if (unit && valueText && !valueText.endsWith(unit)) {
            valueText += unit;
        }
        return {
            label: humanizeFactKey(labelSource),
            value: valueText || "\u2014",
        };
    }
    if (textSource !== undefined) {
        const text = toDisplayText(textSource);
        return text ? { text } : null;
    }
    if (labelSource !== undefined) {
        return { text: humanizeFactKey(labelSource) };
    }
    if (valueSource !== undefined) {
        return { text: String(valueSource) };
    }
    return null;
}

function normalizeEvidenceList(value) {
    if (value === null || value === undefined) {
        return [];
    }
    if (Array.isArray(value)) {
        return value.map((entry) => normalizeEvidenceEntry(entry)).filter(Boolean);
    }
    if (typeof value === "object") {
        return Object.keys(value)
            .map((key) => normalizeEvidenceEntry({ label: key, value: value[key] }))
            .filter(Boolean);
    }
    const single = normalizeEvidenceEntry(value);
    return single ? [single] : [];
}

function normalizeRule(rawRule) {
    if (typeof rawRule === "string") {
        return {
            id: rawRule.trim(),
            name: "",
            severity: "info",
            evidence: [],
            conclusion: "",
            actions: [],
        };
    }
    const rule = rawRule && typeof rawRule === "object" ? rawRule : {};
    return {
        id: toDisplayText(firstDefined(rule.id, rule.rule_id, rule.ruleId)),
        name: toDisplayText(firstDefined(rule.name, rule.rule_name, rule.title)),
        severity: normalizeSeverity(firstDefined(rule.severity, rule.level, rule.priority)),
        evidence: normalizeEvidenceList(
            firstDefined(rule.evidence, rule.because, rule.conditions)
        ),
        conclusion: toDisplayText(
            firstDefined(rule.conclusion, rule.then, rule.therefore, rule.then_text)
        ),
        actions: normalizeStringList(
            firstDefined(
                rule.actions,
                rule.recommendations,
                rule.recommendation,
                rule.action_plan
            )
        ),
    };
}

function normalizeNonFiredRule(rawRule) {
    if (typeof rawRule === "string") {
        return { id: rawRule.trim(), name: "", severity: "info", reason: "" };
    }
    const rule = rawRule && typeof rawRule === "object" ? rawRule : {};
    return {
        id: toDisplayText(firstDefined(rule.id, rule.rule_id, rule.ruleId)),
        name: toDisplayText(firstDefined(rule.name, rule.rule_name, rule.title)),
        severity: normalizeSeverity(firstDefined(rule.severity, rule.level)),
        reason: toDisplayText(
            firstDefined(rule.reason, rule.why_not, rule.explanation, rule.message, rule.text)
        ),
    };
}

// Turn the raw /api/assess payload into one predictable object for rendering.
function normalizeAssessmentPayload(data, submittedFacts) {
    const payload = data && typeof data === "object" ? data : {};
    const result = payload.result && typeof payload.result === "object" ? payload.result : {};
    const explanation = payload.explanation && typeof payload.explanation === "object"
        ? payload.explanation
        : {};

    const severity = normalizeSeverity(
        firstDefined(
            result.overall_severity,
            explanation.overall_severity,
            result.severity
        )
    );
    const overallStatus = toDisplayText(
        firstDefined(result.overall_status, explanation.overall_status)
    ) || SEVERITY_FALLBACK_STATUS[severity];

    // Triggered rules: highest severity first; ties keep backend order.
    const firedRules = firstArray(
        result.fired_rules,
        result.triggered_rules,
        explanation.fired_rules,
        explanation.triggered_rules
    )
        .map((rule) => normalizeRule(rule))
        .filter((rule) =>
            rule.id || rule.name || rule.evidence.length || rule.conclusion || rule.actions.length
        );
    firedRules.sort((left, right) => SEVERITY_RANK[left.severity] - SEVERITY_RANK[right.severity]);

    // Rules that did not fire, with the reason from the explanation facility.
    const nonFiredRules = firstArray(
        explanation.not_fired_rules,
        result.not_fired_rules,
        explanation.non_fired_rules,
        result.non_fired_rules,
        explanation.untriggered_rules,
        result.untriggered_rules,
        explanation.not_triggered_rules,
        result.not_triggered_rules
    )
        .map((rule) => normalizeNonFiredRule(rule))
        .filter((rule) => rule.id || rule.name || rule.reason);

    const recommendationPlan = normalizeStringList(
        firstDefined(
            explanation.recommendation_plan,
            result.recommendation_plan,
            explanation.recommendations,
            result.recommendations,
            explanation.action_plan
        )
    );
    const summary = toDisplayText(
        firstDefined(explanation.summary, result.summary, explanation.overall_summary)
    );

    // Prefer the validated facts echoed by the API; fall back to submitted
    // facts so the table still works with older API responses.
    const facts = Object.assign(
        {},
        firstObject(payload.facts, explanation.facts_used, result.facts_used, submittedFacts)
    );
    if (facts.absence_rate === undefined || facts.absence_rate === null) {
        const absences = facts.absences_hours;
        const total = facts.total_class_hours;
        if (
            absences !== null &&
            absences !== undefined &&
            absences !== "" &&
            total !== null &&
            total !== undefined &&
            total !== "" &&
            Number(total) > 0
        ) {
            facts.absence_rate = Math.round((Number(absences) / Number(total)) * 100 * 100) / 100;
        }
    }

    return {
        assessmentId: firstDefined(payload.assessment_id, result.assessment_id),
        severity,
        overallStatus,
        summary,
        studentName: toDisplayText(facts.student_name) || "Unnamed student",
        studentId: toDisplayText(facts.student_id) || "Not provided",
        recommendationPlan,
        firedRules,
        nonFiredRules,
        facts,
    };
}

// ---------------------------------------------------------------------------
// Results: DOM builders (top to bottom: banner, plan, rules, not-fired, facts)
// ---------------------------------------------------------------------------

function buildStatusBanner(assessment) {
    const banner = el("section", `status-banner status-${assessment.severity}`);
    banner.setAttribute("aria-labelledby", "overall-status-heading");

    const header = el("div", "status-header");
    header.appendChild(el("p", "status-eyebrow", "Overall Status"));

    const titleRow = el("div", "status-title-row");
    const title = el("h2", "status-title", assessment.overallStatus);
    title.id = "overall-status-heading";
    titleRow.appendChild(title);
    titleRow.appendChild(
        el(
            "span",
            `badge badge-${assessment.severity} status-badge`,
            assessment.severity.toUpperCase()
        )
    );
    header.appendChild(titleRow);

    // Student name and ID, plus the saved assessment number when available.
    const studentLine = el("div", "status-student");
    studentLine.appendChild(el("span", "status-student-name", assessment.studentName));
    studentLine.appendChild(
        el("span", "status-student-meta", `Student ID: ${assessment.studentId}`)
    );
    if (
        assessment.assessmentId !== undefined &&
        assessment.assessmentId !== null &&
        assessment.assessmentId !== ""
    ) {
        studentLine.appendChild(
            el("span", "status-student-meta", `Assessment #${assessment.assessmentId}`)
        );
    }
    header.appendChild(studentLine);
    banner.appendChild(header);

    if (assessment.summary) {
        banner.appendChild(el("p", "status-summary", assessment.summary));
    }
    return banner;
}

function buildActionPlanSection(assessment) {
    const section = el("section", "card result-section action-plan-section");
    section.appendChild(el("h2", "", "Recommended Action Plan"));

    if (assessment.recommendationPlan.length === 0) {
        section.appendChild(
            el("p", "empty-note", "No recommendations were returned for this assessment.")
        );
        return section;
    }

    const list = el("ol", "action-plan");
    assessment.recommendationPlan.forEach((step) => {
        list.appendChild(el("li", "", step));
    });
    section.appendChild(list);
    return section;
}

function buildPanelLabel(key, sublabel) {
    const label = el("p", "rule-panel-label");
    label.appendChild(el("span", "rule-panel-key", key));
    label.appendChild(el("span", "rule-panel-sub", sublabel));
    return label;
}

function buildEvidenceItem(entry) {
    const item = el("li", "evidence-item");
    if (entry.label !== undefined) {
        item.classList.add("evidence-pair");
        item.appendChild(el("span", "evidence-label", entry.label));
        item.appendChild(el("span", "evidence-value", entry.value));
    } else {
        item.textContent = entry.text;
    }
    return item;
}

// One triggered rule card: header, then a visible IF (BECAUSE) -> THEN
// (THEREFORE) flow so the rule structure can be read at a glance.
function buildRuleCard(rule) {
    const card = el("article", `rule-card rule-card-${rule.severity}`);

    const header = el("header", "rule-card-header");
    const identity = el("div", "rule-identity");
    if (rule.id) {
        identity.appendChild(el("span", "rule-id", rule.id));
    }
    identity.appendChild(el("h3", "rule-name", rule.name || "Unnamed rule"));
    header.appendChild(identity);
    header.appendChild(
        el("span", `badge badge-${rule.severity}`, rule.severity.toUpperCase())
    );
    card.appendChild(header);

    const flow = el("div", "rule-flow");

    // BECAUSE = the facts/evidence that satisfied the rule's IF conditions.
    const because = el("div", "rule-panel rule-because");
    because.appendChild(buildPanelLabel("BECAUSE", "IF these conditions are met"));
    if (rule.evidence.length > 0) {
        const evidenceList = el("ul", "evidence-list");
        rule.evidence.forEach((entry) => {
            evidenceList.appendChild(buildEvidenceItem(entry));
        });
        because.appendChild(evidenceList);
    } else {
        because.appendChild(el("p", "empty-note", "No evidence details were provided."));
    }

    // The arrow glyph comes from CSS (right arrow on desktop, down arrow when
    // the panels stack), so it stays aligned without rotating a wide box.
    const arrow = el("div", "rule-arrow");
    arrow.setAttribute("aria-hidden", "true");

    // THEREFORE = the rule's conclusion and recommended actions (THEN).
    const therefore = el("div", "rule-panel rule-therefore");
    therefore.appendChild(buildPanelLabel("THEREFORE", "THEN conclude and act"));
    let hasThenContent = false;
    if (rule.conclusion) {
        therefore.appendChild(el("p", "rule-conclusion", rule.conclusion));
        hasThenContent = true;
    }
    if (rule.actions.length > 0) {
        therefore.appendChild(el("p", "rule-actions-title", "Recommended actions"));
        const actions = el("ul", "rule-actions");
        rule.actions.forEach((action) => {
            actions.appendChild(el("li", "", action));
        });
        therefore.appendChild(actions);
        hasThenContent = true;
    }
    if (!hasThenContent) {
        therefore.appendChild(el("p", "empty-note", "No conclusion details were provided."));
    }

    flow.append(because, arrow, therefore);
    card.appendChild(flow);
    return card;
}

function buildTriggeredRulesSection(assessment) {
    const section = el("section", "card result-section triggered-rules-section");
    const headingRow = el("div", "section-heading-row");
    headingRow.appendChild(el("h2", "", "Triggered Rules"));

    const count = assessment.firedRules.length;
    headingRow.appendChild(
        el("span", "count-pill", count === 1 ? "1 rule fired" : `${count} rules fired`)
    );
    section.appendChild(headingRow);

    if (count === 0) {
        section.appendChild(el("p", "empty-note", "No rules were triggered for this assessment."));
        return section;
    }

    const list = el("div", "rule-list");
    assessment.firedRules.forEach((rule) => {
        list.appendChild(buildRuleCard(rule));
    });
    section.appendChild(list);
    return section;
}

// Native <details> gives a keyboard-accessible collapsible section; without
// the "open" attribute it starts closed, as required.
function buildNotFiredSection(assessment) {
    const count = assessment.nonFiredRules.length;
    const details = el("details", "card not-fired");

    const summary = el("summary", "not-fired-summary");
    summary.appendChild(el("span", "not-fired-title", "Why weren't other rules triggered?"));
    summary.appendChild(
        el(
            "span",
            "count-pill count-pill-muted",
            count === 1 ? "1 rule not triggered" : `${count} rules not triggered`
        )
    );
    details.appendChild(summary);

    const body = el("div", "not-fired-body");
    if (count === 0) {
        body.appendChild(
            el("p", "empty-note", "No untriggered rules were reported for this assessment.")
        );
        details.appendChild(body);
        return details;
    }

    const list = el("ul", "not-fired-list");
    assessment.nonFiredRules.forEach((rule) => {
        const item = el("li", "not-fired-item");

        const head = el("div", "not-fired-item-head");
        if (rule.id) {
            head.appendChild(el("span", "rule-id rule-id-muted", rule.id));
        }
        if (rule.name) {
            head.appendChild(el("span", "not-fired-rule-name", rule.name));
        }
        head.appendChild(
            el("span", `badge badge-${rule.severity} badge-small`, rule.severity.toUpperCase())
        );
        item.appendChild(head);

        item.appendChild(
            el("p", "not-fired-reason", rule.reason || "No reason was provided.")
        );
        list.appendChild(item);
    });
    body.appendChild(list);
    details.appendChild(body);
    return details;
}

function formatFactValue(key, value) {
    if (key === "previous_gwa" && (value === null || value === undefined || value === "")) {
        return "No GWA yet (first semester)";
    }
    if (key === "absence_rate") {
        const rate = Number(value);
        return Number.isFinite(rate) ? `${rate.toFixed(2)}%` : "Not available";
    }
    if (value === null || value === undefined || value === "") {
        return "Not provided";
    }
    if (key === "current_grade" || key === "previous_gwa") {
        const grade = Number(value);
        return Number.isFinite(grade) ? grade.toFixed(2) : String(value);
    }
    if (key === "is_working" || key === "has_difficulty" || key === "attended_consultation") {
        return value ? "Yes" : "No";
    }
    if (key === "performance_trend") {
        return capitalizeFirst(value);
    }
    if (typeof value === "object") {
        return JSON.stringify(value);
    }
    return String(value);
}

// Build the rows for the Facts Used table: the known form fields in order,
// then any extra fact keys in case the engine adds more later.
function buildFactRows(facts) {
    const source = facts && typeof facts === "object" ? facts : {};
    const rows = [];
    const knownKeys = new Set();

    FACT_ROWS.forEach((row) => {
        knownKeys.add(row.key);
        if (Object.prototype.hasOwnProperty.call(source, row.key)) {
            rows.push({
                key: row.key,
                label: row.label,
                derived: Boolean(row.derived),
                value: formatFactValue(row.key, source[row.key]),
            });
        }
    });

    Object.keys(source).forEach((key) => {
        if (!knownKeys.has(key)) {
            rows.push({
                key,
                label: humanizeFactKey(key),
                derived: false,
                value: formatFactValue(key, source[key]),
            });
        }
    });

    return rows;
}

function buildFactsSection(assessment) {
    const section = el("section", "card result-section facts-section");
    section.appendChild(el("h2", "", "Facts Used"));
    section.appendChild(
        el(
            "p",
            "section-note",
            "Validated input facts and the derived absence rate, exactly as evaluated by the rule engine."
        )
    );

    const rows = buildFactRows(assessment.facts);
    if (rows.length === 0) {
        section.appendChild(el("p", "empty-note", "No facts were returned for this assessment."));
        return section;
    }

    const wrap = el("div", "table-wrap");
    const table = el("table", "facts-table");
    table.appendChild(el("caption", "sr-only", "Facts used in this assessment"));

    const thead = el("thead");
    const headRow = el("tr");
    ["Fact", "Value"].forEach((label) => {
        const th = el("th", "", label);
        th.scope = "col";
        headRow.appendChild(th);
    });
    thead.appendChild(headRow);
    table.appendChild(thead);

    const tbody = el("tbody");
    rows.forEach((row) => {
        const tr = el("tr", row.derived ? "fact-derived" : "");
        const th = el("th", "fact-label", row.label);
        th.scope = "row";
        if (row.derived) {
            // Space keeps the text readable ("Absence rate derived") for
            // screen readers and when styles are not applied.
            th.appendChild(document.createTextNode(" "));
            th.appendChild(el("span", "derived-tag", "derived"));
        }
        tr.appendChild(th);
        tr.appendChild(el("td", "fact-value", row.value));
        tbody.appendChild(tr);
    });
    table.appendChild(tbody);

    wrap.appendChild(table);
    section.appendChild(wrap);
    return section;
}

// Action buttons for a rendered result. mode "assessment" is used on the
// Assess page (Print, New assessment, View in history). mode "history" is
// used when viewing a saved assessment (Print and a link back to Assess).
function buildResultActions(assessment, options) {
    const mode = options && options.mode === "history" ? "history" : "assessment";
    const actions = el("div", "result-actions");

    const printButton = el("button", "btn btn-primary", "Print / Save as PDF");
    printButton.type = "button";
    printButton.setAttribute("data-result-action", "print");
    actions.appendChild(printButton);

    if (mode === "history") {
        const newLink = el("a", "btn btn-secondary", "New assessment");
        newLink.href = "/";
        actions.appendChild(newLink);
        return actions;
    }

    const newButton = el("button", "btn btn-secondary", "New assessment");
    newButton.type = "button";
    newButton.setAttribute("data-result-action", "new-assessment");

    const historyLink = el("a", "btn btn-secondary", "View in history");
    let historyHref = "/history";
    if (
        assessment.assessmentId !== undefined &&
        assessment.assessmentId !== null &&
        assessment.assessmentId !== ""
    ) {
        historyHref += `#assessment-${encodeURIComponent(String(assessment.assessmentId))}`;
    }
    historyLink.href = historyHref;

    actions.append(newButton, historyLink);
    return actions;
}

function hideResults() {
    resultsSection.hidden = true;
    resultsSection.replaceChildren();
}

// Shared results layout used by both the Assess page and the History detail
// view: status banner, action plan, triggered rules, why-not, facts, actions.
function renderAssessmentInto(container, data, submittedFacts, options) {
    const assessment = normalizeAssessmentPayload(data, submittedFacts);
    container.replaceChildren();
    container.appendChild(buildStatusBanner(assessment));
    container.appendChild(buildActionPlanSection(assessment));
    container.appendChild(buildTriggeredRulesSection(assessment));
    container.appendChild(buildNotFiredSection(assessment));
    container.appendChild(buildFactsSection(assessment));
    container.appendChild(buildResultActions(assessment, options));
    return assessment;
}

function renderResults(data, submittedFacts) {
    renderAssessmentInto(resultsSection, data, submittedFacts, {
        mode: "assessment",
    });
    resultsSection.hidden = false;
    resultsSection.focus({ preventScroll: true });
    scrollToElement(resultsSection, "start");
}

function startNewAssessment() {
    resetForm();
    const pageHeading = document.querySelector(".page-heading");
    if (pageHeading) {
        scrollToElement(pageHeading, "start");
    } else {
        window.scrollTo(0, 0);
    }
    const firstInput = field("student_name");
    if (firstInput) {
        firstInput.focus({ preventScroll: true });
    }
}

function handleResultAction(event) {
    if (!(event.target instanceof Element)) {
        return;
    }
    const trigger = event.target.closest("[data-result-action]");
    if (!trigger) {
        return;
    }
    const action = trigger.getAttribute("data-result-action");
    if (action === "print") {
        window.print();
    } else if (action === "new-assessment") {
        startNewAssessment();
    }
}

// Closed <details> content is skipped by print. Open it for printing and
// restore the closed state afterwards.
let printOpenedDetails = [];

function handleBeforePrint() {
    printOpenedDetails = [];
    // Works for both the Assess results and the History detail view.
    document.querySelectorAll(".results-section details:not([open])").forEach((details) => {
        details.open = true;
        printOpenedDetails.push(details);
    });
}

function handleAfterPrint() {
    printOpenedDetails.forEach((details) => {
        details.open = false;
    });
    printOpenedDetails = [];
}

// ---------------------------------------------------------------------------
// Form submit (POST JSON to /api/assess)
// ---------------------------------------------------------------------------

async function handleSubmit(event) {
    event.preventDefault();
    clearAlert();
    hideResults();

    const { facts, errors } = collectFactsAndErrors();
    if (Object.keys(errors).length > 0) {
        showFieldErrors(errors);
        const firstInvalid = form.querySelector('[aria-invalid="true"]');
        if (firstInvalid) {
            firstInvalid.focus();
        }
        return;
    }

    clearAllErrors();
    setLoading(true);

    try {
        const response = await fetch("/api/assess", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            body: JSON.stringify(facts),
        });

        let data = null;
        try {
            data = await response.json();
        } catch (parseError) {
            data = null;
        }

        if (!response.ok) {
            if (
                response.status === 400 &&
                data &&
                Array.isArray(data.errors) &&
                data.errors.length > 0
            ) {
                showAlert(data.errors, "Please fix the following:");
            } else {
                const message = data && data.error
                    ? data.error
                    : `The server returned an error (HTTP ${response.status}). Please try again.`;
                showAlert([message], "Unable to evaluate assessment");
            }
            return;
        }

        if (!data || typeof data !== "object") {
            showAlert(
                ["The server returned an unexpected response."],
                "Unable to evaluate assessment"
            );
            return;
        }

        renderResults(data, facts);
    } catch (error) {
        showAlert(
            ["Cannot reach the server. Make sure the Flask app is running and try again."],
            "Connection problem"
        );
    } finally {
        setLoading(false);
    }
}

function resetForm() {
    form.reset();
    clearAllErrors();
    clearAlert();
    hideResults();
    sampleSelect.value = "";
    syncPreviousGwaState();
    syncWorkHoursVisibility();
    updateAbsenceRate();
}

// ---------------------------------------------------------------------------
// Sample case loader
// ---------------------------------------------------------------------------

function populateSampleCases() {
    SAMPLE_CASES.forEach((sample) => {
        const option = document.createElement("option");
        option.value = sample.id;
        option.textContent = sample.label;
        sampleSelect.appendChild(option);
    });
}

function fillForm(facts) {
    form.reset();
    clearAllErrors();
    clearAlert();
    hideResults();

    field("student_name").value = facts.student_name || "";
    field("student_id").value = facts.student_id || "";

    NUMBER_FIELDS.forEach((spec) => {
        field(spec.name).value = String(facts[spec.name]);
    });

    noPreviousGwaCheckbox.checked =
        facts.previous_gwa === null || facts.previous_gwa === undefined;
    syncPreviousGwaState();
    if (!noPreviousGwaCheckbox.checked) {
        previousGwaInput.value = String(facts.previous_gwa);
    }

    isWorkingCheckbox.checked = Boolean(facts.is_working);
    syncWorkHoursVisibility();
    if (isWorkingCheckbox.checked) {
        workHoursInput.value = String(facts.work_hours_week ?? 0);
    }

    setRadioValue("has_difficulty", String(Boolean(facts.has_difficulty)));
    setRadioValue(
        "attended_consultation",
        String(Boolean(facts.attended_consultation))
    );
    setRadioValue("performance_trend", String(facts.performance_trend || ""));

    updateAbsenceRate();
    sampleSelect.value = "";
}

function handleSampleCaseChange() {
    const selectedId = sampleSelect.value;
    if (!selectedId) {
        return;
    }
    const sample = SAMPLE_CASES.find((item) => item.id === selectedId);
    if (sample) {
        fillForm(sample.facts);
    }
}

// ---------------------------------------------------------------------------
// Field interaction: live absence rate and clearing stale errors
// ---------------------------------------------------------------------------

function handleFieldInteraction(event) {
    const target = event.target;
    if (!(target instanceof HTMLInputElement || target instanceof HTMLSelectElement)) {
        return;
    }

    if (target === absencesInput || target === totalClassHoursInput) {
        updateAbsenceRate();
    }

    if (!target.name) {
        return;
    }

    if (target.name === "absences_hours" || target.name === "total_class_hours") {
        // The cross-field message lives on absences_hours, so clear both.
        setFieldError("absences_hours", "");
        setFieldError("total_class_hours", "");
    } else {
        setFieldError(target.name, "");
    }
}

// ---------------------------------------------------------------------------
// Knowledge Base page: fetch /api/rules and filter client-side
// ---------------------------------------------------------------------------
//
// Expected JSON from GET /api/rules: an array of 20 rule objects:
// [{
//   "id": "R01",
//   "name": "Rule name",
//   "category": "Attendance",             // used by the Category filter
//   "if_text": "The student has ...",      // condition (shown under IF)
//   "then_text": "Flag ...",               // conclusion (shown under THEN)
//   "recommendations": ["Action", "..."],  // shown under Recommendations
//   "severity": "HIGH"                     // CRITICAL|HIGH|MODERATE|LOW|INFO|NONE
// }]
// A few common alias field names are also accepted below so the page keeps
// working if the knowledge base groups the fields slightly differently.

let kbRules = [];
let kbSearch;
let kbCategory;
let kbSeverity;
let kbClear;
let kbCount;
let kbList;
let kbEmpty;
let kbEmptyMessage;
let kbAlert;

// Turn one API rule into the shape used by the Knowledge Base viewer.
function normalizeKbRule(rawRule, index) {
    const rule = rawRule && typeof rawRule === "object" ? rawRule : {};
    const id = toDisplayText(firstDefined(rule.id, rule.rule_id, rule.ruleId))
        || `Rule ${index + 1}`;
    const name = toDisplayText(firstDefined(rule.name, rule.rule_name, rule.title))
        || "Unnamed rule";
    const category = toDisplayText(firstDefined(rule.category, rule.group, rule.domain))
        || "Uncategorized";
    const ifText = toDisplayText(
        firstDefined(rule.if_text, rule.if, rule.condition, rule.conditions, rule.if_statement)
    ) || "Condition not specified.";
    const thenText = toDisplayText(
        firstDefined(rule.then_text, rule.then, rule.conclusion, rule.then_statement)
    ) || "Conclusion not specified.";
    const recommendations = normalizeStringList(
        firstDefined(rule.recommendations, rule.recommendation, rule.actions, rule.action_plan)
    );
    const severity = normalizeSeverity(firstDefined(rule.severity, rule.level, rule.priority));

    // One lowercase string per rule makes text search simple and fast.
    const searchText = [
        id,
        name,
        category,
        ifText,
        thenText,
        severity,
        ...recommendations,
    ].join(" ").toLowerCase();

    return {
        id,
        name,
        category,
        ifText,
        thenText,
        recommendations,
        severity,
        searchText,
    };
}

// Fill the Category dropdown from whatever categories the rules actually use.
function populateKbCategories(rules) {
    const previous = kbCategory.value;
    const categories = Array.from(new Set(rules.map((rule) => rule.category)))
        .sort((left, right) => left.localeCompare(right));

    kbCategory.replaceChildren(new Option("All categories", ""));
    categories.forEach((category) => {
        kbCategory.appendChild(new Option(category, category));
    });

    kbCategory.value = categories.includes(previous) ? previous : "";
}

function getKbFilters() {
    return {
        query: kbSearch.value.trim().toLowerCase(),
        category: kbCategory.value,
        severity: kbSeverity.value,
    };
}

function ruleMatchesKbFilters(rule, filters) {
    if (filters.category && rule.category !== filters.category) {
        return false;
    }
    if (filters.severity && rule.severity !== filters.severity) {
        return false;
    }
    if (!filters.query) {
        return true;
    }
    // Every word in the search box must appear somewhere in the rule.
    return filters.query
        .split(/\s+/)
        .filter(Boolean)
        .every((token) => rule.searchText.includes(token));
}

// Build one Knowledge Base rule card. All text comes from the API and is
// inserted with textContent, so markup in rule text is shown safely as text.
function buildKbRuleCard(rule) {
    // The severity class colours the left border; the badge still carries the
    // severity word so colour is never the only signal.
    const card = el("article", `kb-card kb-card-${rule.severity}`);

    const header = el("header", "kb-card-header");
    const identity = el("div", "kb-rule-identity");
    identity.appendChild(el("span", "rule-id", rule.id));
    identity.appendChild(el("h3", "rule-name", rule.name));
    header.appendChild(identity);

    const tags = el("div", "kb-rule-tags");
    tags.appendChild(el("span", "category-pill", rule.category));
    tags.appendChild(
        el("span", `badge badge-${rule.severity}`, rule.severity.toUpperCase())
    );
    header.appendChild(tags);
    card.appendChild(header);

    const body = el("div", "kb-card-body");

    const ifBlock = el("div", "kb-block kb-if-block");
    ifBlock.appendChild(el("p", "kb-block-label", "IF"));
    ifBlock.appendChild(el("p", "kb-rule-text", rule.ifText));
    body.appendChild(ifBlock);

    const thenBlock = el("div", "kb-block kb-then-block");
    thenBlock.appendChild(el("p", "kb-block-label", "THEN"));
    thenBlock.appendChild(el("p", "kb-rule-text", rule.thenText));
    thenBlock.appendChild(el("p", "kb-recs-title", "Recommendation(s)"));

    if (rule.recommendations.length > 0) {
        const list = el("ul", "kb-recommendations");
        rule.recommendations.forEach((recommendation) => {
            list.appendChild(el("li", "", recommendation));
        });
        thenBlock.appendChild(list);
    } else {
        thenBlock.appendChild(el("p", "kb-no-recs", "No recommendations listed."));
    }
    body.appendChild(thenBlock);

    card.appendChild(body);
    return card;
}

// Apply the current search/category/severity filters and redraw the list.
function renderKbRules() {
    if (kbRules.length === 0) {
        kbList.replaceChildren();
        kbCount.textContent = "0 rules shown";
        kbEmptyMessage.textContent = "No rules are available in the knowledge base.";
        kbEmpty.hidden = false;
        kbClear.disabled = true;
        return;
    }

    const filters = getKbFilters();
    const matches = kbRules.filter((rule) => ruleMatchesKbFilters(rule, filters));

    const fragment = document.createDocumentFragment();
    matches.forEach((rule) => {
        fragment.appendChild(buildKbRuleCard(rule));
    });
    kbList.replaceChildren(fragment);

    kbCount.textContent = `Showing ${matches.length} of ${kbRules.length} rules`;
    kbClear.disabled = !(filters.query || filters.category || filters.severity);

    if (matches.length === 0) {
        kbEmptyMessage.textContent =
            "No rules match your current search and filters. Try a different keyword or clear the filters.";
        kbEmpty.hidden = false;
    } else {
        kbEmpty.hidden = true;
    }
}

function clearKbAlert() {
    kbAlert.replaceChildren();
    kbAlert.hidden = true;
}

function showKbError(message) {
    clearKbAlert();
    kbAlert.appendChild(el("strong", "", "Unable to load the knowledge base"));
    kbAlert.appendChild(el("p", "", message));

    const retry = el("button", "btn btn-secondary btn-small", "Try again");
    retry.type = "button";
    retry.addEventListener("click", loadKbRules);
    kbAlert.appendChild(retry);
    kbAlert.hidden = false;
}

function setKbControlsEnabled(enabled) {
    kbSearch.disabled = !enabled;
    kbCategory.disabled = !enabled;
    kbSeverity.disabled = !enabled;
    if (!enabled) {
        kbClear.disabled = true;
    }
}

async function loadKbRules() {
    clearKbAlert();
    kbList.replaceChildren();
    kbEmpty.hidden = true;
    kbList.setAttribute("aria-busy", "true");
    kbCount.textContent = "Loading rules\u2026";
    setKbControlsEnabled(false);

    try {
        const response = await fetch("/api/rules", {
            method: "GET",
            headers: { "Accept": "application/json" },
        });

        let data = null;
        try {
            data = await response.json();
        } catch (parseError) {
            data = null;
        }

        if (!response.ok) {
            const message = data && typeof data.error === "string"
                ? data.error
                : `The server returned an error (HTTP ${response.status}). Please try again.`;
            throw new Error(message);
        }

        if (!Array.isArray(data)) {
            throw new Error("The server returned an unexpected response.");
        }

        kbRules = data.map((rule, index) => normalizeKbRule(rule, index));
        populateKbCategories(kbRules);
        setKbControlsEnabled(true);
        renderKbRules();
    } catch (error) {
        kbRules = [];
        kbCount.textContent = "Rules could not be loaded.";
        kbEmpty.hidden = true;
        const message = error instanceof TypeError
            ? "Cannot reach the server. Make sure the Flask app is running and try again."
            : (error && error.message ? error.message : "Could not load the knowledge base.");
        showKbError(message);
    } finally {
        kbList.setAttribute("aria-busy", "false");
    }
}

function handleKbClear() {
    kbSearch.value = "";
    kbCategory.value = "";
    kbSeverity.value = "";
    renderKbRules();
    kbSearch.focus();
}

function initRulesPage() {
    kbList = document.getElementById("kb-list");
    if (!kbList) {
        return;
    }

    kbAlert = document.getElementById("kb-alert");
    kbSearch = document.getElementById("kb-search");
    kbCategory = document.getElementById("kb-category");
    kbSeverity = document.getElementById("kb-severity");
    kbClear = document.getElementById("kb-clear");
    kbCount = document.getElementById("kb-count");
    kbEmpty = document.getElementById("kb-empty");
    kbEmptyMessage = document.getElementById("kb-empty-message");

    kbSearch.addEventListener("input", renderKbRules);
    kbCategory.addEventListener("change", renderKbRules);
    kbSeverity.addEventListener("change", renderKbRules);
    kbClear.addEventListener("click", handleKbClear);

    loadKbRules();
}

// ---------------------------------------------------------------------------
// Assessment History page (saved assessments from /api/history)
// ---------------------------------------------------------------------------

const HISTORY_REACH_ERROR =
    "Cannot reach the server. Make sure the Flask app is running and try again.";

let historyRows = [];
let historySelectedId = null;
let historyDetailToken = 0;

let historyPanel;
let historyAlert;
let historyFeedback;
let historyCount;
let historyLoading;
let historyEmpty;
let historyTableWrap;
let historyTbody;
let historyClear;
let historyDetailSection;
let historyDetailMeta;
let historyDetail;

// Read a JSON body without throwing when the server returns non-JSON text.
async function parseJsonSafely(response) {
    try {
        return await response.json();
    } catch (parseError) {
        return null;
    }
}

// Turn a network failure or server error into a friendly message.
function historyErrorMessage(error, fallback) {
    if (error instanceof TypeError) {
        return HISTORY_REACH_ERROR;
    }
    if (error && typeof error.message === "string" && error.message.trim()) {
        return error.message;
    }
    return fallback;
}

// Turn one /api/history summary row into the shape used by the table.
function normalizeHistorySummary(rawRow) {
    const row = rawRow && typeof rawRow === "object" ? rawRow : {};
    const rawId = firstDefined(row.id, row.assessment_id);
    const severity = normalizeSeverity(firstDefined(row.overall_severity, row.severity));

    // fired_rule_ids is stored as "R01,R16,R18"; also accept an array form.
    let firedRuleIds = [];
    const rawFired = firstDefined(row.fired_rule_ids, row.fired_rules);
    if (Array.isArray(rawFired)) {
        firedRuleIds = rawFired
            .map((item) =>
                item && typeof item === "object"
                    ? firstDefined(item.id, item.rule_id)
                    : item
            )
            .map((item) => toDisplayText(item))
            .filter(Boolean);
    } else if (typeof rawFired === "string") {
        firedRuleIds = rawFired
            .split(/[,\s]+/)
            .map((item) => item.trim())
            .filter(Boolean);
    }

    return {
        id: rawId === undefined || rawId === null ? "" : String(rawId),
        createdAt: toDisplayText(
            firstDefined(row.created_at, row.createdAt, row.date, row.timestamp)
        ),
        studentName: toDisplayText(
            firstDefined(row.student_name, row.studentName, row.name)
        ),
        studentId: toDisplayText(firstDefined(row.student_id, row.studentId)),
        severity,
        overallStatus:
            toDisplayText(firstDefined(row.overall_status, row.overallStatus)) ||
            SEVERITY_FALLBACK_STATUS[severity],
        firedRuleIds,
    };
}

// Format the ISO date/time saved by the database for display in the table.
function formatHistoryDateTime(value) {
    const text = toDisplayText(value);
    if (!text) {
        return "Date not recorded";
    }
    const date = new Date(text);
    if (Number.isNaN(date.getTime())) {
        return text;
    }
    try {
        return date.toLocaleString(undefined, {
            year: "numeric",
            month: "short",
            day: "numeric",
            hour: "numeric",
            minute: "2-digit",
        });
    } catch (formatError) {
        return text;
    }
}

function clearHistoryAlert() {
    if (!historyAlert) {
        return;
    }
    historyAlert.replaceChildren();
    historyAlert.hidden = true;
}

function showHistoryAlert(message, options) {
    if (!historyAlert) {
        return;
    }
    clearHistoryAlert();
    historyAlert.appendChild(
        el("strong", "", (options && options.heading) || "Something went wrong.")
    );
    historyAlert.appendChild(el("p", "", message));
    if (options && typeof options.retry === "function") {
        const retry = el("button", "btn btn-secondary btn-small", "Try again");
        retry.type = "button";
        retry.addEventListener("click", options.retry);
        historyAlert.appendChild(retry);
    }
    historyAlert.hidden = false;
}

function clearHistoryFeedback() {
    if (!historyFeedback) {
        return;
    }
    historyFeedback.replaceChildren();
    historyFeedback.hidden = true;
}

function showHistoryFeedback(message) {
    if (!historyFeedback) {
        return;
    }
    historyFeedback.textContent = message;
    historyFeedback.hidden = false;
}

function findHistoryRow(id) {
    return historyRows.find((row) => row.id === String(id)) || null;
}

// Highlight the table row whose saved result is currently open.
function updateHistorySelection() {
    if (!historyTbody) {
        return;
    }
    historyTbody.querySelectorAll("tr[data-history-id]").forEach((tr) => {
        const selected =
            historySelectedId !== null &&
            tr.getAttribute("data-history-id") === String(historySelectedId);
        tr.classList.toggle("is-selected", selected);
    });
}

// Build one history table row. Student-provided text is inserted with
// textContent only, so names and IDs are always shown as plain text.
function buildHistoryRow(row) {
    const tr = el("tr");
    tr.setAttribute("data-history-id", row.id);

    // Date and time.
    const dateCell = el("td", "history-cell-date");
    dateCell.setAttribute("data-label", "Date and time");
    const time = el("time", "history-datetime", formatHistoryDateTime(row.createdAt));
    if (row.createdAt) {
        time.dateTime = row.createdAt;
        time.title = row.createdAt;
    }
    dateCell.appendChild(time);
    tr.appendChild(dateCell);

    // Student name and ID.
    const studentCell = el("td", "history-cell-student");
    studentCell.setAttribute("data-label", "Student");
    const student = el("span", "history-student");
    student.appendChild(
        el("span", "history-student-name", row.studentName || "Unnamed student")
    );
    student.appendChild(
        el(
            "span",
            "history-student-id",
            row.studentId ? `ID: ${row.studentId}` : "ID not provided"
        )
    );
    studentCell.appendChild(student);
    tr.appendChild(studentCell);

    // Overall status: coloured badge with the severity word, plus status text.
    const statusCell = el("td", "history-cell-status");
    statusCell.setAttribute("data-label", "Overall status");
    const statusWrap = el("span", "history-status");
    statusWrap.appendChild(
        el("span", `badge badge-${row.severity}`, row.severity.toUpperCase())
    );
    statusWrap.appendChild(el("span", "history-status-label", row.overallStatus));
    statusCell.appendChild(statusWrap);
    tr.appendChild(statusCell);

    // Fired rule IDs.
    const rulesCell = el("td", "history-cell-rules");
    rulesCell.setAttribute("data-label", "Fired rule IDs");
    if (row.firedRuleIds.length > 0) {
        const chips = el("span", "history-rule-chips");
        row.firedRuleIds.forEach((ruleId) => {
            chips.appendChild(
                el("span", "rule-id rule-id-muted history-rule-chip", ruleId)
            );
        });
        rulesCell.appendChild(chips);
    } else {
        rulesCell.appendChild(el("span", "history-muted-text", "None"));
    }
    tr.appendChild(rulesCell);

    // Actions: View and Delete.
    const actionsCell = el("td", "history-cell-actions");
    actionsCell.setAttribute("data-label", "Actions");
    const actions = el("div", "history-actions");
    const who = row.studentName || "unnamed student";

    const viewButton = el("button", "btn btn-secondary btn-small", "View");
    viewButton.type = "button";
    viewButton.setAttribute("data-history-action", "view");
    viewButton.setAttribute("data-id", row.id);
    viewButton.setAttribute(
        "aria-label",
        `View saved assessment ${row.id} for ${who}`
    );

    const deleteButton = el("button", "btn btn-danger btn-small", "Delete");
    deleteButton.type = "button";
    deleteButton.setAttribute("data-history-action", "delete");
    deleteButton.setAttribute("data-id", row.id);
    deleteButton.setAttribute(
        "aria-label",
        `Delete saved assessment ${row.id} for ${who}`
    );

    actions.append(viewButton, deleteButton);
    actionsCell.appendChild(actions);
    tr.appendChild(actionsCell);

    return tr;
}

// Redraw the table from historyRows, or show the friendly empty state.
function renderHistoryTable() {
    historyTbody.replaceChildren();
    const count = historyRows.length;

    if (count === 0) {
        historyTableWrap.hidden = true;
        historyEmpty.hidden = false;
        historyCount.textContent = "0 saved assessments";
        historyClear.disabled = true;
        return;
    }

    const fragment = document.createDocumentFragment();
    historyRows.forEach((row) => {
        fragment.appendChild(buildHistoryRow(row));
    });
    historyTbody.appendChild(fragment);

    historyTableWrap.hidden = false;
    historyEmpty.hidden = true;
    historyCount.textContent =
        count === 1
            ? "Showing 1 saved assessment (newest first)"
            : `Showing ${count} saved assessments (newest first)`;
    historyClear.disabled = false;
    updateHistorySelection();
}

// Load the history list from GET /api/history.
async function loadHistory(options) {
    const settings = options && typeof options === "object" ? options : {};

    clearHistoryAlert();
    if (!settings.keepFeedback) {
        clearHistoryFeedback();
    }

    historyTableWrap.hidden = true;
    historyEmpty.hidden = true;
    historyLoading.hidden = false;
    historyClear.disabled = true;
    historyCount.textContent = "Loading saved assessments\u2026";
    historyPanel.setAttribute("aria-busy", "true");

    try {
        const response = await fetch("/api/history", {
            method: "GET",
            headers: { "Accept": "application/json" },
        });
        const data = await parseJsonSafely(response);

        if (!response.ok) {
            const message =
                data && typeof data.error === "string"
                    ? data.error
                    : `The server returned an error (HTTP ${response.status}). Please try again.`;
            throw new Error(message);
        }

        if (!Array.isArray(data)) {
            throw new Error("The server returned an unexpected response.");
        }

        historyRows = data
            .map((row) => normalizeHistorySummary(row))
            .filter((row) => row.id !== "");
        renderHistoryTable();

        if (settings.openId !== undefined && settings.openId !== null) {
            openHistoryDetail(settings.openId);
        }
        return true;
    } catch (error) {
        historyRows = [];
        historyTbody.replaceChildren();
        historySelectedId = null;
        historyTableWrap.hidden = true;
        historyEmpty.hidden = true;
        historyCount.textContent = "Saved assessments could not be loaded.";
        historyClear.disabled = true;
        showHistoryAlert(
            historyErrorMessage(error, "Could not load the assessment history."),
            {
                heading: "Unable to load assessment history",
                retry: () => loadHistory(),
            }
        );
        return false;
    } finally {
        historyLoading.hidden = true;
        historyPanel.setAttribute("aria-busy", "false");
        // Restore the Clear button label after its "Clearing..." state.
        historyClear.textContent = "Clear all history";
    }
}

// Convert a saved history record (GET /api/history/<id>) into the same payload
// shape that POST /api/assess returns, so the results renderer can be reused.
function buildHistoryDetailPayload(data) {
    const record = data && typeof data === "object" ? data : {};
    const explanation =
        record.explanation &&
        typeof record.explanation === "object" &&
        !Array.isArray(record.explanation)
            ? record.explanation
            : {};
    const facts =
        record.facts && typeof record.facts === "object" && !Array.isArray(record.facts)
            ? record.facts
            : {};
    const firedRules = firstArray(explanation.fired_rules);
    const notFiredRules = firstArray(
        explanation.not_fired_rules,
        explanation.why_not
    );

    return {
        assessment_id: firstDefined(record.id, record.assessment_id),
        facts,
        result: {
            overall_severity: firstDefined(
                record.overall_severity,
                explanation.overall_severity
            ),
            overall_status: firstDefined(
                record.overall_status,
                explanation.overall_status
            ),
            fired_rules: firedRules,
            not_fired_rules: notFiredRules,
        },
        explanation: {
            summary: explanation.summary,
            recommendation_plan: explanation.recommendation_plan,
            fired_rules: firedRules,
            not_fired_rules: notFiredRules,
        },
    };
}

function closeHistoryDetail() {
    if (!historyDetailSection) {
        return;
    }
    historyDetailToken += 1;
    historyDetailSection.hidden = true;
    historyDetail.replaceChildren();
    historyDetail.removeAttribute("aria-busy");
    historyDetailMeta.textContent = "";
    historySelectedId = null;
    updateHistorySelection();
}

function showHistoryDetailError(message, options) {
    historyDetail.replaceChildren();
    const box = el("div", "alert alert-error history-detail-alert");
    box.setAttribute("role", "alert");
    box.appendChild(
        el(
            "strong",
            "",
            (options && options.heading) || "Unable to load saved assessment"
        )
    );
    box.appendChild(el("p", "", message));
    if (options && typeof options.retry === "function") {
        const retry = el("button", "btn btn-secondary btn-small", "Try again");
        retry.type = "button";
        retry.addEventListener("click", options.retry);
        box.appendChild(retry);
    }
    historyDetail.appendChild(box);
}

// Open one saved assessment and render it with the shared results layout.
async function openHistoryDetail(rawId) {
    if (
        !historyDetailSection ||
        rawId === undefined ||
        rawId === null ||
        rawId === ""
    ) {
        return;
    }

    const id = String(rawId);
    const token = ++historyDetailToken;
    const row = findHistoryRow(id);

    historySelectedId = id;
    updateHistorySelection();

    historyDetailSection.hidden = false;
    historyDetail.setAttribute("aria-busy", "true");
    historyDetailMeta.textContent = row
        ? `Assessment #${id} \u00b7 ${formatHistoryDateTime(row.createdAt)} \u00b7 ${
              row.studentName || "Unnamed student"
          }`
        : `Assessment #${id}`;

    // Loading state while the saved result is fetched.
    historyDetail.replaceChildren();
    const loadingBox = el("div", "history-state history-detail-state");
    loadingBox.setAttribute("role", "status");
    const spinner = el("span", "spinner history-spinner");
    spinner.setAttribute("aria-hidden", "true");
    loadingBox.appendChild(spinner);
    loadingBox.appendChild(el("span", "", `Loading saved assessment #${id}\u2026`));
    historyDetail.appendChild(loadingBox);
    scrollToElement(historyDetailSection, "start");

    try {
        const response = await fetch(`/api/history/${encodeURIComponent(id)}`, {
            method: "GET",
            headers: { "Accept": "application/json" },
        });
        const data = await parseJsonSafely(response);

        // Ignore stale responses if the user opened or closed another record.
        if (token !== historyDetailToken) {
            return;
        }

        if (!response.ok) {
            const message =
                data && typeof data.error === "string"
                    ? data.error
                    : `The server returned an error (HTTP ${response.status}). Please try again.`;
            const requestError = new Error(message);
            requestError.status = response.status;
            throw requestError;
        }

        if (!data || typeof data !== "object" || Array.isArray(data)) {
            throw new Error("The server returned an unexpected response.");
        }

        renderAssessmentInto(
            historyDetail,
            buildHistoryDetailPayload(data),
            data.facts || {},
            { mode: "history" }
        );
        historyDetail.removeAttribute("aria-busy");
        historyDetailSection.focus({ preventScroll: true });
    } catch (error) {
        if (token !== historyDetailToken) {
            return;
        }
        historyDetail.removeAttribute("aria-busy");
        const message = historyErrorMessage(
            error,
            "Could not load the saved assessment."
        );
        showHistoryDetailError(message, {
            heading: "Unable to load saved assessment",
            retry: () => openHistoryDetail(id),
        });

        // A missing record (for example, deleted in another tab): refresh the
        // list so the stale row disappears.
        if (error && error.status === 404) {
            historySelectedId = null;
            loadHistory({ keepFeedback: true });
        }
    }
}

// Delete one saved assessment after the user confirms.
async function deleteHistoryAssessment(id, button) {
    const row = findHistoryRow(id);
    const label = row && row.studentName ? ` for ${row.studentName}` : "";
    const confirmed = window.confirm(
        `Delete saved assessment #${id}${label}? This cannot be undone.`
    );
    if (!confirmed) {
        return;
    }

    clearHistoryAlert();
    clearHistoryFeedback();

    const originalText = button ? button.textContent : "";
    if (button) {
        button.disabled = true;
        button.textContent = "Deleting\u2026";
    }

    try {
        const response = await fetch(`/api/history/${encodeURIComponent(id)}`, {
            method: "DELETE",
            headers: { "Accept": "application/json" },
        });
        const data = await parseJsonSafely(response);

        if (!response.ok) {
            const message =
                data && typeof data.error === "string"
                    ? data.error
                    : `The server returned an error (HTTP ${response.status}). Please try again.`;
            throw new Error(message);
        }

        // Close the detail view if it was showing the deleted assessment.
        if (historySelectedId !== null && String(historySelectedId) === String(id)) {
            closeHistoryDetail();
        }

        const reloaded = await loadHistory();
        if (reloaded) {
            showHistoryFeedback(`Saved assessment #${id} was deleted.`);
        }
    } catch (error) {
        if (button && button.isConnected) {
            button.disabled = false;
            button.textContent = originalText || "Delete";
        }
        showHistoryAlert(
            historyErrorMessage(error, "Could not delete the saved assessment."),
            { heading: "Unable to delete assessment" }
        );
    }
}

// Delete every saved assessment after the user confirms.
async function clearAllHistory() {
    if (historyRows.length === 0) {
        return;
    }
    const count = historyRows.length;
    const confirmed = window.confirm(
        `Delete all ${count} saved assessment${
            count === 1 ? "" : "s"
        }? This will permanently remove the entire assessment history and cannot be undone.`
    );
    if (!confirmed) {
        return;
    }

    clearHistoryAlert();
    clearHistoryFeedback();

    const originalText = historyClear.textContent;
    historyClear.disabled = true;
    historyClear.textContent = "Clearing\u2026";

    try {
        const response = await fetch("/api/history", {
            method: "DELETE",
            headers: { "Accept": "application/json" },
        });
        const data = await parseJsonSafely(response);

        if (!response.ok) {
            const message =
                data && typeof data.error === "string"
                    ? data.error
                    : `The server returned an error (HTTP ${response.status}). Please try again.`;
            throw new Error(message);
        }

        const deletedCount =
            data && typeof data.deleted_count === "number"
                ? data.deleted_count
                : count;

        closeHistoryDetail();
        const reloaded = await loadHistory();
        if (reloaded) {
            showHistoryFeedback(
                deletedCount === 1
                    ? "Cleared 1 assessment from history."
                    : `Cleared ${deletedCount} assessments from history.`
            );
        }
    } catch (error) {
        historyClear.disabled = historyRows.length === 0;
        historyClear.textContent = originalText || "Clear all history";
        showHistoryAlert(
            historyErrorMessage(error, "Could not clear the assessment history."),
            { heading: "Unable to clear history" }
        );
    }
}

function handleHistoryTableClick(event) {
    if (!(event.target instanceof Element)) {
        return;
    }
    const trigger = event.target.closest("[data-history-action]");
    if (!trigger) {
        return;
    }
    const action = trigger.getAttribute("data-history-action");
    const id = trigger.getAttribute("data-id");
    if (!id) {
        return;
    }
    if (action === "view") {
        openHistoryDetail(id);
    } else if (action === "delete") {
        deleteHistoryAssessment(id, trigger);
    }
}

// Read an optional #assessment-<id> hash so "View in history" on the Assess
// page opens that saved result directly.
function getHistoryIdFromHash() {
    const match = /^#assessment-(\d+)$/.exec(window.location.hash || "");
    return match ? match[1] : null;
}

function initHistoryPage() {
    historyTbody = document.getElementById("history-tbody");
    if (!historyTbody) {
        return;
    }

    historyPanel = document.getElementById("history-panel");
    historyAlert = document.getElementById("history-alert");
    historyFeedback = document.getElementById("history-feedback");
    historyCount = document.getElementById("history-count");
    historyLoading = document.getElementById("history-loading");
    historyEmpty = document.getElementById("history-empty");
    historyTableWrap = document.getElementById("history-table-wrap");
    historyClear = document.getElementById("history-clear");
    historyDetailSection = document.getElementById("history-detail-section");
    historyDetailMeta = document.getElementById("history-detail-meta");
    historyDetail = document.getElementById("history-detail");

    historyTbody.addEventListener("click", handleHistoryTableClick);
    historyClear.addEventListener("click", clearAllHistory);
    // The detail view reuses the results layout, so its Print button uses the
    // same data-result-action="print" handler as the Assess page.
    historyDetailSection.addEventListener("click", handleResultAction);
    window.addEventListener("hashchange", () => {
        const id = getHistoryIdFromHash();
        if (id) {
            openHistoryDetail(id);
        }
    });

    loadHistory({ openId: getHistoryIdFromHash() });
}

// ---------------------------------------------------------------------------
// Startup
// ---------------------------------------------------------------------------

// Open the "Why weren't other rules triggered?" section while printing and
// restore it afterwards. Registered once for both the Assess and History pages.
window.addEventListener("beforeprint", handleBeforePrint);
window.addEventListener("afterprint", handleAfterPrint);

function initAssessmentForm() {
    form = document.getElementById("assessment-form");
    if (!form) {
        return;
    }

    formAlert = document.getElementById("form-alert");
    resultsSection = document.getElementById("results-section");
    evaluateButton = document.getElementById("evaluate-button");
    evaluateLabel = document.getElementById("evaluate-label");
    resetButton = document.getElementById("reset-button");
    sampleSelect = document.getElementById("sample-case");
    noPreviousGwaCheckbox = document.getElementById("no_previous_gwa");
    previousGwaInput = field("previous_gwa");
    isWorkingCheckbox = field("is_working");
    workHoursField = document.getElementById("work_hours_field");
    workHoursInput = field("work_hours_week");
    absencesInput = field("absences_hours");
    totalClassHoursInput = field("total_class_hours");
    absenceRateEl = document.getElementById("absence-rate");

    populateSampleCases();

    form.addEventListener("submit", handleSubmit);
    resetButton.addEventListener("click", resetForm);
    sampleSelect.addEventListener("change", handleSampleCaseChange);
    noPreviousGwaCheckbox.addEventListener("change", syncPreviousGwaState);
    isWorkingCheckbox.addEventListener("change", syncWorkHoursVisibility);
    form.addEventListener("input", handleFieldInteraction);
    form.addEventListener("change", handleFieldInteraction);

    // Result buttons (print, new assessment).
    resultsSection.addEventListener("click", handleResultAction);

    syncPreviousGwaState();
    syncWorkHoursVisibility();
    updateAbsenceRate();
}

document.addEventListener("DOMContentLoaded", initAssessmentForm);
document.addEventListener("DOMContentLoaded", initRulesPage);
document.addEventListener("DOMContentLoaded", initHistoryPage);
