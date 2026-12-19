# AcadAssist: A Rule-Based Student Academic Performance Intervention System

**Course:** ITD 109 – [Course Title]  
**Institution:** [University Name]  
**Instructor:** [Instructor Name]  
**Group:** [Group Name/Number]  
**Date:** [Date]  
**Document status:** First draft for instructor review. Items marked **[VERIFY]** or **[PLACEHOLDER]** must be completed before final submission.

---

## 1. Project Title

**AcadAssist: A Rule-Based Student Academic Performance Intervention System**

AcadAssist is a locally deployed, web-based expert system that helps an adviser, instructor, or student assess a single student's academic risk. The system accepts student information and academic indicators, applies twenty explicit IF-THEN rules, and produces an overall risk status, a set of recommended interventions, and an explanation of the reasoning behind the result. The system is implemented with Python, Flask, SQLite, and plain HTML, CSS, and JavaScript. It does not use machine learning, generative artificial intelligence, external AI services, or a rule-engine library.

---

## 2. Group Members

| Member | Name / Student ID | Assigned Role | Main Responsibilities |
| --- | --- | --- | --- |
| Member 1 | [Full Name] / [Student ID] | Knowledge Base and Rule Engine Lead | Organizes the twenty IF-THEN rules, maintains the rule metadata and thresholds, implements server-side input validation and the rule evaluation mechanism, and verifies rule behavior against the Appendix A rule table. |
| Member 2 | [Full Name] / [Student ID] | Explanation Facility, API, Database, and Testing Lead | Implements the explanation facility, the Flask routes, SQLite assessment history, API behavior, and automated pytest coverage. |
| Member 3 | [Full Name] / [Student ID] | Frontend and User Interface Lead | Builds the assessment form, results view, explanation display, Knowledge Base page, History page, responsive styling, and print behavior. |
| Member 4 | [Full Name] / [Student ID] | QA, Flowcharts, and Documentation Lead | Prepares the test cases, executes the QA checklist, produces the system and rule-evaluation flowcharts, and assembles the project documentation. |

All members are expected to review the rule engine and be able to explain the complete system during the project defense.

---

## 3. Background of the Project

Early academic intervention is important because academic difficulty usually develops before a student receives a failing final grade. Students may begin to miss classes, submit fewer requirements, or experience personal, health, financial, or work-related pressures while their recorded grade still appears acceptable. By the time a final grade is released, the student may already have lost opportunities to recover. Research on student retention and college success emphasizes that timely support, meaningful contact with instructors, and early identification of risk can improve the likelihood that students remain engaged and complete their studies (Kuh et al., 2010; Tinto, 1993). Early-alert systems in higher education apply this principle by using available indicators to prompt timely intervention rather than waiting for end-of-term outcomes (Arnold & Pistilli, 2012).

In Philippine universities, academic advising is often performed alongside heavy teaching, research, and administrative responsibilities. An adviser may be responsible for a large group of students, each with different attendance patterns, grade histories, requirements, and personal circumstances. Tracking these details manually is time-consuming and may depend on informal memory or scattered records. A student with multiple risk indicators may therefore be noticed only after a failure, an incomplete grade, or a probation warning has already occurred. A lightweight tool that organizes the relevant facts and applies consistent criteria can help advisers decide where to focus their limited time.

A rule-based expert system is well suited to this problem because academic intervention decisions often follow established institutional policies and adviser heuristics. Such systems represent knowledge as explicit IF-THEN rules and use an inference mechanism to determine which rules apply to a given case (Giarratano & Riley, 2005; Hayes-Roth et al., 1983; Jackson, 1999; Russell & Norvig, 2021). Unlike a machine-learning model, a rule-based system does not require a large training dataset, does not produce an opaque statistical prediction, and can explain each conclusion by identifying the rules that fired. This transparency is especially valuable in an academic setting, where advisers and students need to understand why a risk status was assigned and what action is recommended.

