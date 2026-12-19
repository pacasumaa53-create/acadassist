# AcadAssist – System Flowcharts

This document contains the two Mermaid flowcharts for AcadAssist, followed by
their plain-text step-by-step versions for the project documentation.

**How to export PNGs:** Copy one `mermaid` code block at a time into
<https://mermaid.live>, wait for the diagram to render, then use
**Actions → PNG** to download the image. The diagrams use rounded stadium
shapes for Start/End, diamonds for decisions, parallelograms for
input/output, and rectangles for processes.

---

## 1. System Flowchart (High Level)

```mermaid
flowchart TD
    Start(["Start"]) --> Open[/"Open Assess page"/]
    Open --> Enter[/"Enter student facts"/]
    Enter --> ClientValid{"Client-side<br/>validation OK?"}
    ClientValid -->|No| ClientErrors["Show field errors"]
    ClientErrors --> Enter
    ClientValid -->|Yes| Submit["Submit to POST /api/assess"]
    Submit --> ServerValid{"Server<br/>validation OK?"}
    ServerValid -->|No| ServerErrors[/"Return errors and show alert"/]
    ServerErrors --> Enter
    ServerValid -->|Yes| Derived["Compute absence_rate<br/>and at_risk"]
    Derived --> Evaluate["Evaluate rules R01-R20"]
    Evaluate --> AnyLow{"Any fired rule<br/>severity ≥ LOW<br/>or R19 fired?"}
    AnyLow -->|No| Default["Fire R20<br/>Good Standing default"]
    AnyLow -->|Yes| Highest["Determine highest severity"]
    Default --> Highest
    Highest --> Status["Overall status"]
    Status --> Explain["Build explanation"]
    Explain --> Save["Save to history database"]
    Save --> Display[/"Display status, action plan,<br/>triggered rules, why-not"/]
    Display --> Action{"User action?"}
    Action -->|"Print / Save as PDF"| Print["Print results"]
    Action -->|"New assessment"| Reset["Reset form"]
    Action -->|"View history"| History[/"Open History page"/]
    Print --> Done(["End"])
    Reset --> Done
    History --> Done
```

### Plain-text version – System Flowchart

1. **Start.**
2. **User opens the Assess page.**
3. **User enters student facts** (student info, attendance, grades, workload,
   support, and progress).
4. **Client-side validation runs.**
   - **Invalid?** Show field errors and loop back to step 3.
   - **Valid?** Continue to step 5.
5. **Submit the facts to the server** (`POST /api/assess`).
6. **Server-side validation runs.**
   - **Invalid?** Return HTTP 400 error messages (shown in the alert box) and
     loop back to step 3 so the user can correct the input.
   - **Valid?** Continue to step 7.
7. **Compute derived facts:** `absence_rate = round(absences_hours /
   total_class_hours × 100, 2)` and `at_risk = current_grade >= 2.75 OR
   failing_subjects >= 1 OR absence_rate >= 10%`.
8. **Evaluate rules R01–R20** using the IF-THEN knowledge base.
9. **Check whether any fired rule has severity LOW or higher, or whether R19
   fired.**
   - **No:** Fire the R20 Good Standing default rule (severity NONE).
   - **Yes:** Keep the fired rules; R20 does not fire.
10. **Determine the highest severity** among the fired rules.
11. **Determine the overall status** from that severity: CRITICAL →
    Immediate Intervention Required; HIGH → High Risk; MODERATE → Needs
    Monitoring; LOW → Low Risk; INFO or NONE → Good Standing.
12. **Build the explanation** (summary, reasoning trace, why-not reasons, and
    de-duplicated recommendation plan).
13. **Save the assessment to the SQLite history database.**
14. **Display the results:** overall status, action plan, triggered rules,
    why-not section, and facts used.
15. **User chooses an action:**
    - **Print / Save as PDF:** print the results, then go to step 16.
    - **New assessment:** reset the form and start a new assessment, then go
      to step 16.
    - **View history:** open the History page, then go to step 16.
16. **End.**

---

## 2. Rule Evaluation Flowchart (Detailed)

