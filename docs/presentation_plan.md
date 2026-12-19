# AcadAssist Presentation and Live Demo Plan

**Project:** AcadAssist – Student Academic Performance Intervention System
**Course:** ITD 109 – Knowledge-Based Systems, Final Project
**Group:** [Group name] — Member 1 [Full Name], Member 2 [Full Name], Member 3 [Full Name], Member 4 [Full Name]
**Format:** 4 presenters, 10 slides, live browser demo and code walkthrough, 10–15 minutes total, followed by panel Q&A
**Planned speaking time:** **13 minutes 30 seconds** (up to 1 minute 30 seconds of transition/overrun buffer before the 15-minute limit)

This plan matches the ownership split in `README.md` and `docs/documentation.md`, Section 2:

| Code | Member | Role | Presentation responsibilities |
| --- | --- | --- | --- |
| **M1** | [Full Name] | Knowledge Base and Rule Engine Lead | Slides 4–5; `engine/inference.py` code walkthrough in demo step 8 |
| **M2** | [Full Name] | Explanation Facility, API, Database, and Testing Lead | Slides 2, 6, 8 |
| **M3** | [Full Name] | Frontend and User Interface Lead | Slides 3, 7; drives the live browser demo |
| **M4** | [Full Name] | QA, Flowcharts, and Documentation Lead | Slides 1, 9, 10; backup operator and timekeeper |

---

## 1. Run of show at a glance

| Time | Slide | Title | Presenter | Purpose |
| --- | --- | --- | --- | --- |
| 0:00–0:30 | 1 | AcadAssist: Student Academic Performance Intervention System | M4 | Title, team, one-sentence pitch |
| 0:30–1:30 | 2 | The Problem: Academic Risk Is Seen Too Late | M2 | Why early, consistent, explainable intervention matters |
| 1:30–2:30 | 3 | What AcadAssist Set Out to Do | M3 | General and six specific objectives; scope |
| 2:30–4:00 | 4 | How a Rule-Based System Works | M1 | Facts → knowledge base → inference → explanation |
| 4:00–5:30 | 5 | Inside Our Knowledge Base: 20 IF–THEN Rules | M1 | Three sample rules and severity design |
| 5:30–6:45 | 6 | Architecture and System Flow | M2 | Six components, files, and data flow |
| 6:45–10:45 | 7 | Live Demo: From Facts to Explanation | M3 (M1 for code step) | Seven-step browser demo and conditional walkthrough |
| 10:45–12:00 | 8 | Testing and Results | M2 | 244 pytest tests, 24 QA cases, 6 UI checks |
| 12:00–13:00 | 9 | Limitations and Future Work | M4 | Honest scope and next steps |
| 13:00–13:30 | 10 | Thank You — Questions? | M4 | Close and hand over to the panel |

**Member totals:** M1 = 3:00; M2 = 3:30; M3 = 5:00 (including demo); M4 = 2:00. Total = **13:30**.

**Timing rules:** If the group is more than one minute behind by slide 7, shorten slide 2 to 45 seconds and slide 9 to 45 seconds. Do **not** cut demo steps (d) why-not, (e) validation, (f) Knowledge Base, or (g) History, and do not cut the `inference.py` walkthrough. Put a phone timer where M3 and M4 can see it; M4 gives a 5-minute and 2-minute warning card during the demo.

---

## 2. Slide-by-slide outline and talking points

### Slide 1 — AcadAssist: Student Academic Performance Intervention System

- **Presenter:** M4 · **Time:** 0:30
- **On screen:**
  - Project title, subtitle "A transparent rule-based expert system for early academic intervention"
  - ITD 109 – Knowledge-Based Systems, Final Project
  - Group [Group name], [Date]
  - Members and roles: M1 Knowledge Base and Rule Engine · M2 Explanation Facility, API, Database, and Testing · M3 Frontend and User Interface · M4 QA, Flowcharts, and Documentation
  - Footer: `http://127.0.0.1:5000` (local deployment) and "20 rules · no ML · fully explainable"
- **Say:** "Good [morning/afternoon]. We are [Group name], and this is AcadAssist, a rule-based expert system that helps an adviser turn a student's attendance, grades, and workload facts into an early risk assessment, a concrete action plan, and a plain-language explanation of why. I'm [M4 name]; with me are [M1], [M2], and [M3]. Every member will speak, and we will finish with a live demo."
- **Transition:** "Let's start with why this problem matters." (M4 hands to M2.)

### Slide 2 — The Problem: Academic Risk Is Seen Too Late

- **Presenter:** M2 · **Time:** 1:00
- **On screen (four short points, one icon or simple before/after graphic):**
  1. Warning signs are spread across attendance, grades, missing requirements, workload, and personal difficulty.
  2. Advisers have limited time; a manual review may miss combinations of small signals or apply criteria inconsistently.
  3. Students need to know *which* facts caused a warning and *what to do next*, not just a label.
  4. **Question:** How can one student's facts be assessed consistently, transparently, and with recommendations an adviser can defend?
- **Say:** "Academic risk rarely appears as one dramatic event. It usually shows up as a pattern: a few absences, a borderline grade, unsubmitted requirements, too many units, or a declining trend. An adviser may only notice when the student is already failing or applies for probation. Research and practice in student success stress early, timely intervention, and advising is only useful if students understand the evidence. A black-box prediction score is hard to trust or act on—the adviser needs to see the reasoning. So our problem is not 'predict the future'; it is 'evaluate today's facts consistently and explain what to do next'."
- **Transition:** "That leads directly to our objectives." (M2 hands to M3.)

### Slide 3 — What AcadAssist Set Out to Do

- **Presenter:** M3 · **Time:** 1:00
- **On screen:**
  - **General objective:** Design, implement, and evaluate a locally deployed rule-based expert system that assists in early identification of academic risk and formulation of intervention recommendations for a single student.
  - **Six specific objectives mapped to the required components:**

    | Component | Objective | Where it lives |
    | --- | --- | --- |
    | Knowledge Base | Encode 20 explicit IF–THEN rules, severities, thresholds, and recommendations | `engine/knowledge_base.py`, `config.py` |
    | User Input | Collect and validate one student's facts | `templates/index.html`, `engine/validator.py`, `static/js/app.js` |
    | Rule Evaluation Mechanism | Apply plain `if` / `elif` / `else` rules and resolve status | `engine/inference.py` |
    | System Output | Produce status, fired rules, action plan, and saved history | `app.py`, `database/db.py`, results view |
    | Explanation Facility | Explain fired rules, non-fired rules, and recommendations | `engine/explanation.py` |
    | User Interface | Assess, explain, browse rules, history, print, accessible errors | `templates/`, `static/` |

  - **Scope line:** One student at a time · 20 fixed rules · local Flask + SQLite · no login · no ML or generative AI
