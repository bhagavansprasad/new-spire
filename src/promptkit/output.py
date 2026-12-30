"""Output rendering — the Answer / Summary block."""
from __future__ import annotations

from typing import Any


def render_answer(state: dict) -> str:
    """The contract output:

    Answer:
    <answer text>
    Summary:
      Steps planned:        N
      Records returned:     N (across all steps)
      Final raw output:     N record(s) under '<key>'
      Synthesized answer:   N record(s)
    """
    s = state.get("summary") or {}
    answer = (state.get("answer") or "").strip()
    lines = [
        "Answer:",
        answer,
        "Summary:",
        f"  Steps planned:        {s.get('steps_planned', 0)}",
        f"  Records returned:     {s.get('records_returned', 0)} (across all steps)",
        f"  Final raw output:     {s.get('result_records', 0)} record(s) under "
        f"'{s.get('result_key', 'result')}'",
        f"  Synthesized answer:   {s.get('synthesized_records', 0)} record(s)",
    ]
    return "\n".join(lines)


def render_details(state: dict) -> str:
    """Provenance shown with --show-plan / --show-calls."""
    lines = ["", "Plan:"]
    lines.append(f"  skill: {state.get('skill_name') or '(none)'}")
    lines.append(f"  params: {state.get('params') or {}}")
    choice = state.get("choice") or {}
    if choice.get("reason"):
        lines.append(f"  decision: {choice['reason']}")
    cands = state.get("candidates") or []
    if cands:
        lines.append("  candidates: " + ", ".join(c["resource"] for c in cands[:10]))
    steps = state.get("steps") or []
    if steps:
        lines.append("  steps:")
        meta = state.get("fetch_meta") or {}
        for i, step in enumerate(steps, 1):
            m = meta.get(step["id"], {})
            q = f"?q={step['q']}" if step.get("q") else ""
            lines.append(
                f"    {i}. GET /{step['resource']}{q}  -> {m.get('rows', '?')} row(s)"
                + (f" (pages: {m.get('pages')})" if m.get("pages") else "")
            )
    facts = state.get("facts")
    if facts:
        lines.append("  facts: " + str(facts)[:800])
    for w in state.get("warnings") or []:
        lines.append(f"  warning: {w}")
    return "\n".join(lines)
