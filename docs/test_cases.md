# AcadAssist – Test Cases and Results

**System:** AcadAssist – Student Academic Performance Intervention System  
**Test phase:** Prompt 15 – End-to-end QA test run  
**Date executed:** 18 December 2026  
**Environment:** Windows, Python 3.12.10 (virtual environment), Flask 3.1.0, SQLite via `sqlite3`, Microsoft Edge 159

The automated cases below are executed through `POST /api/assess` by
`scripts/run_test_cases.py`. The script reads this file, runs every `TC`, `BC`,
and `VAL` row against an isolated temporary SQLite database using the Flask
test client, overwrites the **Actual Fired Rules**, **Actual Status**, and
**Result (Pass/Fail)** columns, and prints a Pass/Fail report.

```powershell
.\venv\Scripts\python.exe scripts\run_test_cases.py
```

**Appendix B baseline:** year level 2, 0 of 54 class hours absent, current
grade 2.00, 0 failing subjects, 0 missing requirements, 0 INC grades, previous
GWA 2.00, 21 units enrolled, 10 study hours per week, not working (0 work hours
per week), no personal/health/financial difficulty, no consultation attended
yet, stable performance trend. Each scenario changes only the fields listed in
its **Input Summary**.

The `UI` cases were exercised against the running Flask application in
headless Microsoft Edge (scripted browser checks). A teammate should re-run
them by hand using the checklist in Section 5.

---

## 1. Appendix B Scenario Cases (TC01–TC10)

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

---

## 2. Boundary Cases (BC01–BC08)

Each row starts from the Appendix B baseline and changes only the fields shown.
`absence_rate` is derived by the server as
`round(absences_hours / total_class_hours * 100, 2)`.

| Test ID | Scenario | Input Summary | Expected Fired Rules | Expected Status | Actual Fired Rules | Actual Status | Result (Pass/Fail) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| BC01 | Absence rate exactly 10% (lower warning threshold, inclusive) | absences_hours=6, total_class_hours=60 — absence rate 10.00% | R02, R16 | Needs Monitoring | R02, R16 | Needs Monitoring | Pass |
| BC02 | Absence rate exactly 20% (critical threshold, inclusive; R01 wins over R02) | absences_hours=12, total_class_hours=60 — absence rate 20.00% | R01, R16, R18 | Immediate Intervention Required | R01, R16, R18 | Immediate Intervention Required | Pass |
| BC03 | Grade exactly 2.75 (lower borderline threshold, inclusive) | current_grade=2.75 | R05 | Needs Monitoring | R05 | Needs Monitoring | Pass |
| BC04 | Grade exactly 3.00 (highest passing grade, still borderline not failing) | current_grade=3.00 | R05 | Needs Monitoring | R05 | Needs Monitoring | Pass |
| BC05 | Grade exactly 3.01 (just above passing, starts failing rules) | current_grade=3.01 | R04, R18 | High Risk | R04, R18 | High Risk | Pass |
| BC06 | Units exactly 24 (overload threshold, inclusive) | units_enrolled=24, failing_subjects=1 — failing subject added so R12 condition is exercised | R12 | Needs Monitoring | R12 | Needs Monitoring | Pass |
| BC07 | Work hours exactly 20 (heavy-workload threshold, inclusive) | is_working=true, work_hours_week=20, current_grade=2.90 | R05, R10 | Needs Monitoring | R05, R10 | Needs Monitoring | Pass |
| BC08 | Study hours exactly 5 (R11 requires strictly fewer than 5) | study_hours_week=5, current_grade=2.90 | R05 | Needs Monitoring | R05 | Needs Monitoring | Pass |

---

## 3. Input Validation Cases (VAL01–VAL06)

All validation cases start from the baseline and send one invalid value. The
API must answer HTTP 400 with the exact JSON body
`{"errors": ["<message>"]}`, return no `result` or `assessment_id`, and save
nothing to history. The **Actual Fired Rules** column is recorded as
`None (HTTP 400)` when the request is rejected.

