"""AcadAssist rule engine package.

System components: Knowledge Base, Rule Evaluation Mechanism, and
Explanation Facility.

Modules in this package:
    knowledge_base.py - the 20 fixed IF-THEN rules (R01-R20) and rule catalog.
    validator.py      - validation and normalization of user input facts.
    inference.py      - plain if/elif/else evaluation of facts against rules.
    explanation.py    - builds the explanation for each conclusion reached.
"""
