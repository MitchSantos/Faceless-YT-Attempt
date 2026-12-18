"""Our timeline (tools/animation/timeline.py) -> a Roblox Studio episode package (JSON).

The package is everything the Luau runtime (tools/studio/runtime/) needs to play one episode inside Roblox
Studio: the cast with their Roblox avatars, where they start, every action on a clock, and every shot with the
list of who MUST be in frame. Audio is not in Studio at all: voices, captions, SFX and music are added afterwards
from the same timeline (tools/studio/post.py), so picture and sound share one clock.

Rules carried over from the Blender director, decided here in plain Python so they are testable without Studio:
  - one pop = one victim: the nearest cast member within POP_RANGE goes flat and bounces back up ~1.2 s later
    (sooner if they're about to speak), others within FLINCH_RANGE step back;
  - a pop is filmed with the face of whoever just spoke (the cold viewers never linked an unseen lie to its pop);
  - whoever talks is in the shot; a line naming a prop shows the prop.

  python -m tools.studio.package episodes/<slug>/timeline.json [out.json]
"""
from __future__ import annotations

import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/animation"))
import setlist  # noqa: E402

STUDS = 2.6            # one of our Blender units in Roblox studs (an R15 avatar is ~5.2 studs tall)
POP_RANGE = 1.6        # our units, same as the Blender director
FLINCH_RANGE = 2.4
WALK_SPEED = 1.6       # our units per second when a walk has no dur
STOP_SHORT = 0.9       # a walk to a person stops this far from them
PROPS = {"bop"}


def load_cast_looks() -> dict:
    return json.loads((ROOT / "series/studio_cast.json").read_text())


def _place(tl: dict, name) -> tuple[float, float] | None:
    if isinstance(name, (list, tuple)):
        return float(name[0]), float(name[1])
    return setlist.places(tl.get("set")).get(name)


class Positions:
    """Where each cast member stands at time t: start spot, then the end of every walk/hop/step_back."""

    def __init__(self, tl: dict):
        self.moves: dict[str, list[tuple[float, float, tuple[float, float]]]] = {}
        start = {c["id"]: (float(c["x"]), float(c["y"])) for c in tl["cast"]}
        self.start = start
        for a in sorted(tl["acts"], key=lambda a: a["t"]):
            who, do = a["who"], a["do"]
            if who not in start:
                continue
            p0 = self.at(who, a["t"])
            tgt = None
            if do == "walk":
                tgt = _place(tl, a.get("to") or a.get("arg"))
                if tgt is None and a.get("arg") in start:   # walk up to someone, stop a little short
                    o = self.at(a["arg"], a["t"])
                    d = math.dist(p0, o)
                    k = max(0.0, (d - STOP_SHORT) / d) if d > 0 else 0
                    tgt = (p0[0] + (o[0] - p0[0]) * k, p0[1] + (o[1] - p0[1]) * k)
                dur = float(a.get("dur") or (math.dist(p0, tgt) / WALK_SPEED if tgt else 0))
            elif do == "hop" and a.get("arg"):
                o = _place(tl, a["arg"]) or (self.at(a["arg"], a["t"]) if a["arg"] in start else None)
                if o:
                    d = math.dist(p0, o)
                    step = min(0.6, max(0.0, d - 0.5))
                    tgt = (p0[0] + (o[0] - p0[0]) / d * step, p0[1] + (o[1] - p0[1]) / d * step) if d > 0 else p0
                dur = 0.38
            elif do == "step_back":
                tgt, dur = (p0[0], p0[1] + 0.35), 0.3
            if tgt:
                a["_to"] = [round(tgt[0], 3), round(tgt[1], 3)]
                a["_dur"] = round(dur, 3)
                self.moves.setdefault(who, []).append((a["t"], a["t"] + dur, tgt))

    def at(self, who: str, t: float) -> tuple[float, float]:
        p = self.start[who]
        for t0, t1, tgt in self.moves.get(who, []):
            if t >= t1:
                p = tgt
            elif t > t0:
                k = (t - t0) / max(t1 - t0, 1e-6)
                return (p[0] + (tgt[0] - p[0]) * k, p[1] + (tgt[1] - p[1]) * k)
        return p


def derive_acts(tl: dict, pos: Positions) -> list[dict]:
    """The acts the Blender director added on its own: pop victims, flinches, getting back up, talking."""
    acts = [dict(a) for a in tl["acts"]]
    people = [c["id"] for c in tl["cast"] if c["id"] not in PROPS]
    extra = []
    for a in tl["acts"]:
        if a["do"] != "pop" or a["who"] not in PROPS:
            continue
        t = a["t"]
        scripted = any(x["do"] == "knocked_over" and abs(x["t"] - t) < 0.4 for x in tl["acts"])
        bp = pos.at(a["who"], t)
        dists = sorted((math.dist(pos.at(c, t), bp), c) for c in people)
        victim = dists[0][1] if dists and dists[0][0] < POP_RANGE and not scripted else None
        for d, c in dists:
            told = any(x["who"] == c and x["do"] in ("knocked_over", "step_back") and abs(x["t"] - t) < 0.4
                       for x in tl["acts"])
            if told:
                continue
            if c == victim:
                extra.append({"who": c, "do": "knocked_over", "t": round(t + 0.03, 3), "from": a["who"], "_auto": True})
                nxt = min((ln["t0"] - 0.45 for ln in tl["lines"] if ln["who"] == c and ln["t0"] > t), default=1e9)
                if not any(x["who"] == c and x["do"] == "get_up" and t < x["t"] <= t + 1.6 for x in tl["acts"]):
                    extra.append({"who": c, "do": "get_up", "t": round(max(t + 0.7, min(t + 1.2, nxt)), 3), "_auto": True})
            elif d < FLINCH_RANGE:
                extra.append({"who": c, "do": "step_back", "t": round(t + 0.03, 3), "_auto": True})
    for x in acts:   # a scripted fall needs a cause to fly away from
        if x["do"] == "knocked_over" and "from" not in x:
            src = next((p["who"] for p in tl["acts"] if p["do"] == "pop" and abs(p["t"] - x["t"]) < 0.4), None)
            if src:
                x["from"] = src
    for ln in tl["lines"]:   # talking: the runtime bobs the head and gestures, unless the body is busy
        if ln["who"] in people:
            extra.append({"who": ln["who"], "do": "talk", "t": ln["t0"], "dur": round(ln["t1"] - ln["t0"], 3), "_auto": True})
    out = sorted(acts + extra, key=lambda a: a["t"])
    return out


