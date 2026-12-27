"""Nightmare Minutes stage: one engine for the night-path folklore stories.

An episode is tools/horror/eps/<slug>.py with EP = dict(slug, look, vo, hold, lanterns, figure, camera, torch, ...).
    python tools/horror/eps/<slug>.py OUT_DIR [--still N,..] [--frames a-b] [--res 720x1280] [--samples 24]
    python tools/horror/eps/<slug>.py FRAMES_DIR OUT.mp4 [BED]      # grade, captions, sound (finish job)

Times are "bN" (beat), "m:mark", "end", numbers, and sums of them (the same clock as Little Lamb).
"""
from __future__ import annotations

import importlib.util
import json
import math
import random
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
FPS = 24


# ---------------------------------------------------------------- time
class Clock:
    def __init__(self, ep):
        f = ROOT / f"assets/horror/{ep['slug']}_vo.json"
        if f.exists():
            v = json.loads(f.read_text())
            self.beats, self.marks, self.end, self.words = v["beats"], v["marks"], v["end"], v["words"]
        else:
            n = len(ep["vo"]["beats"])
            self.beats = [i * 5.0 for i in range(n)]
            self.marks = {k: 2.0 + 2.0 * i for i, k in enumerate(ep["vo"].get("marks", {}))}
            self.end, self.words = n * 5.0 + 3, []

    def __call__(self, x):
        if isinstance(x, (int, float)):
            return float(x)
        t = 0.0
        for sign, tok in re.findall(r"([+-]?)\s*([^+-]+)", x.replace(" ", "")):
            if tok == "end":
                v = self.end
            elif tok.startswith("m:"):
                v = self.marks[tok[2:]]
            elif tok[0] == "b" and tok[1:].isdigit():
                v = self.beats[int(tok[1:])]
            else:
                v = float(tok)
            t += -v if sign == "-" else v
        return t


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


