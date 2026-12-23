"""Little Lamb Stories, channel art in the look of the videos (Pip the lamb, the shepherd, the flock).
    python3 tools/lamb/brand.py OUT_DIR --still 1  --res 1080x1080 --samples 48     the round picture
    python3 tools/lamb/brand.py OUT_DIR --still 49 --res 1640x720  --samples 48     the cover (the name is added by tools/publish/cover.py)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "eps"))
import lost_sheep  # noqa: E402
import stage  # noqa: E402

EP = dict(lost_sheep.EP)
EP["slug"] = "lost_sheep"
EP["set"] = dict(EP["set"], sheep=[(-0.05, 0.75, 0.45), (2.62, 0.62, -0.45), (0.62, 1.30, -0.35), (-1.0, 1.55, 0.3)], stones=5, hills=0, sun=(-3.1, 4.4, 2.0),
                 decor=[("fence", dict(at=(0.4, 2.75), rz=0.0, length=6.4))], trees=[(-2.9, 2.2, 0.9), (3.3, 2.3, 1.0)])
EP["cast"] = dict(shep=dict(preset="shepherd", x=1.72, y=0.45, face=-0.15, armR="hold"), pip=dict(kind="pip", x=0.82, y=-0.40, face=-0.10))
EP["props"] = dict(staff=dict(kind="staff", hold="shep.R"))
EP["keys"] = []
EP["tags"], EP["sfx"] = [], []


def sharp(st, t):
    """The whole lamb in focus, the field behind it soft."""
    import bpy
    bpy.context.scene.camera.data.dof.aperture_fstop = 3.2 if t < 1 else 1.6


EP["each"] = sharp
EP["shots"] = [(1.0, (0.775, -0.40, 0.385), -78, 6, 1.42, 60, 0.0), (None, (0.22, 0.3, 0.84), -90, 6, 8.4, 60, 0.0)]

if __name__ == "__main__":
    stage.main(EP)
