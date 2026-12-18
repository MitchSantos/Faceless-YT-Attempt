"""Comedy reviewer + audience panel. Each reviewer is a separate isolated call."""
from __future__ import annotations

import re
from concurrent.futures import ThreadPoolExecutor

from . import checks, llm

ISSUE = {"type": "object", "additionalProperties": False,
         "required": ["quote", "problem", "fix", "severity"],
         "properties": {"quote": {"type": "string"}, "problem": {"type": "string"}, "fix": {"type": "string"},
                        "severity": {"type": "string", "enum": ["fatal", "major", "minor"],
                                     "description": "fatal = viewers swipe or the joke fails; major = a laugh is clearly lost; minor = polish"}}}

REVIEW_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["swipe_second", "swipe_reason", "issues", "best_line", "score", "verdict"],
    "properties": {
        "swipe_second": {"type": ["number", "null"], "description": "null = would not swipe"},
        "swipe_reason": {"type": "string"},
        "issues": {"type": "array", "maxItems": 3, "items": ISSUE},
        "best_line": {"type": ["string", "null"], "description": "exact quote or null"},
        "score": {"type": "integer", "minimum": 1, "maximum": 10},
        "verdict": {"type": "string", "enum": ["kill", "rewrite", "ship"]},
    },
}

PANEL_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["swipe_second", "laughs", "confusing", "block_flags", "rewatch", "reaction"],
    "properties": {
        "swipe_second": {"type": ["number", "null"], "description": "null = watched to the end"},
        "laughs": {"type": "array", "maxItems": 2, "items": {"type": "string"}, "description": "exact quotes, real laughs only"},
        "confusing": {"type": "array", "items": {"type": "string"}, "description": "exact quotes"},
        "block_flags": {"type": "array", "items": {"type": "string"}, "description": "exact quotes that would get the channel blocked"},
        "rewatch": {"type": "boolean"},
        "reaction": {"type": "string", "description": "one or two sentences, in character"},
    },
}

PANEL = {"swiper_11": "sonnet", "slapstick_8": "sonnet", "parent": "sonnet"}


PTBR_EDITOR = ("\n\nTHIS SCRIPT IS IN BRAZILIAN PORTUGUESE for Brazilian kids, set in an original blocky cartoon world "
               "(not Minecraft/Roblox). Judge it as a Brazilian comedy editor. Any line that sounds translated, dubbed "
               "or written by a foreigner is at least a MAJOR issue: quote it and give the line a Brazilian kid would say. "
               "Write problem and fix in Portuguese. An ON SCREEN action that a simple blocky animation can't show clearly is a major issue.")
PTBR_PANEL = ("\n\nVocê é brasileiro e assiste em português. Se uma fala soa traduzida, dublada ou 'de gringo', você pula ou acha cringe: "
              "cite essa fala em 'confusing'. Responda em português. Cite as falas exatamente como estão no roteiro.")


STORY_PANEL = ("\n\nThis one is a NARRATED STORY, not a sketch. In 'laughs', quote the moment that really grabbed you "
               "(a laugh, a gasp or a 'whoa'), at most 2. 'rewatch' = you would really watch the next part or replay it. "
               "Be as strict as with any Short: most stories lose you in the first 3 seconds.")


def editor(script_text: str, model: str = "opus", lang: str = "en", mode: str = "comedy") -> dict:
    sysp = llm.prompt("story_reviewer.md" if mode == "story" else "comedy_reviewer.md") + (PTBR_EDITOR if lang == "pt-BR" else "")
    out = llm.call(sysp, llm.fence("script", script_text) + "\nReview this script.", REVIEW_SCHEMA, model=model)
    kept, voided = checks.audit_issues(out["issues"], script_text)
    out["issues"], out["voided_issues"] = kept, voided
    if out["best_line"] and not checks.quote_in(out["best_line"], script_text):
        out["best_line_voided"], out["best_line"] = out["best_line"], None
    # praise with no evidence is not trusted
    out["unsupported_praise"] = out["verdict"] == "ship" and not out["best_line"]
    return out


