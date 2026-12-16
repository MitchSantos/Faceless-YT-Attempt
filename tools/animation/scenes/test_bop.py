"""Test scene: 'Ele é super calmo' (He's super calm). ~11 s vertical Short, pt-BR.

  python3 tools/animation/scenes/test_bop.py --preview            # 8 stills for review
  python3 tools/animation/scenes/test_bop.py --render OUT_DIR      # all frames as PNG
"""
import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bpy  # noqa: E402
from mathutils import Vector  # noqa: E402

import blocky as B  # noqa: E402

import voice  # noqa: E402

# Audio first: every time below is derived from the real voice lengths.
SCRIPT = [("pip", "Moss! Olha meu pet novo!"), ("moss", "É um Popper."),
          ("pip", "O nome dele é Bop. Ele é super calmo."), ("moss", "Super calmo.")]
VO = [voice.line(w, t) for w, t in SCRIPT]
T = {}
T["l1"] = 0.15
T["l2"] = T["l1"] + VO[0]["speech_end"] + 0.45          # beat, then cut to Moss
T["l3"] = T["l2"] + VO[1]["speech_end"] + 0.40
T["puff"] = T["l3"] + VO[2]["speech_end"] + 0.25          # uh-oh
T["pop"] = T["puff"] + 1.15
T["back"] = T["pop"] + 1.4                                # poof rule: Bop returns
T["l4"] = T["pop"] + 2.2
END = round(T["l4"] + VO[3]["speech_end"] + 0.9, 2)       # hold on the deadpan
STARTS = [T["l1"], T["l2"], T["l3"], T["l4"]]
# (start, end, speaker, line): caption + lip-sync track
LINES = [(s, round(s + v["speech_end"], 2), v["who"], v["text"]) for s, v in zip(STARTS, VO)]
VOICES = [(s, v["file"]) for s, v in zip(STARTS, VO)]
SFX = [(T["puff"] + 0.05, "whoosh-reverse-1s"), (T["pop"], "pop-1"), (T["pop"] + 0.35, "impact-soft-1"),
       (T["back"], "pop-2")]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    B.world()
    pip = B.Character("pip", loc=(-0.9, 0, 0), facing_deg=-15)
    moss = B.Character("moss", loc=(1.9, 0.9, 0), facing_deg=35)
    bop = B.Popper(loc=(-0.55, -0.95, 0))

    # performance
    pip.idle(0, END, energy=1.4)
    moss.idle(0, END, energy=0.5)
    pip.pose(0.0, "present", hold=LINES[0][1])
    pip.set_brows(0.0, "up")
    moss.blink(T["l2"] - 0.25)
    moss.blink(T["puff"] + 0.3)
    pip.pose(T["l3"] - 0.15, "rest")
    pip.pose(T["l3"] + 1.2, "point", hold=1.0)
    pip.pose(T["puff"] - 0.1, "rest")
    for t0, t1, who, text in LINES:
        {"pip": pip, "moss": moss}[who].talk(t0, t1, text, loud=(who == "pip"))
    # Bop: happy hop, then the puff, then the pop, then back like nothing happened
    for t in (T["l3"] + 0.15, T["l3"] + 0.85, T["l3"] + 1.55):
        bop.root.location = (-0.55, -0.95, 0)
        bop.root.keyframe_insert("location", frame=B.sec(t))
        bop.root.location = (-0.55, -0.95, 0.25)
        bop.root.keyframe_insert("location", frame=B.sec(t + 0.15))
        bop.root.location = (-0.55, -0.95, 0)
        bop.root.keyframe_insert("location", frame=B.sec(t + 0.3))
    bop.puff(T["puff"], T["pop"] - 0.05)
    bop.pop(T["pop"], reappear=T["back"])
    pip.knocked_over(T["pop"] + 0.02)
    pip.hair_frazzle(T["pop"] + 0.02)
    moss.blink(T["l4"] - 0.4)

    head = lambda c: c.root.location + Vector((0, 0, 2.15 * c.root.scale.z))  # noqa: E731
    # shots: something new every 1.2-2.7 s, deadpan gets the tight push-in
    B.shot("c1_pip_close", 0.0, T["l2"] - 0.25, head(pip), "close", side=-0.25, focus=pip.head)
    B.shot("c2_moss_react", T["l2"] - 0.25, T["l3"] - 0.15, head(moss), "reaction", side=0.35, focus=moss.head)
    B.shot("c3_two_shot", T["l3"] - 0.15, T["puff"], Vector((-0.6, -0.4, 1.1)), "medium", side=-0.15, push=0.12)
    B.shot("c4_bop_puff", T["puff"], T["pop"], Vector((-0.55, -0.95, 0.45)), "close", side=0.1, push=0.35, height=0.6)
    B.shot("c5_pop_wide", T["pop"], T["l4"] - 0.4, Vector((0.4, 0.3, 1.0)), "wide", side=0.15, push=0.05)
    B.shot("c6_moss_deadpan", T["l4"] - 0.4, END, head(moss), "reaction", side=0.35, push=0.08, focus=moss.head)
    B.setup_render(t_end=END)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--preview", action="store_true")
    ap.add_argument("--render")
    ap.add_argument("--blend")
    ap.add_argument("--res", default="720x1280")
    ap.add_argument("--samples", type=int, default=12)
    a = ap.parse_args(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:])
    build()
    sc = bpy.context.scene
    sc.render.resolution_x, sc.render.resolution_y = map(int, a.res.split("x"))
    sc.cycles.samples = a.samples
    if a.blend:
        bpy.ops.wm.save_as_mainfile(filepath=a.blend)
    if a.preview:
        out = Path("/tmp/claude-0/s/373530575819/scratchpad/preview")
        out.mkdir(parents=True, exist_ok=True)
        for t in (0.8, T["l2"] + 0.4, T["l3"] + 1.0, T["puff"] + 0.6, T["pop"] + 0.3, T["pop"] + 1.0, T["back"] + 0.3, T["l4"] + 0.5):
            sc.frame_set(B.sec(t))
            sc.render.filepath = str(out / f"t{t:05.2f}.png")
            bpy.ops.render.render(write_still=True)
            print("wrote", sc.render.filepath)
    if a.render:
        sc.render.filepath = str(Path(a.render) / "f_")
        bpy.ops.render.render(animation=True)