AcadAssist applies this approach to a single-student assessment. The system combines attendance, current grade, failing subjects, missing requirements, incomplete grades, previous GWA, units enrolled, study hours, work hours, reported difficulty, consultation history, and performance trend. It evaluates the facts with twenty rules drawn from the project's Appendix A knowledge base, determines the highest severity among the triggered rules, and presents an overall status together with a recommended action plan. The system is intended to support, not replace, professional judgment: it organizes evidence and highlights possible interventions, while the adviser remains responsible for interpreting the student's full situation.

---

## 4. Statement of the Problem

The general problem is that academic risk among university students is often recognized late, while advisers have limited time to monitor multiple risk indicators consistently and to explain the basis for an intervention decision. A manual process may overlook combinations of attendance, grade, workload, and personal factors, and it may produce inconsistent recommendations across students or advisers.

Specifically, this project seeks to answer the following questions:

1. How can a rule-based system systematically assess a single student's academic risk using attendance, grades, missing requirements, incomplete grades, previous GWA, units enrolled, study and work habits, reported difficulty, consultation history, and performance trend?
2. How can the twenty IF-THEN rules be organized into a clear knowledge base and evaluated through a transparent inference mechanism that produces consistent overall risk statuses and recommendations?
3. How can the system explain which rules fired, which rules did not fire, and why, so that an adviser or student can understand and trust the result?
4. How can a locally deployable web interface present the assessment, explanation, and saved history in a usable form and support the validation and testing of the complete system?

---

## 5. Project Objectives

**General objective:** To design, implement, and evaluate AcadAssist, a locally deployed rule-based expert system that assists in the early identification of academic risk and the formulation of intervention recommendations for a single student.

**Specific objectives**, aligned with the six required system components:

1. **Knowledge Base:** To encode the twenty fixed IF-THEN rules, severity levels, thresholds, and recommendations in a clearly documented knowledge base that can be inspected and maintained.
2. **User Input:** To provide a structured assessment form and a server-side validator that collect, normalize, and validate all required student facts before rule evaluation.
3. **Rule Evaluation Mechanism:** To implement the rules using plain Python `if`, `elif`, and `else` statements, including the mutually exclusive attendance and grade chains, the independent rules, and the R20 default rule.
4. **System Output:** To produce a consistent overall severity and status, the list of triggered rules, the recommended action plan, and a saved assessment record in the local SQLite history database.
5. **Explanation Facility:** To generate a readable summary, reasoning trace, why-not explanation, and de-duplicated recommendation plan that make the system's conclusions understandable.
6. **User Interface:** To deliver an offline, browser-based interface that supports assessment, results review, printing, assessment history, a searchable Knowledge Base page, and accessible feedback for validation and server errors.

---

## 6. Scope and Limitations

### 6.1 Scope

AcadAssist covers the following:

- **Single-student assessment.** Each evaluation processes one student at a time. The user enters student information and academic indicators and receives one overall result.
- **Defined input facts.** The assessment uses year level, absences and total class hours, current grade, number of failing subjects, missing requirements, incomplete grade count, previous GWA, units enrolled, study hours per week, working status and work hours per week, reported personal/health/financial difficulty, consultation attendance, and performance trend.
- **Twenty fixed IF-THEN rules.** The system evaluates rules R01 through R20 exactly as defined in the project knowledge base. The attendance rules form a mutually exclusive chain, the grade rules form a mutually exclusive chain, and the remaining rules are evaluated independently.
- **Derived facts.** The server computes the absence rate as `round(absences_hours / total_class_hours × 100, 2)` and uses an at-risk indicator based on grade, failing subjects, and absence rate.
- **Overall status and recommendations.** The highest fired severity determines the overall status: CRITICAL, HIGH, MODERATE, LOW, INFO, or NONE. The system returns triggered rules, recommended actions, a reasoning trace, and why-not explanations.
- **Local deployment.** The application runs on Windows with Python, Flask, and SQLite. It requires no cloud service, external AI API, build step, or internet connection during normal use.
- **Assessment history.** Successful assessments are stored in a local SQLite database and can be viewed or deleted through the History page.
- **Supporting interface features.** The system includes sample cases, client-side and server-side validation, print styling, responsive layouts, a Knowledge Base browser with filters and search, and an About page.
- **Configurable thresholds.** Numeric thresholds are centralized in `config.py` so that the group can align them with the applicable institutional policy before deployment.