- **Say:** "Our general objective was to build an early-intervention adviser aid, not a replacement for the adviser. These six objectives map one-to-one to the six required components. Member 1 owns the rule engine, Member 2 the explanation and data layer, I own the interface, and Member 4 owns QA and documentation. We deliberately limited scope to one student and twenty fixed rules so we could make every part correct, testable, and explainable. The system runs locally in a browser with Flask and SQLite; there is no machine learning, no external AI service, and no invisible model."
- **Transition:** "Member 1 will explain the reasoning model underneath it." (M3 hands to M1.)

### Slide 4 — How a Rule-Based System Works

- **Presenter:** M1 · **Time:** 1:30
- **On screen (left-to-right flow and one-line definitions):**
  - **Facts** (attendance, grades, workload, habits) → **Knowledge Base** (IF condition THEN conclusion, with severity and recommendation) → **Inference Mechanism** (match conditions, fire rules, track non-fired rules) → **Output + Explanation** (status, action plan, reasoning trace, why-not)
  - **Plain Python conditions:** one `if` / `elif` / `else` chain per exclusive group; separate `if` statements for independent rules; deterministic and repeatable.
  - **Two kinds of rule flow:**
    - *Mutually exclusive chains:* attendance R01–R02; grades R03–R05. First matching branch wins.
    - *Independent rules:* R06–R19 may co-fire. Overall severity = highest fired severity.
    - *Default:* R20 fires only when no LOW-or-higher rule and R19 did not fire.
  - **Analogy line:** "A checklist with a memory of every item and the reason each item passed or failed."
- **Say:** "A rule-based system separates domain knowledge from the code that applies it. Our facts are the student's attendance, current grade, missing requirements, INC grades, previous GWA, units, study and work hours, difficulty, consultation, and trend. The knowledge base holds twenty IF–THEN rules written as ordinary Python conditionals—no rule-engine library, no model weights. The inference step starts with the facts, checks each rule, records whether it fired and what evidence triggered it, and refuses to guess. For example, R01 and R02 are an `if`/`elif` chain because they describe the same attendance measure at two thresholds; only the first matching branch should fire. R06 is a separate `if` because multiple failing subjects is a different risk and can co-exist with attendance risk. The engine then takes the highest severity among fired rules as the overall status. That is data-driven, forward-chaining-style reasoning, but kept deliberately shallow and auditable: one evaluated snapshot, no hidden steps."
- **Transition:** "Here are three rules from that knowledge base." (M1 advances.)

### Slide 5 — Inside Our Knowledge Base: 20 IF–THEN Rules

- **Presenter:** M1 · **Time:** 1:30
- **On screen:**
  - **Coverage:** 20 rules · 7 categories (Attendance 2, Grades 4, Academic Standing 5, Workload & Habits 3, Support 2, Progress 3, Default 1)
  - **Severity mix:** CRITICAL 2 (R01, R07) · HIGH 5 (R03, R04, R06, R17, R18) · MODERATE 8 · LOW 2 (R09, R14) · INFO 1 (R15) · NONE 2 (R19, R20)
  - **Three sample rules:**

    | ID | Rule | IF (condition) | THEN (conclusion) | Severity |
    | --- | --- | --- | --- | --- |
    | R01 | Excessive Absences | `absence_rate >= 20.0` | Student is at risk of being dropped for excessive absences | CRITICAL |
    | R03 | Failing with Backlog | `current_grade > 3.00` **and** `missing_requirements >= 3` | High risk of failing because of unsubmitted work | HIGH |
    | R20 | Good Standing (default) | No fired rule has severity LOW or higher **and** R19 did not fire | No intervention needed | NONE |

  - Callout: "Every rule also carries a category, evidence templates, and concrete recommended actions. The full searchable list is on the `/rules` page."
- **Say:** "We have twenty rules, above the fifteen-rule minimum. They cover attendance, grades, academic standing, workload and habits, support needs, progress, plus a fallback. Severity is not the same as probability: it tells the adviser how urgently to act. Look at these three rules. R01 encodes a hard attendance threshold: at twenty percent absence or more, the risk is critical—possible dropping. R03 combines a failing average with at least three missing requirements, which points to unsubmitted work rather than lack of ability; its recommendation is a catch-up plan and consultation. R20 is our default Good Standing rule. It is not simply 'nothing matched': it fires only when no LOW-or-higher rule fired and R19 Excellent Standing did not fire, so a strong student still gets a positive rule and positive recommendations. Every rule also has a category, severity, and recommended actions, and the Knowledge Base page lets you search all twenty."
- **Transition:** "Now Member 2 will show how those rules fit into the full system." (M1 hands to M2.)

### Slide 6 — Architecture and System Flow

- **Presenter:** M2 · **Time:** 1:15
- **On screen:**
  - `docs/images/fig01_system_flowchart.png` (Figure 1) on the left/top; optionally a small inset of `fig02_rule_evaluation_flowchart.png` (Figure 2)
  - **Six component map:**

    | Layer | Files | Responsibility |
    | --- | --- | --- |
    | User Interface | `templates/`, `static/css/style.css`, `static/js/app.js` | Form, results, explanation, Knowledge Base, History, print styles |
    | API / Controller | `app.py` | Page routes and JSON endpoints: `/api/assess`, `/api/rules`, `/api/history` |
    | User Input validation | `engine/validator.py` + client mirror in `app.js` | Required fields, ranges, derived `absence_rate` |
    | Knowledge Base | `engine/knowledge_base.py`, `config.py` | 20 rule definitions, thresholds, severity order, status labels |
    | Rule Evaluation | `engine/inference.py` | Conditional rule evaluation, fired/non-fired evidence, overall severity |
    | Explanation + History | `engine/explanation.py`, `database/db.py` | Reasoning trace, why-not, de-duplicated plan; SQLite persistence |

  - **Pipeline strip:** `Browser form → validate_input → evaluate → build_explanation → save_assessment → JSON → results` (invalid input stops before evaluation and saves nothing)
