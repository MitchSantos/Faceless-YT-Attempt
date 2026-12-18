"""Timeline -> Blender scene -> frames.

  python3 tools/animation/director.py TIMELINE.json --preview OUT_DIR      # one still per shot (+ hook frames)
  python3 tools/animation/director.py TIMELINE.json --render OUT_DIR       # every frame
Options: --res 540x960 (draft) | 720x1280 | 1080x1920 (final), --samples 8
"""
from __future__ import annotations

import argparse
import math
import os as _os
import re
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


CLIPS = _os.environ.get("CLIPS", "1") != "0"
RULES_STAGE = _os.environ.get("CAMERA_RULES", "1") != "0"
CAUSAL = {"pop", "puff", "knocked_over", "jump", "beam", "ring", "flash", "hop"}   # the visible effects of a turn   # 0 = the old canned point/shrug gestures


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
    # Blender drops a key whose value equals the default (influence 1.0 on frame 1): shot 0's tag then faced the
    # world origin and read mirrored. Put every "on" key straight onto the F-curve.
    fcs = {fc.data_path: fc for fc in sets._fcurves(follow)}
    for c, (f, _cam) in zip(follow.constraints, marks):
        fc = fcs.get(f'constraints["{c.name}"].influence')
        if fc is not None:
            fc.keyframe_points.insert(f, 1.0)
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
        body = {"walk", "jump", "knocked_over", "get_up", "step_back", "pose", "turn"}
        busy = any(x["who"] == ln["who"] and x["do"] in body and ln["t0"] - 0.4 <= x["t"] <= ln["t1"] + 0.3 for x in tl["acts"])
        downs = [x["t"] for x in tl["acts"] if x["who"] == ln["who"] and x["do"] == "knocked_over" and x["t"] < ln["t0"]]
        ups = [x["t"] for x in tl["acts"] if x["who"] == ln["who"] and x["do"] == "get_up" and x["t"] < ln["t0"]]
        lying = bool(downs) and (not ups or max(ups) < max(downs))
        if CLIPS and not busy and not lying and ln["t1"] - ln["t0"] > 0.8:
            # real talking gestures (CC0 clip) instead of a canned point/shrug
            sp.play_clip(ln["t0"], ln["t1"] + 0.25, "Idle_Talking_Loop", weight=0.75 if ln["who"] != "moss" else 0.45)
        elif not has_pose and ln["t1"] - ln["t0"] > 1.4:
            sp.pose(ln["t0"] + 0.1, "shrug" if "?" in ln["caption"] else "point", hold=min(1.2, ln["t1"] - ln["t0"] - 0.4))
            sp.pose(ln["t1"] + 0.05, "rest")
    # STAGING RULE: nobody delivers a line lying on the floor (cold viewers couldn't read a face-down speaker):
    # whoever is down when their line starts scrambles up just before it
    if CLIPS or RULES_STAGE:
        for ln in tl["lines"]:
            if ln["who"] not in actors:
                continue
            downs = [x["t"] for x in tl["acts"] if x["who"] == ln["who"] and x["do"] == "knocked_over" and x["t"] < ln["t0"]]
            ups = [x["t"] for x in tl["acts"] if x["who"] == ln["who"] and x["do"] == "get_up" and x["t"] < ln["t0"] + 0.3]
            if downs and (not ups or max(ups) < max(downs)):
                t_up = max(max(downs) + 0.6, ln["t0"] - 0.45)
                tl["acts"].append({"who": ln["who"], "do": "get_up", "t": t_up, "auto": True})
                print(f"[stage] {ln['who']}: gets up at {t_up:.2f} to say {ln['caption'][:25]!r}")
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
            elif do == "deflate":
                p.deflate(t, float(a.get("dur", 0.5)))
            elif do == "pop":
                p.pop(t, reappear=(t + float(a["back"])) if a.get("back") else None)
                fx.append({"do": "_pop", "who": who, "t": t})
                # the poof rule: ONE victim, the nearest within 1.6 m, goes flat; everyone else near flinches.
                # (Proximity alone floored the wrong person: Lumi lied and Pip fell.) A scripted fall overrides.
                scripted = any(x["do"] == "knocked_over" and abs(x["t"] - t) < 0.4 for x in tl["acts"])
                dists = sorted(((ch.root.location.xy - p.root.location.xy).length, cid) for cid, ch in actors.items()
                               if not getattr(ch, "_stand", None))
                victim = dists[0][1] if dists and dists[0][0] < 1.6 and not scripted else None
                for cid, ch in actors.items():
                    dist = (ch.root.location.xy - p.root.location.xy).length
                    near = cid == victim
                    told = any(x["who"] == cid and x["do"] in ("knocked_over", "step_back") and abs(x["t"] - t) < 0.4
                               for x in tl["acts"])
                    if not near and dist < 2.4 and not told and not getattr(ch, "_stand", None):
                        ch.step_back(t + 0.03)   # just outside the blast: flinch
                    elif near and not told and not getattr(ch, "_stand", None):   # the rule kids learn: near Bop = flat
                        ch.knocked_over(t + 0.03)
                        fx.append({"do": "_fall", "who": cid, "t": t + 0.03})
                        ch.hair_frazzle(t + 0.03)
                        # cartoon physics: bounce back up ~1.2 s later (sooner if they're about to speak), unless the
                        # script gets them up itself; a bystander lying on the floor for 12 s read as hurt
                        nxt = min((l["t0"] - 0.45 for l in tl["lines"] if l["who"] == cid and l["t0"] > t), default=1e9)
                        if RULES_STAGE and not any(x["who"] == cid and x["do"] == "get_up" and t < x["t"] <= t + 1.6
                                                   for x in tl["acts"]):
                            t_up = max(t + 0.7, min(t + 1.2, nxt))
                            ch.get_up(t_up)
                            print(f"[stage] {cid}: knocked flat at {t:.2f}, back up at {t_up:.2f}")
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
            # STAGING RULE: finish your line, then walk (a speaker walking off turns their face away from every camera)
            if _os.environ.get("CAMERA_RULES", "1") != "0":
                for ln in tl["lines"]:
                    if ln["who"] == who and ln["t0"] - 0.1 <= t < ln["t1"] - 0.5 and ln["t1"] - t <= 2.5:
                        # still for most of the line, moving off on the last word (a full wait broke gag timing)
                        print(f"[stage] {who}: walk at {t:.2f} waits for the last word of their line ({ln['t1'] - 0.5:.2f})")
                        t = ln["t1"] - 0.5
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
            if _os.environ.get("CAMERA_RULES", "1") != "0" and abs(float(a["arg"])) >= 120:
                for ln in tl["lines"]:   # turning your back: same rule, after the line
                    if ln["who"] == who and ln["t0"] - 0.1 <= t < ln["t1"] - 0.15 and ln["t1"] - t <= 2.5:
                        print(f"[stage] {who}: turn at {t:.2f} waits for the end of their line ({ln['t1']:.2f})")
                        t = ln["t1"] + 0.05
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
        for d in (fwd + right * 0.28, fwd - right * 0.28, fwd + up * 0.45, fwd - up * 0.3,
                  fwd - up * 0.55, fwd - up * 0.55 + right * 0.25, fwd - up * 0.55 - right * 0.25,   # low corners: Bop, legs
                  fwd + right * 0.28 - up * 0.25, fwd - right * 0.28 - up * 0.25):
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

    def path_clear(s, pos, aim):
        """Nobody hops or walks across the lens mid-shot, along the camera's real path (it pushes in
        and travels with a walking subject: that path once went straight through a bystander)."""
        move = Vector()
        if s["on"] in actors or s["on"] in props:
            a_pt, b_pt = live_head(s["on"], s["t0"] + 0.02), live_head(s["on"], s["t1"] - 0.02)
            if (b_pt.xy - a_pt.xy).length > 0.4:
                mid = s["t0"] + min(0.3, (s["t1"] - s["t0"]) / 2)
                move = b_pt - live_head(s["on"], mid)
                move.z = 0
        pos1 = pos + move + (aim - pos).normalized() * ((aim - pos).length * float(s.get("push", 0.12)))
        n = max(2, int((s["t1"] - s["t0"]) / 0.2))
        for i in range(n + 1):
            sc.frame_set(B.sec(s["t0"] + (s["t1"] - s["t0"]) * i / n))
            if inside_someone(pos.lerp(pos1, i / n), pad=0.55, who=list(actors) + list(props)):
                return False
        return True

    def clear_throughout(pos, aim, subjects, s):
        """Clear at the start, middle and end of the shot: people walk into frames."""
        for ts in sorted({s["t0"] + 0.05, s["t0"] + (s["t1"] - s["t0"]) / 2, s["t1"] - 0.05}):
            sc.frame_set(B.sec(ts))
            if not clear(pos, aim, subjects):
                return False
        if RULES and not path_clear(s, pos, aim):
            return False
        return True

    def framed(pt, pos, aim, kind, margin=0.76):
        """Is a point well inside a vertical frame from pos looking at aim (not at the edge, not behind)?"""
        lens = B.SHOT_SPECS.get(kind, (0, 20))[1] * B.LANDSCAPE_ZOOM
        fwd = (aim - pos).normalized()
        right = fwd.cross(Vector((0, 0, 1)))
        if right.length < 1e-4:
            return True
        right.normalize()
        up = right.cross(fwd)
        d = pt - pos
        z = d.dot(fwd)
        if z <= 0.2:
            return False
        half_h, half_v = math.atan(36 * 9 / 16 / 2 / lens), math.atan(18 / lens)
        return abs(math.atan2(d.dot(right), z)) < margin * half_h and abs(math.atan2(d.dot(up), z)) < 0.92 * half_v

    def subject_pt(cid, ts):
        return live_head(cid, ts) if cid in actors else props[cid].root.matrix_world.translation + Vector((0, 0, 0.35))

    def face_ok(s, kind, pos, aim=None):
        """RULE 2: the speaker's face points at the camera (within 70 degrees for close shots, 95 for wider ones),
        RULE 3: the camera is never inside anybody. RULE 5: speaker (and the cause of a causal beat) well inside
        the frame, not at its edge. RULE 6: a shot on Bop shows Bop's face."""
        if not RULES:
            return True
        if aim is not None and kind not in ("down", "floor"):
            sp, on = s.get("_speaker"), s["on"]
            for ts in sorted(set(s.get("_speak_t") or [])):
                sc.frame_set(B.sec(ts))
                if sp in actors and not framed(live_head(sp, ts), pos, aim, kind):
                    return False
            if s.get("_cause") and (on in actors or on in props):
                tm = s["t0"] + (s["t1"] - s["t0"]) / 2
                sc.frame_set(B.sec(tm))
                if not framed(subject_pt(on, tm), pos, aim, kind, margin=0.85):
                    return False
            for who, te in s.get("_events", []):
                if who in actors or who in props:
                    sc.frame_set(B.sec(te - 0.05))
                    if not framed(subject_pt(who, te - 0.05), pos, aim, kind, margin=0.9):
                        return False
            if s.get("_liar") in actors:
                tl_ = s["_liar_t"]
                sc.frame_set(B.sec(tl_))
                if not framed(live_head(s["_liar"], tl_), pos, aim, kind, margin=0.85) or \
                        face_angle(s["_liar"], pos) > 70:
                    return False
            if on in props and kind != "wide":
                tm = s["t0"] + min(0.3, (s["t1"] - s["t0"]) / 2)
                sc.frame_set(B.sec(tm))
                if props[on].root.scale.x > 0.2 and not s.get("_liar") and face_angle(on, pos) > 80:
                    return False
        speak_t = set(s.get("_speak_t") or [])
        for ts in sorted({s["t0"] + 0.05, s["t0"] + (s["t1"] - s["t0"]) / 2, s["t1"] - 0.05} | speak_t):
            sc.frame_set(B.sec(ts))
            if inside_someone(pos):
                return False
            on = s["on"]
            if (on in actors and on != s.get("_speaker") and kind in ("close", "reaction", "low", "medium")
                    and live_head(on, ts).z > 0.8 and face_angle(on, pos) > 100):
                return False   # RULE 4: a shot ON someone never shows the back of their head
            sp = s.get("_speaker")
            if sp and ts in speak_t and sp in actors and kind not in ("down", "floor") and live_head(sp, ts).z > 0.8:
                if face_angle(sp, pos) > (70 if kind in ("close", "reaction", "low", "medium") else 95):
                    return False
            if sp and ts in speak_t and sp in actors and not center_clear(pos, live_head(sp, ts), [sp]):
                return False   # nobody steps between the lens and the speaker's face while they talk
        return True

    # interiors with an open front (the workshop): a camera on the far side looking out shows grey void
    yaw_limit = {"workshop": math.radians(100)}.get(tl.get("set"))

    def yaw_ok(yaw, side=0.0):
        if yaw_limit is None:
            return True
        a = (yaw + side * 0.6 + math.pi) % (2 * math.pi) - math.pi
        return abs(a) <= yaw_limit

    def best_yaw(s, kind, tgt, side, subjects, base=None):
        """First clear camera direction near the ideal one, or None if every candidate is blocked."""
        if base is None:
            base = 0.0 if s["on"] == "group" or kind in ("wide", "down") else facing_yaw(s["on"])
            if kind == "two":
                base *= 0.5
        for dy in (0.0, 0.45, -0.45, 0.9, -0.9, 1.4, -1.4, 2.2, -2.2, math.pi):
            if not yaw_ok(base + dy, side):
                continue
            pos, aim, _, _ = B.place(tgt, kind, side, base + dy)
            if face_ok(s, kind, pos, aim) and clear_throughout(pos, aim, subjects, s):
                return base + dy
        return None

    def head_axis_yaw(cid):
        """For a lying character: a camera yaw on the FEET side (place() puts yaw 0 at -Y); +pi = beyond the head."""
        u = actors[cid].head.matrix_world.to_3x3() @ Vector((0, 0, 1))
        return math.atan2(-u.x, u.y) if u.xy.length > 0.3 else 0.0

    def speaker_during(s):
        """The cast member who speaks the most inside this shot (narration doesn't count), and when.
        Counts even a short line: if anyone talks on screen during the shot, we must see their face then."""
        best, cover, when = None, 0.0, []
        for ln in tl["lines"]:
            if ln["who"] not in actors:
                continue
            a, b = max(s["t0"], ln["t0"]), min(s["t1"], ln["t1"])
            if b - a >= min(0.5, 0.5 * (ln["t1"] - ln["t0"])) and b - a > cover:
                k = max(2, int((b - a - 0.2) / 0.3))   # dense: the audit samples every 0.3 s, so the picker must too
                best, cover, when = ln["who"], b - a, [a + 0.1 + (b - a - 0.2) * i / k for i in range(k + 1)]
        return best, when

    # RULE 1: whoever talks is the subject. A reaction shot of a listener is allowed only when it's short
    # (a cutaway under 0.9 s); otherwise the face we see is the face we hear.
    RULES = _os.environ.get("CAMERA_RULES", "1") != "0"   # 0 = the old camera, for before/after audits
    for s in tl["shots"]:
        sp, when = speaker_during(s)
        if RULES and sp and s["kind"] == "low":
            s["kind"] = "medium"   # low angles cut heads off; dialogue is filmed at eye level
        s["_speaker"], s["_speak_t"] = sp, when
        cause = s["on"] not in (sp, "group", None) and any(
            x["who"] == s["on"] and x["do"] in CAUSAL and s["t0"] - 0.1 <= x["t"] <= s["t1"] for x in tl["acts"])
        if RULES and sp and cause:
            # RULE 1b: the shot is ON what makes the story happen (Bop pops, someone falls): keep it, and widen to a
            # two-shot so the speaker is in it too. Moving it to the speaker hid every proof of the rule.
            s["_cause"] = True
            if s["kind"] in ("close", "reaction", "low", "medium"):
                s["kind"] = "two"
        elif RULES and sp and s["on"] not in (sp, "group") and s["kind"] not in ("wide",) and (s["t1"] - s["t0"]) >= 0.9:
            s["_was_on"], s["on"] = s["on"], sp
            if s["kind"] == "two":
                s["kind"] = "medium"

    # RULE 7: when something happens (a pop, a fall), the one it happens to is in the frame at that moment
    for s in tl["shots"]:
        ev = [(x["who"], x["t"]) for x in tl["acts"] if x["do"] in ("pop", "knocked_over")
              and s["t0"] <= x["t"] <= s["t1"] - 0.05 and x["who"] != s["on"]]
        s["_events"] = ev
        if RULES and ev and s["on"] != "group" and s["kind"] in ("close", "reaction", "low", "medium"):
            s["kind"], s["_with"] = "two", ev[0][0]
        # RULE 8: a pop is the PROOF of a lie: the face of whoever just spoke must be in the same frame, facing us,
        # when it pops. Render 3 filmed the "horrivel" pop on Bop from behind the liar and nobody linked the two.
        pops = [x["t"] for x in tl["acts"] if x["do"] == "pop" and x["who"] == s["on"] and s["t0"] - 0.1 <= x["t"] <= s["t1"]]
        if RULES and pops and s["on"] in props:
            prev = [ln for ln in tl["lines"] if ln["who"] in actors and ln["t1"] <= pops[0] + 0.2 and pops[0] - ln["t1"] < 2.0]
            if prev:
                liar = max(prev, key=lambda ln: ln["t1"])["who"]
                s["_liar"], s["_liar_t"] = liar, pops[0] - 0.1
                if s["kind"] in ("close", "reaction", "low", "medium"):
                    s["kind"], s["_with"] = "two", liar

    # RULE 9: a line that NAMES a prop ("se mentir, o Bop ESTOURA!") shows that prop with the speaker: viewers never
    # learned what Bop was because the hook was a close-up of Pip with Bop cut off at the frame edge.
    for s in tl["shots"]:
        sp = s.get("_speaker")
        if not (RULES and sp in actors and s["on"] == sp and s["kind"] in ("close", "reaction", "medium")):
            continue
        for ln in tl["lines"]:
            if ln["who"] != sp or ln["t1"] < s["t0"] or ln["t0"] > s["t1"]:
                continue
            named = [pid for pid in props if pid.lower() in re.findall(r"\w+", ln["caption"].lower())]
            if named:
                te = max(s["t0"], ln["t0"]) + 0.3
                s["kind"], s["_with"] = "two", named[0]
                s["_events"] = s.get("_events", []) + [(named[0], te + 0.05)]
                break

    def parts_of(cid):
        return [ob for ob in sc.objects if ob.type == "MESH" and ob.name.startswith(f"{cid}_")]

    def inside_someone(pos, pad=0.18, who=None):
        """Camera inside (or touching) any character's body: the shots where the lens was in a torso."""
        for cid in (who or people):
            for ob in parts_of(cid):
                bb = [ob.matrix_world @ Vector(c) for c in ob.bound_box]
                lo = Vector((min(v.x for v in bb), min(v.y for v in bb), min(v.z for v in bb)))
                hi = Vector((max(v.x for v in bb), max(v.y for v in bb), max(v.z for v in bb)))
                if all(lo[i] - pad <= pos[i] <= hi[i] + pad for i in range(3)):
                    return cid
        return None

    def face_angle(cid, pos):
        """Degrees between where this character's face points and the direction to the camera (0 = straight at us)."""
        if cid in props:
            bd = props[cid].body
            f = (bd.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
            to_cam = (pos - (bd.matrix_world @ Vector((0, 0, 0.3)))).normalized()
            return math.degrees(f.angle(to_cam)) if f.length > 0 and to_cam.length > 0 else 0.0
        if cid not in actors:
            return 0.0
        hd = actors[cid].head
        f = (hd.matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
        to_cam = (pos - (hd.matrix_world @ Vector((0, 0, actors[cid].head_mid)))).normalized()
        return math.degrees(f.angle(to_cam))

    for n, s in enumerate(tl["shots"]):
        mid = s["t0"] + min(0.3, (s["t1"] - s["t0"]) / 2)
        tgt = live_group(mid) if s["on"] == "group" else live_head(s["on"], mid)
        if s["kind"] == "two" and s["on"] != "group":
            others = [c for c in list(actors) + list(props) if c != s["on"]]
            if others:
                near = s.get("_with") if s.get("_with") in others else \
                    min(others, key=lambda c: (live_head(c, mid).xy - tgt.xy).length)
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
        liar_base = facing_yaw(s["_liar"]) if s.get("_liar") in actors else None   # RULE 8: shoot from the liar's front
        yaw = best_yaw(s, kind, tgt, side, subjects,
                       base=(head_axis_yaw(s["on"]) + (math.pi if kind == "floor" else 0.0)) if kind in ("floor", "down") else liar_base)
        # nothing clear at this size (walls, other bodies): step wider until something is
        for wider in ("medium", "two", "wide"):
            if yaw is not None:
                break
            order = ["close", "reaction", "medium", "two", "wide"]
            if order.index(wider) <= (order.index(kind) if kind in order else 1):
                continue
            kind, side = wider, side * 0.5
            subjects = people if wider in ("two", "wide") else subjects
            yaw = best_yaw(s, kind, tgt, side, subjects, base=liar_base)
        if yaw is None and RULES:
            # nothing passes every rule: take the least-bad candidate instead of a blind wide shot
            best = None
            sp = s.get("_speaker")
            for k2 in ("medium", "two", "wide"):
                subj = people if k2 in ("two", "wide") else [s["on"]]
                base = liar_base if liar_base is not None else \
                    facing_yaw(sp) if sp in actors else (facing_yaw(s["on"]) if s["on"] in actors else 0.0)
                for dy in [math.radians(d) for d in range(-180, 180, 20)]:
                    if not yaw_ok(base + dy):
                        continue
                    pos, aim, _, _ = B.place(tgt, k2, 0.0, base + dy)
                    pen = 0.0 if path_clear(s, pos, aim) else 2000.0   # a lens through a body is the worst frame
                    for ts in sorted(set(s.get("_speak_t") or [])):
                        sc.frame_set(B.sec(ts))
                        if sp in actors and not framed(live_head(sp, ts), pos, aim, k2):
                            pen += 150
                    for who, te in s.get("_events", []):
                        if who in actors or who in props:
                            sc.frame_set(B.sec(te - 0.05))
                            if not framed(subject_pt(who, te - 0.05), pos, aim, k2, margin=0.9):
                                pen += 400   # a pop nobody sees is a story beat that didn't happen
                    if s.get("_liar") in actors:
                        sc.frame_set(B.sec(s["_liar_t"]))
                        if not framed(live_head(s["_liar"], s["_liar_t"]), pos, aim, k2, margin=0.9):
                            pen += 400   # the pop has to land next to the face that lied
                        pen += 6 * max(0.0, face_angle(s["_liar"], pos) - 45)
                    for ts in sorted({s["t0"] + 0.05, (s["t0"] + s["t1"]) / 2, s["t1"] - 0.05} | set(s.get("_speak_t") or [])):
                        sc.frame_set(B.sec(ts))
                        if inside_someone(pos):
                            pen += 1000
                        if not center_clear(pos, aim, subj):
                            pen += 60
                        if sp in actors and live_head(sp, ts).z > 0.8:
                            pen += max(0.0, face_angle(sp, pos) - 60)
                    pen += {"medium": 0, "two": 5, "wide": 15}[k2]
                    if best is None or pen < best[0]:
                        best = (pen, k2, base + dy)
            if best:
                _pen, kind, yaw = best
            else:
                kind, yaw = "wide", 0.0
            side = 0.0
        if yaw is None:
            kind, yaw = "wide", 0.0
        print(f"[camera] {s['t0']:6.2f} {s['kind']:>8}->{kind:<8} on={s['on']:<6} yaw={math.degrees(yaw):5.0f}"
              + (f" (was on {s['_was_on']}: {s['_speaker']} is talking)" if s.get("_was_on") else ""), flush=True)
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
    # AUDIT: for every spoken line, is the speaker on camera, facing us, unblocked, with the lens outside everyone?
    from bpy_extras.object_utils import world_to_camera_view
    marks = sorted((m.frame, m.camera) for m in sc.timeline_markers if m.camera)
    report = []
    for ln in tl["lines"]:
        if ln["who"] not in actors:
            continue
        probs = []
        n_s = max(2, int((ln["t1"] - ln["t0"]) / 0.3))
        for ts in [ln["t0"] + 0.1 + (ln["t1"] - ln["t0"] - 0.2) * i / n_s for i in range(n_s + 1)]:
            if ts <= ln["t0"]:
                continue
            fr = B.sec(ts)
            cam = next((c for f, c in reversed(marks) if f <= fr), None)
            if cam is None:
                continue
            sc.frame_set(fr)
            cp = cam.matrix_world.translation.copy()
            hp = live_head(ln["who"], ts)
            v = world_to_camera_view(sc, cam, hp)
            if not (0.04 <= v.x <= 0.96 and 0.04 <= v.y <= 0.96 and v.z > 0):
                probs.append(f"{ts:.1f}s speaker off frame ({cam.name})")
            elif not (0.1 <= v.x <= 0.9 and v.y <= 0.94) and hp.z > 0.8:
                probs.append(f"{ts:.1f}s speaker at the frame edge ({cam.name})")
            elif hp.z > 0.8 and face_angle(ln["who"], cp) > 100:
                probs.append(f"{ts:.1f}s speaker faces away ({face_angle(ln['who'], cp):.0f} deg, {cam.name})")
            elif not center_clear(cp, hp, [ln["who"]]):
                probs.append(f"{ts:.1f}s speaker blocked ({cam.name})")
            ins = inside_someone(cp, pad=0.05)
            if ins:
                probs.append(f"{ts:.1f}s camera inside {ins} ({cam.name})")
        report.append({"t0": ln["t0"], "who": ln["who"], "caption": ln["caption"], "problems": sorted(set(probs))})
    for x in tl["acts"]:   # every pop and fall is seen when it happens
        if x["do"] in ("pop", "knocked_over") and (x["who"] in actors or x["who"] in props):
            fr = B.sec(x["t"] - 0.05)
            cam = next((c for f, c in reversed(marks) if f <= fr), None)
            if cam is None:
                continue
            sc.frame_set(fr)
            v = world_to_camera_view(sc, cam, subject_pt(x["who"], x["t"] - 0.05))
            if not (0.05 <= v.x <= 0.95 and 0.03 <= v.y <= 0.97 and v.z > 0):
                report.append({"t0": round(x["t"], 2), "who": x["who"], "caption": f"({x['do']})",
                               "problems": [f"{x['t']:.1f}s {x['who']} {x['do']} happens off screen ({cam.name})"]})
            if x["do"] == "pop" and x["who"] in props:   # ...and the liar's face is in the frame when it pops
                prev = [ln for ln in tl["lines"] if ln["who"] in actors and ln["t1"] <= x["t"] + 0.2 and x["t"] - ln["t1"] < 2.0]
                if prev:
                    liar = max(prev, key=lambda ln: ln["t1"])["who"]
                    ts = x["t"] - 0.1
                    sc.frame_set(B.sec(ts))
                    cp = cam.matrix_world.translation.copy()
                    v = world_to_camera_view(sc, cam, live_head(liar, ts))
                    if not (0.05 <= v.x <= 0.95 and 0.03 <= v.y <= 0.97 and v.z > 0) or face_angle(liar, cp) > 80:
                        report.append({"t0": round(x["t"], 2), "who": liar, "caption": "(pop proof)",
                                       "problems": [f"{x['t']:.1f}s pop without {liar}'s face in frame ({cam.name})"]})
    for f0, cam in marks:   # whole-shot check on the real (moving) camera: never inside or brushing a body
        f1 = next((f for f, c in marks if f > f0), sc.frame_end)
        for fr in range(f0, f1, 3):
            sc.frame_set(fr)
            ins = inside_someone(cam.matrix_world.translation, pad=0.3, who=list(actors) + list(props))
            if ins:
                report.append({"t0": round((fr - 1) / sc.render.fps, 2), "who": ins, "caption": "(camera path)",
                               "problems": [f"{(fr - 1) / sc.render.fps:.1f}s camera passes through {ins} ({cam.name})"]})
                break
    bad = [r for r in report if r["problems"]]
    print(f"[audit] {len(report) - len(bad)}/{len(report)} spoken lines clean", flush=True)
    for r in bad:
        print(f"[audit] {r['t0']:6.2f} {r['who']}: {'; '.join(r['problems'])}", flush=True)
    tl["_camera_audit"] = report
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
    ap.add_argument("--audit", help="write the camera audit (speaker visible/facing/unblocked per line) to this JSON")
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
    if a.audit:
        Path(a.audit).write_text(json.dumps(tl.get("_camera_audit", []), indent=1, ensure_ascii=False))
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