### 6.2 Limitations

AcadAssist has the following limitations:

- **It does not replace adviser judgment.** The result is a structured decision aid, not a final academic decision. Advisers must consider context that is not captured by the rules, including documented accommodations, prior interventions, and the student's own account.
- **It is not integrated with the official registrar system.** Student facts are entered manually. The system does not read official grades, attendance records, enrollment data, or student information systems.
- **Thresholds are policy-dependent.** The thresholds in this draft are based on the project's Appendix A placeholders and must be checked against the **[University Name] Student Handbook [VERIFY exact title, edition/year, and section]** and the policies of the relevant college. Thresholds may differ across colleges or programs.
- **It has no user accounts or authentication.** The application is intended for local, supervised use. Anyone with access to the running application can view or delete saved assessments.
- **It does not use machine learning or generative AI.** The system does not learn from data, generate free-form advice, or call external AI services. Its conclusions are limited to the explicit rules and recommendations in its knowledge base.
- **It evaluates only the facts entered.** Missing, inaccurate, or outdated information can produce an inappropriate result. The system does not verify the truth of the input.
- **It is not a predictive model.** The output describes rule-based risk indicators; it does not estimate a probability of failure, dropout, or graduation.
- **It is a single-user, local prototype.** It does not provide multi-user concurrency, institutional backup, role-based access, audit trails, or production-level security.
- **It covers a fixed rule set.** New policies or newly discovered risk patterns require an explicit revision of the knowledge base, inference code, tests, and documentation.

### 6.3 System Architecture

AcadAssist follows a simple layered architecture. The browser presents the interface and performs preliminary client-side validation. The Flask application receives the request, validates and normalizes the facts, calls the rule engine, builds the explanation, saves the assessment, and returns JSON. The browser then renders the result using the same shared result renderer used by the History page. SQLite is used only for record-keeping and never for decision-making.

| Required component | Responsibility in AcadAssist | Main files |
| --- | --- | --- |
| **Knowledge Base** | Stores the twenty rule definitions, rule names, IF-THEN text, recommendations, severity levels, status labels, and configurable thresholds. | `engine/knowledge_base.py`, `config.py` |
| **User Input** | Provides the assessment form, collects facts, performs client-side checks, and validates and normalizes input on the server. | `templates/index.html`, `static/js/app.js`, `engine/validator.py` |
| **Rule Evaluation Mechanism** | Evaluates the attendance chain, grade chain, independent rules R06–R19, and the R20 default using plain Python conditionals. | `engine/inference.py` |
| **System Output** | Produces the JSON result, overall status, triggered rules, action plan, history record, and rendered results view. | `app.py`, `database/db.py`, `templates/history.html`, `static/js/app.js` |
| **Explanation Facility** | Builds the summary, reasoning trace, why-not explanations, recommendation plan, and the explanation data used in saved history. | `engine/explanation.py`, `static/js/app.js` |
| **User Interface** | Provides the Assess, Knowledge Base, History, and About pages; handles navigation, responsive layout, loading and error states, printing, and result display. | `templates/*.html`, `static/css/style.css`, `static/js/app.js` |

Supporting components include the Flask API routes in `app.py`, the SQLite history helpers in `database/db.py`, the pytest suite in `tests/`, the QA runner in `scripts/run_test_cases.py`, and the project documentation in `docs/`.

The main request flow is:

```text
Browser form
  → client-side validation
  → POST /api/assess
  → server validation and normalization
  → derived facts (absence_rate, at_risk)
  → rule evaluation R01–R20
  → overall severity and status
  → explanation facility
  → SQLite history
  → JSON response
  → shared results renderer in the browser
```

---

## 7. System Flowchart