| Test ID | Scenario | Input Summary | Expected Fired Rules | Expected Status | Actual Fired Rules | Actual Status | Result (Pass/Fail) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| VAL01 | Grade above valid range | current_grade=6.00 | None (HTTP 400) | Error: Current grade must be between 1.00 and 5.00. | None (HTTP 400) | Error: Current grade must be between 1.00 and 5.00. | Pass |
| VAL02 | Negative absences | absences_hours=-1 | None (HTTP 400) | Error: Absences hours must be at least 0. | None (HTTP 400) | Error: Absences hours must be at least 0. | Pass |
| VAL03 | Absences exceed total class hours | absences_hours=60, total_class_hours=54 | None (HTTP 400) | Error: Absences hours cannot exceed total class hours. | None (HTTP 400) | Error: Absences hours cannot exceed total class hours. | Pass |
| VAL04 | Missing year level | year_level=<missing> — field omitted from JSON | None (HTTP 400) | Error: Year level is required. | None (HTTP 400) | Error: Year level is required. | Pass |
| VAL05 | Letters in a decimal number field | current_grade="abc" | None (HTTP 400) | Error: Current grade must be a number between 1.00 and 5.00. | None (HTTP 400) | Error: Current grade must be a number between 1.00 and 5.00. | Pass |
| VAL06 | Letters in a whole-number field | missing_requirements="two" | None (HTTP 400) | Error: Missing requirements must be a whole number between 0 and 20. | None (HTTP 400) | Error: Missing requirements must be a whole number between 0 and 20. | Pass |

---

## 4. UI Cases (UI01–UI06)

These cases exercise the browser interface and are verified manually with the
checklist in Section 5. The outcomes below were observed in headless Edge
against the running Flask app and should be confirmed by hand.

| Test ID | Scenario | Input Summary | Expected Fired Rules | Expected Status | Actual Fired Rules | Actual Status | Result (Pass/Fail) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| UI01 | Load sample case | On Assess page, choose TC03 – Excessive absences (expected: R01, R16, R18) from "Load sample case" | N/A — form fill only, no API call yet | Form fills TC03 values (year 2, absences 12, total 54, grade 2.00, other baseline); live absence rate shows 22.22%; sample dropdown returns to placeholder | N/A | TC03 form populated correctly, live absence rate showed 22.22%, dropdown reset to placeholder | Pass |
| UI02 | Reset form / New assessment | Populate TC03, then click Reset form; also evaluate a case and click the New assessment result button | N/A | All fields cleared to blank/default placeholders, absence rate shows dash, sample dropdown reset, alerts and results hidden | N/A | Reset form and New assessment both cleared fields, alerts, and results and restored initial state | Pass |
| UI03 | Print results | Evaluate TC03, then click Print / Save as PDF (or press Ctrl+P) | N/A — prints displayed TC03 result | Print preview shows results (status banner, action plan, triggered rules, facts) only; closed "Why weren't other rules triggered?" details expand for print and close again afterwards | N/A | Print media showed results only; closed why-not details opened on beforeprint and restored closed on afterprint | Pass |
| UI04 | View saved assessment from history | Save TC03 (plus TC01 and TC06), open History, click View on TC03; also open the saved detail URL with #assessment-id | R01, R16, R18 — TC03 detail; row lists saved rule IDs | History lists rows newest first with date/time, student, status badge and label, fired rule chips, View and Delete; View renders the same results layout as Assess with Print / Save as PDF and New assessment only (no View in history); detail survives reload/deep link | R01, R16, R18 — TC03 detail | History rows newest first with all fields; View rendered shared results layout with why-not and facts; deep link reopened the saved detail | Pass |
| UI05 | Delete history and Clear all history | On History page delete one row (cancel, then confirm); click Clear all history (cancel, then confirm) | N/A | Each delete asks for confirmation; Cancel keeps everything; confirmed single delete removes row and shows success feedback naming it; confirmed Clear all empties history and shows exact empty state "No assessments yet. Run your first evaluation on the Assess page." with Clear all disabled | N/A | Confirm/cancel kept rows; confirmed delete removed row and showed success; Clear all cancel kept rows; confirmed Clear all emptied history, showed exact empty state, disabled Clear all | Pass |
| UI06 | Knowledge Base filter and search | Open Knowledge Base; view all rules; filter Category and Severity; search; clear filters; try a no-match search | N/A — displays rules R01–R20 | All 20 Appendix A rules load from /api/rules with exact IF, THEN, severity, and recommendations; category, severity, and search filters narrow results and show an empty state when nothing matches; Clear filters restores all 20 | N/A | 20 rule cards loaded with exact Appendix A text; category/severity/search filters worked, no-match empty state shown, Clear filters restored 20 cards | Pass |

