"""Bake CC0 Quaternius Universal Animation Library clips (glTF mirror: github.com/J-Ponzo/gltf-universal-animation-library)
into tiny per-part rotation tracks for our rigid block characters (no elbows/knees): each limb follows the
shoulder->wrist / hip->ankle direction, plus spine lean, head turn and hips bob. Output: assets/clips/<clip>.json

  python tools/animation/bake_clips.py /path/to/AnimationLibrary_Godot_Standard.gltf
"""
import json
import sys
from pathlib import Path

import bpy
from mathutils import Vector

CLIPS = ["Idle_Loop", "Idle_Talking_Loop", "Walk_Loop", "Jog_Fwd_Loop", "Hit_Chest", "Hit_Head", "Death01",
         "Interact", "Dance_Loop", "Jump_Start", "Jump_Land", "Sitting_Talking_Loop", "Punch_Jab", "Spell_Simple_Shoot"]
OUT = Path(__file__).resolve().parents[2] / "assets/clips"
FPS = 30


def main(src: str):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.ops.import_scene.gltf(filepath=src)
    rig = next(o for o in bpy.data.objects if o.type == "ARMATURE")
    sc = bpy.context.scene
    OUT.mkdir(parents=True, exist_ok=True)
    rig.animation_data_create()
    pb = rig.pose.bones
    for name in CLIPS:
        act = bpy.data.actions.get(name)
        if act is None:
            print("missing", name)
            continue
        rig.animation_data.action = act
        f0, f1 = map(int, act.frame_range)
        src_fps = sc.render.fps
        frames = []
        n = int((f1 - f0) / src_fps * FPS) + 1
        for i in range(n):
            sc.frame_set(f0 + round(i * src_fps / FPS))
            M = rig.matrix_world
            P = lambda b, tail=False: M @ (pb[b].tail if tail else pb[b].head)   # noqa: E731
            hips = P("DEF-hips")
            # character frame: facing direction from the hips' rest; the rig faces -Y like ours
            def d(a, b):
                v = (b - a)
                return [round(x, 4) for x in v.normalized()]
            frames.append({
                "arm_l": d(P("DEF-upper_arm.L"), P("DEF-hand.L")), "arm_r": d(P("DEF-upper_arm.R"), P("DEF-hand.R")),
                "leg_l": d(P("DEF-thigh.L"), P("DEF-foot.L")), "leg_r": d(P("DEF-thigh.R"), P("DEF-foot.R")),
                "spine": d(hips, P("DEF-neck")), "head": d(P("DEF-head"), P("DEF-head", True)),
                "face": [round(x, 4) for x in (pb["DEF-head"].matrix.to_3x3() @ Vector((0, 0, 1))).normalized()]
                if False else None,
                "hips": [round(hips.x, 4), round(hips.y, 4), round(hips.z, 4)],
            })
        (OUT / f"{name}.json").write_text(json.dumps({"fps": FPS, "loop": name.endswith("_Loop"), "frames": frames}))
        print("baked", name, len(frames), "frames")
    # rest pose for reference (what "standing still" looks like in this rig)
    rig.animation_data.action = bpy.data.actions.get("A_TPose")


if __name__ == "__main__":
    main(sys.argv[-1])