> **[PLACEHOLDER – Figure 1]** Insert the PNG exported from `docs/flowchart.md`, Section 1 (System Flowchart), as `docs/images/fig01_system_flowchart.png`.
>
> *Caption:* **Figure 1.** AcadAssist system flowchart showing input, validation, rule evaluation, explanation, history saving, result display, and user actions.

The high-level flowchart begins when the user opens the Assess page and enters student facts. Client-side validation either returns the user to the form with field errors or submits the facts to the server. Server-side validation either returns error messages or allows the system to compute the derived absence rate and at-risk indicator. The rule engine evaluates R01–R20, applies the R20 default when appropriate, determines the highest severity, maps it to the overall status, and builds the explanation. The assessment is then saved to the SQLite history database and displayed. From the results view, the user may print the result, start a new assessment, or open the History page.

> **[PLACEHOLDER – Figure 2]** Insert the PNG exported from `docs/flowchart.md`, Section 2 (Rule Evaluation Flowchart), as `docs/images/fig02_rule_evaluation_flowchart.png`.
>
> *Caption:* **Figure 2.** AcadAssist rule evaluation flowchart showing the attendance chain, grade chain, independent rules R06–R19, and the R20 default.

The detailed rule-evaluation flowchart shows that the attendance rules are mutually exclusive: R01 fires when the absence rate is at least 20%, otherwise R02 is considered when the rate is at least 10%. The grade rules are also mutually exclusive: R03 handles a failing grade with at least three missing requirements, R04 handles a failing grade with fewer missing requirements, and R05 handles a borderline passing grade. Rules R06–R19 are independent and may fire together. R20 is evaluated last and fires only when no rule with severity LOW or higher fired and R19 did not fire.

---

## 8. Knowledge Base / IF-THEN Rule Table

The AcadAssist knowledge base contains exactly twenty rules. The grade scale follows the Philippine university convention in which 1.00 is the highest grade, 3.00 is the lowest passing grade, and 5.00 is failing; a numerically higher grade is worse. The thresholds below are the project's current values and must be checked against the applicable student handbook before deployment.

| ID | Rule Name | IF | THEN | Severity |
| --- | --- | --- | --- | --- |
| R01 | Excessive Absences | absence_rate ≥ 20% | Student is at risk of being dropped for excessive absences | CRITICAL |
| R02 | Attendance Warning | ELSE IF absence_rate ≥ 10% (and < 20%) | Attendance is a concern | MODERATE |
| R03 | Failing with Backlog | current_grade > 3.00 AND missing_requirements ≥ 3 | High risk of failing because of unsubmitted work | HIGH |
| R04 | Failing Grade | ELSE IF current_grade > 3.00 (missing_requirements < 3) | Currently failing despite submitting work, which suggests learning gaps | HIGH |
| R05 | Borderline Passing | ELSE IF 2.75 ≤ current_grade ≤ 3.00 | Grade is borderline | MODERATE |
| R06 | Multiple Failing Subjects | failing_subjects ≥ 2 | Academic warning | HIGH |
| R07 | Probation Risk | previous_gwa is given AND previous_gwa > 2.50 AND failing_subjects ≥ 1 | Risk of academic probation | CRITICAL |
| R08 | Incomplete Grades | inc_count ≥ 1 | Has unresolved INC grades | MODERATE |
| R09 | Pending Requirements | 1 ≤ missing_requirements < 3 AND current_grade ≤ 3.00 | Minor backlog while still passing | LOW |
| R10 | Work–Study Conflict | is_working AND work_hours_week ≥ 20 AND current_grade ≥ 2.75 | Work schedule is likely hurting performance | MODERATE |
| R11 | Insufficient Study Time | study_hours_week < 5 AND current_grade ≥ 2.75 | Study effort is too low for the current standing | MODERATE |
| R12 | Academic Overload | units_enrolled ≥ 24 AND failing_subjects ≥ 1 | Heavy load is contributing to failure | MODERATE |
| R13 | Needs Support Services | has_difficulty AND at_risk | Non-academic factors are affecting performance | MODERATE |
| R14 | Early Decline | performance_trend = declining AND current_grade < 2.75 | Still passing but slipping | LOW |
| R15 | Positive Recovery | performance_trend = improving AND current_grade ≥ 2.75 | Student is responding to effort | INFO |
| R16 | Hidden Disengagement | current_grade ≤ 2.25 AND absence_rate ≥ 10% | Good grades but disengaging | MODERATE |
| R17 | Graduation Delay Risk | year_level ≥ 4 AND (failing_subjects ≥ 1 OR inc_count ≥ 1) | Graduation may be delayed | HIGH |
| R18 | Mandatory Consultation | NOT attended_consultation AND (current_grade > 3.00 OR failing_subjects ≥ 2 OR absence_rate ≥ 20%) | Serious risk with no consultation yet | HIGH |
| R19 | Excellent Standing | current_grade ≤ 1.75 AND absence_rate < 10% AND missing_requirements = 0 AND failing_subjects = 0 AND inc_count = 0 | Excellent standing | NONE |
| R20 | Good Standing | ELSE: no rule with severity ≥ LOW fired AND R19 did not fire | No intervention needed | NONE |

