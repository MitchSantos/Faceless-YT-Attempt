"""Timeline -> Blender scene -> frames.

  python3 tools/animation/director.py TIMELINE.json --preview OUT_DIR      # one still per shot (+ hook frames)
  python3 tools/animation/director.py TIMELINE.json --render OUT_DIR       # every frame
Options: --res 540x960 (draft) | 720x1280 | 1080x1920 (final), --samples 8
"""
from __future__ import annotations

import argparse
import math
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import blocky as B  # noqa: E402
from timeline import PLACES  # noqa: E402


def build(tl: dict, seed: int = 7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rnd = random.Random(seed)
    B.world()
    actors, props = {}, {}
    for c in tl["cast"]:
        if c["id"] == "bop":
            props["bop"] = B.Popper(loc=(c["x"], c["y"], 0))
        else:
            actors[c["id"]] = B.Character(c["id"], loc=(c["x"], c["y"], 0), facing_deg=c.get("face", 0))
    end = tl["end"]

    def head(cid):
        if cid in props:
            return props[cid].root.location + Vector((0, 0, 0.45))
        a = actors[cid]
        return a.root.location + Vector((0, 0, 2.15 * a.root.scale.z))

    def group():
        pts = [head(c) for c in list(actors) + list(props)]
        return sum(pts, Vector()) / len(pts)

    # baseline life: breathing, natural blinks
    for cid, a in actors.items():
        a.idle(0, end, energy=1.4 if cid == "pip" else 0.7)
        t = rnd.uniform(0.6, 1.6)
        while t < end:
            a.blink(t)
            t += rnd.uniform(2.0, 3.6)
    # dialogue: speaker talks (word-timed), listeners look at the speaker, long lines get a gesture
    explicit_pose = {(x["who"], round(x["t"], 1)) for x in tl["acts"] if x["do"] == "pose"}
    for ln in tl["lines"]:
        sp = actors.get(ln["who"])
        if not sp:
            continue
        rel = [{"w": w["w"], "s": w["s"] - ln["t0"], "e": w["e"] - ln["t0"]} for w in ln["words"]]
        sp.talk(ln["t0"], ln["t1"], ln["caption"], loud=ln["who"] in ("pip", "bento", "lumi"), words=rel)
        for lid, la in actors.items():
            if lid != ln["who"]:
                la.look(ln["t0"] - 0.1, head(ln["who"]))
        others = [c for c in actors if c != ln["who"]]
        if others:
            sp.look(ln["t0"] - 0.05, head(others[0]))
        has_pose = any(w == ln["who"] and ln["t0"] - 0.3 <= t <= ln["t1"] for (w, t) in explicit_pose)
        if not has_pose and ln["t1"] - ln["t0"] > 1.4:
            sp.pose(ln["t0"] + 0.1, "shrug" if "?" in ln["caption"] else "point", hold=min(1.2, ln["t1"] - ln["t0"] - 0.4))
            sp.pose(ln["t1"] + 0.05, "rest")
    # scripted acts
    def spot(name):
        """A place or the current position of a cast member, as (x, y)."""
        if name in PLACES:
            return PLACES[name]
        ob = props[name].root if name in props else actors[name].root
        return (ob.location.x, ob.location.y)

    for a in sorted(tl["acts"], key=lambda x: x["t"]):
        who, do, t = a["who"], a["do"], a["t"]
        if who in props:
            p = props[who]
            if do == "hop":
                p.hop(t, toward=spot(a["arg"]) if a.get("arg") else None)
            elif do == "puff":
                p.puff(t, t + float(a.get("dur", 1.1)))
            elif do == "pop":
                p.pop(t, reappear=(t + float(a["back"])) if a.get("back") else None)
                # the poof rule: anyone close gets knocked flat (unless the stage already says so)
                for cid, ch in actors.items():
                    near = (ch.root.location.xy - p.root.location.xy).length < 1.6
                    told = any(x["who"] == cid and x["do"] == "knocked_over" and abs(x["t"] - t) < 0.4 for x in tl["acts"])
                    if near and not told and not getattr(ch, "_stand", None):
                        ch.knocked_over(t + 0.03)
                        ch.hair_frazzle(t + 0.03)
            continue
        c = actors[who]
        if do == "pose":
            c.pose(t, a["arg"], hold=float(a.get("hold", 0)))
        elif do == "look":
            c.look(t, head(a["arg"]))
        elif do == "jump":
            c.jump(t)
        elif do == "nod":
            c.nod(t)
        elif do == "shake_head":
            c.shake_head(t)
        elif do == "walk":
            if getattr(c, "_stand", None):   # can't walk while lying down: scramble up first
                c.get_up(t)
                t += 0.45
            to = a.get("to")
            if to is None:  # walk toward someone (stopping a metre short) or to a place
                gx, gy = spot(a["arg"])
                here = c.root.location
                d = Vector((gx - here.x, gy - here.y, 0))
                stop = 0.0 if a["arg"] in PLACES else 1.0
                step = d - d.normalized() * stop if d.length > stop else Vector()
                to = (here.x + step.x, here.y + step.y)
                if d.length > 0.1:
                    c.turn(t, math.degrees(math.atan2(d.x, -d.y)), ease=0.15)
            c.walk(t, to, float(a.get("dur", 1.0)))
        elif do == "turn":
            c.turn(t, float(a["arg"]))
        elif do == "blink":
            c.blink(t)
        elif do == "brows":
            c.set_brows(t, a["arg"])
        elif do == "knocked_over":
            c.knocked_over(t, back=a.get("arg") != "front")
        elif do == "get_up":
            c.get_up(t)
        elif do == "step_back":
            c.step_back(t)
        elif do == "wink":
            c.wink(t)
        elif do == "frazzle":
            c.hair_frazzle(t)
    # cameras: aim where the subject actually IS at that moment (after jumps, walks, falls)
    sc = bpy.context.scene

    def live_head(cid, t):
        sc.frame_set(B.sec(t))
        if cid in props:
            return props[cid].body.matrix_world.translation + Vector((0, 0, 0.3))
        hd = actors[cid].head
        return hd.matrix_world @ Vector((0, 0, 0.4))

    def live_group(t):
        pts = [live_head(c, t) for c in list(actors) + list(props)]
        return sum(pts, Vector()) / len(pts)

    for n, s in enumerate(tl["shots"]):
        mid = s["t0"] + min(0.3, (s["t1"] - s["t0"]) / 2)
        tgt = live_group(mid) if s["on"] == "group" else live_head(s["on"], mid)
        if s["kind"] == "two" and s["on"] != "group":
            others = [c for c in list(actors) + list(props) if c != s["on"]]
            if others:
                near = min(others, key=lambda c: (live_head(c, mid).xy - tgt.xy).length)
                tgt = (tgt + live_head(near, mid)) / 2
        if s["kind"] in ("medium", "two", "wide") and s["on"] != "group":
            tgt = tgt - Vector((0, 0, 0.6))
        focus = actors[s["on"]].head if s["on"] in actors else (props[s["on"]].body if s["on"] in props else None)
        side = float(s.get("side", 0) or 0)
        kind = s["kind"]
        if s["on"] in actors and tgt.z < 0.8:   # lying down: close/low/reaction become a top-down on the face
            if kind in ("close", "reaction", "low"):
                kind, side = "down", 0.0
            else:                                # wider shots go across the body, not along it
                side = 2.25 if side >= 0 else -2.25
        cam = B.shot(f"s{n:02d}_{kind}_{s['on']}", s["t0"], s["t1"], tgt, kind, side=side,
                     push=float(s.get("push", 0.12)), focus=focus, whip_in=bool(s.get("whip_in")))
        if s.get("punch_at") is not None:
            B.punch(cam, s["punch_at"])
        if s.get("shake_at") is not None:
            B.shake(cam, s["shake_at"], seed=n)
    sc.frame_set(1)
    B.setup_render(t_end=end)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("--preview")
    ap.add_argument("--render")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--device", default="auto", choices=["auto", "gpu", "cpu"],
                    help="auto/gpu: use OptiX/CUDA/HIP/Metal if present, else CPU")
    ap.add_argument("--engine", default="cycles", choices=["cycles", "eevee"],
                    help="eevee: near real-time on a desktop GPU (needs a GPU; does not work headless in the cloud)")
    a = ap.parse_args()
    tl = json.loads(Path(a.timeline).read_text())
    build(tl)
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = map(int, a.res.split("x"))
    sc.cycles.samples = a.samples
    dev = B.use_gpu(a.device)
    if a.device == "gpu" and dev == "CPU":
        sys.exit("--device gpu asked for, but Blender found no GPU backend")
    if a.engine == "eevee":
        sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in {e.identifier for e in
                                                bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items} else "BLENDER_EEVEE"
    print(f"[director] engine={sc.render.engine} device={dev} res={a.res} samples={a.samples}", flush=True)
    if a.preview:
        out = Path(a.preview)
        out.mkdir(parents=True, exist_ok=True)
        times = sorted({round(s["t0"] + min(0.35, (s["t1"] - s["t0"]) / 2), 2) for s in tl["shots"]})
        for t in times:
            sc.frame_set(B.sec(t))
            sc.render.filepath = str(out / f"t{t:06.2f}.png")
            bpy.ops.render.render(write_still=True)
        print(f"wrote {len(times)} preview stills to {out}")
    if a.render:
        sc.render.filepath = str(Path(a.render) / "f_")
        bpy.ops.render.render(animation=True)
