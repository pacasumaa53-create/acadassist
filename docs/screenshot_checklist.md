# AcadAssist Screenshot Checklist

This checklist matches the ten figure placeholders in `docs/documentation.md`, Section 7 (Figures 1–2) and Section 9 (Figures 3–10). Figures 1–2 are exported diagrams; Figures 3–10 are browser screenshots. Save every file in `docs/images/` using the exact filename shown below, then replace the matching `> **[PLACEHOLDER – Figure N]**` block in `docs/documentation.md` with the image and its caption (see `docs/images/README.md`).

---

## 1. Browser, zoom, and window settings (use the same settings for every screenshot)

| Setting | Value |
| --- | --- |
| Browser | Microsoft Edge or Google Chrome (desktop), default light theme, no browser extensions that change appearance |
| Browser zoom | **100%** — press `Ctrl+0` and confirm the browser menu shows 100% |
| Viewport (page area) | **1440 × 900 CSS pixels** |
| Device pixel ratio | **1** (so a 1440-pixel-wide viewport produces a 1440-pixel-wide PNG) |
| Output format | PNG |
| Browser UI | Not included in the image (DevTools screenshots capture the page only) |
| Bookmarks bar / notifications | Hidden / off before capturing |

**How to get exactly 1440 × 900 at 100% zoom**

1. Open the page in Edge or Chrome.
2. Press `F12` to open DevTools, then press `Ctrl+Shift+M` to turn on the device toolbar.
3. In the Dimensions dropdown choose **Responsive**, set **Width 1440**, **Height 900**, and set **DPR 1** (shown as 100% in the toolbar). Leave zoom at 100% (`Ctrl+0`).
4. Take the screenshot with DevTools (`Ctrl+Shift+P` opens the Command Menu):
   - **Full page** — type and choose **Capture full size screenshot** (captures the whole page at 1440 px width, however tall it is).
   - **Visible viewport only** — type and choose **Capture screenshot** (captures exactly the 1440 × 900 area on screen).
   - **A single page section** — in the **Elements** tab press `Ctrl+F`, search for the element id (for example `id="results-section"`), right-click that element in the Elements panel, and choose **Capture node screenshot**. This captures only that section at full height, without the form above it.
5. The PNG is saved to your **Downloads** folder; rename it to the filename in the checklist and move it to `docs/images/`.

The page content is capped at a 1040 px-wide container (`static/css/style.css`), so on any screen at 1440 px or wider the layout is identical. On a 1920 × 1080 monitor, a maximized browser at 100% zoom also looks right, but the image will be wider than 1440 px. Avoid widths below 900 px, where the layout switches to its single-column mobile breakpoint.

**Capture order that keeps the History page clean**

Evaluating a case on the Assess page adds a row to the history. Capture the History figure (Figure 9) first, or re-run the seed script before capturing it:

1. `.\venv\Scripts\python.exe scripts\seed_history.py` (6 seeded rows, ids 1–6).
2. Capture **Figure 9** (History) while the history contains exactly the 6 seeded rows.
3. Capture **Figure 8** (Knowledge Base), **Figure 3** (empty form), **Figure 4** (filled form), and **Figure 10** (validation error) — none of these add a history row.
4. Capture **Figure 5** (TC03 results), **Figure 7** (TC04 why-not), and **Figure 6** (TC01 results) — each of these evaluates a case and adds a row.
5. Re-run `scripts/seed_history.py` afterwards to restore the clean 6-row history for the live demo.

Measured heights at 1440 px for reference: empty/filled Assess page 1831 px; `/rules` 6134 px; `/history` with 6 rows 1047 px; TC03 results section about 2435 px; TC01 results section 1846 px; TC04 results section 2339 px (3690 px with why-not expanded); TC05 results section 2772 px.

---

## 2. Numbered checklist

### 1. Figure 1 — System flowchart (diagram export, not a screenshot)

- **Page / source:** `docs/flowchart.md`, Section 1, "System Flowchart" (Mermaid diagram).
- **Action:** Export the diagram as a high-resolution PNG (for example from the Mermaid Live Editor at a 2× scale, or the Mermaid render already used to validate the diagram). Do not crop off labels.
- **Save as:** `docs/images/fig01_system_flowchart.png`
- **Exact caption:**

  **Figure 1.** AcadAssist system flowchart showing input, validation, rule evaluation, explanation, history saving, result display, and user actions.

### 2. Figure 2 — Rule evaluation flowchart (diagram export, not a screenshot)