- **Say:** "This is the system flowchart from our documentation. The browser form collects facts and mirrors the server's validation for fast feedback. On a valid submission, JavaScript sends one JSON object to `POST /api/assess`. Flask calls `validate_input`, which checks types, ranges, and computes the absence rate; then `evaluate` applies the twenty rules using the shared knowledge base; then `build_explanation` turns the result into a summary, per-rule reasoning, why-not reasons, and a de-duplicated action plan. Only a valid assessment is saved to SQLite. The response is returned as JSON and rendered below the form, with Print, New assessment, and View in history actions. The same explanation object is stored so History's View shows exactly what the student saw. The architecture is deliberately thin: no ORM, no rule engine library, no external service. That means fewer moving parts and a clear audit trail."
- **Transition:** "The best way to see this is to run it. Member 3 will drive the demo." (M2 hands to M3; M1 moves to the code window or stays ready.)

### Slide 7 — Live Demo: From Facts to Explanation

- **Presenter:** M3 (drives browser); M1 joins for the code walkthrough at step 8 · **Time:** 4:00
- **On screen:** A simple title and "demo map" so the audience can follow; keep this slide up behind the browser:
  - `TC01` Good Standing → `TC04` Multi-rule HIGH → `TC05` CRITICAL probation → explanation / why-not → `TC10` validation error → Knowledge Base → History → `engine/inference.py` R01–R05
  - Reminder box: "Follow the script in Section 3. If the browser or server fails, switch to the backup video after one quick recovery attempt."
- **Say (brief intro before switching to browser):** "We will use the sample cases from our test plan, which use the same baseline facts and vary only the fields named in the case. Watch three things: the status, the fired rules with their reasons, and what the system says about the rules that did *not* fire. We will also trigger a validation error on purpose, inspect the Knowledge Base and saved history, and finish in the rule engine code."
- **Do:** Switch to the browser at `http://127.0.0.1:5000/`. Follow Section 3 exactly.
- **Transition:** After step 8, close with "That is the complete path from input to explanation, and the code is readable top to bottom." Hand back to M2 for testing.

### Slide 8 — Testing and Results

- **Presenter:** M2 · **Time:** 1:15
- **On screen:**
  - **244 pytest tests passed** — `test_inference.py` (86), `test_validator.py` (118), `test_explanation.py` (19), `test_api.py` (21)
  - **24 / 24 API QA cases passed** — `scripts/run_test_cases.py` replays the cases in `docs/test_cases.md` and writes actual rules and statuses back to the tables
  - **6 UI cases exercised in headless Edge** — sample loading, reset/new assessment, print media, history view, delete/clear, Knowledge Base filters; manual checklist is in `docs/test_cases.md`, Section 5
  - **6 seeded scenarios independently asserted** — `scripts/seed_history.py` stops if the real engine's fired rule IDs or overall status differs from Appendix B
  - **What the tests target:** threshold boundaries, `if`/`elif` exclusion, multi-rule combinations, every validation rule, explanation content, API error codes, and database round-trips
- **Say:** "Correctness is checked at three levels. First, 244 automated pytest tests exercise the engine, validator, explanation builder, API, and database; they were written specifically around boundaries—exactly 3.00 is passing, 2.75 is borderline, 22.22 percent absence triggers R01—and around the `elif` chain so a later branch can never fire after an earlier one. Second, our QA runner executes the 24 API test cases from our test-case document and rewrites their actual results; all 24 pass. Third, the six UI cases were exercised in headless Edge, with a manual checklist included for final human confirmation. The seed script is an extra guard: it refuses to seed history if any expected rule set or status changes. Current results: 244 passed, 24 of 24 API cases passed, and the UI checks pass. The seed cases are deterministic, so the panel can reproduce any of these from the README."
- **Optional evidence:** Open `docs/test_cases.md` or run `.\venv\Scripts\python.exe -m pytest -q` only if the panel asks; do not spend demo time on it.
- **Transition:** "No system is complete without limits. Member 4 will cover ours and what comes next." (M2 hands to M4.)

### Slide 9 — Limitations and Future Work

- **Presenter:** M4 · **Time:** 1:00
- **On screen (two columns):**

  | Current limitation | Future work |
  | --- | --- |
  | Single-student, user-supplied snapshot; no semester-long tracking | Add trend views and cohort/batch dashboards using saved assessments |
  | Thresholds follow the project's Appendix A table and still need verification against the official [University Name] student handbook and adviser practice | Validate thresholds with the handbook and advisers; support per-college policy profiles |
  | No accounts or roles; local SQLite only | Adviser accounts, role-based access, and audit trails |
  | No integration with the registrar or LMS | Import official records instead of manual entry |
  | Rules cover 20 patterns; no ML or generative AI, by design | Keep rules explicit; add rules only with tests, documentation, and policy review |
  | No formal usability or screen-reader study yet | Run usability and accessibility testing with advisers and students |

- **Say:** "We are deliberate about what AcadAssist is not. It assesses one student from facts a user enters today; it does not replace the adviser, pull official records, or learn from history. Our thresholds come from the project's Appendix A rule table and still need to be verified against the official student handbook and the college's actual practices—that is why thresholds are centralized in `config.py`. There are no user accounts in this prototype, so it should not hold real student records until access controls and a privacy review exist. The rule engine clearly separates what can change without touching everything else. Next steps are handbook validation, adviser accounts, registrar import, cohort views, and usability testing—while keeping the rules explicit and explainable."
- **Transition:** "Let me close with the main takeaway." (M4 advances.)

### Slide 10 — Thank You — Questions?

- **Presenter:** M4 · **Time:** 0:30
- **On screen:**
  - "AcadAssist: early, consistent, explainable academic intervention."
  - "20 rules · plain Python conditionals · every result explained · local by design"
  - "Try it: `http://127.0.0.1:5000`" (if server is still running)
  - Group members and roles; "Thank you — we welcome your questions."
