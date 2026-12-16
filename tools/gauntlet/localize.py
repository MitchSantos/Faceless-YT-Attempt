"""Transcreate a finished script into Brazilian Portuguese and review it with Brazilian reviewers.

  python -m tools.gauntlet.localize scripts/<slug> --rounds 2

The pt-BR version must fit the SAME recorded footage: same beats, speakers and on-screen actions,
with each line's length (in syllables) within 20% of the English line. Only lines and delivery tags change.
Output: scripts/<slug>/pt-BR/{final.json, report.md, history.json}
"""
from __future__ import annotations

import argparse
import copy
import json
import re
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from . import checks, gates, llm

MAX_RATIO = 1.20
SLACK_SYL = 2  # short lines ("No." -> "Não.") get a little room

OUT_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["lines", "adaptation_notes", "rerecord"],
    "properties": {
        "lines": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["i", "line", "delivery"],
            "properties": {"i": {"type": "integer"}, "line": {"type": "string"}, "delivery": {"type": "string"}}}},
        "adaptation_notes": {"type": "array", "items": {"type": "string"},
                             "description": "jokes you replaced rather than translated, and why"},
        "rerecord": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["i", "pt_text"],
            "properties": {"i": {"type": "integer"}, "pt_text": {"type": "string",
                           "description": "the in-game text this shot should show in the pt-BR take"}}},
            "description": "beats whose ON-SCREEN in-game text (signs, name tags, chat, game messages) must be re-recorded in Portuguese"},
    },
}
REVIEW_SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["sounds", "issues", "score"],
    "properties": {
        "sounds": {"type": "string", "enum": ["natural", "traduzido"]},
        "issues": {"type": "array", "maxItems": 3, "items": {
            "type": "object", "additionalProperties": False, "required": ["quote", "problem", "fix", "severity"],
            "properties": {"quote": {"type": "string"}, "problem": {"type": "string"}, "fix": {"type": "string"},
                           "severity": {"type": "string", "enum": ["fatal", "major", "minor"],
                                        "description": "fatal = a kid swipes or the joke dies in Portuguese; major = sounds translated or a laugh is lost; minor = polish"}}}},
        "score": {"type": "integer", "minimum": 1, "maximum": 10},
    },
}
KID_SCHEMA = {
    "type": "object", "additionalProperties": False,
    "required": ["swipe_second", "laughs", "sounds_translated", "send_to_friend", "reaction"],
    "properties": {
        "swipe_second": {"type": ["number", "null"]},
        "laughs": {"type": "array", "maxItems": 2, "items": {"type": "string"}},
        "sounds_translated": {"type": "array", "items": {"type": "string"}},
        "send_to_friend": {"type": "boolean"},
        "reaction": {"type": "string"},
    },
}


TAG = re.compile(r"\[[^\]]*\]")


def syllables(s: str, lang: str) -> int:
    s = TAG.sub(" ", s or "")
    v = "aeiouáéíóúâêôãõàü" if lang == "pt" else "aeiouy"
    return sum(len(re.findall(f"[{v}]+", w)) or 1 for w in re.findall(r"[^\W\d_]+", (s or "").lower()))


def numbered(script: dict) -> str:
    return "\n".join(f'{i}. {b["speaker"]} {b.get("delivery", "")}: "{b["line"]}"   (on screen: {b["action"]})'
                     for i, b in enumerate(script["beats"]))


def transcreate(src: dict, feedback: str | None = None, prev: dict | None = None) -> tuple[dict, list[str]]:
    user = llm.fence("english-script", numbered(src))
    user += ("\nReturn one entry per beat, with the same i. For silent beats return an empty line. "
             f"There are exactly {len(src['beats'])} beats.")
    if feedback and prev:
        user += "\n" + llm.fence("previous-pt-br", numbered(prev)) + "\n" + llm.fence("critique", feedback)
        user += "\nFix the quoted problems and keep what works."
    out = llm.call(llm.prompt("localize_ptbr.md"), user, OUT_SCHEMA, model="opus")
    by_i = {x["i"]: x for x in out["lines"]}
    if sorted(by_i) != list(range(len(src["beats"]))):
        raise llm.LLMError(f"beat count mismatch: got {sorted(by_i)}")
    pt = copy.deepcopy(src)
    pt["lang"] = "pt-BR"
    for i, b in enumerate(pt["beats"]):  # actions/sfx/holds stay identical: same footage
        line, tags = by_i[i]["line"], by_i[i]["delivery"]
        lead = TAG.findall(line)  # models sometimes put [tags] inside the line
        b["line"] = TAG.sub("", line).strip()
        b["delivery"] = " ".join(dict.fromkeys(TAG.findall(tags) + lead)) or tags
    for rr in out["rerecord"]:
        if 0 <= rr["i"] < len(pt["beats"]):
            pt["beats"][rr["i"]]["rerecord_pt_text"] = rr["pt_text"]
    return pt, out["adaptation_notes"]


def fit_gate(src: dict, pt: dict) -> dict:
    fails = []
    for i, (a, b) in enumerate(zip(src["beats"], pt["beats"])):
        se, sp = syllables(a["line"], "en"), syllables(b["line"], "pt")
        if bool(a["line"].strip()) != bool(b["line"].strip()):
            fails.append(f"beat {i}: silent/spoken mismatch")
        elif se and sp > se * MAX_RATIO + SLACK_SYL:
            fails.append(f'beat {i}: {sp} syllables vs {se} in English: "{b["line"]}"')
    g = gates.run(pt)
    return {"passed": not fails and g["passed"], "fails": fails + g["fails"], "warnings": g["warnings"],
            "runtime_s": g["runtime_s"], "source_runtime_s": gates.run(src)["runtime_s"]}


