"""Blind pairwise judging, run in BOTH orders to cancel position bias.

A judge that flips its pick when the order is swapped is recorded as 'inconsistent',
never silently counted as a tie: that rate is itself a measure of judge noise.
"""
from __future__ import annotations

from . import llm

SCHEMA = {"type": "object", "additionalProperties": False,
          "required": ["winner", "decisive_line", "loser_weakness"],
          "properties": {"winner": {"type": "string", "enum": ["A", "B"]},
                         "decisive_line": {"type": "string"},
                         "loser_weakness": {"type": "string"}}}


def _once(a: str, b: str, model: str) -> str:
    user = llm.fence("script-A", a) + "\n" + llm.fence("script-B", b) + "\nWhich one wins?"
    return llm.call(llm.prompt("pairwise_judge.md"), user, SCHEMA, model=model)["winner"]


def judge(x: str, y: str, model: str = "opus") -> str:
    """Returns 'x', 'y', or 'inconsistent'."""
    first = _once(x, y, model)    # x shown as A
    second = _once(y, x, model)   # x shown as B
    if first == "A" and second == "B":
        return "x"
    if first == "B" and second == "A":
        return "y"
    return "inconsistent"


def tournament(items: dict[str, str], models=("opus", "sonnet")) -> dict:
    """Round-robin across judges; Borda-style points (win=1, inconsistent=0.5)."""
    names = list(items)
    pts = {n: 0.0 for n in names}
    log = []
    for i, a in enumerate(names):
        for b in names[i + 1:]:
            for m in models:
                r = judge(items[a], items[b], m)
                log.append({"a": a, "b": b, "judge": m, "result": r})
                if r == "x":
                    pts[a] += 1
                elif r == "y":
                    pts[b] += 1
                else:
                    pts[a] += 0.5
                    pts[b] += 0.5
    ranking = sorted(names, key=lambda n: -pts[n])
    incons = sum(1 for e in log if e["result"] == "inconsistent") / max(len(log), 1)
    return {"ranking": ranking, "points": pts, "inconsistent_rate": round(incons, 2), "log": log}
