"""Deterministic anti-sycophancy checks on reviewer output.

quote-or-void: ported from the idea in mrdmitrydouble/anti-sycophancy (as_verify_verdict.check_anchor):
any critique whose quote is not literally in the script is voided.
empty-critique: in the spirit of arminanton/council sycophancy.py: generic notes get flagged.
"""
from __future__ import annotations

import re
import unicodedata

MIN_QUOTE_CHARS = 4


def _norm(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = s.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    s = re.sub(r"[\"'`]", "", s)
    return re.sub(r"\s+", " ", s).strip(" .,!?…-")


def quote_in(quote: str, text: str) -> bool:
    q = _norm(quote)
    return len(q) >= MIN_QUOTE_CHARS and q in _norm(text)


GENERIC = re.compile(
    r"\b(could be (funnier|better|stronger|punchier)|add more (energy|humor|jokes|excitement)|"
    r"make it (funnier|more engaging|more exciting)|needs? more (punch|pizzazz|energy)|"
    r"overall (good|great|solid|fun)|great job|well done|nice work|"
    r"consider (adding|making)|tighten (it|this) up)\b", re.I)


def is_generic(note: str) -> bool:
    return bool(GENERIC.search(note)) and len(note.split()) < 25


def audit_issues(issues: list[dict], script_text: str) -> tuple[list[dict], list[dict]]:
    kept, voided = [], []
    for it in issues:
        reason = None
        if not quote_in(it.get("quote", ""), script_text):
            reason = "quote not found in script"
        elif is_generic(it.get("problem", "")) or is_generic(it.get("fix", "")):
            reason = "generic critique"
        (voided if reason else kept).append({**it, **({"void_reason": reason} if reason else {})})
    return kept, voided
