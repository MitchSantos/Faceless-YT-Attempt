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
import setlist  # noqa: E402


def make_character(cid, loc, face):
    if B.STYLE == "roblox":
        import avatar
        return avatar.Avatar(cid, loc=loc, facing_deg=face)
    return B.Character(cid, loc=loc, facing_deg=face)


NAMES = {"pip": "Pip", "moss": "Moss", "lumi": "Lumi", "bento": "Bento", "bop": "Bop"}


def name_tags(actors):
    """Floating name over each character, always upright and turned to whichever camera is live
    (the top story channels all do this: a new viewer knows who is who in one glance)."""
    import avatar
    from PIL import Image, ImageDraw, ImageFont
    sc = bpy.context.scene
    marks = sorted((m.frame, m.camera) for m in sc.timeline_markers if m.camera)
    if not marks:
        return
    follow = bpy.data.objects.new("tag_cam_follow", None)   # sits on the live camera, shot by shot
    sc.collection.objects.link(follow)
    for k, (f, cam) in enumerate(marks):
        c = follow.constraints.new("COPY_LOCATION")
        c.target = cam
        nxt = marks[k + 1][0] if k + 1 < len(marks) else 10 ** 6
        for fr, val in ((1, 0.0), (f, 1.0), (nxt, 0.0)):
            if fr == 1 and f == 1:
                continue
            c.influence = val
            c.keyframe_insert("influence", frame=fr)
    import sets
    for fc in sets._fcurves(follow):
        for kp in fc.keyframe_points:
            kp.interpolation = "CONSTANT"
    font = ImageFont.truetype(str(Path(__file__).resolve().parents[2] / "assets/fonts/Inter-Black.otf"), 110)
    for cid, a in actors.items():
        name = NAMES.get(cid, cid.capitalize())
        tw = int(ImageDraw.Draw(Image.new("L", (1, 1))).textlength(name, font=font)) + 60

        def draw(dr, w, h, name=name):
            dr.text((30, 18), name, font=font, fill=(255, 255, 255, 255), stroke_width=12, stroke_fill=(20, 20, 28, 255))
        path = avatar._tex(f"tag_{cid}", draw, (tw, 170))
        h = 0.3
        tag = avatar.decal(f"{cid}_nametag", path, None, h * tw / 170, h)
        m = tag.data.materials[0].copy()          # unlit: emission + alpha, so light and shadow never dim the name
        nt = m.node_tree
        img = next(n for n in nt.nodes if n.type == "TEX_IMAGE")
        for n in [n for n in nt.nodes if n.type not in ("TEX_IMAGE", "OUTPUT_MATERIAL")]:
            nt.nodes.remove(n)
        em, tr, mix = nt.nodes.new("ShaderNodeEmission"), nt.nodes.new("ShaderNodeBsdfTransparent"), nt.nodes.new("ShaderNodeMixShader")
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        nt.links.new(img.outputs["Color"], em.inputs["Color"])
        nt.links.new(img.outputs["Alpha"], mix.inputs["Fac"])
        nt.links.new(tr.outputs[0], mix.inputs[1])
        nt.links.new(em.outputs[0], mix.inputs[2])
        nt.links.new(mix.outputs[0], out.inputs["Surface"])
        tag.data.materials[0] = m
        tag.visible_shadow = False
        cl = tag.constraints.new("COPY_LOCATION")
        cl.target, cl.use_offset = a.head, True
        tag.location = (0, 0, (avatar.HEAD_H + 0.42) * a.root.scale[2])
        lt = tag.constraints.new("LOCKED_TRACK")
        lt.target, lt.track_axis, lt.lock_axis = follow, "TRACK_NEGATIVE_Y", "LOCK_Z"
        # hide the tag in shots where its character is right at the lens (it would fill the frame as a giant letter)
        for k, (f, cam) in enumerate(marks):
            nxt = marks[k + 1][0] if k + 1 < len(marks) else sc.frame_end + 1
            near = False
            for fr in (f, (f + nxt) // 2, max(f, nxt - 1)):
                sc.frame_set(fr)
                if (a.head.matrix_world.translation - cam.matrix_world.translation).length < 2.6 * a.root.scale[2]:
                    near = True
            tag.hide_render = near
            tag.keyframe_insert("hide_render", frame=f)
        for fc in sets._fcurves(tag):
            for kp in fc.keyframe_points:
                kp.interpolation = "CONSTANT"


def build_fx(fx, actors, props, body, end):
    """Scripted effects (aura, sparkle, ring, beam, flash) and automatic ones on physical gags."""
    import vfx
    for k, a in enumerate(sorted(fx, key=lambda x: x["t"])):
        do, who, t = a["do"], a.get("who"), a["t"]
        col = a.get("arg") or "gold"
        dur = float(a.get("dur") or 1.2)
        root = actors[who].root if who in actors else props[who].root if who in props else None
        if do == "_pop":
            c = body(who, t)
            vfx.ring((c.x, c.y, 0), t, "white", r1=3.2)
            vfx.sparkles(c, t, "gold", n=18, seed=k)
            vfx.hit(c, t, "white", size=0.7)
        elif do == "_fall":
            c = body(who, t + 0.3)
            vfx.dust(c, t + 0.28, seed=k)
            vfx.hit(c + Vector((0, 0, 0.3)), t + 0.28, "gold", size=0.45)
        elif do == "_land":
            vfx.dust(body(who, t), t, n=6, seed=k, spread=0.6)
        elif do == "aura" and root:
            vfx.aura(root, t, t + dur, col, seed=k)
        elif do == "sparkle":
            vfx.sparkles(body(who, t) + Vector((0, 0, 0.6)), t, col, seed=k)
        elif do == "ring":
            c = body(who, t)
            vfx.ring((c.x, c.y, 0), t, col)
        elif do == "beam":
            c = body(who, t)
            vfx.beam((c.x, c.y), t, t + dur, col)
            vfx.sparkles(c + Vector((0, 0, 1.0)), t + 0.1, col, n=26, seed=k)
        elif do == "flash":
            vfx.flash(t, a.get("arg") or "white")


def build(tl: dict, seed: int = 7):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    rnd = random.Random(seed)
    import sets
    built = sets.build(tl.get("set"), tl["end"])
    PLACES = setlist.places(built)
    actors, props = {}, {}
    for c in tl["cast"]:
        if c["id"] == "bop":
            props["bop"] = B.Popper(loc=(c["x"], c["y"], 0))
        else:
            actors[c["id"]] = make_character(c["id"], (c["x"], c["y"], 0), c.get("face", 0))
    end = tl["end"]

    def head(cid):
        if cid in props:
            return props[cid].root.location + Vector((0, 0, 0.45))
        a = actors[cid]
        return a.root.location + Vector((0, 0, a.head_top * a.root.scale.z))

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

    fx = []   # effects are built AFTER the cameras: their glowing shells must not block camera ray-casts

    def body(who, t):
        """Where someone's chest is at time t (for effects)."""
        bpy.context.scene.frame_set(B.sec(t))
        if who in props:
            return props[who].body.matrix_world.translation.copy()
        return actors[who].torso.matrix_world @ Vector((0, 0, 0.4))

    for a in sorted(tl["acts"], key=lambda x: x["t"]):
        who, do, t = a["who"], a["do"], a["t"]
        if do in ("aura", "sparkle", "ring", "beam", "flash"):
            fx.append(a)
            continue
        if who in props:
            p = props[who]
            if do == "hop":
                p.hop(t, toward=spot(a["arg"]) if a.get("arg") else None)
            elif do == "puff":
                p.puff(t, t + float(a.get("dur", 1.1)))
            elif do == "pop":
                p.pop(t, reappear=(t + float(a["back"])) if a.get("back") else None)
                fx.append({"do": "_pop", "who": who, "t": t})
                # the poof rule: anyone close gets knocked flat (unless the stage already says so)
                for cid, ch in actors.items():
                    near = (ch.root.location.xy - p.root.location.xy).length < 1.6
                    told = any(x["who"] == cid and x["do"] == "knocked_over" and abs(x["t"] - t) < 0.4 for x in tl["acts"])
                    if near and not told and not getattr(ch, "_stand", None):
                        ch.knocked_over(t + 0.03)
                        fx.append({"do": "_fall", "who": cid, "t": t + 0.03})
                        ch.hair_frazzle(t + 0.03)
            continue
        c = actors[who]
        if do == "pose":
            c.pose(t, a["arg"], hold=float(a.get("hold", 0)))
        elif do == "look":
            c.look(t, head(a["arg"]))
        elif do == "jump":
            c.jump(t)
            fx.append({"do": "_land", "who": who, "t": t + 0.45})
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
                stop = 0.0 if a["arg"] in PLACES else 1.4
                step = d - d.normalized() * stop if d.length > stop else Vector()
                to = (here.x + step.x, here.y + step.y)
                if d.length > 0.1:
                    c.turn(t, math.degrees(math.atan2(d.x, -d.y)), ease=0.15)
            goal = Vector((to[0], to[1], 0))
            for oid, other in actors.items():
                if other is c:
                    continue
                d2 = goal.xy - other.root.location.xy
                if d2.length < 1.3:   # someone's there: stop beside them, not inside them
                    push = d2.normalized() if d2.length > 0.05 else Vector((1, 0))
                    goal.xy = other.root.location.xy + push * 1.3
            to = (goal.x, goal.y)
            c.walk(t, to, float(a.get("dur", 1.0)))
            if a.get("arg") in PLACES:   # arrive and turn back toward the square, like a stage actor
                c.turn(t + float(a.get("dur", 1.0)), 0.0, ease=0.25)
        elif do == "turn":
            c.turn(t, float(a["arg"]))
        elif do == "blink":
            c.blink(t)
        elif do == "brows":
            c.set_brows(t, a["arg"])
        elif do == "knocked_over":
            c.knocked_over(t)   # always on the back: a face in the grass can't be seen from anywhere
            fx.append({"do": "_fall", "who": who, "t": t})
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
        return hd.matrix_world @ Vector((0, 0, actors[cid].head_mid))

    def live_group(t):
        pts = [live_head(c, t) for c in list(actors) + list(props)]
        return sum(pts, Vector()) / len(pts)

    people = list(actors) + list(props)

    def facing_yaw(cid):
        """Yaw that puts the camera in front of this character's face right now."""
        if cid not in actors:
            return 0.0
        f = actors[cid].head.matrix_world.to_3x3() @ Vector((0, -1, 0))
        if f.xy.length < 0.3:          # looking straight up/down (lying): no useful facing
            return 0.0
        return math.atan2(f.x, -f.y)

    import re as _re
    GROUND = _re.compile(r"^(g-?\d+_-?\d+|d-?\d+)$")

    def ok_hit(name, subjects):
        return name.startswith("confetti") or any(name.startswith(f"{s}_") for s in subjects)

    def clear(pos, aim, subjects):
        """True if the center line is clear (nothing but the subjects between camera and aim, camera not inside
        anything) AND no wall/tree/other body fills the edges of the frame close to the lens."""
        if not center_clear(pos, aim, subjects):
            return False
        dg = bpy.context.evaluated_depsgraph_get()
        fwd = (aim - pos).normalized()
        right = fwd.cross(Vector((0, 0, 1))).normalized()
        up = right.cross(fwd).normalized()
        reach = (aim - pos).length * 0.75
        for d in (fwd + right * 0.28, fwd - right * 0.28, fwd + up * 0.45, fwd - up * 0.3):
            hit, hl, _n, _i, ob, _m = sc.ray_cast(dg, pos, d.normalized(), distance=reach)
            if hit and not GROUND.match(ob.name) and not ob.name.startswith("confetti"):
                if not ok_hit(ob.name, subjects) or (hl - pos).length < 0.4 * (aim - pos).length:
                    return False   # a wall/tree in frame, or anyone (even a subject) right against the lens
        return True

    def center_clear(pos, aim, subjects):
        dg = bpy.context.evaluated_depsgraph_get()
        d = pos - aim
        dist, o = d.length, aim.copy()
        d.normalize()
        travelled = 0.0
        for _ in range(12):
            hit, loc, _n, _i, ob, _m = sc.ray_cast(dg, o, d, distance=dist - travelled)
            if not hit:
                return True
            if not ok_hit(ob.name, subjects):
                return False
            if len(subjects) > 1 and not ob.name.startswith("confetti") and (loc - aim).length > 0.6 * dist:
                return False   # a body right in front of the lens blocks a group shot
            step = (loc - o).length + 0.01
            travelled += step
            o = loc + d * 0.01
        return False

    def clear_throughout(pos, aim, subjects, s):
        """Clear at the start, middle and end of the shot: people walk into frames."""
        for ts in sorted({s["t0"] + 0.05, s["t0"] + (s["t1"] - s["t0"]) / 2, s["t1"] - 0.05}):
            sc.frame_set(B.sec(ts))
            if not clear(pos, aim, subjects):
                return False
        return True

    def best_yaw(s, kind, tgt, side, subjects, base=None):
        """First clear camera direction near the ideal one, or None if every candidate is blocked."""
        if base is None:
            base = 0.0 if s["on"] == "group" or kind in ("wide", "down") else facing_yaw(s["on"])
            if kind == "two":
                base *= 0.5
        for dy in (0.0, 0.45, -0.45, 0.9, -0.9, 1.4, -1.4, 2.2, -2.2, math.pi):
            pos, aim, _, _ = B.place(tgt, kind, side, base + dy)
            if clear_throughout(pos, aim, subjects, s):
                return base + dy
        return None

    def head_axis_yaw(cid):
        """For a character lying face-down: direction from the body toward the top of the head."""
        u = actors[cid].head.matrix_world.to_3x3() @ Vector((0, 0, 1))
        return math.atan2(-u.x, u.y) if u.xy.length > 0.3 else 0.0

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
        if s["on"] in actors and tgt.z < 0.8:   # lying down: close/low/reaction show the face
            sc.frame_set(B.sec(mid))
            if kind in ("close", "reaction", "low"):
                kind, side = "down", 0.0
            else:                                # wider shots go across the body, not along it
                side = 2.25 if side >= 0 else -2.25
        subjects = people if s["on"] == "group" or kind in ("two", "wide") else [s["on"]]
        sc.frame_set(B.sec(mid))
        yaw = best_yaw(s, kind, tgt, side, subjects,
                       base=(head_axis_yaw(s["on"]) + (math.pi if kind == "floor" else 0.0)) if kind in ("floor", "down") else None)
        # nothing clear at this size (walls, other bodies): step wider until something is
        for wider in ("medium", "two", "wide"):
            if yaw is not None:
                break
            order = ["close", "reaction", "medium", "two", "wide"]
            if order.index(wider) <= (order.index(kind) if kind in order else 1):
                continue
            kind, side = wider, side * 0.5
            subjects = people if wider in ("two", "wide") else subjects
            yaw = best_yaw(s, kind, tgt, side, subjects)
        if yaw is None:
            kind, yaw = "wide", 0.0
        print(f"[camera] {s['t0']:6.2f} {s['kind']:>8}->{kind:<8} on={s['on']:<6} yaw={math.degrees(yaw):5.0f}", flush=True)
        end_pt = None
        if s["on"] in actors or s["on"] in props:   # does the subject travel during this shot?
            a_pt, b_pt = live_head(s["on"], s["t0"] + 0.02), live_head(s["on"], s["t1"] - 0.02)
            if (b_pt.xy - a_pt.xy).length > 0.4:
                end_pt = tgt + (b_pt - live_head(s["on"], mid))
        cam = B.shot(f"s{n:02d}_{kind}_{s['on']}", s["t0"], s["t1"], tgt, kind, side=side,
                     push=float(s.get("push", 0.12)), focus=focus, whip_in=bool(s.get("whip_in")), yaw=yaw,
                     target_end=end_pt)
        if s.get("punch_at") is not None:
            B.punch(cam, s["punch_at"])
        if s.get("shake_at") is not None:
            B.shake(cam, s["shake_at"], seed=n)
    build_fx(fx, actors, props, body, end)
    if B.STYLE == "roblox" and tl.get("name_tags", True):
        name_tags(actors)
    sc.frame_set(1)
    B.setup_render(t_end=end)
    import vfx
    vfx.bloom()


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("--preview")
    ap.add_argument("--render")
    ap.add_argument("--frames", help="render only this frame range, e.g. 1-150 (render farm chunks)")
    ap.add_argument("--resume", action="store_true", help="keep frames already in the --render folder (after a crash)")
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=8)
    ap.add_argument("--device", default="auto", choices=["auto", "gpu", "cpu"],
                    help="auto/gpu: use OptiX/CUDA/HIP/Metal if present, else CPU")
    ap.add_argument("--engine", default="cycles", choices=["cycles", "eevee"],
                    help="eevee: near real-time on a desktop GPU (needs a GPU; does not work headless in the cloud)")
    a = ap.parse_args()
    tl = json.loads(Path(a.timeline).read_text())
    _w, _h = map(int, a.res.split("x"))
    if _w > _h:
        B.LANDSCAPE_ZOOM = 1.3   # long-form 16:9 re-render of a vertical episode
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
        sc.render.use_overwrite = not a.resume
        if a.frames:
            f0, f1 = map(int, a.frames.split("-"))
            sc.frame_start, sc.frame_end = max(f0, sc.frame_start), min(f1, sc.frame_end)
        bpy.ops.render.render(animation=True)
