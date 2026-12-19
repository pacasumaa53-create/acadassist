# Documentation images

This folder holds the figures referenced by `docs/documentation.md`. The documentation uses placeholders until the final files below are added. Export the flowcharts from `docs/flowchart.md` and capture the screenshots from the running application at a consistent browser size and zoom level. The step-by-step capture instructions, exact state to load for each figure, scrolling, and browser settings are in [`docs/screenshot_checklist.md`](../screenshot_checklist.md).

| Figure | File | Source | Checklist step |
| --- | --- | --- | --- |
| Figure 1 | `fig01_system_flowchart.png` | Export Section 1 of `docs/flowchart.md` (System Flowchart). | 1 |
| Figure 2 | `fig02_rule_evaluation_flowchart.png` | Export Section 2 of `docs/flowchart.md` (Rule Evaluation Flowchart). | 2 |
| Figure 3 | `fig03_form_empty.png` | Assess page (`/`) before any input. | 3 |
| Figure 4 | `fig04_form_filled.png` | Assess page after loading the TC03 excessive-absences sample case. | 4 |
| Figure 5 | `fig05_results_critical.png` | TC03 results showing Immediate Intervention Required. | 5 |
| Figure 6 | `fig06_results_good_standing.png` | TC01 results showing Good Standing. | 6 |
| Figure 7 | `fig07_explanation_why_not.png` | TC04 results with the explanation and why-not section expanded. | 7 |
| Figure 8 | `fig08_knowledge_base.png` | Knowledge Base page (`/rules`) with all 20 rules. | 8 |
| Figure 9 | `fig09_history.png` | History page (`/history`) with the six seeded assessments. | 9 |
| Figure 10 | `fig10_validation_error.png` | Client-side validation error for the TC10 current grade of 6.00. | 10 |

After the files are added, replace each `> **[PLACEHOLDER – Figure N]**` block in `docs/documentation.md` with the image and keep its caption, for example:

```markdown
![Figure 3. The empty AcadAssist assessment form](docs/images/fig03_form_empty.png)

*Caption:* **Figure 3.** The empty AcadAssist assessment form, showing the five input sections, sample-case loader, Evaluate button, and Reset form button.
```