**Severity and status mapping:** CRITICAL → Immediate Intervention Required; HIGH → High Risk; MODERATE → Needs Monitoring; LOW → Low Risk; INFO or NONE → Good Standing.

The rule metadata is stored in `engine/knowledge_base.py`, while the actual decision logic is implemented as explicit conditionals in `engine/inference.py`. The Knowledge Base page (`/rules`) displays the same rule information through the `/api/rules` endpoint, allowing users to inspect the system's knowledge without reading the source code.

---

## 9. System Screenshots

The following screenshots are required for the final documentation. Each placeholder should be replaced with a clean screenshot captured at a consistent browser size and zoom level.

> **[PLACEHOLDER – Figure 3]** Insert `docs/images/fig03_form_empty.png`.
>
> *Caption:* **Figure 3.** The empty AcadAssist assessment form, showing the five input sections, sample-case loader, Evaluate button, and Reset form button.

> **[PLACEHOLDER – Figure 4]** Insert `docs/images/fig04_form_filled.png`.
>
> *Caption:* **Figure 4.** The assessment form populated with the TC03 excessive-absences sample case, including the live absence-rate indicator.

> **[PLACEHOLDER – Figure 5]** Insert `docs/images/fig05_results_critical.png`.
>
> *Caption:* **Figure 5.** Assessment results for the critical TC03 case, showing the Immediate Intervention Required status, action plan, triggered rules, and result actions.

> **[PLACEHOLDER – Figure 6]** Insert `docs/images/fig06_results_good_standing.png`.
>
> *Caption:* **Figure 6.** Assessment results for a good-standing case, showing the Good Standing status and the rule responsible for the result.

> **[PLACEHOLDER – Figure 7]** Insert `docs/images/fig07_explanation_why_not.png`.
>
> *Caption:* **Figure 7.** The explanation facility, showing the reasoning trace and the expanded why-not section that explains why the remaining rules did not fire.

> **[PLACEHOLDER – Figure 8]** Insert `docs/images/fig08_knowledge_base.png`.
>
> *Caption:* **Figure 8.** The Knowledge Base page, showing rule cards, severity legend, category and severity filters, and the rule search field.

> **[PLACEHOLDER – Figure 9]** Insert `docs/images/fig09_history.png`.
>
> *Caption:* **Figure 9.** The Assessment History page, showing saved assessments in newest-first order with status badges, fired rule IDs, and View and Delete actions.

> **[PLACEHOLDER – Figure 10]** Insert `docs/images/fig10_validation_error.png`.
>
> *Caption:* **Figure 10.** Client-side validation feedback for an invalid current grade, shown beside the field without submitting the assessment.

---

## 10. Test Cases and Results

The QA phase used the test cases in `docs/test_cases.md`. The automated runner in `scripts/run_test_cases.py` sends every scenario, boundary, and validation case through `POST /api/assess` using an isolated temporary SQLite database. It compares the actual fired rules and status with the expected values, verifies the exact HTTP 400 error messages for invalid input, and confirms that invalid requests are not saved to history.

