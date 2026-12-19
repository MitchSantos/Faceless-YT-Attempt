"""CuboLab channel picture: the teal-shirt cube person, head and shoulders, on a plain warm backdrop.
    python tools/explainer/logo.py OUT_DIR --still 1 --res 800x800 --samples 48
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import box, mat  # noqa: E402


def build():
    sc, M = kit.start("B")
    bg = mat("bg", (0.93, 0.56, 0.16))
    box("back", (0, 1.6, 1.0), (12, 0.2, 12), bg, 0.0)
    box("floor", (0, 0, -0.3), (12, 12, 0.2), bg, 0.0)
    p = kit.person(M, random.Random(3), you=True, marker=False)
    return sc, dict(M=M, p=p)


def pose(sc, O, i):
    kit.pose_person(O["p"], (0, 0, 0), heading=(-0.33, -1), s=1.0, tilt=(0.0, 0.06))
    kit.aim(O["M"], (0.03, 0, 0.80), az=-90, el=5, dist=9.0, lens=255)
    sc.camera.data.dof.use_dof = False
    return {"pts": {}}


kit.run(build, pose, 1, default_samples=48)
