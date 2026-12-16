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

# (start, end, speaker, line) — the caption + lip-sync track
LINES = [
    (0.15, 1.6, "pip", "Moss! Olha meu pet novo!"),
    (2.25, 3.0, "moss", "É um Popper."),
    (3.45, 5.7, "pip", "O nome dele é Bop. Ele é super calmo."),
    (9.4, 10.3, "moss", "Super calmo."),
]
END = 11.2
SFX = [(6.05, "whoosh-reverse-1s"), (7.2, "pop-1"), (7.55, "impact-soft-1"), (8.6, "pop-2")]


def build():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    B.world()
    pip = B.Character("pip", loc=(-0.9, 0, 0), facing_deg=-15)
    moss = B.Character("moss", loc=(1.9, 0.9, 0), facing_deg=35)
    bop = B.Popper(loc=(-0.55, -0.95, 0))

    # performance
    pip.idle(0, END, energy=1.4)
    moss.idle(0, END, energy=0.5)
    pip.pose(0.0, "present", hold=1.6)
    pip.set_brows(0.0, "up")
    moss.blink(2.0)
    moss.blink(6.4)
    pip.pose(3.3, "rest")
    pip.pose(4.6, "point", hold=1.0)
    pip.pose(5.9, "rest")
    for t0, t1, who, text in LINES:
        {"pip": pip, "moss": moss}[who].talk(t0, t1, text, loud=(who == "pip"))
    # Bop: happy hop, then the puff, then the pop, then back like nothing happened
    for t in (3.6, 4.3, 5.0):
        bop.root.location = (-0.55, -0.95, 0)
        bop.root.keyframe_insert("location", frame=B.sec(t))
        bop.root.location = (-0.55, -0.95, 0.25)
        bop.root.keyframe_insert("location", frame=B.sec(t + 0.15))
        bop.root.location = (-0.55, -0.95, 0)
        bop.root.keyframe_insert("location", frame=B.sec(t + 0.3))
    bop.puff(6.0, 7.15)
    bop.pop(7.2, reappear=8.6)
    pip.knocked_over(7.22)
    pip.hair_frazzle(7.22)
    moss.blink(9.0)

    head = lambda c: c.root.location + Vector((0, 0, 2.15 * c.root.scale.z))  # noqa: E731
    # shots: something new every 1.2-2.7 s, deadpan gets the tight push-in
    B.shot("c1_pip_close", 0.0, 1.9, head(pip), "close", side=-0.25, focus=pip.head)
    B.shot("c2_moss_react", 1.9, 3.3, head(moss), "reaction", side=0.35, focus=moss.head)
    B.shot("c3_two_shot", 3.3, 6.0, Vector((-0.6, -0.4, 1.1)), "medium", side=-0.15, push=0.12)
    B.shot("c4_bop_puff", 6.0, 7.2, Vector((-0.55, -0.95, 0.45)), "close", side=0.1, push=0.35, height=0.6)
    B.shot("c5_pop_wide", 7.2, 9.0, Vector((0.4, 0.3, 1.0)), "wide", side=0.15, push=0.05)
    B.shot("c6_moss_deadpan", 9.0, END, head(moss), "reaction", side=0.35, push=0.08, focus=moss.head)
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
        for t in (0.8, 2.6, 4.5, 6.6, 7.5, 8.2, 8.9, 10.0):
            sc.frame_set(B.sec(t))
            sc.render.filepath = str(out / f"t{t:05.2f}.png")
            bpy.ops.render.render(write_still=True)
            print("wrote", sc.render.filepath)
    if a.render:
        sc.render.filepath = str(Path(a.render) / "f_")
        bpy.ops.render.render(animation=True)