```mermaid
flowchart TD
    Start(["Start rule evaluation"]) --> Load[/"Read validated facts and absence_rate"/]
    Load --> R01{"absence_rate ≥ 20%?"}
    R01 -->|Yes| Fire01["Fire R01: Excessive Absences (CRITICAL)"]
    R01 -->|No| R02{"absence_rate ≥ 10%?"}
    R02 -->|Yes| Fire02["Fire R02: Attendance Warning (MODERATE)"]
    R02 -->|No| NoAtt["R01 and R02 do not fire"]
    Fire01 --> Grade1{"current_grade > 3.00?"}
    Fire02 --> Grade1
    NoAtt --> Grade1
    Grade1 -->|Yes| Missing{"missing_requirements ≥ 3?"}
    Missing -->|Yes| Fire03["Fire R03: Failing with Backlog (HIGH)"]
    Missing -->|No| Fire04["Fire R04: Failing Grade (HIGH)"]
    Grade1 -->|No| Border{"2.75 ≤ current_grade ≤ 3.00?"}
    Border -->|Yes| Fire05["Fire R05: Borderline Passing (MODERATE)"]
    Border -->|No| NoGrade["R03-R05 do not fire"]
    Fire03 --> R06{"failing_subjects ≥ 2?"}
    Fire04 --> R06
    Fire05 --> R06
    NoGrade --> R06
    R06 -->|Yes| Fire06["Fire R06: Multiple Failing Subjects (HIGH)"]
    R06 -->|No| R07{"previous_gwa given AND<br/>previous_gwa > 2.50 AND<br/>failing_subjects ≥ 1?"}
    Fire06 --> R07
    R07 -->|Yes| Fire07["Fire R07: Probation Risk (CRITICAL)"]
    R07 -->|No| R08{"inc_count ≥ 1?"}
    Fire07 --> R08
    R08 -->|Yes| Fire08["Fire R08: Incomplete Grades (MODERATE)"]
    R08 -->|No| R09{"1 ≤ missing_requirements < 3<br/>AND current_grade ≤ 3.00?"}
    Fire08 --> R09
    R09 -->|Yes| Fire09["Fire R09: Pending Requirements (LOW)"]
    R09 -->|No| R10{"is_working AND<br/>work_hours_week ≥ 20 AND<br/>current_grade ≥ 2.75?"}
    Fire09 --> R10
    R10 -->|Yes| Fire10["Fire R10: Work-Study Conflict (MODERATE)"]
    R10 -->|No| R11{"study_hours_week < 5 AND<br/>current_grade ≥ 2.75?"}
    Fire10 --> R11
    R11 -->|Yes| Fire11["Fire R11: Insufficient Study Time (MODERATE)"]
    R11 -->|No| R12{"units_enrolled ≥ 24 AND<br/>failing_subjects ≥ 1?"}
    Fire11 --> R12
    R12 -->|Yes| Fire12["Fire R12: Academic Overload (MODERATE)"]
    R12 -->|No| R13{"has_difficulty AND at_risk?"}
    Fire12 --> R13
    R13 -->|Yes| Fire13["Fire R13: Needs Support Services (MODERATE)"]
    R13 -->|No| R14{"trend = declining AND<br/>current_grade < 2.75?"}
    Fire13 --> R14
    R14 -->|Yes| Fire14["Fire R14: Early Decline (LOW)"]
    R14 -->|No| R15{"trend = improving AND<br/>current_grade ≥ 2.75?"}
    Fire14 --> R15
    R15 -->|Yes| Fire15["Fire R15: Positive Recovery (INFO)"]
    R15 -->|No| R16{"current_grade ≤ 2.25 AND<br/>absence_rate ≥ 10%?"}
    Fire15 --> R16
    R16 -->|Yes| Fire16["Fire R16: Hidden Disengagement (MODERATE)"]
    R16 -->|No| R17{"year_level ≥ 4 AND<br/>(failing_subjects ≥ 1 OR inc_count ≥ 1)?"}
    Fire16 --> R17
    R17 -->|Yes| Fire17["Fire R17: Graduation Delay Risk (HIGH)"]
    R17 -->|No| R18{"NOT attended_consultation AND<br/>(current_grade > 3.00 OR<br/>failing_subjects ≥ 2 OR absence_rate ≥ 20%)?"}
    Fire17 --> R18
    R18 -->|Yes| Fire18["Fire R18: Mandatory Consultation (HIGH)"]
    R18 -->|No| R19{"current_grade ≤ 1.75 AND<br/>absence_rate < 10% AND<br/>missing_requirements = 0 AND<br/>failing_subjects = 0 AND inc_count = 0?"}
    Fire18 --> R19
    R19 -->|Yes| Fire19["Fire R19: Excellent Standing (NONE)"]
    R19 -->|No| R20Check{"Any fired rule<br/>severity ≥ LOW OR R19 fired?"}
    Fire19 --> R20Check
    R20Check -->|No| Fire20["Fire R20: Good Standing default (NONE)"]
    R20Check -->|Yes| Skip20["Do not fire R20"]
    Fire20 --> Overall["Compute overall severity and status<br/>from highest fired severity"]
    Skip20 --> Overall
    Overall --> Return[/"Return fired rules, status, and explanation"/]
    Return --> Done(["End"])
```

