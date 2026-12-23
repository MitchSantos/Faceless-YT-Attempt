"""Little Lamb: instant changes that miss their camera cut by a frame or two (they would flash).
   python3 tools/ci/flash.py [slug ...]      The stage snaps these to the cut by itself; this lists where it had to."""
import importlib.util
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/lamb"))
import stage  # noqa: E402

for f in sorted((ROOT / "tools/lamb/eps").glob("*.py")):
    if (sys.argv[1:] and f.stem not in sys.argv[1:]) or not (ROOT / f"assets/lamb/{f.stem}_vo.json").exists():
        continue
    try:
        sp = importlib.util.spec_from_file_location("ep_" + f.stem, f)
        m = importlib.util.module_from_spec(sp)
        sp.loader.exec_module(m)
        T, fr = stage.Clock(m.EP), lambda t: math.ceil(t * stage.FPS - 1e-4)
        cuts = [(T(s[0]), s[0]) for s in m.EP["shots"] if s[0] is not None]
        inst = [(T(k[0]), k[0], k[1]) for k in m.EP.get("keys", []) if len(k) > 3 and not isinstance(k[3], str) and k[3] <= 0.06]
        inst += [(T(k[0]), k[0], "mood " + k[1]) for k in m.EP.get("mood", ()) if k[2] <= 0.06]
    except Exception as e:  # noqa: BLE001
        print(f"{f.stem:12s} could not be read: {type(e).__name__} {e}")
        continue
    bad = {}
    for t, a, who in inst:
        for u, b in cuts:
            if 0 < abs(fr(t) - fr(u)) <= 2 and abs(t - u) < 2.5 / stage.FPS:
                bad.setdefault((b, round(u, 2), fr(t) - fr(u)), []).append(f"{who}@{a}")
    print(f"{f.stem:12s} {'ok' if not bad else ''}")
    for (b, u, d), w in bad.items():
        print(f"     cut {b} at {u}s, {d:+d} frame: {', '.join(w[:5])}{' ...' if len(w) > 5 else ''}")
