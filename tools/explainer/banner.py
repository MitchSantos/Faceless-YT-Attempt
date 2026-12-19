"""CuboLab channel banner art: a row of cube people on the warm backdrop (text is added by banner_text.py).
    python tools/explainer/banner.py OUT_DIR --still 1 --res 2560x1440 --samples 24
"""
from __future__ import annotations

import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from kit import box, mat  # noqa: E402

SPOTS = [(0.15, 0.25, False, 0.92), (0.80, -0.05, False, 1.0), (1.50, 0.0, True, 1.0), (2.20, 0.10, False, 0.96),
         (2.80, 0.35, False, 0.88)]


def build():
    sc, M = kit.start("B")
    bg = mat("bg", (0.93, 0.56, 0.16))
    box("back", (0, 2.2, 1.0), (40, 0.2, 14), bg, 0.0)
    box("floor", (0, -40, -0.1), (60, 90, 0.2), bg, 0.0)
    rng = random.Random(11)
    P = [kit.person(M, rng, you=you, marker=False) for _, _, you, _ in SPOTS]
    return sc, dict(M=M, P=P)


def pose(sc, O, i):
    for p, (x, y, you, s) in zip(O["P"], SPOTS):
        kit.pose_person(p, (x, y, 0.0), heading=((1.5 - x) * 0.25 - 0.1, -1), s=s, arms_up=you)
    kit.aim(O["M"], (0.0, 0, 0.62), az=-90, el=4, dist=40.0, lens=153)
    sc.camera.data.dof.use_dof = False
    return {"pts": {}}


kit.run(build, pose, 1, default_samples=24)