- **Say:** "To summarize: AcadAssist turns twenty explicit IF–THEN rules into an early warning, a recommended action plan, and an explanation a student or adviser can read. It is small enough to inspect completely and tested at every layer. Thank you for listening; we are happy to take questions, and each of us will answer in our area while the others can add detail."
- **Then:** All four stay standing; M4 moderates ("Who would like to begin?"). Use Section 6 for answers.

---

## 3. Live demo script (exact order)

### 3.1 Before the session (done by M4 and M3, 10 minutes before presenting)

1. Open a terminal in `C:\Users\HP\acadassist` and run:
   ```powershell
   .\venv\Scripts\python.exe scripts\seed_history.py
   ```
   Confirm it prints **6 sample assessments** and the newest-first list ends with Mark Angelo C. Bautista (oldest). This resets the history to the six clean seeded rows (ids 1–6).
2. Start the server and leave the terminal visible only if it is needed:
   ```powershell
   .\venv\Scripts\python.exe app.py
   ```
   Open `http://127.0.0.1:5000/` in Edge or Chrome. Confirm the Assess page loads.
3. Set browser zoom to **100%** (`Ctrl+0`) and hide bookmarks bar/extensions that cover the page. Recommended: use a 1440 × 900 DevTools-responsive viewport or a maximized 1920 × 1080 window; do not use zoom above 100%.
4. Open `http://127.0.0.1:5000/rules` and `/history` once to warm the pages, then return to the Assess page and click **Reset form** (so no sample is selected and no results are shown).
5. In a second window or split screen, open Visual Studio Code at `C:\Users\HP\acadassist` with `engine/inference.py` at lines 138–190 (R01–R02) and lines 192–289 (R03–R05). Also keep `docs/screenshot_checklist.md` and the backup demo video accessible; close messaging/email notifications.
6. Confirm the **backup kit** (Section 4) is on the desktop and the pre-recorded demo plays with sound.
7. During the demo, type `Demo Student` into **Student name** for TC01, TC04, and TC05 if you want readable rows on the History page; the sample loader clears the name field each time, so it must be retyped per case. Leave Student ID blank (History will show "Not provided" in detail). The seeded six rows already contain fictional full names and IDs.

**Expected state check:** `/history` should show 6 rows before the demo. During the demo, only TC01, TC04, and TC05 are evaluated, so History will show **9 rows** at step 6g (the 3 demo rows on top plus 6 seeded rows). TC10 is invalid and must not add a row.

### 3.2 Step-by-step browser demo

Total demo time: about **4:00**, including the `inference.py` walkthrough. M3 speaks and operates the browser; M1 speaks during step 8.