**Automated API test run:** 24 cases executed; **24 passed, 0 failed**.

**pytest summary:** **244 passed** with `.\venv\Scripts\python.exe -m pytest -q`.

The six UI cases were exercised in a scripted headless browser against the running Flask application and all passed. They should still be confirmed manually using the checklist in `docs/test_cases.md`, Section 5.

| Test ID | Scenario | Input Summary | Expected Fired Rules | Expected Status | Actual Fired Rules | Actual Status | Result (Pass/Fail) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| TC01 | Excellent standing | current_grade=1.50 | R19 | Good Standing | R19 | Good Standing | Pass |
| TC02 | Good standing, default rule | Baseline (no changes) | R20 | Good Standing | R20 | Good Standing | Pass |
| TC03 | Excessive absences | absences_hours=12 — 12 of 54 hrs absent (22.22%) | R01, R16, R18 | Immediate Intervention Required | R01, R16, R18 | Immediate Intervention Required | Pass |
| TC04 | Failing with backlog | current_grade=3.50, missing_requirements=4, failing_subjects=1, absences_hours=2, study_hours_week=3 — 2 of 54 hrs absent (3.70%) | R03, R11, R18 | High Risk | R03, R11, R18 | High Risk | Pass |
| TC05 | Probation risk | current_grade=3.25, previous_gwa=2.80, failing_subjects=2, missing_requirements=1, units_enrolled=24, attended_consultation=true | R04, R06, R07, R12 | Immediate Intervention Required | R04, R06, R07, R12 | Immediate Intervention Required | Pass |
| TC06 | Working student | current_grade=2.90, is_working=true, work_hours_week=25, study_hours_week=4, has_difficulty=true, performance_trend="improving", absences_hours=3 — 3 of 54 hrs absent (5.56%) | R05, R10, R11, R13, R15 | Needs Monitoring | R05, R10, R11, R13, R15 | Needs Monitoring | Pass |
| TC07 | Graduating with INC | year_level=4, current_grade=2.25, inc_count=1 | R08, R17 | High Risk | R08, R17 | High Risk | Pass |
| TC08 | Early decline | current_grade=2.25, missing_requirements=2, performance_trend="declining" | R09, R14 | Low Risk | R09, R14 | Low Risk | Pass |
| TC09 | Hidden disengagement | current_grade=1.75, absences_hours=7 — 7 of 54 hrs absent (12.96%) | R02, R16 | Needs Monitoring | R02, R16 | Needs Monitoring | Pass |
| TC10 | Invalid input: grade above 5.00 | current_grade=6.00 — HTTP 400 expected, nothing saved | None (HTTP 400) | Error: Current grade must be between 1.00 and 5.00. | None (HTTP 400) | Error: Current grade must be between 1.00 and 5.00. | Pass |
| BC01 | Absence rate exactly 10% (lower warning threshold, inclusive) | absences_hours=6, total_class_hours=60 — absence rate 10.00% | R02, R16 | Needs Monitoring | R02, R16 | Needs Monitoring | Pass |
| BC02 | Absence rate exactly 20% (critical threshold, inclusive; R01 wins over R02) | absences_hours=12, total_class_hours=60 — absence rate 20.00% | R01, R16, R18 | Immediate Intervention Required | R01, R16, R18 | Immediate Intervention Required | Pass |
| BC03 | Grade exactly 2.75 (lower borderline threshold, inclusive) | current_grade=2.75 | R05 | Needs Monitoring | R05 | Needs Monitoring | Pass |
| BC04 | Grade exactly 3.00 (highest passing grade, still borderline not failing) | current_grade=3.00 | R05 | Needs Monitoring | R05 | Needs Monitoring | Pass |
| BC05 | Grade exactly 3.01 (just above passing, starts failing rules) | current_grade=3.01 | R04, R18 | High Risk | R04, R18 | High Risk | Pass |
| BC06 | Units exactly 24 (overload threshold, inclusive) | units_enrolled=24, failing_subjects=1 — failing subject added so R12 condition is exercised | R12 | Needs Monitoring | R12 | Needs Monitoring | Pass |
| BC07 | Work hours exactly 20 (heavy-workload threshold, inclusive) | is_working=true, work_hours_week=20, current_grade=2.90 | R05, R10 | Needs Monitoring | R05, R10 | Needs Monitoring | Pass |
| BC08 | Study hours exactly 5 (R11 requires strictly fewer than 5) | study_hours_week=5, current_grade=2.90 | R05 | Needs Monitoring | R05 | Needs Monitoring | Pass |
| VAL01 | Grade above valid range | current_grade=6.00 | None (HTTP 400) | Error: Current grade must be between 1.00 and 5.00. | None (HTTP 400) | Error: Current grade must be between 1.00 and 5.00. | Pass |
| VAL02 | Negative absences | absences_hours=-1 | None (HTTP 400) | Error: Absences hours must be at least 0. | None (HTTP 400) | Error: Absences hours must be at least 0. | Pass |
| VAL03 | Absences exceed total class hours | absences_hours=60, total_class_hours=54 | None (HTTP 400) | Error: Absences hours cannot exceed total class hours. | None (HTTP 400) | Error: Absences hours cannot exceed total class hours. | Pass |
| VAL04 | Missing year level | year_level=<missing> — field omitted from JSON | None (HTTP 400) | Error: Year level is required. | None (HTTP 400) | Error: Year level is required. | Pass |
| VAL05 | Letters in a decimal number field | current_grade="abc" | None (HTTP 400) | Error: Current grade must be a number between 1.00 and 5.00. | None (HTTP 400) | Error: Current grade must be a number between 1.00 and 5.00. | Pass |
| VAL06 | Letters in a whole-number field | missing_requirements="two" | None (HTTP 400) | Error: Missing requirements must be a whole number between 0 and 20. | None (HTTP 400) | Error: Missing requirements must be a whole number between 0 and 20. | Pass |
| UI01 | Load sample case | On Assess page, choose TC03 – Excessive absences (expected: R01, R16, R18) from "Load sample case" | N/A — form fill only, no API call yet | Form fills TC03 values (year 2, absences 12, total 54, grade 2.00, other baseline); live absence rate shows 22.22%; sample dropdown returns to placeholder | N/A | TC03 form populated correctly, live absence rate showed 22.22%, dropdown reset to placeholder | Pass |
| UI02 | Reset form / New assessment | Populate TC03, then click Reset form; also evaluate a case and click the New assessment result button | N/A | All fields cleared to blank/default placeholders, absence rate shows dash, sample dropdown reset, alerts and results hidden | N/A | Reset form and New assessment both cleared fields, alerts, and results and restored initial state | Pass |
| UI03 | Print results | Evaluate TC03, then click Print / Save as PDF (or press Ctrl+P) | N/A — prints displayed TC03 result | Print preview shows results (status banner, action plan, triggered rules, facts) only; closed "Why weren't other rules triggered?" details expand for print and close again afterwards | N/A | Print media showed results only; closed why-not details opened on beforeprint and restored closed on afterprint | Pass |
| UI04 | View saved assessment from history | Save TC03 (plus TC01 and TC06), open History, click View on TC03; also open the saved detail URL with #assessment-id | R01, R16, R18 — TC03 detail; row lists saved rule IDs | History lists rows newest first with date/time, student, status badge and label, fired rule chips, View and Delete; View renders the same results layout as Assess with Print / Save as PDF and New assessment only (no View in history); detail survives reload/deep link | R01, R16, R18 — TC03 detail | History rows newest first with all fields; View rendered shared results layout with why-not and facts; deep link reopened the saved detail | Pass |
| UI05 | Delete history and Clear all history | On History page delete one row (cancel, then confirm); click Clear all history (cancel, then confirm) | N/A | Each delete asks for confirmation; Cancel keeps everything; confirmed single delete removes row and shows success feedback naming it; confirmed Clear all empties history and shows exact empty state "No assessments yet. Run your first evaluation on the Assess page." with Clear all disabled | N/A | Confirm/cancel kept rows; confirmed delete removed row and showed success; Clear all cancel kept rows; confirmed Clear all emptied history, showed exact empty state, disabled Clear all | Pass |
| UI06 | Knowledge Base filter and search | Open Knowledge Base; view all rules; filter Category and Severity; search; clear filters; try a no-match search | N/A — displays rules R01–R20 | All 20 Appendix A rules load from /api/rules with exact IF, THEN, severity, and recommendations; category, severity, and search filters narrow results and show an empty state when nothing matches; Clear filters restores all 20 | N/A | 20 rule cards loaded with exact Appendix A text; category/severity/search filters worked, no-match empty state shown, Clear filters restored 20 cards | Pass |