def review(src: dict, pt: dict) -> dict:
    pt_text = gates.render(pt)
    en_text = gates.render(src)
    with ThreadPoolExecutor(2) as ex:
        ed = ex.submit(llm.call, llm.prompt("ptbr_reviewer.md"),
                       llm.fence("original-en", en_text) + "\n" + llm.fence("adaptacao-pt-br", pt_text) + "\nAvalie a adaptação.",
                       REVIEW_SCHEMA, "opus")
        kid = ex.submit(llm.call, llm.prompt("panel/ptbr_kid_11.md"),
                        llm.fence("roteiro", pt_text) + "\nAssista (leia) e reaja.", KID_SCHEMA, "sonnet")
        ed, kid = ed.result(), kid.result()
    ed["issues"], ed["voided_issues"] = checks.audit_issues(ed["issues"], pt_text)
    for k in ("laughs", "sounds_translated"):
        kid[k] = [q for q in kid[k] if checks.quote_in(q, pt_text)]
    return {"editor": ed, "kid": kid}


def decide(rv: dict, fit: dict) -> dict:
    r = list(fit["fails"])
    ed, kid = rv["editor"], rv["kid"]
    if ed["sounds"] != "natural":
        r.append("Brazilian editor says it sounds translated")
    blocking = [i for i in ed["issues"] if i.get("severity") in ("fatal", "major")]
    if blocking:
        r.append(f"Brazilian editor has {len(blocking)} fatal/major issue(s) open (score {ed['score']}/10)")
    if kid["sounds_translated"]:
        r.append(f"kid flags translated-sounding lines: {kid['sounds_translated']}")
    if kid["swipe_second"] is not None and kid["swipe_second"] < 0.8 * fit["runtime_s"]:
        r.append(f"kid swipes at {kid['swipe_second']}s of {fit['runtime_s']}s")
    return {"ship": not r, "reasons": r}


def feedback(rv: dict, fit: dict) -> str:
    L = ["TIMING/GATE FAILURES:\n- " + "\n- ".join(fit["fails"])] if fit["fails"] else []
    ed, kid = rv["editor"], rv["kid"]
    L.append(f"BRAZILIAN EDITOR ({ed['sounds']}, {ed['score']}/10):")
    L += [f'- "{i["quote"]}" -> {i["problem"]}. Correção: {i["fix"]}' for i in ed["issues"]]
    L.append(f"BRAZILIAN KID: swipe={kid['swipe_second']} laughs={kid['laughs']} "
             f"sounds-translated={kid['sounds_translated']} | {kid['reaction']}")
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("folder")
    ap.add_argument("--rounds", type=int, default=2)
    a = ap.parse_args()
    folder = Path(a.folder)
    src = json.loads((folder / "final.json").read_text())
    hist, pt, notes, fb = [], None, [], None
    for r in range(a.rounds + 1):
        pt, notes = transcreate(src, fb, pt)
        fit = fit_gate(src, pt)
        rv = review(src, pt)
        d = decide(rv, fit)
        hist.append({"round": r, "script": pt, "notes": notes, "fit": fit, "review": rv, "decision": d})
        if d["ship"]:
            break
        fb = feedback(rv, fit)
    out = folder / "pt-BR"
    out.mkdir(exist_ok=True)
    last = hist[-1]
    (out / "final.json").write_text(json.dumps(last["script"], indent=2, ensure_ascii=False))
    (out / "history.json").write_text(json.dumps(hist, indent=2, ensure_ascii=False))
    ed, kid = last["review"]["editor"], last["review"]["kid"]
    rep = [f"# pt-BR: {src['title']}", "",
           f"## Verdict: {'READY' if last['decision']['ship'] else 'NOT GOOD ENOUGH YET'} (after {len(hist)} round(s))", ""]
    rep += [f"- {x}" for x in last["decision"]["reasons"]]
    rep += ["", "| # | English | Português (BR) |", "|---|---|---|"]
    rep += [f'| {i} | {a["line"] or "_(silent)_"} | {b["line"] or "_(silent)_"} |'
            for i, (a, b) in enumerate(zip(src["beats"], last["script"]["beats"]))]
    rep += ["", f"Runtime: {last['fit']['runtime_s']}s pt-BR vs {last['fit']['source_runtime_s']}s English (estimates)",
            "", "Adapted rather than translated:"] + [f"- {n}" for n in notes]
    rr = [(i, b["rerecord_pt_text"]) for i, b in enumerate(last["script"]["beats"]) if b.get("rerecord_pt_text")]
    rep += ["", "## Shots to re-record for pt-BR (game language: Português (Brasil))"]
    rep += [f'- beat {i}: {src["beats"][i]["action"][:90]} → show: "{t}"' for i, t in rr] or ["- none"]
    rep += ["", f"## Brazilian editor: {ed['sounds']}, {ed['score']}/10"]
    rep += [f'- "{i["quote"]}": {i["problem"]} → {i["fix"]}' for i in ed["issues"]]
    rep += ["", f"## Brazilian kid (11): swipe={kid['swipe_second']}, laughs={kid['laughs']}, "
                f"send to friend={kid['send_to_friend']}", f"_{kid['reaction']}_",
            "", "> A native Brazilian speaker should hear the ElevenLabs render before upload: these reviewers are models, "
                "not Brazilians."]
    (out / "report.md").write_text("\n".join(rep))
    print(out / "report.md")


if __name__ == "__main__":
    main()
