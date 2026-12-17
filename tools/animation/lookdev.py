"""Render the same moments in each art style, side by side, to choose a look.

  python3 tools/animation/lookdev.py TIMELINE.json OUT.png --times 0.5 3.8 9.4 --styles plastic pixel toon
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from tools.portable import FONT, ff  # noqa: E402

ONE = r'''
import sys, json
sys.path.insert(0, "{here}")
import blocky as B
B.set_style("{style}")
import director, bpy
tl = json.load(open("{tl}"))
director.build(tl)
sc = bpy.context.scene
sc.render.resolution_x, sc.render.resolution_y = {w}, {h}
sc.cycles.samples = {samples}
B.use_gpu("auto")
for t in {times}:
    sc.frame_set(B.sec(t))
    sc.render.filepath = "{out}/{style}_%06.2f.png" % t
    bpy.ops.render.render(write_still=True)
'''

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("timeline")
    ap.add_argument("out")
    ap.add_argument("--times", type=float, nargs="+", default=[0.5, 3.8, 9.4])
    ap.add_argument("--styles", nargs="+", default=["plastic", "roblox"])
    ap.add_argument("--res", default="540x960")
    ap.add_argument("--samples", type=int, default=16)
    a = ap.parse_args()
    w, h = map(int, a.res.split("x"))
    with tempfile.TemporaryDirectory() as tmp:
        for st in a.styles:
            code = ONE.format(here=HERE, style=st, tl=Path(a.timeline).resolve(), w=w, h=h, samples=a.samples,
                              times=a.times, out=tmp)
            subprocess.run([sys.executable, "-c", code], check=True, stdout=subprocess.DEVNULL)
        rows = []
        for st in a.styles:
            files = [f"{tmp}/{st}_{t:06.2f}.png" for t in a.times]
            row = f"{tmp}/row_{st}.png"
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum((["-i", f] for f in files), []), "-filter_complex",
                            "".join(f"[{i}]" for i in range(len(files))) + f"hstack=inputs={len(files)}," +
                            f"drawtext=fontfile={ff(FONT)}:text='{st}':x=12:y=12:fontsize=44:fontcolor=white:box=1:boxcolor=black@0.6",
                            row], check=True)
            rows.append(row)
        if len(rows) == 1:
            shutil.move(rows[0], a.out)
        else:
          subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *sum((["-i", r] for r in rows), []), "-filter_complex",
                        "".join(f"[{i}]" for i in range(len(rows))) + f"vstack=inputs={len(rows)}", a.out], check=True)
    print(a.out)
