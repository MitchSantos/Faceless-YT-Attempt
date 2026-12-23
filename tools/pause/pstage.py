"""Runs a pause-game episode: draws frames (shared runner in tools/explainer/kit.py) and finishes the video (hud.py)."""
import sys
from pathlib import Path


def main(ep):
    argv = sys.argv[1:]
    if len(argv) >= 2 and argv[1].endswith(".mp4"):
        import hud
        return hud.finish(ep, argv)
    if len(argv) >= 2 and argv[1] == "--cards":                 # finished single frames: FRAMES --cards OUT_DIR n,n
        import hud
        Path(argv[2]).mkdir(parents=True, exist_ok=True)
        return hud.finish(ep, [argv[0], "x", "", argv[3]], only=argv[2])
    if "--labels-only" in argv:
        return
    import kit
    kit.run(ep.build, ep.pose, ep.N, default_samples=24)