### Plain-text version – Rule Evaluation Flowchart

1. **Start rule evaluation.** Read the validated facts, including the derived
   `absence_rate` and `at_risk` values.
2. **Attendance chain (mutually exclusive: R01, else R02).**
   - If `absence_rate ≥ 20%`: fire **R01 – Excessive Absences (CRITICAL)**;
     do not evaluate R02.
   - Else if `absence_rate ≥ 10%`: fire **R02 – Attendance Warning
     (MODERATE)**.
   - Else: neither R01 nor R02 fires.
3. **Grade chain (mutually exclusive: R03, else R04, else R05).**
   - If `current_grade > 3.00`:
     - If `missing_requirements ≥ 3`: fire **R03 – Failing with Backlog
       (HIGH)**.
     - Else: fire **R04 – Failing Grade (HIGH)**.
   - Else if `2.75 ≤ current_grade ≤ 3.00`: fire **R05 – Borderline Passing
     (MODERATE)**.
   - Else: none of R03–R05 fires.
4. **Independent rules R06–R19 (each is a separate IF; several may fire).**
   - **R06:** If `failing_subjects ≥ 2`, fire Multiple Failing Subjects
     (HIGH).
   - **R07:** If `previous_gwa` is given AND `previous_gwa > 2.50` AND
     `failing_subjects ≥ 1`, fire Probation Risk (CRITICAL).
   - **R08:** If `inc_count ≥ 1`, fire Incomplete Grades (MODERATE).
   - **R09:** If `1 ≤ missing_requirements < 3` AND `current_grade ≤ 3.00`,
     fire Pending Requirements (LOW).
   - **R10:** If `is_working` AND `work_hours_week ≥ 20` AND
     `current_grade ≥ 2.75`, fire Work–Study Conflict (MODERATE).
   - **R11:** If `study_hours_week < 5` AND `current_grade ≥ 2.75`, fire
     Insufficient Study Time (MODERATE).
   - **R12:** If `units_enrolled ≥ 24` AND `failing_subjects ≥ 1`, fire
     Academic Overload (MODERATE).
   - **R13:** If `has_difficulty` AND `at_risk`, fire Needs Support Services
     (MODERATE).
   - **R14:** If `performance_trend = declining` AND `current_grade < 2.75`,
     fire Early Decline (LOW).
   - **R15:** If `performance_trend = improving` AND `current_grade ≥ 2.75`,
     fire Positive Recovery (INFO).
   - **R16:** If `current_grade ≤ 2.25` AND `absence_rate ≥ 10%`, fire Hidden
     Disengagement (MODERATE).
   - **R17:** If `year_level ≥ 4` AND (`failing_subjects ≥ 1` OR
     `inc_count ≥ 1`), fire Graduation Delay Risk (HIGH).
   - **R18:** If NOT `attended_consultation` AND (`current_grade > 3.00` OR
     `failing_subjects ≥ 2` OR `absence_rate ≥ 20%`), fire Mandatory
     Consultation (HIGH).
   - **R19:** If `current_grade ≤ 1.75` AND `absence_rate < 10%` AND
     `missing_requirements = 0` AND `failing_subjects = 0` AND
     `inc_count = 0`, fire Excellent Standing (NONE).
5. **R20 default rule at the end.**
   - If no fired rule has severity LOW or higher AND R19 did not fire: fire
     **R20 – Good Standing (NONE)**.
   - Otherwise: do not fire R20.
6. **Compute overall severity and status** from the highest severity among all
   fired rules.
7. **Return** the fired rules, overall status, and explanation; **End**.