- **Page / source:** `docs/flowchart.md`, Section 2, "Rule Evaluation Flowchart (Detailed)" (Mermaid diagram).
- **Action:** Export the diagram as a high-resolution PNG at the same scale as Figure 1.
- **Save as:** `docs/images/fig02_rule_evaluation_flowchart.png`
- **Exact caption:**

  **Figure 2.** AcadAssist rule evaluation flowchart showing the attendance chain, grade chain, independent rules R06–R19, and the R20 default.

### 3. Figure 3 — Empty assessment form

- **Page:** Assess — `http://127.0.0.1:5000/`
- **State / sample case:** None. Click **Reset form** first. The sample dropdown must read "Choose a sample…", all fields must be blank or show their placeholders, and "Absence rate: —" must be showing. Wait until any previous results are gone.
- **What to show / scroll to:** Top of the page. All five sections (1. Student Information, 2. Attendance, 3. Academic Performance, 4. Workload & Habits, 5. Support & Progress), the **Evaluate** and **Reset form** buttons, and the **Load sample case** dropdown. No results section, no error messages, no alerts.
- **Capture:** **Full size screenshot** (the page is 1831 px tall at 1440 px width; the 900 px viewport alone cannot show sections 4–5 or the buttons).
- **Save as:** `docs/images/fig03_form_empty.png`
- **Exact caption:**

  **Figure 3.** The empty AcadAssist assessment form, showing the five input sections, sample-case loader, Evaluate button, and Reset form button.

### 4. Figure 4 — Filled assessment form

- **Page:** Assess — `http://127.0.0.1:5000/` (start from the empty form).
- **Sample case to load:** Select **"TC03 – Excessive absences (expected: R01, R16, R18)"** from the **Load sample case** dropdown. The loader fills the form and resets the dropdown to "Choose a sample…".
- **Recommended extra step:** Type **Joshua Miguel R. Dela Cruz** in Student name and **2022-00457** in Student ID so the form matches the seeded History record. **Do not click Evaluate.**
- **Verify before capturing:** Year level 2; Hours absent 12; Total class hours so far 54; live indicator reads **"Absence rate: 22.22%"**; Current average grade 2.00; Failing subjects 0; Missing requirements 0; INC grades 0; Previous GWA 2.00; Units enrolled 21; Study hours per week 10; Currently working off; Reported difficulty No; Attended consultation No; Performance trend Stable. No results section visible.
- **What to show / scroll to:** Top of the page. Use the full-page capture so every populated section and the absence-rate indicator are visible together; a plain viewport capture at the top shows sections 1–2 and the indicator but cuts off sections 4–5.
- **Capture:** **Full size screenshot** (1831 px tall at 1440 px width).
- **Save as:** `docs/images/fig04_form_filled.png`
- **Exact caption:**

  **Figure 4.** The assessment form populated with the TC03 excessive-absences sample case, including the live absence-rate indicator.

### 5. Figure 5 — Results for the critical TC03 case

- **Page:** Assess — `http://127.0.0.1:5000/`
- **Sample case to load:** Load **"TC03 – Excessive absences (expected: R01, R16, R18)"**, optionally enter **Joshua Miguel R. Dela Cruz / 2022-00457** again, then click **Evaluate**. Wait for the results and the automatic scroll to finish.
- **Verify before capturing:** Status banner shows **"Immediate Intervention Required"** with the **CRITICAL** badge; summary reads "AcadAssist evaluated 20 rules. 3 rules were triggered. The highest severity is CRITICAL, so the overall status is 'Immediate Intervention Required'."; Recommended Action Plan has 5 numbered steps; Triggered Rules shows **3 rules fired** (R01 Excessive Absences, R18 Mandatory Consultation, R16 Hidden Disengagement — cards are ordered by severity); "Why weren't other rules triggered?" is collapsed and says **17 rules not triggered**; result buttons are **Print / Save as PDF**, **New assessment**, **View in history**.
- **What to show / scroll to:** The results section only, from the "OVERALL STATUS" banner down through the result buttons. Do not include the filled form above the results.
- **Capture:** With the results on screen, use the Elements tab: search `id="results-section"`, right-click that `<section>` element, and choose **Capture node screenshot** (includes status banner, action plan, triggered rules, collapsed why-not bar, facts table, and result buttons). Alternative: do a **full size screenshot** and crop from the status banner to the bottom result buttons.
- **Save as:** `docs/images/fig05_results_critical.png`
- **Exact caption:**

  **Figure 5.** Assessment results for the critical TC03 case, showing the Immediate Intervention Required status, action plan, triggered rules, and result actions.

