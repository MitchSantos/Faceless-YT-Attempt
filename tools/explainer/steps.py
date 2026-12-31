"""python tools/explainer/steps.py <episode> ...: finds the moves a script makes from one picture to the next (an arm that is down and then up,
a head that is suddenly turned) and writes them to eps/steps.json. cena.Boneco then spreads each one over seven pictures.
Cuts, set changes and people who appear, vanish or are put somewhere else are left alone."""
import importlib.util
import inspect
import json
import math
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
OUT = HERE / "eps" / "steps.json"
MIN = dict(armL=0.35, armR=0.35, look=0.12, legs=0.30, face=0.25, lean=0.07, side=0.07, tilt=0.10, hop=0.022, roll=0.15, pitch=0.12)


def find(name):
    sys.path[:0] = [str(HERE), str(HERE / "eps")]
    sys.argv = sys.argv[:1]
    import cena
    sp = importlib.util.spec_from_file_location("ep_" + name, HERE / "eps" / (name + ".py"))
    ep = importlib.util.module_from_spec(sp)
    sp.loader.exec_module(ep)
    st = cena.Stage(ep.EP)
    O = ep.build(st)
    st.close()
    cena.Boneco.steps = {}
    real, sig, row = cena.Boneco.set, inspect.signature(cena.Boneco.set), {}

    def spy(self, *a, **k):
        b = sig.bind(self, *a, **k)
        b.apply_defaults()
        row[self.no] = b.arguments
        return real(self, *a, **k)
    cena.Boneco.set = spy
    n = int(round(ep.EP["end"] * cena.FPS))
    cuts = {math.ceil(q[0] * cena.FPS - 1e-6) for q in ep.EP["shots"] if q[-1] == "cut"}
    P = []
    for f in range(n):
        row = {}
        s = st.frame(f / cena.FPS)
        ep.pose(st, O, f / cena.FPS)
        P.append((s, row))

    def val(f, who, what, i):
        a = P[f][1].get(who) if 0 <= f < n else None
        if not a or a["s"] < 0.05:
            return None
        v = a[what]
        return float(v[i]) if isinstance(v, (tuple, list)) else float(v)
    hits = []
    for f in range(1, n):
        if P[f][0] != P[f - 1][0] or {f - 1, f, f + 1} & cuts:
            continue
        for who, a in P[f][1].items():
            b = P[f - 1][1].get(who)
            if not b or a["s"] < 0.05 or b["s"] < 0.05 or sum((x - y) ** 2 for x, y in zip(a["loc"], b["loc"])) > 0.10 ** 2:
                continue
            for what, least in MIN.items():
                for i in range(2 if what in ("armL", "armR", "look", "legs") else 1):
                    x, y = val(f - 1, who, what, i), val(f, who, what, i)
                    d = y - x
                    if what == "face":
                        d = (d + math.pi) % (2 * math.pi) - math.pi
                    if abs(d) < least:
                        continue
                    near = [abs(q - p) for p, q in ((val(f - 2, who, what, i), x), (y, val(f + 1, who, what, i))) if p is not None and q is not None]
                    if all(q < 0.4 * abs(d) for q in near):
                        hits.append([who, what, i, f, round(d, 3)])
    return " ".join(ep.EP["title"]), hits


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--one":
        print("@" + json.dumps(find(sys.argv[2]), ensure_ascii=False))
    else:
        for name in sys.argv[1:]:
            r = subprocess.run([sys.executable, __file__, "--one", name], capture_output=True, text=True)
            got = [q for q in r.stdout.splitlines() if q.startswith("@")]
            if not got:
                print(name, "FAILED", r.stderr[-300:])
                continue
            title, hits = json.loads(got[0][1:])
            d = json.loads(OUT.read_text()) if OUT.exists() else {}
            d.pop(title, None)
            if hits:
                d[title] = hits
            OUT.write_text("{\n" + ",\n".join(f" {json.dumps(k, ensure_ascii=False)}: {json.dumps(v)}" for k, v in sorted(d.items())) + "\n}\n")
            print(name, len(hits), " ".join(f"{h[1]}{h[2]}@{h[3] / 24:.2f}:{h[4]:+.2f}" for h in hits)[:400])
