"""Stager: an approved script (final.json) -> an animation stage plan the director can render.

The stager is a separate isolated call. It only chooses HOW each beat is shown (shot, actions, sounds).
It never touches the words: lines, delivery tags and holds are copied from the script by code, so nothing
the gauntlet approved can drift. Positions on the set are fixed slots, also by code.

  python -m tools.gauntlet.stage scripts/<slug>/final.json OUT.stage.json
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from . import gates, llm

sys.path.insert(0, str(llm.ROOT / "tools/animation"))
import setlist  # noqa: E402
import timeline as T  # noqa: E402

MUSIC = sorted(p.stem for p in (llm.ROOT / "vendor/kmilo93sd__agent-video-editor/skills/editing-videos/library/music").glob("*.mp3"))
SFX = sorted({p.stem for d in T.SFX_DIRS[:2] for p in d.glob("*.wav")} - {"ambience-office-busy-45s", "ambience-office-hvac-45s"})
SLOTS = [(-0.9, 0.0, -15), (1.9, 0.9, 35), (0.5, 2.0, 5)]   # speaker positions, tested framings
BOP_SLOT = (-0.55, -0.95)

ACT = {"type": "object", "additionalProperties": False, "required": ["who", "do", "at"],
       "properties": {"who": {"type": "string"}, "do": {"type": "string", "enum": sorted(T.ACTS)},
                      "arg": {"type": "string", "description": "pose: present|point|shrug|arms_up|hold_out|rest; brows: up|flat|down; look: who to look at; aura/beam/sparkle/ring: colour"},
                      "at": {"type": "number", "minimum": 0, "description": "seconds after the beat starts"},
                      "hold": {"type": "number", "minimum": 0, "maximum": 3}, "dur": {"type": "number", "minimum": 0, "maximum": 3},
                      "back": {"type": "number", "minimum": 0, "maximum": 3, "description": "pop: seconds until the Popper is back"}}}
SCHEMA = {
    "type": "object", "additionalProperties": False, "required": ["music", "beats", "unstageable"],
    "properties": {
        "music": {"type": "string", "enum": MUSIC},
        "beats": {"type": "array", "items": {
            "type": "object", "additionalProperties": False, "required": ["i", "shot", "acts"],
            "properties": {
                "i": {"type": "integer", "description": "beat index from the numbered script"},
                "shot": {"type": "object", "additionalProperties": False, "required": ["kind", "on"],
                         "properties": {"kind": {"type": "string", "enum": sorted(T.SHOT_KINDS)},
                                        "on": {"type": "string", "description": "cast id or 'group'"},
                                        "side": {"type": "number", "minimum": -1, "maximum": 1},
                                        "push": {"type": "number", "minimum": 0, "maximum": 0.5},
                                        "whip_in": {"type": "boolean"}}},
                "acts": {"type": "array", "items": ACT},
                "sfx": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["name", "at"],
                                                   "properties": {"name": {"type": "string", "enum": SFX},
                                                                  "at": {"type": "number", "minimum": 0}}}},
                "punch": {"type": "boolean", "description": "snap zoom on the last word"},
                "shake": {"type": ["number", "null"], "description": "camera shake at this many seconds into the beat"},
                "react": {"type": ["string", "null"], "description": "who to cut to if the line is long"}}}},
        "unstageable": {"type": "array", "items": {"type": "object", "additionalProperties": False, "required": ["i", "reason"],
                                                   "properties": {"i": {"type": "integer"}, "reason": {"type": "string"}}}},
    },
}

SYSTEM = """You are the director of a blocky cartoon Short. You get an approved script and turn each beat into staging for our animation engine.
You do NOT change any words. You decide, per beat: the shot, the actions, extra sound effects, snap zooms and shakes.