---

## 5. Manual Browser Checklist (for teammate re-run)

Run this checklist by hand in a normal browser window. Tick each box only if
the observed behavior matches the line.

### Setup

- [ ] Activate the virtual environment and start the app: `.\venv\Scripts\Activate.ps1` then `python app.py`.
- [ ] Open `http://127.0.0.1:5000` in the browser and confirm the Assess page loads.
- [ ] Open **History** from the top navigation. If any saved assessments exist, click **Clear all history**, confirm **OK**, and confirm the page shows exactly: `No assessments yet. Run your first evaluation on the Assess page.` and **Clear all history** is disabled.
- [ ] Keep the browser developer console open (F12 → Console) and confirm no red JavaScript errors appear during the rest of this checklist.

### UI01 – Load sample case

- [ ] On the Assess page, open **Load sample case** and confirm there are 10 choices, TC01 through TC10, each with its expected rule hint.
- [ ] Select **TC03 – Excessive absences (expected: R01, R16, R18)**.
- [ ] Confirm the form shows: Year level `2`, Hours absent `12`, Total class hours so far `54`, Current average grade `2.00`, failing subjects `0`, missing requirements `0`, INC grades `0`, Previous GWA `2.00`, Units enrolled `21`, Study hours per week `10`, Currently working unchecked, Difficulty `No`, Consultation `No`, Performance trend `Stable`.
- [ ] Confirm the live absence rate reads `Absence rate: 22.22%` and the sample dropdown itself shows the placeholder **Choose a sample…** again.
- [ ] Type a recognizable name/ID if desired (for example `QA Manual TC03` / `UI-001`) so the History row is easy to identify.

### UI02 – Reset form and New assessment

- [ ] With TC03 fields populated, click **Reset form**.
- [ ] Confirm all inputs are cleared to placeholders/defaults (no student name/ID, Year level shows **Select year level**, numeric fields empty, checkboxes and radios unselected, work-hours field hidden, absence rate shows a dash) and no alerts or results are visible.
- [ ] Load TC03 again, click **Evaluate**, wait for results, then click **New assessment** in the result action buttons.
- [ ] Confirm the form is cleared as above, the results section is hidden, and focus returns to the top of the form/Assess page.

### UI03 – Print results

- [ ] Load TC03, click **Evaluate**, and wait for the results section (status banner, Recommended Action Plan, Triggered Rules, Why weren’t other rules triggered?, Facts Used, and action buttons).
- [ ] Confirm **Why weren’t other rules triggered?** is collapsed (closed) before printing.
- [ ] Click **Print / Save as PDF** (or press Ctrl+P) and inspect the print preview.
- [ ] Confirm the preview shows the assessment results (status, action plan, triggered rules, why-not details, facts) without the form, navigation menu, sample loader, or alerts.
- [ ] Confirm the closed why-not details are expanded in the print preview; cancel the print dialog and confirm the why-not section is collapsed again (and the page still shows the results normally).

### UI04 – View saved assessment from History

