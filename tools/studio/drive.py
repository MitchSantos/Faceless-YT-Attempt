"""Drive Roblox Studio from Python: one command films a whole episode.

Runs on the PC that runs Studio (the cloud PC), with Studio open on any place and the CubopolisBridge plugin
installed (docs/STUDIO_SETUP.md).

  python -m tools.studio.drive ping
  python -m tools.studio.drive verify-anims                 # are the animation ids in tools/studio/anims.json usable?
  python -m tools.studio.drive run "print(workspace:GetChildren())"
  python -m tools.studio.drive install episodes/<slug>/timeline.json      # set the take up, don't play it
  python -m tools.studio.drive episode episodes/<slug>/timeline.json [OUT.mp4] [--no-obs] [--res 1080x1920]

`episode`: timeline -> package -> install into Studio -> OBS starts recording -> Play -> wait for the take to end
-> OBS stops -> tools/studio/post.py crops, syncs and adds voices, captions, SFX and music. With --no-obs it only
plays the take (record it yourself, then run tools.studio.post on the file).
"""
from __future__ import annotations

import argparse
import json
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tools.studio import package as packager  # noqa: E402
from tools.studio.bridge import Bridge, StudioError  # noqa: E402

RUNTIME = ROOT / "tools/studio/runtime"
MODULES = ["Util", "Set", "Cast", "Fx", "Acts"]
CLOSE = "]" + "=" * 8 + "]"      # must match the long bracket the plugin wraps the package in


def install_args(pkg: dict) -> dict:
    text = json.dumps(pkg, ensure_ascii=False, separators=(",", ":"))
    if CLOSE in text:
        raise ValueError("the package contains the long-bracket terminator")
    return {
        "modules": {m: (RUNTIME / f"{m}.luau").read_text() for m in MODULES},
        "runner": (RUNTIME / "Runner.server.luau").read_text(),
        "camera": (RUNTIME / "Camera.client.luau").read_text(),
        "package": text,
    }


def install(b: Bridge, tl_path: Path) -> dict:
    pkg = packager.build(json.loads(tl_path.read_text()))
    tl_path.with_name("studio_package.json").write_text(json.dumps(pkg, indent=1, ensure_ascii=False))
    b.call("install", install_args(pkg))
    m = pkg.get("map") or {}
    res = b.call("insert_map", {"asset_id": m.get("asset_id"), "pivot": m.get("pivot")}, timeout=180)
    print(f"installed: {len(pkg['acts'])} acts, {len(pkg['shots'])} shots, {pkg['end']:.1f}s, map={res.get('map')}")
    return pkg


def play(b: Bridge, pkg: dict) -> dict:
    b.call("play")
    limit = pkg["end"] + 120          # build + client wait (30 s) + the take + slack
    t = time.time()
    while time.time() - t < limit:
        time.sleep(1)
        st = b.call("status")
        if not st["playing"]:
            if st.get("error"):
                raise StudioError(f"play session failed: {st['error']}")
            return st
    b.call("run", {"code": "game:GetService('StudioTestService'):EndTest('timeout')"})
    raise StudioError(f"the take didn't finish within {limit:.0f} s")


def main(argv=None):
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("ping")
    sub.add_parser("verify-anims")
    r = sub.add_parser("run")
    r.add_argument("code")
    i = sub.add_parser("install")
    i.add_argument("timeline")
    e = sub.add_parser("episode")
    e.add_argument("timeline")
    e.add_argument("out", nargs="?")
    e.add_argument("--no-obs", action="store_true")
    e.add_argument("--res", default="1080x1920")
    a = ap.parse_args(argv)

    with Bridge() as b:
        print("waiting for the Studio plugin...")
        b.wait_for_plugin(90)
        if a.cmd == "ping":
            print(b.call("ping"))
        elif a.cmd == "verify-anims":
            anims = json.loads((ROOT / "tools/studio/anims.json").read_text())
            ids = {k: v for k, v in anims.items() if isinstance(v, str) and v.startswith("rbxassetid://")}
            res = b.call("verify_anims", {"anims": ids}, timeout=120)
            bad = [k for k, ok in res.items() if not ok]
            print(json.dumps(res, indent=1))
            print("all animation ids load" if not bad else f"NOT loading: {', '.join(bad)}")
            anims["verified"] = not bad
            (ROOT / "tools/studio/anims.json").write_text(json.dumps(anims, indent=1) + "\n")
        elif a.cmd == "run":
            print(json.dumps(b.call("run", {"code": a.code}), indent=1, ensure_ascii=False))
        elif a.cmd == "install":
            install(b, Path(a.timeline))
        elif a.cmd == "episode":
            tl_path = Path(a.timeline)
            out = Path(a.out) if a.out else tl_path.with_name("studio.mp4")
            pkg = install(b, tl_path)
            rec = None
            if not a.no_obs:
                from tools.studio.obs import Recorder
                rec = Recorder()
                rec.start()
                time.sleep(1.0)
            try:
                st = play(b, pkg)
                print(f"take finished: {st}")
            finally:
                path = None
                if rec:
                    time.sleep(1.0)       # keep the green end card in the recording
                    path = rec.stop()
            if path:
                print(f"recording: {path}")
                from tools.studio import post
                post.main([str(path), str(tl_path), str(out), "--res", a.res])
                print(f"done: {out}")


if __name__ == "__main__":
    main()
