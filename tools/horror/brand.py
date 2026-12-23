"""Nightmare Minute, channel art from our own scenes.
    python3 tools/horror/brand.py cover OUT_DIR --still 600  --res 1640x922  --samples 24     the woman on the shrine path (EP01), moved right so that the name fits beside her
    python3 tools/horror/brand.py round OUT_DIR --still 1128 --res 3600x3600 --samples 24     the wolf's face (EP02), a cut of 1080x1080 out of the picture
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parent / "eps"))
CUT = (0.364, 0.375, 0.664, 0.675)                              # left, bottom, right, top


def cover():
    import lantern
    import nstage
    build = nstage.Stage.build

    def moved(self):
        r = build(self)
        self.cam.data.shift_x = -0.17
        return r
    nstage.Stage.build = moved
    nstage.main(lantern.EP)


def face():
    import importlib.util
    import dstage
    sp = importlib.util.spec_from_file_location("ep_wolf", Path(__file__).resolve().parent / "eps/wolf.py")    # the set module is called wolf too
    wolf = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(wolf)
    build = wolf.EP["build"]

    def cut(st):
        sc = build(st)
        r = sc.render
        r.use_border = r.use_crop_to_border = True
        r.border_min_x, r.border_min_y, r.border_max_x, r.border_max_y = CUT
        return sc
    wolf.EP["build"] = cut
    dstage.main(wolf.EP)


if __name__ == "__main__":
    dict(cover=cover, round=face)[sys.argv.pop(1)]()
