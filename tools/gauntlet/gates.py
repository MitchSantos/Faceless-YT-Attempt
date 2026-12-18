"""Hard numeric gates. No model can argue with these.

The constants are STARTING HYPOTHESES from Shorts craft norms, not facts.
Retune them from our own retention data (the 'stayed to watch' rate vs our median) once we have ~30 uploads.
"""
from __future__ import annotations

import re

WORDS_PER_SEC = 2.7          # energetic ElevenLabs delivery; measure ours and update
RATE = {"en": 2.7, "pt-BR": 2.4}  # pt-BR measured 2.36 w/s on our first ElevenLabs v3 render (bop_v2)
HOOK = {"en": (2.0, 8), "pt-BR": (2.5, 6)}  # (seconds, words) per language
MIN_S, MAX_S = 18.0, 45.0    # total runtime window
STORY = {"runtime": (28.0, 58.0), "hook": (3.0, 7)}   # narrated stories: open on a moment (7 words ≈ 2.9 s at 2.4 w/s)
HOOK_MAX_S = 2.0             # first beat must land within this
HOOK_MAX_WORDS = 8
MAX_LINE_WORDS = 16
MAX_STATIC_S = 4.0           # longest single beat with no new action
BANNED = re.compile(
    r"\b(subscribe|like and|smash that|free robux|little did|meanwhile|epic fail|"
    r"kill yourself|die in real life|try this at home|lighter|knife|gun|inscreva|deixa o like|deixe seu like|robux gr[aá]tis|tente em casa|faca|arma)\b", re.I)


def words(s: str) -> int:
    return len(re.findall(r"[\w']+", s or ""))


def beat_seconds(b: dict, wps: float = WORDS_PER_SEC) -> float:
    return words(b.get("line", "")) / wps + float(b.get("hold_after_s") or 0) + float(b.get("visual_only_s") or 0)


def timeline(script: dict) -> list[tuple[float, float, dict]]:
    wps = RATE.get(script.get("lang", "en"), WORDS_PER_SEC)
    t, out = 0.0, []
    for b in script["beats"]:
        d = max(beat_seconds(b, wps), 0.4)
        out.append((round(t, 2), round(t + d, 2), b))
        t += d
    return out


def run(script: dict) -> dict:
    tl = timeline(script)
    total = tl[-1][1] if tl else 0
    fails, warns = [], []
    first = script["beats"][0]
    story = script.get("mode") == "story"
    hook_s, hook_w = STORY["hook"] if story else HOOK.get(script.get("lang", "en"), (HOOK_MAX_S, HOOK_MAX_WORDS))
    lo, hi = STORY["runtime"] if story else (MIN_S, MAX_S)
    if tl[0][1] > hook_s or words(first.get("line", "")) > hook_w:
        fails.append(f"hook too slow: first beat ends at {tl[0][1]}s / {words(first.get('line',''))} words")
    if not (lo <= total <= hi):
        fails.append(f"runtime {total:.1f}s outside {lo}-{hi}s")
    if story:
        narr = [b for b in script["beats"] if (b.get("speaker") or "").lower() in ("narrador", "narrator") and b.get("line")]
        cast_lines = [b for b in script["beats"] if b.get("line") and b not in narr and (b.get("speaker") or "").upper() != "SFX"]
        if not narr:
            fails.append("story mode with no narration")
        if len(cast_lines) < 2:
            warns.append("fewer than 2 character lines: the story will feel like an audiobook")
        if script.get("ending") not in ("twist", "cliffhanger"):
            fails.append(f"story ending must be twist or cliffhanger, not {script.get('ending')}")
        for b in script["beats"]:
            kw = (b.get("keyword") or "").strip()
            if b.get("line") and kw and kw.lower() not in b["line"].lower():
                warns.append(f"keyword '{kw}' is not in its line: {b['line'][:50]}")
    for s, e, b in tl:
        if words(b.get("line", "")) > MAX_LINE_WORDS:
            warns.append(f"long line at {s}s ({words(b['line'])} words): {b['line'][:60]}")
        narrated = (b.get("speaker") or "").lower() in ("narrador", "narrator")
        if e - s > MAX_STATIC_S and not narrated:   # narration is cut into new angles every ~2 s by the timeline
            warns.append(f"static beat {s}-{e}s: nothing new on screen for {e - s:.1f}s")
        if not (b.get("action") or "").strip():
            fails.append(f"beat at {s}s has no on-screen action (unrecordable)")
        m = BANNED.search(f"{b.get('line','')} {b.get('action','')}")
        if m:
            fails.append(f"banned phrase '{m.group(0)}' at {s}s")
    speakers = {b["speaker"] for b in script["beats"] if b.get("line")}
    if len(speakers) == 1 and len(script["beats"]) > 6 and not story:
        warns.append("single speaker monologue: consider a second voice to react")
    lens = [words(b.get("line", "")) for b in script["beats"] if b.get("line")]
    if lens and max(lens) - min(lens) <= 2 and len(lens) > 5:
        warns.append("every line is the same length: rhythm will feel robotic")
    if not any((b.get("hold_after_s") or 0) >= 0.3 or (b.get("visual_only_s") or 0) > 0 for b in script["beats"]):
        warns.append("no reaction hold anywhere: laughs will get stepped on")
    # story clarity (the first renders: nobody could retell them)
    card = script.get("story_card")
    if script.get("game") == "cubopolis":
        if not card:
            fails.append("no story_card")
        else:
            nb = len(script["beats"])
            for t in card.get("turns", []):
                if not 0 <= t.get("beat", -1) < nb:
                    fails.append(f"story_card turn points at beat {t.get('beat')} which doesn't exist")
            if len(card.get("premise_line", "").split()) > 12:
                fails.append("story_card premise_line over 12 words: the idea isn't simple enough")
            if card.get("kid_retelling", "").lower().count("because") + card.get("kid_retelling", "").lower().count("porque") >= 3:
                warns.append("kid_retelling needs several 'because': probably too complicated")
        speakers = {b.get("speaker") for b in script["beats"]} - {"SFX", "Narrador", "Narrator", None, ""}
        if len(speakers) > 2:
            fails.append(f"{len(speakers)} speaking characters ({', '.join(sorted(speakers))}); at most 2 plus narrator")
    return {"passed": not fails, "runtime_s": round(total, 1), "fails": fails, "warnings": warns}


def render(script: dict) -> str:
    """Plain-text, author-free rendering that reviewers read, with timestamps."""
    lines = [f"TITLE: {script['title']}", f"GAME: {script['game']}"]
    if script.get("mode") == "story":
        lines.append(f"FORMAT: narrated story" + (f", series \"{script.get('series')}\" part {script.get('part')}" if script.get("part") else ""))
    lines.append("")
    for s, e, b in timeline(script):
        tag = f" {b['delivery']}" if b.get("delivery") else ""
        say = f'{b["speaker"]}{tag}: "{b["line"]}"' if b.get("line") else "(no dialogue)"
        extra = ""
        if b.get("hold_after_s"):
            extra += f" [hold {b['hold_after_s']}s]"
        if b.get("sfx"):
            extra += f" [sfx: {b['sfx']}]"
        lines.append(f"[{s:05.2f}-{e:05.2f}] {say}{extra}\n    ON SCREEN: {b['action']}")
    lines.append(f"\nENDING TYPE: {script['ending']}")
    return "\n".join(lines)
