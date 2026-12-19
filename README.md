# AcadAssist – Student Academic Performance Intervention System

AcadAssist is a mini rule-based expert system for college academic advising. An adviser, instructor, or student enters facts about a student's current academic situation, and the system evaluates those facts against a fixed knowledge base of 20 explicit IF-THEN rules (written as ordinary Python `if` / `elif` / `else` conditionals, with no machine learning, generative AI, external AI APIs, or rule-engine libraries). It then outputs an overall risk status, specific intervention recommendations, and an explanation of why each conclusion was reached. Assessment history is saved in SQLite, which is used only for record-keeping and never for decision-making.

## Group Members and Ownership

| Member | Assigned Role | Owns |
| --- | --- | --- |
| Member 1 – [Full Name] | Knowledge Base and Rule Engine Lead | Knowledge base and thresholds (`engine/knowledge_base.py`, `config.py`), server-side input validation (`engine/validator.py`), rule evaluation (`engine/inference.py`) |
| Member 2 – [Full Name] | Explanation Facility, API, Database, and Testing Lead | Explanation facility (`engine/explanation.py`), Flask routes (`app.py`), SQLite history (`database/db.py`), automated tests (`tests/`) |
| Member 3 – [Full Name] | Frontend and User Interface Lead | Templates, styling, client-side validation and results rendering (`templates/`, `static/css/style.css`, `static/js/app.js`) |
| Member 4 – [Full Name] | QA, Flowcharts, and Documentation Lead | Test cases and QA runs (`docs/test_cases.md`, `scripts/run_test_cases.py`), flowcharts (`docs/flowchart.md`), documentation, screenshots, and demo materials (`docs/`) |

Every member reviews the rule engine and can explain the complete system during the project defense.

## Tech Stack

- **Backend:** Python 3.11+ and Flask
- **Database:** SQLite via Python's built-in `sqlite3` (no ORM), used only to save assessment history
- **Frontend:** Plain HTML, CSS, and vanilla JavaScript served by Flask (no React, no build step)
- **Tests:** pytest

## Project Structure

```text
acadassist/
├── app.py                  # Flask entry point, pages, and JSON API
├── config.py               # Rule thresholds and configuration
├── requirements.txt        # Pinned Python dependencies
├── README.md
├── .gitignore
├── engine/                 # Knowledge Base, Rule Evaluation, Explanation Facility
│   ├── knowledge_base.py   # Rule catalog (R01–R20)
│   ├── validator.py        # User input validation and normalization
│   ├── inference.py        # Rule evaluation with plain conditionals
│   └── explanation.py      # Explanation facility
├── database/               # SQLite helpers for assessment history
│   └── db.py
├── templates/              # base.html, index.html, history.html, rules.html, about.html
├── static/
│   ├── css/style.css
│   └── js/app.js
├── scripts/
│   ├── run_test_cases.py   # Runs the automated QA cases from docs/test_cases.md
│   └── seed_history.py     # Fills the history with 6 realistic sample assessments
├── tests/                  # test_inference.py, test_validator.py, test_explanation.py, test_api.py
├── docs/
│   ├── documentation.md    # Required 12-section documentation draft
│   ├── test_cases.md       # TC, BC, VAL, and UI test cases with results
│   ├── flowchart.md        # Mermaid flowcharts and plain-text versions
│   ├── screenshot_checklist.md
│   ├── presentation_plan.md
│   └── images/             # Screenshots and exported flowcharts
└── .vscode/                # Interpreter, pytest discovery, and F5 launch configs
```

## Setup and Run (Windows)

From the project folder (`acadassist`), using the included virtual environment:

```powershell
.\venv\Scripts\python.exe app.py
```

Then open **http://127.0.0.1:5000**. Stop the server with `Ctrl+C`.

To recreate the virtual environment from scratch:

```powershell
python -m venv venv
.\venv\Scripts\python.exe -m pip install -r requirements.txt
.\venv\Scripts\python.exe app.py
```

In VS Code, open the `acadassist` folder, install the recommended Microsoft Python extension, and use the **Run and Debug** configurations `AcadAssist: Flask app (app.py)` or `AcadAssist: pytest (tests/)`.

## Sample History for Screenshots and Demo

`scripts/seed_history.py` clears the saved assessments and inserts six realistic sample records (Appendix B cases with fictional Filipino student names and IDs). Every record is produced by the real `validate_input` -> `evaluate` -> `build_explanation` -> `save_assessment` pipeline, so the History page is ready for screenshots and the live demo.

```powershell
.\venv\Scripts\python.exe scripts\seed_history.py
```

The six records, newest first: TC05 Probation risk (Immediate Intervention Required), TC03 Excessive absences (Immediate Intervention Required), TC04 Failing with backlog (High Risk), TC06 Working student (Needs Monitoring), TC01 Excellent standing (Good Standing), and TC08 Early decline (Low Risk).

## Running the Tests

```powershell
.\venv\Scripts\python.exe -m pytest -q
```

Expected: **244 passed** (rule inference, validation, explanation, and API/database tests). Each test uses a temporary SQLite database, so the real history is never changed.

To re-run the 24 automated API test cases from `docs/test_cases.md` and rewrite their Actual columns:

```powershell
.\venv\Scripts\python.exe scripts\run_test_cases.py
```

Expected: **24 cases, 24 passed, 0 failed**. The six manual UI cases in `docs/test_cases.md` are checked in a browser using its checklist.

## Current Status

The application is fully implemented: Assess page, results and explanation view, Knowledge Base page, History page, About page, validation, print styling, and SQLite history.

- Automated tests: 244 pytest tests pass; QA runner passes 24/24 API cases; 6 UI cases pass automated checks in headless Edge (manual confirmation with the checklist is still recommended).
- Documentation and presentation: all 12 documentation sections and the 10-figure screenshot checklist are drafted; `docs/presentation_plan.md` has the 10-slide run of show, live demo script, backup plan, and 20 Q&A answers.
- Still to be completed by the group: member names and student IDs, course and instructor details, the 10 image files in `docs/images/`, manual confirmation of the 6 UI cases, recording the backup demo video, contribution percentages, and verification of the thresholds against the official student handbook.

## Documentation

- `docs/documentation.md` – formal project documentation draft
- `docs/test_cases.md` – test cases, actual results, and manual UI checklist
- `docs/flowchart.md` – system and rule-evaluation flowcharts (Mermaid)
- `docs/screenshot_checklist.md` – numbered capture checklist for the 10 documentation figures
- `docs/presentation_plan.md` – 10-slide outline, live demo script, backup plan, and 20 Q&A answers
- `docs/images/README.md` – image file list and replacement instructions
