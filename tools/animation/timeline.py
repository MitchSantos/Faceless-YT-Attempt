"""Staging plan -> exact timeline (pure Python, no Blender), audio first.

The staging plan says WHAT happens (lines, shots, actions). This module decides WHEN, from the real
ElevenLabs audio, and enforces pacing so every Short is cut tight:
  - no shot longer than MAX_SHOT; long lines cut to a new angle of the speaker (a listener only if the stage says "react")
  - a final reaction shot on a listener when the picture would otherwise sit still after the last word
  - leading silence in each voice clip is trimmed so lines butt up against each other
  - punch words get a snap zoom; impacts get camera shake; whip transitions get a whoosh
  - actions get their sound automatically (jump -> boing, pop -> pop, knock-down -> impact ...)

  python3 tools/animation/timeline.py STAGE.json OUT_timeline.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import setlist  # noqa: E402
import voice  # noqa: E402

MAX_SHOT = 2.0          # seconds; Shorts pacing (hypothesis, tune from retention)
CUTAWAY_MIN = 2.6       # only cut away to a listener mid-line on lines longer than this (frame review: shorter
                        # cutaways made kids think the listener was talking); never during the hook line
FIRST_CUT_BY = 1.6      # the hook shot must cut by then
GAP = 0.08              # breath after an action beat (no voice) or before one
GAP_SAME = 0.18         # same speaker, next line
GAP_TURN = 0.38         # a different character answers: owner watched the draft, "they speak too quickly after
                        # one another" (0.08 sounded like one voice cutting the other off)
GAP_NARRATOR = 0.45     # narrator hands over to a character, or back
MIN_TURN = 0.28         # floor for a stage's own `gap` on a speaker change, unless the beat is marked "interrupt"


def breath(prev_who, who, b: dict) -> float:
    """Pause before a beat. Speaker changes need air so a kid hears two people, not one blur."""
    if prev_who is None or not who:
        return b.get("gap", GAP)
    if who == prev_who:
        return b.get("gap", GAP_SAME)
    default = GAP_NARRATOR if NARRATOR in (who, prev_who) else GAP_TURN
    if b.get("interrupt"):
        return b.get("gap", 0.05)
    return max(b.get("gap", default), MIN_TURN)
CHARACTERS = {"pip", "moss", "lumi", "bento"}
NARRATOR = "narrator"   # a voice with no body: lines, captions and shots, but nobody lip-syncs
PROPS = {"bop"}
FX_COLORS = {"gold", "cyan", "pink", "green", "purple", "red", "white"}
ACTS = {
    "pose": {"present", "point", "shrug", "arms_up", "hold_out", "rest"},
    "look": None, "jump": None, "nod": None, "shake_head": None, "walk": None, "turn": None,
    "blink": None, "brows": {"up", "flat", "down"}, "knocked_over": None, "frazzle": None,
    "puff": None, "pop": None, "hop": None, "deflate": None,
    "get_up": None, "step_back": None, "wink": None,
    # effects (vfx.py); arg = colour
    "aura": FX_COLORS, "sparkle": FX_COLORS, "ring": FX_COLORS, "beam": FX_COLORS, "flash": None,
}
PLACES = setlist.places("island")   # legacy default; each set has its own named spots (setlist.py)
AUTO_SFX = {"deflate": "whoosh-reverse-1s", "jump": "boing", "hop": "squeak", "pop": "pop-1", "knocked_over": "impact-soft-1",
            "puff": "whoosh-reverse-1s", "walk": None, "shake_head": None,
            "aura": "power-up", "sparkle": "sparkle", "beam": "power-up", "ring": "whoosh-short", "flash": "stinger-hit-short"}
SHOT_KINDS = {"close", "reaction", "medium", "two", "wide", "low"}


class StageError(ValueError):
    pass


def validate(stage: dict) -> list[str]:
    errs = []
    ids = {c["id"] for c in stage.get("cast", [])}
    PL = setlist.places(stage.get("set"))
    if stage.get("set") and stage["set"] not in setlist.SETS:
        errs.append(f"unknown set {stage['set']}; sets: {sorted(setlist.SETS)}")
    for c in stage.get("cast", []):
        if c["id"] not in CHARACTERS | PROPS:
            errs.append(f"unknown cast id {c['id']}")
    for i, b in enumerate(stage.get("beats", [])):
        if b.get("who") and b["who"] not in ids | {NARRATOR}:
            errs.append(f"beat {i}: speaker {b['who']} not in cast")
        if b.get("who") and not b.get("line"):
            errs.append(f"beat {i}: speaker without a line")
        if not b.get("who") and not b.get("dur"):
            errs.append(f"beat {i}: silent beat needs dur")
        sh = b.get("shot", {})
        if sh.get("kind") not in SHOT_KINDS:
            errs.append(f"beat {i}: bad shot kind {sh.get('kind')}")
        if sh.get("on") not in ids | {"group"}:
            errs.append(f"beat {i}: shot subject {sh.get('on')} not in cast")
        for a in b.get("acts", []):
            if a.get("do") not in ACTS:
                errs.append(f"beat {i}: unknown act {a.get('do')}")
            elif ACTS[a["do"]] and a.get("arg") not in ACTS[a["do"]]:
                errs.append(f"beat {i}: bad arg {a.get('arg')} for {a['do']}")
            if a.get("who") not in ids:
                errs.append(f"beat {i}: act by {a.get('who')} not in cast")
            if a.get("do") == "look" and a.get("arg") not in ids:
                errs.append(f"beat {i}: look needs arg = a cast id")
            if a.get("do") == "walk" and not a.get("to") and a.get("arg") not in ids | set(PL):
                errs.append(f"beat {i}: walk needs arg = a cast id or a place of this set {sorted(PL)}")
            if a.get("do") == "hop" and a.get("arg") and a["arg"] not in ids | set(PL):
                errs.append(f"beat {i}: hop arg must be a cast id or place to hop toward")
            if a.get("do") == "turn":
                try:
                    float(a.get("arg"))
                except (TypeError, ValueError):
                    errs.append(f"beat {i}: turn needs arg = degrees")
            if a.get("do") in ("puff", "pop", "hop", "deflate") and a.get("who") not in PROPS:
                errs.append(f"beat {i}: {a['do']} only works on a Popper")
        for s in b.get("sfx", []):
            if not voice_sfx_exists(s["name"]):
                errs.append(f"beat {i}: unknown sfx {s['name']}")
    return errs


ROOT = Path(__file__).resolve().parents[2]
SFX_DIRS = [ROOT / "assets/sfx", ROOT / "vendor/kmilo93sd__agent-video-editor/skills/editing-videos/library/sfx",
            ROOT / "vendor/kmilo93sd__agent-video-editor/skills/editing-videos/library/music"]


def sfx_path(name: str) -> Path | None:
    for d in SFX_DIRS:
        for ext in (".wav", ".mp3", ".ogg"):
            p = d / f"{name}{ext}"
            if p.exists():
                return p
    return None


def voice_sfx_exists(name: str) -> bool:
    return sfx_path(name) is not None


def plan(stage: dict) -> dict:
    errs = validate(stage)
    if errs:
        raise StageError("; ".join(errs))
    ids = [c["id"] for c in stage["cast"]]
    chars = [i for i in ids if i in CHARACTERS]
    t = 0.05
    beats, lines, sfx, acts, shots = [], [], [], [], []
    prev_who = None
    for i, b in enumerate(stage["beats"]):
        t += breath(prev_who, b.get("who"), b) if i else 0
        if b.get("who"):
            prev_who = b["who"]
        if b.get("who"):
            vo = voice.line(b["who"], b["line"])
            lead = vo["words"][0]["s"] if vo["words"] else 0
            dur = vo["speech_end"] - lead
            words = [{"w": w["w"], "s": round(t + w["s"] - lead, 3), "e": round(t + w["e"] - lead, 3)} for w in vo["words"]]
            lines.append({"who": b["who"], "t0": round(t, 3), "t1": round(t + dur, 3), "caption": vo["caption"],
                          "keyword": b.get("keyword"),
                          "words": words, "audio": vo["file"], "audio_at": round(t - lead, 3),
                          "voice_issues": [i["kind"] for i in vo.get("listen", {}).get("audio", [])]
                          + [("misheard " if (len(voice._norm(w)) >= 5 or w.isupper() or
                              voice._norm(w) == voice._norm(b.get("keyword") or "")) else "misheard? ") + w
                             for w in vo.get("listen", {}).get("missing", [])]
                          + (["pronunciation unchecked"] if vo.get("listen", {}).get("unchecked") else [])})
        else:
            dur, words = float(b["dur"]), []
        t0, t1 = t, t + dur
        beats.append({"i": i, "t0": round(t0, 3), "t1": round(t1, 3), "who": b.get("who"), "words": words})
        b_acts = list(b.get("acts", []))
        for a in list(b_acts):   # every pop is set up by a visible puff (frame review: "the explosion comes out of nowhere")
            if a.get("do") == "pop" and not any(x.get("do") == "puff" and x.get("who") == a["who"] for x in b_acts):
                already = any(x["do"] == "puff" and x["who"] == a["who"] and x["t"] > t0 - 1.5 for x in acts)
                if not already:
                    b_acts.append({"who": a["who"], "do": "puff", "at": float(a.get("at", 0)) - 0.7, "dur": 0.68})
        for a in b_acts:
            at = t0 + (dur if a.get("at") == "end" else float(a.get("at", 0)))
            at = max(at, 0.0)
            acts.append({**a, "t": round(at, 3)})
            if AUTO_SFX.get(a["do"]) and not a.get("silent"):
                lead_in = 0.9 if a["do"] == "puff" else 0
                sfx.append({"t": round(max(0, at - lead_in + (0.05 if a["do"] == "puff" else 0)), 3), "name": AUTO_SFX[a["do"]]})
        for s in b.get("sfx", []):
            at = t0 + (dur if s.get("at") == "end" else float(s.get("at", 0)))
            sfx.append({"t": round(at, 3), "name": s["name"]})
        t = t1 + b.get("hold", 0)
    end = round(t + stage.get("tail", 0.6), 3)

    # shots: one per beat, spanning to the next beat; split anything longer than MAX_SHOT
    for k, b in enumerate(stage["beats"]):
        sh = dict(b["shot"])
        # while someone talks the camera is on them (frame review: "wrong speaker" twice); listeners only via "react"
        if any(a.get("do") == "pop" for a in b.get("acts", [])) and sh.get("kind") == "wide":
            # the pop is the gag: frame the Popper and whoever it hits, not the whole square
            sh = {**sh, "kind": "two", "on": next(a["who"] for a in b["acts"] if a.get("do") == "pop")}
        narr = b.get("who") == NARRATOR
        if b.get("who") and not narr and sh.get("on") not in (b["who"], "group") and sh.get("kind") in ("close", "reaction", "medium", "low", "two"):
            sh["on"] = b["who"]
            if sh["kind"] == "reaction":
                sh["kind"] = "close"
        s0 = 0.0 if k == 0 else beats[k]["t0"] - 0.04   # cut a hair before the line: J-cut feel
        s1 = beats[k + 1]["t0"] - 0.04 if k + 1 < len(beats) else end
        words = beats[k]["words"]
        punch_t = words[-1]["s"] if (b.get("punch") and words) else None
        segs = [(s0, s1, sh)]
        if narr and words and s1 - s0 > (FIRST_CUT_BY if k == 0 else MAX_SHOT * 1.25):
            # narration: keep the picture moving, a new angle every ~MAX_SHOT, each cut on a word
            # (the hook shot cuts by FIRST_CUT_BY, like every other first shot)
            first = FIRST_CUT_BY - 0.3 if k == 0 else (s1 - s0) / (int((s1 - s0) // MAX_SHOT) + 1)
            n = 1 + max(1, round((s1 - s0 - first) / MAX_SHOT + 0.5))
            step = (s1 - s0 - first) / max(n - 1, 1)
            cuts = [s0]
            for j in range(1, n):
                target = s0 + first + (j - 1) * step
                w = min(words, key=lambda x: abs(x["s"] - target))["s"] - 0.02
                if w - cuts[-1] > 0.8 and s1 - w > 0.8:
                    cuts.append(w)
            cuts.append(s1)
            cycle = {"close": ["close", "medium", "two"], "medium": ["medium", "close", "wide"], "two": ["two", "close", "medium"],
                     "wide": ["wide", "medium", "close"], "low": ["low", "close", "medium"], "reaction": ["close", "medium", "two"]}
            kinds = cycle.get(sh.get("kind"), ["medium", "close", "wide"])
            segs = [(cuts[j], cuts[j + 1], {**sh, "kind": kinds[j % 3] if sh.get("on") != "group" or j % 3 != 1 else "wide",
                                            "side": round((sh.get("side") or 0.3) * (-1) ** j, 2), "whip_in": sh.get("whip_in") and j == 0})
                    for j in range(len(cuts) - 1)]
        elif k == 0 and s1 - s0 > FIRST_CUT_BY and words:
            # hook line: cut by FIRST_CUT_BY to a new angle of the SAME speaker (a cutaway here confuses who's talking)
            cut = min((w["s"] for w in words if w["s"] > 0.7), key=lambda x: abs(x - 1.25), default=FIRST_CUT_BY)
            alt = {**sh, "kind": "medium" if sh.get("kind") == "close" else "close",
                   "side": -(sh.get("side") or 0.3), "whip_in": False}
            segs = [(s0, cut - 0.02, sh), (cut - 0.02, s1, alt)]
        elif s1 - s0 > (MAX_SHOT if not words else CUTAWAY_MIN):
            # cut to a listener only when the stage asks for it (frame review, twice: unrequested cutaways read as
            # "the wrong character is talking" with captions on). Otherwise: a new angle on the speaker.
            listener = b.get("react")
            if words and not listener and len(words) >= 4:
                cut = min(words[len(words) // 3:], key=lambda w: abs(w["s"] - (s0 + (s1 - s0) / 2)))["s"] - 0.02
                alt = {**sh, "kind": "close" if sh.get("kind") in ("medium", "two", "wide") else "medium",
                       "on": (b.get("who") if not narr else None) or sh.get("on"), "side": -(sh.get("side") or 0.3), "whip_in": False}
                segs = [(s0, cut, sh), (cut, s1, alt)] if cut - s0 > 0.6 and s1 - cut > 0.6 else segs
            elif words and listener and len(words) >= 4 and k > 0:
                mid = min(words[len(words) // 3:], key=lambda w: abs(w["s"] - (s0 + MAX_SHOT * 0.7)))["s"]
                back = words[-1]["s"] - 0.05 if punch_t else words[max(len(words) * 2 // 3, 1)]["s"]
                if back - mid < 0.5:
                    back = min(s1 - 0.3, mid + 0.8)
                react = {"kind": "reaction", "on": listener, "side": -sh.get("side", 0) or 0.4}
                alt = {**sh, "side": -(sh.get("side") or 0.3), "whip_in": False}
                segs = [(s0, mid, sh), (mid, back, react), (back, s1, alt)]
                if s1 - back < 0.6:      # no tiny tail shot: stay on the reaction
                    segs = [(s0, mid, sh), (mid, s1, react)]
                if mid - s0 < 0.6:       # no tiny head shot either
                    segs = [(s0, segs[1][1], react)] + segs[2:] if len(segs) > 2 else [(s0, s1, sh)]
            else:   # no listener/too few words: alternate angles every MAX_SHOT
                n = int((s1 - s0) // MAX_SHOT) + 1
                step = (s1 - s0) / n
                segs = [(s0 + j * step, s0 + (j + 1) * step, {**sh, "side": (sh.get("side") or 0) * (-1) ** j + 0.15 * j,
                                                             "whip_in": sh.get("whip_in") and j == 0})
                        for j in range(n)]
        for (a, c, spec) in segs:
            shot = {"t0": round(a, 3), "t1": round(c, 3), **spec}
            if punch_t and a <= punch_t < c:
                shot["punch_at"] = round(punch_t, 3)
            if b.get("shake") is not None:
                st = beats[k]["t0"] + float(b["shake"]) if not isinstance(b["shake"], bool) else beats[k]["t0"]
                if a <= st < c:
                    shot["shake_at"] = round(st, 3)
            shots.append(shot)
            if spec.get("whip_in"):
                sfx.append({"t": round(max(0, a - 0.12), 3), "name": "whoosh-short"})
    # button: if the picture would sit still after the last word, cut to a listener's face for the tail
    last = shots[-1] if shots else None
    last_line = max(lines, key=lambda l: l["t1"]) if lines else None
    if last and last_line and stage.get("end_react", True) and last["t1"] - last_line["t1"] > 0.5 \
            and last_line["t1"] + 0.1 - last["t0"] > 0.6:
        who = stage.get("end_react") if isinstance(stage.get("end_react"), str) else \
            next((c for c in chars if c != last_line["who"]), None)
        if who:
            cut = round(last_line["t1"] + 0.1, 3)
            shots.append({"t0": cut, "t1": last["t1"], "kind": "reaction", "on": who, "side": 0.3, "punch_at": round(cut + 0.15, 3)})
            last["t1"] = cut
    # merge back-to-back shots of the same framing (a cut to the identical angle reads as a jump cut)
    merged = []
    for sh in shots:
        if merged and merged[-1]["kind"] == sh["kind"] and merged[-1]["on"] == sh["on"] and not sh.get("whip_in"):
            prev = merged[-1]
            prev["t1"] = sh["t1"]
            for k in ("punch_at", "shake_at"):
                if sh.get(k) is not None and prev.get(k) is None:
                    prev[k] = sh[k]
            continue
        merged.append(sh)
    # vary repeated angles on the same subject so cutting back to someone never looks identical
    seen = {}
    for sh in merged:
        key = (sh["kind"], sh["on"])
        n = seen.get(key, 0)
        if n:
            base = float(sh.get("side") or 0.3)
            sh["side"] = round([base, -base * 0.5, base * 0.4 + 0.2][n % 3], 2)
        seen[key] = n + 1
    shots = merged
    return {"title": stage.get("title", ""), "set": stage.get("set") or setlist.DEFAULT, "mode": stage.get("mode", "comedy"), "end": end, "cast": stage["cast"], "beats": beats, "lines": lines,
            "shots": shots, "acts": acts, "sfx": sorted(sfx, key=lambda s: s["t"]), "music": stage.get("music")}


def qc(tl: dict) -> dict:
    """Deterministic pacing checks on the planned edit."""
    lens = [s["t1"] - s["t0"] for s in tl["shots"]]
    fails, warns = [], []
    if tl["shots"] and tl["shots"][0]["t1"] > FIRST_CUT_BY + 0.01:
        fails.append(f"first cut at {tl['shots'][0]['t1']:.2f}s (hook shot must cut by {FIRST_CUT_BY}s)")
    for s, d in zip(tl["shots"], lens):
        if d > MAX_SHOT + 0.25:
            warns.append(f"shot {s['t0']:.2f}-{s['t1']:.2f}s is {d:.2f}s long")
        if d < 0.35:
            warns.append(f"shot {s['t0']:.2f}s is only {d:.2f}s: may read as a glitch")
    # dead air: gaps between lines with no sfx or action covering them
    ls = sorted(tl["lines"], key=lambda l: l["t0"])
    for a, b in zip(ls, ls[1:]):
        gap0, gap1 = a["t1"], b["t0"]
        busy = any(gap0 <= x["t"] <= gap1 for x in tl["sfx"]) or any(gap0 <= x["t"] <= gap1 for x in tl["acts"])
        if gap1 - gap0 > 0.9 and not busy:
            fails.append(f"dead air {gap0:.2f}-{gap1:.2f}s: nothing said, heard or happening")
    for ln in tl["lines"]:   # speaking rate: kids 8-14 lose a rule said faster than ~3.4 words/s
        n, d = len(ln.get("words") or ln["caption"].split()), ln["t1"] - ln["t0"]
        if n >= 4 and d > 0:
            wps = n / d
            if wps > 4.0:
                fails.append(f"line {ln['t0']:.2f}s {ln['caption'][:30]!r} is rushed ({wps:.1f} words/s; kids follow <= 3.4)")
            elif wps > 3.4:
                warns.append(f"line {ln['t0']:.2f}s {ln['caption'][:30]!r} is fast ({wps:.1f} words/s)")
            elif wps < 1.5:
                warns.append(f"line {ln['t0']:.2f}s {ln['caption'][:30]!r} drags ({wps:.1f} words/s)")
    for ln in tl["lines"]:   # after 3 takes; a chopped or misheard word is something a viewer hears
        for v in ln.get("voice_issues", []):
            (warns if v.startswith(("pronunciation unchecked", "misheard?")) else fails).append(f"voice {ln['t0']:.2f}s {ln['caption'][:30]!r}: {v}")
    return {"passed": not fails, "fails": fails, "warnings": warns, "shots": len(lens),
            "avg_shot_s": round(sum(lens) / max(len(lens), 1), 2), "runtime_s": tl["end"]}


if __name__ == "__main__":
    st = json.loads(Path(sys.argv[1]).read_text())
    tl = plan(st)
    tl["qc"] = qc(tl)
    Path(sys.argv[2]).write_text(json.dumps(tl, indent=1, ensure_ascii=False))
    print(json.dumps(tl["qc"], indent=1))