- [ ] Save at least two assessments (for example TC03 and TC01). On History confirm the newest saved assessment is listed first.
- [ ] Confirm every row shows: date and time, student name/ID, overall status badge and status label, fired rule IDs, and **View** and **Delete** buttons.
- [ ] Confirm TC03’s row shows badge `CRITICAL`, status `Immediate Intervention Required`, and rule IDs `R01`, `R16`, `R18`.
- [ ] Click **View** on the TC03 row. Confirm it opens **Saved Assessment Detail** below/above the list and reuses the same results layout as the Assess page: status banner, action plan, triggered rules, collapsed why-not details, facts table.
- [ ] Confirm the open detail shows **Print / Save as PDF** and **New assessment** actions, and does **not** show a **View in history** button.
- [ ] Confirm the TC03 row is highlighted while its detail is open.
- [ ] Reload the page (or reopen the address with `#assessment-<id>` from the address bar). Confirm the same saved detail opens automatically.
- [ ] Optionally repeat View on TC01 to confirm `R19` / `Good Standing` and the 19 why-not entries appear.

### UI05 – Delete one assessment and Clear all history

- [ ] Click **Delete** on one history row, then click **Cancel** in the confirmation dialog. Confirm the row is still present and nothing was removed.
- [ ] Click **Delete** again on the same row and click **OK**. Confirm the row disappears, the count updates, and a success message says that saved assessment number was deleted.
- [ ] If the deleted row was open in detail view, confirm the detail view closes.
- [ ] Click **Clear all history**, then click **Cancel**. Confirm all remaining rows stay.
- [ ] Click **Clear all history** again and click **OK**. Confirm all rows disappear, the success message says how many assessments were cleared, **Clear all history** is disabled, and the page shows exactly: `No assessments yet. Run your first evaluation on the Assess page.` with a **Go to the Assess page** button.

### UI06 – Knowledge Base filter and search

- [ ] Open **Knowledge Base** from the navigation and wait for loading to finish.
- [ ] Confirm the count says `Showing 20 of 20 rules`, the 20 cards cover R01–R20, and each card shows ID, name, category, severity, IF, THEN, and recommendation(s).
- [ ] Choose Category **Attendance**. Confirm only attendance rules remain and the count updates (for example, R01 and R02).
- [ ] Also choose Severity **CRITICAL** (with Attendance selected if desired). Confirm only matching rules remain, and **Clear filters** becomes enabled.
- [ ] Click **Clear filters**. Confirm all 20 rules and `Showing 20 of 20 rules` return and search/filters are reset.
- [ ] Type a keyword in **Search rules** (for example `probation`) and confirm only matching rules remain.
- [ ] Type a nonsense keyword (for example `zzzz`) and confirm the empty-state message appears: `No rules match your current search and filters. Try a different keyword or clear the filters.`
- [ ] Click **Clear filters** and confirm all 20 rules return.

### Extra state checks (recommended)

- [ ] **Loading state:** On Assess, click **Evaluate** and confirm the button shows its busy/loading label (`Evaluating…`) and is disabled until the response returns. On History, reload and confirm `Loading saved assessments…` with a spinner appears briefly before the list/empty state. On Knowledge Base, reload and confirm `Loading rules…` appears briefly before the cards.
- [ ] **Error state (offline):** Stop the Flask server (Ctrl+C in its terminal), then click **Evaluate** on a valid filled form. Confirm the alert heading is `Connection problem` and the message is exactly `Cannot reach the server. Make sure the Flask app is running and try again.` and no results are shown.
- [ ] With the server still stopped, reload **History**. Confirm the error alert says `Cannot reach the server. Make sure the Flask app is running and try again.` and offers **Try again**. Confirm **Knowledge Base** shows the same unreachable message with **Try again**.
- [ ] Restart the server (`python app.py`) and click **Try again** on each page. Confirm History and Knowledge Base recover and load normally.