| Step | Time | Action on screen | What should appear | What to say (M3 unless noted) |
| --- | --- | --- | --- | --- |
| 1. Good Standing | 0:30 | On **Assess** (`/`), open **Load sample case** and choose **"TC01 – Excellent (expected: R19, Good Standing)"**. Type `Demo Student` in Student name if desired. Click **Evaluate** and wait for the automatic scroll to the results. | Status **Good Standing** with **NONE** badge; summary "AcadAssist evaluated 20 rules. 1 rule was triggered. The highest severity is NONE, so the overall status is 'Good Standing'." Triggered Rules: **1 rule fired — R19 Excellent Standing**. Recommended Action Plan: 2 steps ("Encourage Dean's List application", "invite to be a peer tutor"). Why-not bar: **19 rules not triggered**. | "We start with a strong student: grade 1.50, no absences, no missing requirements. The engine still evaluates all twenty rules. R19 fires because every excellence condition is met—grade at most 1.75, absence rate under 10 percent, and zero missing requirements, failing subjects, or INCs. Because R19 fires, the default R20 does not. The status is Good Standing—note that one rule fired, it simply has severity NONE. The action plan is positive: encourage Dean's List and peer tutoring." |
| 2. Multi-rule HIGH | 0:35 | Open **Load sample case** and choose **"TC04 – Failing with backlog (expected: R03, R11, R18)"**. Type `Demo Student` in Student name. Click **Evaluate.** | Status **High Risk** with **HIGH** badge; summary "3 rules were triggered. The highest severity is HIGH, so the overall status is 'High Risk'." Cards in severity order: **R03 Failing with Backlog (HIGH)**, **R18 Mandatory Consultation (HIGH)**, **R11 Insufficient Study Time (MODERATE)**. Action plan has 4 steps. Why-not bar: **17 rules not triggered**. | "Now one failing grade with four missing requirements, one failing subject, three study hours a week, and two absence hours. Three rules fire together. R03 fires because the grade is 3.50—above the passing cutoff of 3.00—and missing requirements is four, at least three. R18 fires because there is serious risk and no consultation yet. R11 fires because study time is below five hours and the grade is at least 2.75. The overall status is the highest severity among them: HIGH, so High Risk." |
| 3. CRITICAL probation | 0:35 | Open **Load sample case** and choose **"TC05 – Probation risk (expected: R04, R06, R07, R12)"**. Type `Demo Student` in Student name. Click **Evaluate.** | Status **Immediate Intervention Required** with **CRITICAL** badge; summary "4 rules were triggered. The highest severity is CRITICAL, so the overall status is 'Immediate Intervention Required'." Cards in order: **R07 Probation Risk (CRITICAL)**, **R04 Failing Grade (HIGH)**, **R06 Multiple Failing Subjects (HIGH)**, **R12 Academic Overload (MODERATE)**. Action plan has 7 de-duplicated steps. Why-not bar: **16 rules not triggered**. | "This case adds a previous GWA of 2.80, two failing subjects, one missing requirement, 24 units, and an attended consultation. Four rules fire. In the grade chain, R04 fires—not R03—because the grade is above 3.00 but missing requirements is only one, below three. Separately, R06 fires for two failing subjects, R07 fires because previous GWA is above 2.50 with at least one failing subject, and R12 fires for 24 units with a failing subject. R07 is CRITICAL, so it decides the overall status: Immediate Intervention Required and a seven-step plan. Notice R18 does *not* fire because the student already attended consultation." |
| 4. "Why not" explanation | 0:30 | Scroll to just below the triggered-rule cards, to the bar **"Why weren't other rules triggered? 16 rules not triggered"**. Click the bar once to expand it. Optionally scroll slightly so the heading sits near the top of the viewport and point to R01, R02, R03, and R05. | The bar expands (icon changes from `+` to `−`); a list of 16 non-fired rules appears, each with its rule name, severity badge, and one-line reason, including **R01** "Absence rate 0.00% is below 20.0%"; **R02** "Absence rate 0.00% is below 10.0%"; **R03** "Missing requirements is 1, which is below 3"; **R05** "Not reached because R04 already fired in the grade chain"; **R18** "Consultation already attended this term"; **R20** "Default not used because rule(s) with severity LOW or higher fired (R04, R06, R07, R12)". | "The explanation facility also answers the opposite question: why did a rule *not* fire? R03 did not fire because missing requirements is only one, below three. R05 was not even reached because R04 already won the grade chain—Python's `elif` stops there. R18 did not fire because consultation was already attended. And R20 did not fire because four rules of severity LOW or higher fired. These are not generated by an AI model; each line is assembled from the evidence recorded while the rule was evaluated. The triggered cards above use the same evidence in a BECAUSE / THEREFORE format, and the action plan is merged and de-duplicated so the student gets one clear list." |
| 5. Input validation error | 0:20 | Open **Load sample case** and choose **"TC10 – Invalid input, grade 6.00 (validation demo)"**. Click **Evaluate.** If the invalid field is not already on screen, scroll up to **Section 3. Academic Performance**. | No results appear and no row is added to history. The **Current average grade** field shows `6`, a red invalid border, and the inline message **"Current grade must be between 1.00 and 5.00."** The form-level alert stays hidden. | "Next, bad input. The form loads a grade of 6.00, which is outside the 1.00-to-5.00 scale. The moment we click Evaluate, client-side validation stops the request before it leaves the browser and marks the exact field. The server repeats the same checks in `engine/validator.py`, so bypassing JavaScript with curl would still get a 400 error—but here the user gets an immediate, specific correction and nothing is saved. Remember, 1.00 is the highest grade and 3.00 is the lowest passing grade." |
| 6. Knowledge Base page | 0:20 | Click **Knowledge Base** in the navigation bar (`/rules`). At the top, point to the Severity Legend and count **"Showing 20 of 20 rules"**. Change **Severity** to **CRITICAL** and show **2** rules; type `probation` into **Search rules** to narrow to **R07 Probation Risk**; click **Clear filters** to restore all 20. | Count changes to **"Showing 2 of 20 rules"** with cards for R01 Excessive Absences and R07 Probation Risk; searching within that shows **"Showing 1 of 20 rules"** (R07); Clear filters restores **"Showing 20 of 20 rules"** and returns focus to the search box. Legend states "the highest severity among all triggered rules wins: CRITICAL → HIGH → MODERATE → LOW → INFO → NONE." | "This is the knowledge base as the adviser can inspect it: every rule shows its ID, name, category, severity, exact IF condition, THEN conclusion, and recommended actions. The legend explains our status rule: the highest severity among triggered rules wins. Filtering to CRITICAL shows only the two urgent rules, R01 for excessive absences and R07 for probation risk. Searching 'probation' finds R07. Clear filters brings back all twenty. This page reads the same rule catalog the engine uses, so documentation and behavior stay aligned." |
| 7. History page | 0:15 | Click **History** in the navigation bar (`/history`). Keep the page at the top. | Heading **Assessment History**; **Saved Assessments** panel reading **"Showing 9 saved assessments (newest first)"**: the top three are Demo Student rows for **TC05** (Immediate Intervention Required; R04, R06, R07, R12), **TC04** (High Risk; R03, R11, R18), and **TC01** (Good Standing; R19), followed by the six seeded fictional students. If Demo Student was not typed, the top three show "Unnamed student". Each row ends with **View** and **Delete**; no detail panel is open. | "Finally, every valid assessment is saved automatically to local SQLite. Newest first, you can see the three cases we just ran—probation risk, high risk, and good standing—with their fired rule IDs. Below them are the six seeded sample assessments. **View** reopens the full result and explanation from storage, and **Delete** removes a single row. Notice there is no row for the invalid grade 6.00, which confirms validation blocked it before saving. This history is for record-keeping only; it never feeds back into or trains the rules." |
| 8. Code walkthrough: `engine/inference.py` | 0:55 | Alt-Tab or switch to VS Code with `engine/inference.py` open. **Hand over to M1.** Scroll to lines 138–190 first, then 192–289. | Editor shows exact commented code: R01/R02 attendance chain at lines 138–190 and R03–R05 grade chain at lines 192–289. | **M1:** "Let me show what actually executes. At line 148, `if absence_rate >= ABSENCE_CRITICAL_PCT:` calls `_record_fired` for R01. At line 163, `elif absence_rate >= ABSENCE_WARNING_PCT:` records R02—only if R01 did not match. If R01 fires, R02 is explicitly recorded as not fired because R01 already fired, and the `else` at line 178 records both as not fired. That is our `if`/`elif`/`else` attendance chain. Starting at line 207, the grade chain follows the same pattern. The `if` fires R03 when the grade is above 3.00 and missing requirements is at least three. The first `elif` at line 228 fires R04 when the grade is above 3.00 but missing requirements is below three. The second `elif` at line 250 fires R05 for the borderline range 2.75 to 3.00 inclusive. The `else` at line 271 records all three as not fired. In our demo, TC04 took the first branch, so R04 and R05 were recorded as 'Not reached because R03 already fired in the grade chain'—exactly what the why-not panel showed. R06, at line 297, is a separate `if failing_subjects >= 2` with no `elif`, because it can fire alongside any of these. Finally, lines 749–755 compute the overall severity as the maximum fired severity using `SEVERITY_ORDER`, and map it to the status label. No inference library, no model—just readable conditions." |

**After step 8:** M3 returns to the browser or stays in VS Code; M2 takes over for Slide 8. Do not click **Clear all history** or **Delete** during the live demo. If the panel asks to see a saved detail, click **View** on the top row, then **Back to History**; avoid editing anything else.

### 3.3 If asked follow-up questions during the demo