### 6. Figure 6 — Results for a good-standing case

- **Page:** Assess — `http://127.0.0.1:5000/`
- **Sample case to load:** Select **"TC01 – Excellent (expected: R19, Good Standing)"** from the Load sample case dropdown (this clears the previous form and results). Optionally type **Andrea Nicole B. Santos** and **2023-00123**. Click **Evaluate**.
- **Verify before capturing:** Status banner shows **"Good Standing"** with the **NONE** badge; summary reads "AcadAssist evaluated 20 rules. 1 rule was triggered. The highest severity is NONE, so the overall status is 'Good Standing'."; Recommended Action Plan has 2 steps ("Encourage Dean's List application", "invite to be a peer tutor"); Triggered Rules shows **1 rule fired** — **R19 Excellent Standing**; "Why weren't other rules triggered?" says **19 rules not triggered**.
- **What to show / scroll to:** The results section only (or, if capturing a viewport, the top of the results, where the status banner, action plan, and the complete R19 card all fit within 1440 × 900).
- **Capture:** Elements tab -> `id="results-section"` -> **Capture node screenshot** (1846 px tall, includes the R19 BECAUSE/THEREFORE card and the result buttons). A **Capture screenshot** viewport shot at the top of the results is an acceptable shorter alternative for this figure.
- **Save as:** `docs/images/fig06_results_good_standing.png`
- **Exact caption:**

  **Figure 6.** Assessment results for a good-standing case, showing the Good Standing status and the rule responsible for the result.

### 7. Figure 7 — Explanation and why-not section

- **Page:** Assess — `http://127.0.0.1:5000/`
- **Sample case to load:** Select **"TC04 – Failing with backlog (expected: R03, R11, R18)"**, optionally type **Patricia Mae L. Reyes** and **2023-00189**, then click **Evaluate**. Expected: **High Risk** (HIGH) with 3 fired rules — **R03 Failing with Backlog** (HIGH), **R18 Mandatory Consultation** (HIGH), and **R11 Insufficient Study Time** (MODERATE) — and the why-not bar reads **17 rules not triggered**.
- **Action to show the why-not section:** Scroll below the Triggered Rules cards and click the **"Why weren't other rules triggered?"** bar (**17 rules not triggered**) so it expands (the icon changes from `+` to `−` and the reasons list appears: R01 "Absence rate 3.70% is below 20.0%", R02 "below 10.0%", R04 and R05 "Not reached because R03 already fired in the grade chain", R06 "Failing subjects is 1, which is below 2", R07 "Previous GWA 2.00 is not above 2.50", and so on).
- **What to scroll to:** Scroll so the expanded "Why weren't other rules triggered?" heading sits about 120–150 px below the top of the viewport. At that position the end of the R11 BECAUSE/THEREFORE card is visible at the top, followed by the open why-not list: R01–R09 in full and the start of R10 in a 900 px-tall viewport (the remaining R10–R20 reasons continue below the fold).
- **Capture:** **Capture screenshot** (visible 1440 × 900 viewport). An alternative for a single tall image is Elements -> `id="results-section"` -> **Capture node screenshot** while the why-not section is expanded.
- **Save as:** `docs/images/fig07_explanation_why_not.png`
- **Exact caption:**

  **Figure 7.** The explanation facility, showing the reasoning trace and the expanded why-not section that explains why the remaining rules did not fire.

### 8. Figure 8 — Knowledge Base page

- **Page:** Knowledge Base — `http://127.0.0.1:5000/rules`
- **State / sample case:** No sample case. Make sure the search box is empty, Category is "All categories", Severity is "All severities", and the count reads **"Showing 20 of 20 rules"** (click **Clear filters** if needed). Wait for the rule cards to load.
- **What to show / scroll to:** Scroll to the top of the page. The figure should show the page heading, the **Severity Legend** (CRITICAL, HIGH, MODERATE, LOW, INFO, NONE) with the "How the overall status is chosen" note, the **Browse the Rules** controls (Search rules, Category, Severity, count, Clear filters), and the rule cards starting with R01.
- **Capture:** **Full size screenshot** (the full page is 6134 px tall at 1440 px and contains all 20 cards, R01–R20; the top 900 px alone shows the legend, filters, search field, and the start of the R01 card).
- **Save as:** `docs/images/fig08_knowledge_base.png`
- **Exact caption:**

  **Figure 8.** The Knowledge Base page, showing rule cards, severity legend, category and severity filters, and the rule search field.