**Interpretation.** The Appendix B scenarios verify the expected rule combinations and statuses for representative cases. The boundary cases verify inclusive and exclusive threshold behavior, including absence rates of exactly 10% and 20%, grades of exactly 2.75, 3.00, and 3.01, exactly 24 units, exactly 20 work hours, and exactly 5 study hours. The validation cases verify that invalid grades, negative absences, absences exceeding total class hours, missing year levels, and non-numeric values are rejected with the required messages and are not saved. The UI cases verify sample loading, form reset, printing, saved-result viewing, deletion behavior, and Knowledge Base filtering and search.

---

## 11. Individual Contributions

| Member | Name / Student ID | Assigned Role | Specific Contributions | Percentage |
| --- | --- | --- | --- | --- |
| Member 1 | [Full Name] / [Student ID] | Knowledge Base and Rule Engine Lead | [PLACEHOLDER: describe specific rule, engine, and testing contributions] | [TBD] |
| Member 2 | [Full Name] / [Student ID] | Explanation Facility, API, Database, and Testing Lead | [PLACEHOLDER: describe specific explanation facility, Flask, SQLite, validation wrapper, and pytest contributions] | [TBD] |
| Member 3 | [Full Name] / [Student ID] | Frontend and User Interface Lead | [PLACEHOLDER: describe specific HTML, CSS, JavaScript, accessibility, and print contributions] | [TBD] |
| Member 4 | [Full Name] / [Student ID] | QA, Flowcharts, and Documentation Lead | [PLACEHOLDER: describe specific test-case, flowchart, QA, and documentation contributions] | [TBD] |
| **Total** | | | | **100%** |