- **"Show us R20."** Scroll to lines 710–743: R20 fires only when no listed rule with severity LOW or higher fired and R19 did not fire; otherwise it records why the default was skipped.
- **"Where does absence rate come from?"** `engine/validator.py` computes `absence_rate = round(absences_hours / total_class_hours * 100, 2)` after validating ranges and that absences do not exceed total class hours.
- **"What if grade is exactly 3.00?"** The comparison is strictly `> 3.00`, so 3.00 passes and falls into R05 Borderline Passing (2.75–3.00 inclusive).
- **"Where are the recommendations?"** In each rule's metadata in `engine/knowledge_base.py`; `engine/explanation.py` orders and de-duplicates them into the action plan.
- **"Where is history stored?"** Local `acadassist.db` (SQLite) beside `app.py`; the schema and helpers are in `database/db.py`.

---

## 4. Backup plan if the live demo fails

### 4.1 Backup kit to prepare before the presentation

- **Pre-recorded screen video:** `docs/demo_backup/acadassist_demo.mp4` (or on the presentation desktop and a USB drive). Record the exact sequence from Section 3.2—TC01 → TC04 → TC05 → expanded why-not → TC10 validation → Knowledge Base filters → History → `engine/inference.py` R01–R05—with narration and a visible pointer/cursor highlight. Keep it **4–5 minutes**, 1080p, MP4 (H.264 + AAC), with clear audio. Record it at least one day before and test playback, volume, and captions/legibility on the presentation laptop.
- **Screenshot set:** the final exported figures in `docs/images/` (at minimum Figures 5–10) in a single folder plus a PDF or slide appendix with the same images, so they open even without the browser or network. Also print or save a PDF of `docs/demo_backup_code.pdf` containing `engine/inference.py` lines 138–289 so M1 can point to the code without VS Code.
- **Seed backup:** run `scripts/seed_history.py` after recording the video and again right before presenting; the video does not need a live database. If desired, copy the freshly seeded `acadassist.db` to the backup folder, but treat it as a disposable demo file and never commit it.
- **Slide deck in two formats:** `.pptx` and `.pdf` on both the presentation laptop and USB; embed the backup video in the `.pptx` as well if file size allows, but keep the standalone MP4 as the primary copy.

### 4.2 Failure thresholds and recovery ladder

| Situation | Response | Who acts | What the audience hears |
| --- | --- | --- | --- |
| Page looks stale or a single click did nothing | Refresh once (`F5`), then retry the current step | M3 | "Let me refresh the page and pick up from this case." |
| Server stopped or connection refused | M4 restarts `.\\venv\\Scripts\\python.exe app.py` (one attempt, 10–15 seconds max), while M3 keeps talking through the expected case using the slide's demo map | M4 restarts; M3 narrates | "The local server has stopped; while it restarts, here is what this case tests…" |
| Data/history looks wrong (not 6 seeded rows, missing rule) | Do **not** debug live. If more than 15 seconds would be needed, switch to backup | M3 signals M4 | "Let's use our recorded run so you can see the exact expected output." |
| Browser, projector, or laptop failure | Play the backup video from the USB/desktop on the working machine; if video cannot play, use the screenshot appendix and code PDF | M4 operates backup; M3 narrates | "We recorded the demo on this same build; I'll walk you through it." |
| VS Code/code step unavailable | M1 points to the printed/PDF code or the backup video segment; M2 displays the same excerpt if available | M1, M2 | "The lines we need are here in the backup excerpt." |

**Rules for the fallback:** Try **at most one** refresh and **one** server restart. Do not install packages, edit code, or troubleshoot in front of the panel. If the live demo fails before step 1, M3 says one sentence and starts the backup video from the corresponding chapter; M4 operates playback silently and pauses after the History segment or code segment if the group wants to narrate live. If the failure happens after step 6, skip the video and just show the screenshots for the remaining step and move on.

### 4.3 Backup demo script (if playing the video)

Introduce it exactly as a recording of the same seeded build: "The live environment is not cooperating, so we will use our pre-recorded run of the same system and same sample cases; I'll pause at the key outputs." Play TC01, TC04, TC05, why-not, TC10, Knowledge Base, History, and code; pause after the History segment to point out the three new rows, and after the code segment so M1 can add one sentence about the `elif` lockout. Then continue to Slide 8 as planned.

---

## 5. Rehearsal checklist

- [ ] Each member reads their slide notes aloud and times their own slides; total run of show is 13:30 or less (two complete timed rehearsals).
- [ ] M3 and M4 rehearse the handoffs (slide changes) and the live demo on the actual presentation laptop and browser at 100% zoom.
- [ ] M1 rehearses the `inference.py` walkthrough using only line references and can point to lines 148, 163, 178, 207, 228, 250, 271, 297, and 750 without searching.
- [ ] Run `scripts/seed_history.py` before every rehearsal and again 10 minutes before the real presentation; confirm `/history` shows 6 rows before starting.
- [ ] Verify backup video, screenshot folder, slide PDF, and code PDF open offline; USB copy is up to date.
- [ ] Run the Q&A drill in Section 6 with a timer: each answer 20–30 seconds, then stop. Every member practices answering one question outside their primary area.
- [ ] M4 checks the final figure filenames in `docs/images/` against `docs/images/README.md` and `docs/screenshot_checklist.md`; replace placeholders in `docs/documentation.md` only after the final images are inserted.

---

## 6. Q&A preparation: 20 likely panel questions

**Answer style:** answer in 20–30 seconds (3–5 sentences), name the evidence, then stop. The **lead** answers; the **backup** adds only one new detail if needed, otherwise stays quiet. If a question falls outside the group's testing, say what *is* known and what would be tested next—do not guess.

### A. Knowledge base, rules, and reasoning

#### 1. Why use IF–THEN rules instead of machine learning?

**Lead:** M1 · **Backup:** M4

The advising problem here is governed by a small set of explicit policy conditions, and the adviser must be able to inspect and defend every conclusion. Twenty IF–THEN rules can be read, tested at boundaries, and explained line by line without training data; thresholds can be updated when policy changes. A machine-learning model would add opacity, data requirements, and bias risk while making the explanation problem harder. Our goal is consistent, transparent decision support, not prediction from historic data.

#### 2. Where did your thresholds come from?

**Lead:** M1 · **Backup:** M4