### 9. Figure 9 — Assessment History page

- **Page:** Assessment History — `http://127.0.0.1:5000/history`
- **State / sample case:** Run `.\venv\Scripts\python.exe scripts\seed_history.py` first (if the server is running, just open the History page or press refresh). Expected: heading "Assessment History", "Saved Assessments" panel showing **"Showing 6 saved assessments (newest first)"**, **Clear all history** button, and 6 rows in this order. The seed script dates each row relative to the day it runs (10, 8, 6, 4, 2, and 1 days before today); the dates below are what appeared when it was run on 18 December 2026. On a later capture date only the timestamps shift—the names, order, statuses, rule IDs, and row count stay the same.

  | Date and time shown | Student | Status | Fired rule IDs |
  | --- | --- | --- | --- |
  | Dec 17, 2026, 1:35 PM | John Paul V. Mendoza — ID: 2021-00074 | CRITICAL — Immediate Intervention Required | R04, R06, R07, R12 |
  | Dec 16, 2026, 9:50 AM | Joshua Miguel R. Dela Cruz — ID: 2022-00457 | CRITICAL — Immediate Intervention Required | R01, R16, R18 |
  | Dec 14, 2026, 3:20 PM | Patricia Mae L. Reyes — ID: 2023-00189 | HIGH — High Risk | R03, R11, R18 |
  | Dec 12, 2026, 10:40 AM | Kristine Joy A. Villanueva — ID: 2023-00210 | MODERATE — Needs Monitoring | R05, R10, R11, R13, R15 |
  | Dec 10, 2026, 2:05 PM | Andrea Nicole B. Santos — ID: 2023-00123 | NONE — Good Standing | R19 |
  | Dec 8, 2026, 9:15 AM | Mark Angelo C. Bautista — ID: 2022-00631 | LOW — Low Risk | R09, R14 |

  Each row ends with **View** and **Delete** buttons. No detail section is open ("Saved Assessment Detail" stays hidden), no success or error alert is showing, and the rows are sorted newest first. If there are more or fewer than 6 rows, re-run the seed script before refreshing.
- **What to show / scroll to:** Top of the page. The full page is 1047 px tall at 1440 px, so it fits everything including the footer.
- **Capture:** **Full size screenshot** at 1440 px width.
- **Save as:** `docs/images/fig09_history.png`
- **Exact caption:**

  **Figure 9.** The Assessment History page, showing saved assessments in newest-first order with status badges, fired rule IDs, and View and Delete actions.

### 10. Figure 10 — Validation error

- **Page:** Assess — `http://127.0.0.1:5000/`
- **Sample case to load:** Select **"TC10 – Invalid input, grade 6.00 (validation demo)"** from the Load sample case dropdown (it fills the form with Current average grade 6.00), or click **Reset form** and load TC10. Click **Evaluate**.
- **Verify before capturing:** No results section appears and nothing is added to history. The **Current average grade** field is marked invalid (red border) and its error message below it reads exactly **"Current grade must be between 1.00 and 5.00."** The form-level alert stays hidden — this is client-side validation, not a server error.
- **What to scroll to:** Scroll down to Section **3. Academic Performance** so the "Current average grade" label with the value 6, the hint "1.00 = highest, 3.00 = passing, 5.00 = failing", the red error message **"Current grade must be between 1.00 and 5.00."**, and the neighbouring fields are centred in the viewport. Do not capture the top of the form where the error is below the fold.
- **Capture:** **Capture screenshot** (visible 1440 × 900 viewport).
- **Save as:** `docs/images/fig10_validation_error.png`
- **Exact caption:**

  **Figure 10.** Client-side validation feedback for an invalid current grade, shown beside the field without submitting the assessment.

---

## 3. Final check after capturing

- [ ] All 10 files exist in `docs/images/` with the exact names above.
- [ ] Every image was captured in Edge or Chrome at 1440 × 900 viewport (or the same 1440 px width for full-page / node captures) with 100% browser zoom.
- [ ] Figures 1–2 are crisp exports with all flowchart labels readable.
- [ ] Figures 5 and 7 show the names and rules described in the checklist; Figure 10 shows the exact error text.
- [ ] For each figure, replace the matching `> **[PLACEHOLDER – Figure N]**` block in `docs/documentation.md` with `![Figure N caption](docs/images/filename.png)` followed by the caption line, and confirm no `PLACEHOLDER` marker remains.
- [ ] Re-run `.\venv\Scripts\python.exe scripts\seed_history.py` so the live demo starts with the clean 6-row history.