def panelist(name: str, script_text: str, model: str, lang: str = "en", mode: str = "comedy") -> dict:
    out = llm.call(llm.prompt(f"panel/{name}.md") + (STORY_PANEL if mode == "story" else "") + (PTBR_PANEL if lang == "pt-BR" else ""), llm.fence("script", script_text) +
                   "\nWatch this (read the script) and react.", PANEL_SCHEMA, model=model)
    for k in ("laughs", "confusing", "block_flags"):
        out[k] = [q for q in out[k] if checks.quote_in(q, script_text)]
    return out


def full(script_text: str, editor_model: str = "opus", lang: str = "en", mode: str = "comedy") -> dict:
    with ThreadPoolExecutor(4) as ex:
        ed = ex.submit(editor, script_text, editor_model, lang, mode)
        pan = {n: ex.submit(panelist, n, script_text, m, lang, mode) for n, m in PANEL.items()}
        return {"editor": ed.result(), "panel": {n: f.result() for n, f in pan.items()}}


def _k(line: str) -> str:
    return re.sub(r"[^\w]+", " ", str(line).lower()).strip()


def decide(review: dict, gates: dict) -> dict:
    ed, pan = review["editor"], review["panel"]
    rt = gates["runtime_s"]
    reasons = []
    if not gates["passed"]:
        reasons.append("failed hard gates")
    if ed["verdict"] != "ship" or ed["score"] < 7:
        reasons.append(f"editor: {ed['verdict']} {ed['score']}/10")
    if ed.get("unsupported_praise"):
        reasons.append("editor praised it without a valid quote (not trusted)")
    for who, sw in (("editor", ed["swipe_second"]), ("11-year-old", pan["swiper_11"]["swipe_second"])):
        if sw is not None and sw < 0.8 * rt:
            reasons.append(f"{who} predicts a swipe at {sw}s of {rt}s")
    blocking = [i for i in ed["issues"] if i.get("severity") in ("fatal", "major")]
    if blocking:
        reasons.append(f"editor has {len(blocking)} fatal/major issue(s) open: " + "; ".join(f'"{i["quote"][:40]}"' for i in blocking))
    if not pan["swiper_11"]["laughs"] and not pan["slapstick_8"]["laughs"]:
        reasons.append("no kid on the panel laughed at (or was grabbed by) a quotable line")
    confused = {n: p["confusing"] for n, p in pan.items() if p.get("confusing")}
    # a line that loses 2+ readers is a real problem (calibrated on "Eu sou mais alta que você": all 3 flagged it);
    # three readers each stumbling on a different line is noise that whack-a-moles forever, so it no longer blocks
    from collections import Counter
    hits = Counter(_k(l) for c in confused.values() for l in set(map(_k, c)))
    shared = [l for l, n in hits.items() if n >= 2]
    if shared or len(confused.get("swiper_11") or []) >= 2:
        # the first renders failed exactly here: the panel flagged the setup lines and nothing listened
        reasons.append("panel found it confusing: " + "; ".join(f"{n}: {c}" for n, c in confused.items())[:400])
    if pan["parent"]["block_flags"]:
        reasons.append(f"parent would block: {pan['parent']['block_flags']}")
    return {"ship": not reasons, "reasons": reasons}


def feedback_for_writer(review: dict, gates: dict) -> str:
    ed, pan = review["editor"], review["panel"]
    parts = ["HARD GATE FAILURES:\n- " + "\n- ".join(gates["fails"])] if gates["fails"] else []
    if gates["warnings"]:
        parts.append("WARNINGS:\n- " + "\n- ".join(gates["warnings"]))
    parts.append(f"EDITOR ({ed['verdict']}, {ed['score']}/10). Swipe at {ed['swipe_second']}s: {ed['swipe_reason']}")
    for i in ed["issues"]:
        parts.append(f'- [{i.get("severity", "?")}] "{i["quote"]}" -> {i["problem"]}. Fix: {i["fix"]}')
    if ed["best_line"]:
        parts.append(f'Best line (keep the energy of this): "{ed["best_line"]}"')
    for n, p in pan.items():
        parts.append(f"{n}: swipe={p['swipe_second']} laughs={p['laughs']} confused={p['confusing']} "
                     f"block={p['block_flags']} | {p['reaction']}")
    return "\n".join(parts)