They follow the project's Appendix A rule table and are centralized in `config.py`—for example, 20% and 10% absence cutoffs, 3.00 passing, 2.75 borderline, 24 units overload, 5 study hours, 20 work hours, and 2.50 probation GWA. These are course-project starting values and **must still be verified against the official [University Name] student handbook and adviser practice**; we do not present them as official university policy. Keeping them in one configuration file makes validation and updates straightforward.

#### 3. What happens when two rules fire or "conflict"?

**Lead:** M1 · **Backup:** M2

Rules do not contradict each other: independent rules may fire together and each contributes a severity and recommendations. The overall status is the highest severity among fired rules. To prevent overlapping rules from double-counting, the attendance pair R01–R02 and grade group R03–R05 are exclusive `if`/`elif` chains, so only the first matching branch fires. When independent rules co-fire, all are shown as triggered rules, and the action plan merges and de-duplicates their recommendations.

#### 4. Why are R01/R02 an `elif` chain, but R06 is a separate `if`?

**Lead:** M1 · **Backup:** M4

R01 and R02 measure the same attendance continuum at two thresholds. A 25% absence rate is both "at least 20%" and "at least 10%", but only the critical rule should fire, so `if` for R01 and `elif` for R02 selects the higher branch and records R02 as not reached. R06 uses a different fact—failing subjects—so it can be true alongside attendance or grade risk; it must be an independent `if` so all applicable risks fire. R03–R05 use the same first-match logic for mutually exclusive grade bands. You can see this directly in `engine/inference.py` lines 138–190 and 192–289.

#### 5. How does the explanation facility work without generative AI?

**Lead:** M2 · **Backup:** M1

`engine/explanation.py` is a deterministic template builder over the `evaluate` result. It creates a summary from the counts and highest severity, a reasoning trace with each fired rule's evidence ("BECAUSE"), conclusion ("THEREFORE"), and recommended actions, a why-not entry from every non-fired rule's recorded reason, a severity-ordered de-duplicated action plan, and the facts used. Every sentence traces back to a rule or fact; no model generates free text. The same explanation is displayed on the Assess page and restored from saved history.

#### 6. How would you add a 21st rule?

**Lead:** M1 · **Backup:** M4

Add a rule dictionary to `engine/knowledge_base.py` with its ID, name, category, IF/THEN text, recommendation, and severity; put any new threshold in `config.py`; then implement a plain `if` or `elif` in `engine/inference.py` using `_record_fired` and `_record_not_fired`, with evidence strings. Decide whether it belongs to an existing exclusive chain or is independent. R20's check reads fired severities dynamically, and the explanation builder reads the rule's metadata, so both pick it up automatically. Then add boundary and combination tests, update `docs/test_cases.md`, rerun pytest and the QA script, and update documentation and figures.

#### 7. What does forward chaining mean, and does AcadAssist use it?

**Lead:** M1 · **Backup:** M4

Forward chaining is data-driven reasoning: start with known facts, match IF conditions, fire rules to derive conclusions, and use those conclusions as the process continues. AcadAssist follows the forward-chaining *style* in a single pass: `validate_input` derives `absence_rate`, `evaluate` derives `at_risk` and checks all twenty rules, then computes the overall status from fired severities. It is not a full production rule engine: rule conclusions are not asserted back as new facts, and there is no backward chaining from a goal. That shallow, one-pass design is deliberate for transparency and testability.

#### 8. Why is 1.00 the highest grade and 3.00 passing? How do you avoid getting "higher" backwards?

**Lead:** M1 · **Backup:** M4

The system follows the Philippine college grading scale, where 1.00 is the highest mark and 3.00 is the lowest passing grade; higher numbers are worse, and 5.00 is failing. Therefore failing is strictly `current_grade > 3.00`, so an exact 3.00 still passes and falls in the borderline band 2.75–3.00 inclusive; excellent is at most 1.75. The semantics are stated in comments in `engine/inference.py` and `config.py`, and boundary tests cover values such as 3.00, just above 3.00, 2.75, and 1.75. We also label the form clearly—"1.00 = highest, 3.00 = passing, 5.00 = failing"—so input error is less likely.

#### 9. How is the overall status chosen, and what does NONE mean?

**Lead:** M1 · **Backup:** M2

Each rule has a severity; the overall severity is the maximum among fired rules using `SEVERITY_ORDER`: CRITICAL → HIGH → MODERATE → LOW → INFO → NONE. `STATUS_LABELS` maps that severity to the status name; NONE maps to Good Standing. NONE does not mean "no rule fired": R19 Excellent Standing or the R20 default Good Standing can fire with severity NONE. R20 is a true default—it fires only when no LOW-or-higher rule fires and R19 did not fire; otherwise it is listed in the why-not section with the blocking rules.

#### 10. Does AcadAssist use artificial intelligence or machine learning at runtime?

**Lead:** M1 · **Backup:** M2

No. At runtime it uses Python's standard library, Flask/Jinja for pages, `sqlite3` for history, and plain HTML/CSS/JavaScript in the browser. All twenty rules are hand-written `if`/`elif`/`else` conditionals; there is no model, no LLM, no external AI API, and no third-party rule-engine library. The system is deterministic and works offline. That constraint was intentional: we wanted the reasoning to be inspectable and repeatable, not learned from data.

### B. API, database, and testing

#### 11. What are the main routes and how does a request flow through the system?

**Lead:** M2 · **Backup:** M1

Pages are `/`, `/rules`, `/history`, and `/about`. The key API route is `POST /api/assess`, which runs `validate_input` → `evaluate` → `build_explanation` → `save_assessment` and returns JSON; invalid input returns a 400 with errors and saves nothing. `GET /api/rules` serves the twenty rule definitions, `GET /api/history` returns newest-first summaries, `GET /api/history/<id>` returns the full saved assessment and explanation, and `DELETE` on `/api/history/<id>` or `/api/history` removes a row or clears all history. The browser renders the results and history from those JSON responses.

#### 12. Why SQLite, and does saved history influence future decisions?

**Lead:** M2 · **Backup:** M1