**Note:** Every member should review the rule engine and be prepared to explain the complete system during the defense. Percentages and specific contributions must be agreed upon by the group.

---

## 12. References

References follow APA 7th edition. Apply hanging indents in the final formatted document. The student handbook entry is intentionally marked for verification because the exact title, edition, and section must match the institution's current policy.

- Arnold, K. E., & Pistilli, M. D. (2012). Course Signals at Purdue: Using learning analytics to increase student success. In *Proceedings of the 2nd International Conference on Learning Analytics and Knowledge* (pp. 267–270). Association for Computing Machinery. https://doi.org/10.1145/2330601.2330666
- Giarratano, J. C., & Riley, G. D. (2005). *Expert systems: Principles and programming* (4th ed.). Thomson Course Technology.
- Hayes-Roth, F., Waterman, D. A., & Lenat, D. B. (Eds.). (1983). *Building expert systems*. Addison-Wesley.
- Jackson, P. (1999). *Introduction to expert systems* (3rd ed.). Addison-Wesley.
- Kuh, G. D., Kinzie, J., Schuh, J. H., & Whitt, E. J. (2010). *Student success in college: Creating conditions that matter*. Jossey-Bass.
- Russell, S. J., & Norvig, P. (2021). *Artificial intelligence: A modern approach* (4th ed.). Pearson.
- Tinto, V. (1993). *Leaving college: Rethinking the causes and cures of student attrition* (2nd ed.). University of Chicago Press.
- [University Name]. (n.d.). *[Official student handbook title]*. [University office or department]. **[VERIFY exact title, edition/year, and URL before submission.]**
