"""Explanation Facility for AcadAssist.

System component: Explanation Facility.

This module turns the inference result from engine/inference.py into a
human-readable, rule-based explanation. Every sentence is assembled from
fixed templates and the rule metadata; no machine learning, generative AI, or
free-form text generation is used.

Public function:
    build_explanation(result) -> dict

The returned dict contains:
    summary             One paragraph naming the rule count, fired count,
                        highest severity, and overall status
    reasoning_trace     One entry per fired rule, ordered by severity (highest
                        first, then rule ID), with:
                            rule                "R01 - Excessive Absences"
                            because             IF conditions with actual values
                            therefore           THEN conclusion
                            recommended_actions list of actions
    why_not             Every non-fired rule with its reason, for the
                        "Why weren't other rules triggered?" section
    recommendation_plan Merged, de-duplicated action list ordered by severity
    not_fired_rules     Same content as why_not (used by the UI)
    fired_rules         Copy of the fired rules (used when viewing saved
                        assessments from the history page)
    facts_used          Copy of the facts that were evaluated
    overall_severity    Highest severity among fired rules
    overall_status      Overall status label for that severity
"""

import copy

from engine.knowledge_base import RULES, SEVERITY_ORDER, STATUS_LABELS


def _severity_rank(rule):
    """Sort key: most severe first, then rule ID (for example, R01)."""
    severity = str(rule.get("severity", "NONE")).upper()
    try:
        rank = SEVERITY_ORDER.index(severity)
    except ValueError:
        rank = 0
    # Negative rank so CRITICAL comes first when sorted ascending.
    return (-rank, str(rule.get("id", "")))


def _lower_first(text):
    """Lowercase only the first character of a sentence-like string."""
    text = str(text).strip()
    if not text:
        return text
    return text[0].lower() + text[1:]


def _rule_actions(rule):
    """Return a rule's recommendations as a clean list of non-empty strings."""
    actions = rule.get("recommendation")
    if actions is None:
        actions = rule.get("recommendations")
    if actions is None:
        actions = rule.get("actions")
    if isinstance(actions, str):
        actions = [actions]
    if not isinstance(actions, (list, tuple)):
        return []
    return [str(action).strip() for action in actions if str(action).strip()]


def _build_because(rule):
    """Build the IF part of the trace using the actual evidence values."""
    evidence = rule.get("evidence") or []
    if isinstance(evidence, str):
        evidence = [evidence]
    parts = []
    for item in evidence:
        if isinstance(item, dict):
            text = item.get("text") or item.get("description") or ""
            if not text and item.get("label") is not None:
                text = f"{item.get('label')} is {item.get('value', '')}".strip()
        else:
            text = str(item)
        text = text.strip()
        if text:
            parts.append(text)
    if parts:
        return "IF " + _lower_first("; ".join(parts))
    # Fallback when a fired-rule record has no evidence strings.
    if_text = str(rule.get("if_text") or "").strip()
    return "IF " + _lower_first(if_text) if if_text else "IF the rule condition was met"


def build_explanation(result: dict) -> dict:
    """Build the explanation dict for an inference result.

    result is the dict returned by engine.inference.evaluate. It must contain
    at least overall_severity, overall_status, fired_rules, and
    not_fired_rules.
    """
    fired_rules = list(result.get("fired_rules") or [])
    not_fired_rules = list(result.get("not_fired_rules") or [])
    rules_evaluated = result.get("rules_evaluated", len(RULES))

    severity = str(result.get("overall_severity", "NONE")).upper()
    status = result.get("overall_status") or STATUS_LABELS.get(severity, "Good Standing")

    # Sort fired rules by severity (highest first), then by rule ID.
    ordered_fired = sorted(fired_rules, key=_severity_rank)

    # ------------------------------------------------------------------
    # 1. Summary paragraph
    # ------------------------------------------------------------------
    fired_count = len(ordered_fired)
    if fired_count == 1:
        fired_sentence = "1 rule was triggered."
    else:
        fired_sentence = f"{fired_count} rules were triggered."
    summary = (
        f"AcadAssist evaluated {rules_evaluated} rules. {fired_sentence} "
        f"The highest severity is {severity}, so the overall status is "
        f"'{status}'."
    )

    # ------------------------------------------------------------------
    # 2. Reasoning trace + 4. Recommendation plan (in severity order)
    # ------------------------------------------------------------------
    reasoning_trace = []
    recommendation_plan = []
    seen_actions = set()

    for rule in ordered_fired:
        rule_id = str(rule.get("id", "")).strip()
        rule_name = str(rule.get("name", "")).strip()
        rule_label = f"{rule_id} \u2013 {rule_name}" if rule_name else rule_id

        actions = _rule_actions(rule)
        because = _build_because(rule)
        therefore = str(
            rule.get("conclusion") or rule.get("then_text") or ""
        ).strip()

        reasoning_trace.append(
            {
                "rule": rule_label,
                "because": because,
                "therefore": therefore,
                "recommended_actions": list(actions),
            }
        )

        # Merge actions in severity order and remove duplicates (case-insensitive).
        for action in actions:
            key = action.casefold()
            if key not in seen_actions:
                seen_actions.add(key)
                recommendation_plan.append(action)

    # ------------------------------------------------------------------
    # 3. Why not: every rule that did not fire, with its reason
    # ------------------------------------------------------------------
    why_not = []
    for rule in not_fired_rules:
        if not isinstance(rule, dict):
            why_not.append(
                {"id": "", "name": "", "severity": "NONE", "reason": str(rule)}
            )
            continue
        why_not.append(
            {
                "id": str(rule.get("id", "")).strip(),
                "name": str(rule.get("name", "")).strip(),
                "severity": str(rule.get("severity", "NONE")).upper(),
                "reason": str(rule.get("reason", "")).strip(),
            }
        )
    why_not.sort(key=lambda item: item["id"])

    return {
        "summary": summary,
        "reasoning_trace": reasoning_trace,
        "why_not": why_not,
        "recommendation_plan": recommendation_plan,
        # Extra keys used by the results renderer / history detail view.
        "not_fired_rules": copy.deepcopy(why_not),
        "fired_rules": copy.deepcopy(ordered_fired),
        "facts_used": copy.deepcopy(result.get("facts") or {}),
        "overall_severity": severity,
        "overall_status": status,
    }