SQLite is built into Python, needs no separate server, and gives us a local single-file history that fits an offline prototype. It stores only record-keeping data—summary columns plus the facts, result, and explanation as JSON—so the History page can reopen exactly what was shown. Decisions come solely from the current facts and the fixed twenty rules; saved rows are never used as training data, feedback, or hidden adjustments. Tests use temporary databases, and the UI supports deleting one record or clearing all history.

#### 13. How did you test correctness, and what are the actual results?

**Lead:** M2 · **Backup:** M4

We tested in three layers. First, **244 pytest tests** cover rule boundaries, `if`/`elif` exclusion, multi-rule cases, every validator rule, explanation contents, API responses, and database round-trips—all 244 pass. Second, `scripts/run_test_cases.py` replays **24 API QA cases** from `docs/test_cases.md` and writes actual rules/statuses back; all 24 pass. Third, **6 UI cases** were exercised in headless Edge—load/reset, print media, history view, delete/clear, and Knowledge Base filters—with a manual checklist included for final human confirmation. In addition, `scripts/seed_history.py` asserts six expected rule sets before seeding, so a rule change cannot silently alter the demo history.

#### 14. How do you keep the knowledge base consistent across the engine, Knowledge Base page, and documentation?

**Lead:** M1 · **Backup:** M4

`engine/knowledge_base.py` is the single canonical catalog of the twenty rules. The inference engine reads its metadata, and `GET /api/rules` serves the same definitions to the Knowledge Base page, so the engine's rule names, severities, conditions, and recommendations cannot drift from what the page displays. The documentation rule table, test cases, and seed assertions are compared against that catalog during QA; any rule change requires rerunning pytest, the QA script, and updating the written documentation. The written docs are maintained manually, which is why the final audit cross-checks all twenty rows.

### C. Interface and user input

#### 15. How do you validate bad input, and what happens if someone bypasses the browser?

**Lead:** M3 · **Backup:** M1

Validation has two layers. JavaScript mirrors the limits from `config.py` for immediate feedback—for example, grade must be 1.00–5.00, absences cannot exceed total class hours, and units must be 1–35. It marks the field with `aria-invalid`, shows a specific inline message, focuses the first invalid field, and does not send the request. On the server, `engine/validator.py` repeats every check and returns a 400 JSON error if anyone bypasses the page, and only valid facts reach the engine. For TC10, grade 6.00 shows "Current grade must be between 1.00 and 5.00." and nothing appears in results or history.

#### 16. Why build the frontend with plain HTML, CSS, and JavaScript instead of React or a framework?

**Lead:** M3 · **Backup:** M1

The project is a locally deployed, single-user advising tool with four pages and a focused set of interactions. Server-rendered Jinja templates plus vanilla JavaScript need no build step, no package manager, and no extra runtime, so the app is easy to launch in a lab or on an adviser's laptop and easy to audit. Vanilla JavaScript is enough for validation, fetch calls, rendering results, history actions, and Knowledge Base filters. React would add tooling and complexity without improving the rule-based core or the explanation.

#### 17. How usable and accessible is the interface? How did you check it?

**Lead:** M3 · **Backup:** M4

The form uses semantic fieldsets and legends, explicit labels and hints, inline errors tied to the field with `aria-invalid`, clear focus movement to results, keyboard-operable controls, `aria-live` updates, and severity badges that always include the severity word so color is not the only signal. The layout adapts at several breakpoints and includes print styles that hide the form and print only the assessment. We verified the six UI cases in headless Edge and provided a manual checklist; we have **not** yet run a formal usability study or a full screen-reader audit, which is listed as future work.

#### 18. Why are there no user accounts or adviser/admin roles?

**Lead:** M4 · **Backup:** M3

User accounts are outside the declared scope of this single-user, local prototype. Adding authentication would also require authorization, secure password storage, and a privacy review, and we did not want to fake security with a superficial login. AcadAssist is intended for a single adviser or student on one machine and does not connect to official student records. Before any real deployment with real student data, accounts, role-based access, and an audit trail are the first future-work items.

### D. Limitations, documentation, and next steps

#### 19. What are the main limitations of AcadAssist?

**Lead:** M4 · **Backup:** M1

It assesses one student at a time from a user-supplied snapshot, evaluated against twenty fixed rules; it does not pull official records or track a student across a semester beyond saved history. Thresholds come from the course's Appendix A table and still need verification against the official student handbook and adviser practice. There are no accounts, no registrar or LMS integration, and no formal usability study. Most importantly, it is decision support—it organizes evidence and suggests interventions, but it does not replace the adviser's professional judgment, and it is not intended for production use with real student data yet.

#### 20. What would you do next if you had another term?

**Lead:** M4 · **Backup:** M1

First, validate every threshold against the official university handbook and interviews with advisers, then support college-specific policy profiles. Next, add adviser accounts and roles, import official records safely, and build trend or cohort views from saved assessments so advisers can see patterns rather than one snapshot. After that, run usability and screen-reader testing with actual advisers and students, improve report exports, and harden deployment. We would keep the rules explicit and tested—new capability should not come at the cost of the transparency that makes AcadAssist useful.

---

## 7. Quick reference for panel questions during the demo

| If the panel asks… | Show or say… |
| --- | --- |
| "What happens if the grade is exactly 3.00?" | It passes (failing is strictly `> 3.00`); R05 Borderline Passing covers 2.75–3.00 inclusive. |
| "Why didn't R02 fire when R01 fired?" | They are one `elif` chain; R02's why-not reason says R01 already fired at or above 20%. |
| "Why didn't R04/R05 fire in TC04?" | R03 matched first; `elif` skips the rest and records "Not reached because R03 already fired in the grade chain". |
| "Is the why-not list AI-generated?" | No—it comes from `_record_not_fired` reasons stored during evaluation. |
| "What if I refresh History?" | Rows persist in `acadassist.db`; View calls `GET /api/history/<id>` for the full stored explanation. |
| "Can I run it without internet?" | Yes—Flask, SQLite, and all CSS/JS assets are local; no external service is called. |
| "Where are the rest of the rule conditions?" | Slide 5 shows R01, R03, R20; the full twenty are on `/rules` and in `engine/knowledge_base.py`. |
| "What should we do if the demo fails?" | Switch to the recorded MP4 or finalized figures after one quick retry; the backup kit is on the desktop and USB. |