Engine vocabulary (anything else will be rejected):
- Shot kinds: close (face), reaction (listener's face), two (two characters), wide (everyone), low (low angle, for someone on the ground or a hero moment). "on" = the cast id the camera looks at, or "group". side = -1..1 swings the camera left/right; vary it so cutting back to the same person never looks identical. push = slow push-in (0.1 normal, 0.3 dramatic). whip_in = arrive with a whip pan (use for a surprise or a change of topic, at most twice).
- Acts: pose(arg present|point|shrug|arms_up|hold_out|rest, hold seconds), look(arg = cast id), jump, nod, shake_head,
  walk(arg = cast id to walk up to, or one of the PLACES ON THIS SET listed with the script; dur seconds), step_back (startled), turn(arg = degrees, 0 = facing camera),
  blink, wink, brows(arg up|flat|down), knocked_over (always lands on the back, face up), get_up (after being knocked over), frazzle (hair),
  and for Poppers only: hop(optional arg = cast id or place to hop toward), puff(dur), pop(back = seconds until it is back).
- Effects (arg = colour: gold|cyan|pink|green|purple|red|white): aura(dur) = a glowing power-up aura that follows the character;
  beam(dur) = a pillar of light from the sky onto them; sparkle = a burst of glints around their head; ring = a shockwave ring
  on the ground; flash (no arg) = the whole frame flashes white. They come with their own sounds. Use them for real story
  moments (a power-up, a discovery, a reveal, a transformation), at most 2-3 per Short: if everything glows, nothing does.
  Pops, falls and landings already get sparks and dust automatically.
  A pop automatically knocks flat (and frazzles) every character within about 1.5 m of the Popper; they stay down until you add get_up.
  "at" is seconds after the beat starts. Talking, blinking, idle motion and listeners looking at the speaker are AUTOMATIC: don't add them.
- Sounds: jump, hop, pop, puff and knocked_over get their sound automatically. Add sfx only for extra comic punctuation (a ding when someone has an idea, error buzz for a failed plan, a stinger on the button). Less is more: at most one extra sound every 2-3 seconds.
- punch: snap zoom on the last word of the line. Use on punchlines and deadpan reactions, not on every line.
- shake: camera shake for impacts (pops, falls).
- One music bed for the whole Short: playful for gags, tension tracks only for fake-suspense.

NARRATOR beats (story mode, who = narrator): the narrator is a voice, not on screen. Frame what the narration is about:
"on" = the character the line describes, or group. Narration is where the story moves, so stage the action it describes
(walks, reactions, effects) during it, vary shot kinds, and let character lines land in close-ups. A hero/power moment = low.
Editing principles: cut on every line, show the listener's face for reactions (comedy lives in reactions), wide shot when something physical happens so the viewer understands the geography, close-up for the punch. The first shot must be a close or two with immediate motion.
If a beat's ON SCREEN action cannot be shown with this vocabulary, stage the closest version AND list it in "unstageable" with the reason. Be honest: a writer will fix it."""


def speaker_id(name: str | None) -> str:
    sp = (name or "").strip().lower()
    return T.NARRATOR if sp in ("narrador", "narradora", "narrator") else sp


def script_to_stage_base(script: dict) -> tuple[dict, list[str]]:
    """The deterministic half: cast, slots, lines, delivery tags, holds."""
    voices = json.loads((llm.ROOT / "series/voices.json").read_text())["cast"]
    errs, beats = [], []
    names = []
    for b in script["beats"]:
        sp = speaker_id(b.get("speaker"))
        if sp == T.NARRATOR:   # a voice, not a body: no slot on the set
            if sp not in voices:
                errs.append("no narrator voice in series/voices.json")
            continue
        if b.get("line") and sp not in ("sfx", ""):
            if sp not in voices:
                errs.append(f"speaker {b['speaker']} has no voice in series/voices.json")
            elif sp not in names:
                names.append(sp)
    for c in script.get("cast", []):
        c = c.strip().lower()
        if c in T.CHARACTERS and c not in names:
            names.append(c)
    if len(names) > len(SLOTS):
        errs.append(f"{len(names)} speaking characters; the set has {len(SLOTS)} slots")
    cast = [{"id": n, "x": SLOTS[k][0], "y": SLOTS[k][1], "face": SLOTS[k][2]} for k, n in enumerate(names[:len(SLOTS)])]
    if any("bop" in (c.lower()) for c in script.get("cast", [])) or any("bop" in (b.get("action") or "").lower() for b in script["beats"]):
        cast.append({"id": "bop", "x": BOP_SLOT[0], "y": BOP_SLOT[1]})
    for b in script["beats"]:
        sp = speaker_id(b.get("speaker"))
        # only [bracketed] v3 tags reach the voice: a writer's "[indignant] then [surprised]" made Pip
        # say an English "then" (heard as "Damn!") and put it in the captions
        tag = " ".join(re.findall(r"\[[^\]]*\]", b.get("delivery") or ""))
        if b.get("line") and sp in voices:
            beat = {"who": sp, "line": f"{tag} {b['line']}".strip()}
            if b.get("keyword"):
                beat["keyword"] = b["keyword"]
        else:
            beat = {"who": None, "dur": float(b.get("visual_only_s") or 1.0)}
        if b.get("hold_after_s"):
            beat["hold"] = float(b["hold_after_s"])
        beats.append(beat)
    st_set = script.get("set") or setlist.DEFAULT
    if st_set not in setlist.SETS:
        errs.append(f"unknown set {st_set}")
    return {"title": script["title"], "set": st_set, "mode": script.get("mode", "comedy"), "cast": cast, "beats": beats, "tail": 0.7}, errs


def numbered(script: dict) -> str:
    out = []
    for i, (s, e, b) in enumerate(gates.timeline(script)):
        say = f'{b["speaker"]}: "{b["line"]}"' if b.get("line") else "(no dialogue)"
        out.append(f"#{i} [{s:.1f}-{e:.1f}s] {say}\n    ON SCREEN: {b['action']}" + (f"\n    SFX: {b['sfx']}" if b.get("sfx") else ""))
    return "\n".join(out)


def merge(base: dict, staged: dict) -> dict:
    st = json.loads(json.dumps(base))
    st["music"] = staged["music"]
    by_i = {b["i"]: b for b in staged["beats"]}
    for i, b in enumerate(st["beats"]):
        s = by_i.get(i, {})
        b["shot"] = s.get("shot") or {"kind": "medium", "on": (b["who"] if b["who"] != T.NARRATOR else None) or "group"}
        b["acts"] = s.get("acts", [])
        if s.get("sfx"):
            b["sfx"] = s["sfx"]
        if s.get("punch"):
            b["punch"] = True
        if s.get("shake") is not None:
            b["shake"] = s["shake"]
        if s.get("react"):
            b["react"] = s["react"]
    return st


def stage(script: dict, feedback: str | None = None, tries: int = 3, model: str = "opus") -> dict:
    base, errs = script_to_stage_base(script)
    if errs:
        return {"stage": None, "errors": errs, "unstageable": []}
    ids = [c["id"] for c in base["cast"]]
    card = script.get("story_card")
    story = ""
    if card:   # the stager serves the story: every turn's visible effect must actually be seen
        story = llm.fence("story", json.dumps(card, ensure_ascii=False, indent=1)) + (
            "\nEach turn's visible_effect must be ON SCREEN in its beat, in a shot ON the character it happens to. "
            "Show the rule clearly the first time it is used. Don't add falls, pops or effects the story doesn't need: "
            "Bop's pop knocks flat ONLY the nearest person within 1.6 m (others within 2.4 m flinch back): hop Bop right next to whoever the story says gets hit, and keep that person closest. A puff that turns out wrong ends with 'deflate'. "
            "Nobody walks off or turns their back while saying their own line.\n")
    user = (story + llm.fence("script", numbered(script)) + f"\nCAST IDS ON SET: {ids}\nSET: {base['set']}: {setlist.get(base['set'])['desc']}\nPLACES ON THIS SET: {sorted(setlist.places(base['set']))}\nNumber of beats: {len(base['beats'])} (#0-#{len(base['beats']) - 1}).\n")
    if feedback:
        user += "\n" + llm.fence("notes-from-the-frame-review-of-the-last-render", feedback) + "\nRe-stage to fix these notes.\n"
    user += "\nStage every beat."
    errors: list[str] = []
    for _ in range(tries):
        out = llm.call(SYSTEM, user + ("\n\nYOUR LAST ATTEMPT WAS REJECTED:\n- " + "\n- ".join(errors) if errors else ""),
                       SCHEMA, model=model)
        st = merge(base, out)
        missing = sorted(set(range(len(st["beats"]))) - {b["i"] for b in out["beats"]})
        errors = T.validate(st) + ([f"beats not staged: {missing}"] if missing else [])
        if not errors:
            return {"stage": st, "errors": [], "unstageable": out["unstageable"]}
    return {"stage": None, "errors": errors, "unstageable": []}


if __name__ == "__main__":
    res = stage(json.loads(Path(sys.argv[1]).read_text()))
    if res["stage"]:
        Path(sys.argv[2]).write_text(json.dumps(res["stage"], indent=1, ensure_ascii=False))
    print(json.dumps({k: v for k, v in res.items() if k != "stage"}, indent=1, ensure_ascii=False))