def shot_subjects(tl: dict, acts: list[dict]) -> list[dict]:
    """Each shot's list of who must be visible, in priority order (the first one is who the camera favours)."""
    people = {c["id"] for c in tl["cast"]}
    shots = []
    for s in tl["shots"]:
        t0, t1 = s["t0"], s["t1"]
        must = [] if s["on"] == "group" else [s["on"]]
        speaking = [ln for ln in tl["lines"] if ln["who"] in people and min(t1, ln["t1"]) - max(t0, ln["t0"]) > 0.3]
        for ln in speaking:
            if ln["who"] not in must:
                must.append(ln["who"])
            for pid in PROPS & people:   # RULE 9: a line naming a prop shows the prop
                if pid in re.findall(r"\w+", ln["caption"].lower()) and pid not in must:
                    must.append(pid)
        for a in acts:
            if t0 - 0.05 <= a["t"] < t1 and a["do"] in ("pop", "knocked_over", "puff", "deflate") and a["who"] not in must:
                must.append(a["who"])
            if a["do"] == "pop" and t0 - 0.05 <= a["t"] < t1:   # RULE 8: the liar's face is in the pop's frame
                prev = [ln for ln in tl["lines"] if ln["who"] in people - PROPS and ln["t1"] <= a["t"] + 0.2
                        and a["t"] - ln["t1"] < 2.0]
                if prev:
                    liar = max(prev, key=lambda ln: ln["t1"])["who"]
                    if liar not in must:
                        must.append(liar)
        speaker = max(speaking, key=lambda ln: min(t1, ln["t1"]) - max(t0, ln["t0"]))["who"] if speaking else None
        kind = s["kind"]
        if len(must) > 1 and kind in ("close", "reaction", "low"):
            kind = "two"           # more than one face must read: widen
        if s["on"] == "group" or not must:
            must, kind = [c["id"] for c in tl["cast"]], "wide" if kind not in ("medium", "two") else kind
        shots.append({"t0": round(t0, 3), "t1": round(t1, 3), "kind": kind, "must": must, "favour": speaker or must[0],
                      "side": float(s.get("side") or 0), "push": float(s.get("push") or 0.1),
                      "shake_at": s.get("shake_at"), "punch_at": s.get("punch_at"), "whip_in": bool(s.get("whip_in"))})
    return shots


def build(tl: dict) -> dict:
    looks = load_cast_looks()
    pos = Positions(tl)
    acts = derive_acts(tl, pos)
    for a in acts:   # moves computed on the original acts: copy their resolved targets across
        src = next((o for o in tl["acts"] if o is not a and o["who"] == a["who"] and o["do"] == a["do"]
                    and o["t"] == a["t"] and "_to" in o), None)
        if src:
            a["_to"], a["_dur"] = src["_to"], src["_dur"]
    for a in acts:   # step_backs the rules added need a target too
        if a["do"] == "step_back" and "_to" not in a:
            p = pos.at(a["who"], a["t"])
            a["_to"], a["_dur"] = [round(p[0], 3), round(p[1] + 0.35, 3)], 0.3
    places = setlist.places(tl.get("set"))
    cast = []
    for c in tl["cast"]:
        look = looks["cast"].get(c["id"], {})
        cast.append({"id": c["id"], "x": c["x"], "y": c["y"], "face": c.get("face", 0),
                     "kind": "prop" if c["id"] in PROPS else "avatar", "look": look})
    lines = [{"who": ln["who"], "t0": ln["t0"], "t1": ln["t1"], "caption": ln["caption"]} for ln in tl["lines"]]
    return {
        "format": 1,
        "title": tl.get("title"),
        "set": tl.get("set") or "square",
        "map": looks.get("maps", {}).get(tl.get("set") or "square"),
        "places": {k: list(v) for k, v in places.items()},
        "studs": STUDS,
        "end": tl["end"],
        "cast": cast,
        "acts": [{k: v for k, v in a.items() if k not in ("at",)} for a in acts],
        "lines": lines,
        "shots": shot_subjects(tl, acts),
        "anims": json.loads((ROOT / "tools/studio/anims.json").read_text()),
        "yaw_limit_deg": {"workshop": 100}.get(tl.get("set")),
    }


def main():
    tl_path = Path(sys.argv[1])
    out = Path(sys.argv[2]) if len(sys.argv) > 2 else tl_path.with_name("studio_package.json")
    pkg = build(json.loads(tl_path.read_text()))
    out.write_text(json.dumps(pkg, indent=1, ensure_ascii=False))
    print(f"wrote {out}: {len(pkg['cast'])} cast, {len(pkg['acts'])} acts, {len(pkg['shots'])} shots, {pkg['end']:.1f}s")


if __name__ == "__main__":
    main()