# ---------------------------------------------------------------- the world
def load_sf():
    s = importlib.util.spec_from_file_location("horror_style_frames", HERE / "style_frames.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


class Stage:
    def __init__(self, ep):
        self.ep, self.T = ep, Clock(ep)
        self.n_frames = int(round(self.T.end * FPS))
        T = self.T
        # camera keys: (time, (x, y, z), yaw, pitch, lens[, "cut"]); yaw 0 looks up the path (+Y), degrees
        self.cam_keys = [(T(k[0]), k[1], k[2], k[3], k[4], len(k) > 5) for k in ep["camera"]]
        self.torch_keys = [(T(a), v) for a, v in ep.get("torch", [(0, 1.0)])]
        self.lanterns = [dict(l, out=T(l["out"]) if l.get("out") is not None else None) for l in ep["lanterns"]]
        self.fig_keys = [(T(a), v) for a, v in ep.get("figure", [])]   # (time, (x, y, z, yaw) or None)

    # ------------------------------------------------ build
    def build(self):
        import bpy
        from mathutils import Vector
        sf = load_sf()
        sys.path.insert(0, str(HERE))
        import detail as D
        rng = random.Random(self.ep.get("seed", 5))
        sc = sf.build(self.ep.get("look", "cine"), rng)
        self.sc = sc
        # the style frame placed one lantern and one figure: remove everything from them on, then place ours
        for o in list(bpy.data.objects):
            if o.name.startswith("candle"):
                bpy.data.objects.remove(o)
        M = {m.name.split(".")[0]: m for m in bpy.data.materials}
        mats = dict(stone=M["stone"], stone_dark=M["sd"], candle=M["candle"], kimono=M["kimono"],
                    hairblack=M["hairb"], paleskin=M["pale"], eyes=M["eyes"], bark=M["bark"])
        # delete the style frame's own lantern/figure meshes (they sit near x 1.7,y 4.2 and x .35,y 7.5)
        for o in list(bpy.data.objects):
            if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("rock"):
                bpy.data.objects.remove(o)             # the test frame's disc-like pebbles
        for o in list(bpy.data.objects):
            if o.type == "MESH":
                p = o.location
                if (abs(p.x - 1.7) < 0.7 and abs(p.y - 4.2) < 0.7 and p.z < 2.2) or \
                   (abs(p.x - 0.35) < 0.5 and abs(p.y - 7.5) < 0.5 and p.z < 2.2):
                    bpy.data.objects.remove(o)
        # lanterns: each gets its own candle material and light, so it can go out
        self.L = []
        moss = D.mat("mossy", (0.17, 0.17, 0.155), 0.95, (0.060, 0.072, 0.042), 7, 1.0)
        wood = D.mat("lattice", (0.03, 0.02, 0.012), 0.9)
        for i, l in enumerate(self.lanterns):
            cm = mats["candle"].copy()
            cm.name = f"candle{i}"
            for o in D.lantern(l["x"], l["y"], moss, wood, cm, random.Random(40 + i)):
                o.visible_shadow = False                 # let the flame light the ground around the lantern
            ld = bpy.data.lights.new(f"flame{i}", "POINT")
            ld.color = (1.0, 0.55, 0.2)
            light = bpy.data.objects.new(f"flame{i}", ld)
            light.location = (l["x"], l["y"], 1.33)
            sc.collection.objects.link(light)
            light.data.energy = self.ep.get("candle", 22)
            light.data.shadow_soft_size = 0.06
            bsdf = next(n for n in cm.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
            for lk in list(bsdf.inputs["Base Color"].links):
                cm.node_tree.links.remove(lk)
            bsdf.inputs["Base Color"].default_value = (0.012, 0.011, 0.010, 1)   # a dead lantern is a black hole
            self.L.append(dict(l, light=light, bsdf=bsdf, base=light.data.energy))
        # a red torii gate at the foot of the path
        if self.ep.get("torii") is not None:
            ty = self.ep["torii"]
            red = sf.simple("torii", (0.22, 0.035, 0.02), 0.7)
            for sx in (-1, 1):
                sf.cyl((0.2 + sx * 1.35, ty, 1.7), 0.13, 0.12, 3.4, red)
            sf.boxo((0.2, ty, 3.45), (3.9, 0.22, 0.24), red)
            sf.boxo((0.2, ty, 3.62), (4.3, 0.3, 0.12), sf.simple("torii_top", (0.02, 0.02, 0.022), 0.6))
            sf.boxo((0.2, ty, 2.85), (3.0, 0.14, 0.16), red)
            D.rope(-1.1, 1.5, ty - 0.16, 2.80)
        D.undergrowth(random.Random(11))
        for o in list(bpy.data.objects):                 # the test frame's plain trees
            if o.type == "MESH" and o.data.materials and o.data.materials[0] == mats["bark"]:
                bpy.data.objects.remove(o)
        D.forest(random.Random(self.ep.get("seed", 5) + 100), mats["bark"], keep=[(l["x"], l["y"]) for l in self.lanterns])
        # the figure, on an empty so it can be moved and turned
        self.fig = bpy.data.objects.new("figure", None)
        sc.collection.objects.link(self.fig)
        D.woman(self.fig)
        # camera and flashlight
        self.cam = sc.camera
        self.cam.data.dof.use_dof = True
        self.cam.data.dof.aperture_fstop = 3.2
        tor = bpy.data.objects.get("torch")
        if tor is None:
            sp = bpy.data.lights.new("torch", "SPOT")
            sp.energy, sp.color, sp.spot_size, sp.spot_blend, sp.shadow_soft_size = 900, (1.0, 0.92, 0.78), 0.5, 0.35, 0.04
            tor = bpy.data.objects.new("torch", sp)
            sc.collection.objects.link(tor)
        self.torch, self.torch_base = tor, tor.data.energy
        # a second moon on the other side, for shots that look back down the path
        self.moon = bpy.data.objects["moon"]
        self.moon2 = self.moon.copy()
        self.moon2.data = self.moon.data.copy()
        sc.collection.objects.link(self.moon2)
        self.moon2.location = (3, -60, 28)
        self.moon2.rotation_euler = (Vector((0, 10, 0)) - self.moon2.location).to_track_quat("-Z", "Y").to_euler()
        self.moon_base = self.moon.data.energy
        tor.data.spot_size, tor.data.spot_blend = 0.85, 0.6
        self.torch_base *= self.ep.get("torch_level", 0.45)
        sc.cycles.volume_step_rate = 4.0
        sc.cycles.volume_max_steps = 64
        # fog far enough to reach the end of the path
        for o in bpy.data.objects:
            if o.type == "MESH" and o.data.materials and o.data.materials[0].name.startswith("fog"):
                o.location = (0, 26, 6)
                o.scale = (24, 34, 6.5)
        return sc, {}

    # ------------------------------------------------ animation
    def cam_at(self, t):
        ks = self.cam_keys
        prev = ks[0]
        for k in ks:
            if k[0] > t:
                if k[5]:                              # a cut: hold until it happens
                    return prev[1:5], 0.0
                u = smooth((t - prev[0]) / max(1e-3, k[0] - prev[0]))
                pos = tuple(a + (b - a) * u for a, b in zip(prev[1], k[1]))
                sp = math.dist(prev[1], k[1]) / max(0.1, k[0] - prev[0])
                return (pos, prev[2] + (k[2] - prev[2]) * u, prev[3] + (k[3] - prev[3]) * u,
                        prev[4] + (k[4] - prev[4]) * u), sp
            prev = k
        return prev[1:5], 0.0

    def step(self, keys, t, default):
        v = default
        for a, x in keys:
            if a <= t:
                v = x
        return v

    def pose(self, sc, O, i):
        from mathutils import Euler, Vector
        t = i / FPS
        (pos, yaw, pitch, lens), speed = self.cam_at(t)
        # handheld: slow drift, plus a walking bob when moving
        w = min(1.0, speed / 1.0)
        n = lambda f, p: math.sin(t * f + p) * 0.6 + math.sin(t * f * 2.3 + p * 1.7) * 0.4    # noqa: E731
        bob = 0.035 * w * abs(math.sin(math.pi * 1.8 * t))
        x = pos[0] + 0.02 * n(0.7, 1.3) + 0.03 * w * math.sin(math.pi * 1.8 * t)
        z = pos[2] + 0.012 * n(0.9, 4.0) - bob
        yaw += 0.8 * n(0.5, 2.1) + 0.6 * w * math.sin(math.pi * 1.8 * t + 0.6)
        pitch += 0.6 * n(0.6, 5.2) + 0.5 * w * math.sin(math.pi * 3.6 * t)
        self.cam.location = (x, pos[1], z)
        self.cam.rotation_euler = Euler((math.radians(90 + pitch), 0, math.radians(-yaw)), "XYZ")
        self.cam.data.lens = lens
        # focus on what is ahead
        self.cam.data.dof.focus_distance = self.ep.get("focus", 6.0)
        # flashlight: a little lower and to the right of the eyes, aimed slightly down the view, with flicker
        q = self.cam.rotation_euler.to_quaternion()
        self.torch.location = Vector((x, pos[1], z)) + q @ Vector((0.16, -0.18, 0.05))
        lag = 0.7 * math.sin(t * 0.9) + 0.5 * math.sin(t * 1.7 + 1)
        aim = Euler((math.radians(-3 + lag * 0.6), math.radians(lag), 0)).to_matrix()
        self.torch.rotation_euler = (q.to_matrix() @ aim).to_euler()
        k = self.step(self.torch_keys, t, 1.0)
        if isinstance(k, str):                       # "flicker": the bulb stutters
            r = random.Random(int(t * 12))
            k = r.choice((0.0, 0.15, 0.5, 1.0, 0.05))
        self.torch.data.energy = self.torch_base * k
        # lanterns: living flames; some go out
        for j, l in enumerate(self.L):
            r = random.Random(int(t * 10) * 31 + j * 97)
            on = 1.0 if l["out"] is None or t < l["out"] else 0.0
            if l["out"] is not None and l["out"] - 0.5 < t < l["out"]:
                on = r.choice((0.2, 0.6, 1.0))
            fl = on * (0.85 + 0.3 * r.random())
            l["light"].data.energy = l["base"] * fl
            if "Emission Strength" in l["bsdf"].inputs:
                l["bsdf"].inputs["Emission Strength"].default_value = 6.0 * fl
        back = smooth((0.35 - math.cos(math.radians(yaw))) / 0.7)      # 0 looking up the path, 1 looking back
        self.moon.data.energy = self.moon_base * (1 - back)
        self.moon2.data.energy = self.moon_base * back
        # the figure
        at = self.step(self.fig_keys, t, None)
        if at is None:
            self.fig.location = (0, -500, 0)
        else:
            self.fig.location = at[:3]
            self.fig.rotation_euler = (0, 0, math.radians(at[3]))
        return {"pts": {}}


# ---------------------------------------------------------------- finish: grade, captions, sound
def _finish_init(ep, fd, tmp):
    """Per process: the grade, fonts and captions."""
    global G
    import numpy as np
    from PIL import ImageFont
    sp = importlib.util.spec_from_file_location("horror_post", HERE / "post.py")
    post = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(post)
    y, x = np.mgrid[0:post.H, 0:post.W].astype(np.float32)
    r = np.sqrt(((x - post.W / 2) / (post.W / 2)) ** 2 + ((y - post.H / 2) / (post.H / 2)) ** 2)
    edge = np.clip(r - 0.35, 0, 1) ** 1.6
    post.vignette = lambda a, k=0.55: a * (1 - k * edge)[..., None]
    noise = np.random.default_rng(1).normal(0, 1, (post.H + 400, post.W + 400)).astype(np.float32)
    for ax in (0, 1):                                 # soft, film-sized grain (single-pixel grain dies in compression)
        noise = (np.roll(noise, 1, ax) + 2 * noise + np.roll(noise, -1, ax)) / 4
    noise *= 0.55 / noise.std()
    G = dict(post=post, noise=noise, i=0, T=Clock(ep), ep=ep, fd=Path(fd), tmp=Path(tmp),
             font=lambda n: ImageFont.truetype(str(ROOT / "assets/fonts/Lora-Bold.ttf"), n))
    G["caps"] = _chunks(G["T"].words)

    def grain(a, amt, seed=1):                        # moving grain: one big noise field, a new corner every frame
        g = random.Random(G["i"] * 7 + seed)
        oy, ox = g.randrange(400), g.randrange(400)
        return a + amt * noise[oy:oy + post.H, ox:ox + post.W][..., None]
    post.grain = grain


def _finish_frame(i):
    import numpy as np
    from PIL import Image, ImageDraw
    post, ep, T = G["post"], G["ep"], G["T"]
    f = next((x for x in (G["fd"] / f"f_{i + 1:04d}.png", G["fd"] / f"still_{i + 1:04d}.png") if x.exists()), None)
    if f is None:
        return
    t, G["i"] = i / FPS, i
    a = {"cine": post.cine, "vhs": post.vhs, "ink": post.ink, "dusk": post.dusk}[ep.get("look", "cine")](post.load(f))
    if ep.get("black_from") and t >= T(ep["black_from"]):
        a = a * 0.0
    img = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).convert("RGBA")
    lay = Image.new("RGBA", img.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    for c in G["caps"]:
        if c["s"] - 0.04 <= t < c["e"]:
            k, sz = min(1.0, (t - c["s"] + 0.04) / 0.10), 74
            while d.textlength(c["text"], font=G["font"](sz)) > post.W - 150:
                sz -= 3
            d.text((post.W / 2, 1400), c["text"], font=G["font"](sz), fill=(244, 240, 232, int(255 * k)), anchor="mm",
                   stroke_width=6, stroke_fill=(0, 0, 0, int(200 * k)))
            break
    Image.alpha_composite(img, lay).convert("RGB").save(G["tmp"] / f"o_{i + 1:04d}.jpg", quality=94)


def finish(ep, argv):
    from multiprocessing import Pool
    T = Clock(ep)
    fd, out = Path(argv[0]), argv[1]
    bed = argv[2] if len(argv) > 2 and argv[2] else str(ROOT / f"assets/horror/{ep['slug']}_bed.mp3")
    vo = str(ROOT / f"assets/horror/{ep['slug']}_vo.mp3")
    with tempfile.TemporaryDirectory() as tmp:
        with Pool(initializer=_finish_init, initargs=(ep, str(fd), tmp)) as p:
            p.map(_finish_frame, range(int(round(T.end * FPS))), chunksize=8)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-framerate", str(FPS), "-i", f"{tmp}/o_%04d.jpg",
                        "-i", vo, "-i", bed, "-filter_complex",
                        f"[1:a]volume={ep.get('vo_vol', 1.15)},apad[v];[2:a]volume={ep.get('bed_vol', 0.9)},apad[b];"
                        "[v][b]amix=inputs=2:duration=longest:normalize=0,alimiter=limit=0.95[a]",
                        "-map", "0:v", "-map", "[a]", "-t", f"{T.end}", "-c:v", "libx264", "-crf", "20", "-maxrate", "16M",
                        "-bufsize", "32M", "-preset", "medium", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", out], check=True)
    print(out)


def _chunks(words, maxw=4):
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        if len(cur) >= maxw or (w["w"][-1] in ".,?!\u2026" and w["w"] not in ("Mr.", "Mrs.")) or (nxt and nxt["s"] - w["e"] > 0.4) or (nxt and w["w"][-1] == ":" and (w.get("cut") or nxt.get("id") != w.get("id"))) or nxt is None:
            out.append({"text": " ".join(x["w"] for x in cur).replace("...", "\u2026"), "s": cur[0]["s"],
                        "e": cur[-1]["e"]})
            cur = []
    for a, b in zip(out, out[1:]):
        a["e"] = min(a["e"] + 0.7, b["s"])
    return out


def main(ep):
    argv = sys.argv[1:]
    if len(argv) >= 2 and argv[1].endswith(".mp4"):
        return finish(ep, argv)
    sys.path.insert(0, str(ROOT / "tools/explainer"))
    import kit
    st = Stage(ep)
    kit.run(st.build, st.pose, st.n_frames, default_samples=24)
