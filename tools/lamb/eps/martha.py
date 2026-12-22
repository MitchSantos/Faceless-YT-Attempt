"""Little Lamb Stories EP33: Martha's dinner (Luke 10:38-42). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
HY = 0.55                                    # the middle of the house; its open front is at y = -0.5
POT = (-1.42, 0.62)                          # the cooking pot on its coals
TB = (-0.62, 0.60)                           # the kitchen table, 0.44 high
JX, JY = 1.46, 0.40                          # where Jesus sits
MX, MY = 0.22, 0.46                          # where Mary sits
KIT = ("crock", "jar", "tray", "knife", "ladle", "besom", "jug", "cup", "pour", "drop")
BANG = (("m:loudly-0.02", 0.055), ("m:louder-0.04", 0.110))


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def place(t, names, **ch):
    return [(t, n, dict(ch), 0.04) for n in names]


def martha(t, x, y, face=0.0, **ch):
    return [(t, "martha", arm(dict(x=x, y=y, z=0.0, s=0.95, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0), ch), 0.04)]


def tools(t, *on):
    """Only these kitchen things are in her hands or about."""
    return [(t, n, dict(vis=1.0 if n in on else 0.0), 0.04) for n in KIT]


def guests(t, on=True, **ch):
    """Jesus on his cushion, Mary on the floor in front of him, two friends behind."""
    s = 0.95 if on else 0.0
    return [(t, "jesus", arm(dict(x=JX, y=JY, z=0.0, s=1.0 if on else 0.0, face=-PI2 + 0.12, kneel=0.62, arms="down", head=(0.08, 0, 0), joy=0.7, lean=0.0), ch), 0.04),
            (t, "mary", dict(x=MX, y=MY, z=0.0, s=s, face=PI2 - 0.10, kneel=1.0, arms="pray", head=(-0.24, 0, 0), joy=0.8, lean=-0.06), 0.04),
            (t, "peter", dict(x=1.02, y=1.18, z=0.0, s=s, face=0.25, arms="down", head=(0.05, 0, 0), joy=0.4, lean=0.0), 0.04), (t, "laz", dict(x=-0.10, y=1.16, s=s, face=0.75, arms="down", head=(0.08, 0, 0), joy=0.4, lean=0.0), 0.04)]


def shake(t, who, n=5, w=0.12, dt=0.10, head=(0.0, 0, 0)):
    return [(f"{t}+{dt * i:.2f}", who, dict(head=(head[0], 0, w * (-1) ** i) if i < n - 1 else head), dt) for i in range(n)]


def kitchen(st, t):
    """Steam over the pot, and the jump of everything in the house when a pot is put down loudly."""
    T = st.T
    if not hasattr(st, "K"):
        st.K = [o for o in st.family(st.A["steam"]["root"]) if "_wisp" in o.name]
    big = 1.0 + 0.7 * stage.smooth(min(1.0, max(0.0, (t - T("b8")) / 1.0)))
    for o in st.K:
        u = (o["ph"] + t * 0.30) % 1.0
        o.location = (o["x"] * (1 + 1.2 * u) + 0.05 * math.sin(3 * u + 9 * o["ph"]), o["y"], 0.42 + 0.72 * u)
        k = big * (0.30 + 1.0 * u) * min(1.0, 6 * u) * min(1.0, 3.2 * (1 - u))
        o.scale = (k, k, k)
    hop = 0.0
    for a, h in BANG:
        q = (t - T(a)) / 0.34
        if 0 < q < 1:
            hop += h * 4 * q * (1 - q)
    if hop:
        for n, a in st.A.items():
            c = st.state[n]
            if n in ("steam",) or c.get("hold") or c["s"] < 0.1 or n == "martha":
                continue
            k = 0.45 if a["kind"] == "person" else 1.0
            if n in ("crock", "jar"):
                k = 0.0
            a["root"].location.z += hop * k
    if T("m:carried-0.4") < t < T("b2"):       # the pile sways
        r = st.A["tray"]["root"]
        r.matrix_world = r.matrix_world @ stage.Euler((0, 0.10 * math.sin(t * 7.0), 0)).to_matrix().to_4x4()


def jolt(st, t):
    """The camera feels it too."""
    T = st.T
    for a, h in BANG:
        q = t - T(a)
        if 0 <= q < 0.45:
            k = 0.55 * h * (1 - q / 0.45) ** 2
            st.cam.location.z += k * math.sin(q * 62)
            st.cam.location.x += 0.6 * k * math.sin(q * 49 + 1)


EP = dict(
    slug="martha", title="MARTHA LOST IT", ref="Luke 10:38-42",
    verse=["\u201cBut one thing", "is needful.\u201d"],
    verse_ref="LUKE 10:42 (KJV)",
    vo=dict(
        text=("Jesus came over for dinner... and Martha completely lost it.\n"
              "She was so excited! So she swept. She chopped. She stirred, and baked, and poured, and carried.\n"
              "And her sister Mary? She was just... sitting there. On the floor. Listening to Jesus.\n"
              "Martha put down a pot. Loudly.\n"
              "Nothing.\n"
              "So she put down another one. Louder!\n"
              "And finally, she marched right up to him. \"Lord! Don't you care that my sister left me to do all the work? Tell her to help me!\"\n"
              "And the whole room went quiet.\n"
              "But Jesus wasn't mad. He said, \"Martha... Martha. You're worried about so many things. But only one thing matters. And Mary found it.\"\n"
              "He didn't come for the dinner. He came for them.\n"
              "I like to think Martha put down her spoon... and sat right down, next to her sister.\n"
              "So today, before you do one more thing... sit with him for a minute. The dishes can wait."),
        beats=["Jesus came", "She was so", "And her sister", "Martha put down a", "Nothing", "So she put", "And finally", "And the whole", "But Jesus", "He didn't", "I like", "So today"],
        marks={"dinner": "for dinner", "lost": "completely lost", "swept": "swept", "chopped": "chopped", "stirred": "stirred", "baked": "baked", "poured": "poured", "carried": "carried", "sister": "her sister Mary", "sitting": "sitting there", "floor": "On the floor", "listening": "Listening", "pot": "a pot", "loudly": "Loudly", "another": "another one", "louder": "Louder", "marched": "marched", "lord": "Lord!", "care": "you care", "sister7": "my sister", "work": "all the work", "tell": "Tell her", "quiet": "went quiet", "mad": "wasn't mad", "m1": "Martha... Martha", "m2": "Martha. You're", "worried": "worried", "one": "only one thing", "mary": "Mary found", "come": "didn't come", "came": "He came for them", "spoon": "her spoon", "sat": "sat right", "next": "next to her", "before": "before you", "sit": "sit with him", "dishes": "The dishes", "wait": "can wait"}),
    music=dict(sad="b6", resolve="m:m1"),
    endcard_at="b11-0.1",
    each=kitchen, after=jolt,
    labels=[("m:loudly-0.02", "b4-0.1", "CLONK."), ("m:louder-0.04", "b6-0.12", "CLONK!!!")],
    clip_ok=[("steam", "*"), ("glow", "*"), ("ladle", "martha"), ("ladle", "cookpot"), ("tray", "martha"), ("jug", "martha"), ("besom", "martha"), ("knife", "*"), ("pour", "*"), ("crock", "martha"), ("jar", "martha")],
    near={("martha", "mary"): 0.44},
    set=dict(road=False, hills=8, stones=8, trees=[(-3.4, 2.4, 1.0), (3.3, 2.5, 0.9)], sun=(1.7, 4.4, 3.6), clouds=[(-2.2, 4.1, 4.7, 0.9), (0.4, 4.1, 5.4, 0.7)], clear=[(-2.3, 2.3, -1.2, 1.9)],
             decor=[("openhouse", dict(at=(0, HY), w=4.1, d=2.15, h=1.78, hole=False)), ("bush", dict(at=(-2.75, 0.2), thorns=False, r=0.30)), ("bush", dict(at=(2.75, 0.0), thorns=False, r=0.26))]),
    cast=dict(
        martha=dict(preset="woman3", robe=(0.74, 0.38, 0.20), cloth=(0.93, 0.86, 0.70), sash=(0.95, 0.92, 0.86), brows=True),
        mary=dict(preset="woman2", robe=(0.34, 0.48, 0.66), cloth=(0.86, 0.80, 0.86)),
        jesus=dict(preset="jesus"), peter=dict(preset="man4", robe=(0.34, 0.46, 0.42), brows=True), laz=dict(preset="man2", robe=(0.58, 0.46, 0.62)),
        pip=dict(kind="pip", x=-1.0, y=-0.95, face=0.3, s=0.0),
    ),
    props=dict(
        cookpot=dict(kind="cookpot", x=POT[0], y=POT[1]), steam=dict(kind="steam", x=POT[0], y=POT[1], args=dict(count=7)), table=dict(kind="worktable", x=TB[0], y=TB[1]),
        bread=dict(kind="bakestone", x=-1.50, y=-0.12), stool=dict(kind="stool", x=1.80, y=-0.17, s=0.72, args=dict(h=0.40)), cup=dict(kind="goblet", x=1.80, y=-0.17, z=0.365, s=0.95),
        crock=dict(kind="crock", x=TB[0] - 0.32, y=TB[1] - 0.10, z=0.44, vis=0.0, args=dict(r=0.135)), jar=dict(kind="crock", x=0.86, y=0.36, z=0.0, vis=0.0, args=dict(r=0.205)),
        tray=dict(kind="traypile", hold="martha.robe", x=0.0, y=-0.50, z=0.66), knife=dict(kind="knife", hold="martha.R", rx=0.35), ladle=dict(kind="ladle", hold="martha.R"), besom=dict(kind="besom", hold="martha.R"),
        jug=dict(kind="jug", hold="martha.L", rz=PI2), pour=dict(kind="pour", x=1.812, y=-0.19, z=0.645, sz=0.22, vis=0.0), drop=dict(kind="dumpling", x=0.8, y=-0.2, z=1.0, vis=0.0, s=1.45),
        glow=dict(kind="glow", x=0.80, y=0.75, z=1.05, s=0.02, lit=0.0, args=dict(power=26.0, r=0.40, count=46, size=0.30)),
    ),
    keys=[
        # the hook: everybody is fine, except Martha
        *guests("0"), *tools("0", "tray"), *martha("0", -0.95, -0.27, PI2, arms=(-1.10, 0.02), sad=0.3), ("0.05", "martha", dict(x=1.25), 2.1), ("0", "jesus", dict(armR=(-1.0, 0.25)), 0.04), ("0.5", "jesus", dict(armR=(-0.7, 0.35)), 0.6), ("1.2", "jesus", dict(armR=(-1.1, 0.15)), 0.6),
        *tools("m:lost-0.72", "ladle"), ("m:lost-0.72", "ladle", dict(hold="martha.R"), 0.04), *martha("m:lost-0.72", -0.30, -0.10, 0.0, armR=(-2.35, 0.55), armL=(-2.35, 0.55), sad=1.0, head=(-0.12, 0, 0)), ("m:lost-0.72", "ladle", dict(rx=PI, z=0.02), 0.04), *shake("m:lost-0.45", "martha", 15, 0.34, 0.12, (-0.15, 0, 0)), ("m:lost+1.4", "martha", dict(armL=(-1.9, -0.35), armR=(-1.6, 0.35), head=(0.05, 0, 0)), 0.35),
        # so much to do
        *tools("b1-0.06", "besom"), ("b1-0.06", "ladle", dict(rx=0.0, z=0.0), 0.04), *guests("b1-0.06", False), *martha("b1-0.06", -0.10, -0.15, 0.0, joy=1.0, arms=(-1.35, -0.25)), ("b1-0.06", "besom", dict(vis=0.0), 0.04), *[(f"b1+{0.15 + 0.32 * i:.2f}", "martha", dict(z=0.09 if i % 2 == 0 else 0.0), 0.16) for i in range(6)], ("b1+1.7", "martha", dict(arms=(-1.0, 0.7)), 0.3),
        *tools("m:swept-0.45", "besom"), *martha("m:swept-0.45", 0.55, 0.10, 0.55, joy=0.7, armR=(-0.80, 0.05), armL=(-0.85, -0.45)), *[(f"m:swept+{-0.4 + 0.24 * i:.2f}", "martha", dict(armR=(-0.80, 0.45 if i % 2 else -0.25), x=0.55 - 0.05 * i), 0.24) for i in range(6)], *[(f"m:swept+{-0.4 + 0.24 * i:.2f}", "besom", dict(ry=-0.42 if i % 2 else 0.35), 0.24) for i in range(6)],
        *tools("m:chopped-0.35", "knife"), *martha("m:chopped-0.35", TB[0] + 0.02, TB[1] + 0.55, 0.0, joy=0.6, armR=(-1.30, -0.05), armL=(-1.05, -0.20), lean=-0.12, head=(0.18, 0, 0)), *[(f"m:chopped+{-0.3 + 0.115 * i:.2f}", "martha", dict(armR=(-1.42 if i % 2 else -1.12, -0.05)), 0.115) for i in range(14)],
        *tools("m:stirred-0.30", "ladle"), *martha("m:stirred-0.30", POT[0] + 0.02, POT[1] + 0.56, 0.0, joy=0.4, armR=(-1.32, -0.30), armL=(-1.2, 0.15), lean=-0.05, head=(0.20, 0, 0)), *[(f"m:stirred+{-0.25 + 0.21 * i:.2f}", "martha", dict(armR=((-1.24, -1.36, -1.42, -1.30)[i % 4], (-0.18, -0.32, -0.46, -0.32)[i % 4])), 0.21) for i in range(8)],
        *tools("m:baked-0.30"), *martha("m:baked-0.30", -0.92, -0.14, -PI2, kneel=0.75, lean=-0.35, joy=0.3, arms=(-1.35, -0.12)), ("m:baked+0.35", "martha", dict(arms=(-1.75, 0.35), lean=0.05, head=(-0.2, 0, 0)), 0.18), ("m:baked+0.65", "martha", dict(arms=(-1.6, -0.35)), 0.2), *shake("m:baked+0.75", "martha", 6, 0.12, 0.1, (0.1, 0, 0)),
        *tools("m:poured-0.32", "jug", "cup"), ("m:poured+0.05", "pour", dict(vis=1.0), 0.04), ("m:poured+1.02", "pour", dict(vis=0.0), 0.04), *martha("m:poured-0.32", 1.30, 0.02, PI2, armL=(-1.55, 0.02), armR=(-0.5, 0.2), joy=0.2, head=(0.2, 0, 0)), ("m:poured-0.32", "jug", dict(rx=0.4), 0.04), ("m:poured-0.25", "jug", dict(rx=1.45), 0.35), ("m:poured+1.0", "jug", dict(rx=0.3), 0.25),
        *tools("m:carried-0.40", "tray"), *guests("m:carried-0.40"), *martha("m:carried-0.40", -0.93, -0.20, PI2, arms=(-1.10, 0.02), sad=0.4), ("m:carried-0.36", "martha", dict(x=0.35), 1.85),
        # and her sister?
        *tools("b2-0.08", "tray"), *martha("b2-0.08", -0.55, -0.10, PI2, arms=(-1.10, 0.02), sad=0.3), ("m:sister-0.05", "martha", dict(head=(0.0, 0, -0.45)), 0.35), ("m:sister+0.9", "martha", dict(sad=1.0, head=(0.12, 0, -0.30)), 0.4),
        ("m:sitting-1.35", "martha", dict(s=0.0), 0.04), *martha("m:sitting+0.50", -1.10, -0.36, PI2, arms=(-1.10, 0.02), sad=0.8, lean=-0.10), ("m:sitting+0.54", "martha", dict(x=1.50), 1.15), ("m:sitting+1.66", "martha", dict(s=0.0), 0.04), ("m:sitting-0.2", "mary", dict(head=(-0.24, 0, 0.14)), 0.8), ("m:floor", "mary", dict(head=(-0.28, 0, -0.06)), 0.9),
        ("m:listening-0.55", "jesus", dict(armR=(-1.15, 0.30), head=(0.12, 0, 0.0)), 0.5), ("m:listening+0.1", "jesus", dict(armR=(-0.85, 0.55)), 0.6), ("m:listening+0.8", "jesus", dict(armR=(-1.25, 0.05), joy=1.0), 0.6), ("m:listening+1.5", "jesus", dict(armR=(-0.7, 0.2)), 0.5),
        # clonk
        *tools("b3-0.10", "crock"), *guests("b3-0.10"), *martha("b3-0.10", TB[0] - 0.32, TB[1] + 0.56, 0.0, sad=0.9, arms=(-1.75, -0.02), head=(-0.02, 0, 0.35)), ("b3-0.10", "crock", dict(z=0.86, y=TB[1] - 0.02), 0.04), ("m:loudly-0.42", "crock", dict(z=0.98), 0.24), ("m:loudly-0.42", "martha", dict(arms=(-1.95, -0.02)), 0.24), ("m:loudly-0.16", "crock", dict(z=0.44, y=TB[1] - 0.10), 0.12), ("m:loudly-0.16", "martha", dict(arms=(-1.20, -0.02), lean=-0.16), 0.12), ("m:loudly+0.35", "martha", dict(arms="hips", lean=0.0, head=(0.0, 0, 0.75)), 0.35),
        # nothing
        ("b4-0.05", "martha", dict(s=0.0), 0.04), ("b4+0.15", "mary", dict(head=(-0.26, 0, 0.10)), 0.6),
        # CLONK
        *tools("b5-0.10", "crock", "jar"), *martha("b5-0.10", 0.30, -0.16, PI2 + 0.45, sad=1.0, arms=(-1.50, 0.06), head=(0.05, 0, 0.0)), ("b5-0.10", "martha", dict(x=-0.62), 0.04), ("b5-0.05", "martha", dict(x=0.42), 1.55), ("b5-0.10", "jar", dict(hold="martha.robe", x=0.0, y=-0.52, z=0.62), 0.04),
        ("m:louder-0.42", "jar", dict(hold=None, x=0.86, y=0.16, z=0.78), 0.04), ("m:louder-0.40", "jar", dict(z=0.98), 0.20), ("m:louder-0.40", "martha", dict(arms=(-1.95, 0.05)), 0.20), ("m:louder-0.18", "jar", dict(z=0.0, y=0.22), 0.13), ("m:louder-0.18", "martha", dict(arms=(-0.75, 0.05), lean=-0.25), 0.13), ("m:louder+0.22", "martha", dict(arms="hips", lean=0.0, head=(0.05, 0, 0.2)), 0.25), ("m:louder+0.75", "martha", dict(s=0.0), 0.04), ("m:louder+0.02", "peter", dict(z=0.0, armR=(-1.6, 0.3), armL=(-1.6, 0.3), head=(-0.1, 0, 0)), 0.15), ("m:louder+0.80", "mary", dict(y=MY - 0.26, head=(-0.20, 0.32, 0.0)), 0.40),
        # she has had enough
        *tools("b6-0.10", "crock", "ladle"), ("b6-0.10", "ladle", dict(hold="martha.L"), 0.04), *guests("b6-0.10", face=-PI2 + 0.42), *martha("b6-0.10", -0.95, -0.20, PI2, sad=1.0, armR=(-1.1, 0.25), armL=(-0.8, 0.2), lean=-0.14), ("b6-0.05", "martha", dict(x=0.62, y=-0.14), "m:lord-0.45"), ("m:lord-0.45", "martha", dict(lean=0.0, face=PI2 + 0.40), 0.3),
        ("m:lord-0.75", "jesus", dict(head=(-0.06, 0, -0.12)), 0.5), ("m:lord-0.1", "martha", dict(armL=(-2.0, 0.55), armR=(-1.0, 0.45), head=(-0.10, 0, 0)), 0.25), ("m:care-0.1", "martha", dict(armL=(-1.15, 0.55), armR=(-1.15, 0.55), head=(0.05, 0, 0.1)), 0.3), ("m:sister7-0.1", "martha", dict(face=PI2 + 1.25, armL=(-1.55, 0.05), armR="down", head=(0.12, 0, 0.0)), 0.3), ("m:sister7+0.2", "mary", dict(head=(-0.10, 0, -0.85), arms="pray", joy=0.0), 0.4),
        ("m:work-0.25", "martha", dict(face=PI2 - 0.55, armR=(-1.5, 0.75), armL=(-1.5, 0.75), head=(-0.1, 0, 0.2)), 0.3), ("m:tell-0.1", "martha", dict(face=PI2 + 0.40, armL=(-1.4, 0.1), armR="down", head=(0, 0, 0)), 0.3), ("m:tell-0.1", "ladle", dict(rx=PI), 0.04), ("m:tell+0.62", "martha", dict(armL=(-2.5, 0.35)), 0.18),
        ("m:tell+0.72", "drop", dict(vis=1.0, x=0.66, y=-0.30, z=1.42), 0.04), ("m:tell+0.76", "drop", dict(x=0.84, y=0.42, z=1.60), 0.26), ("m:tell+1.02", "drop", dict(x=1.02, y=1.19, z=1.225), 0.26), ("m:tell+1.28", "peter", dict(head=(0.16, 0, 0)), 0.10), ("m:tell+1.40", "peter", dict(head=(0.05, 0, 0)), 0.12),
        # silence
        ("b7-0.05", "martha", dict(armL=(-1.5, 0.3), face=PI2, head=(0.0, 0, 0.0)), 0.04), ("m:quiet+0.95", "martha", dict(armL=(-0.6, 0.1), sad=0.6), 0.5), ("m:quiet+0.35", "drop", dict(x=1.06, y=1.02, z=1.15), 0.45), ("m:quiet+0.80", "drop", dict(x=1.09, y=0.86, z=0.03), 0.22), ("m:quiet+0.75", "peter", dict(head=(0.30, 0, 0)), 0.25),
        # but Jesus was not mad
        *tools("b8-0.08", "crock", "ladle"), ("b8-0.08", "peter", dict(head=(0.05, 0, 0)), 0.04), ("b8-0.08", "jesus", dict(face=-PI2 + 0.62), 0.04), ("m:mad-0.3", "jesus", dict(joy=1.0, head=(0.0, 0, 0.12)), 0.3), ("m:mad", "jesus", dict(head=(0.0, 0, -0.18)), 0.35), ("m:mad+0.4", "jesus", dict(head=(0.0, 0, 0.0)), 0.35),
        ("m:m1-0.55", "jesus", dict(kneel=0.0, x=1.42, y=-0.10, face=-PI2 + 0.10, head=(0.05, 0, 0), arms="down"), 0.04), *martha("m:m1-0.55", 0.60, -0.10, PI2 - 0.10, sad=0.9, arms="hips"), ("m:m1-0.55", "ladle", dict(vis=0.0), 0.04), ("m:m1-0.1", "jesus", dict(armL=(-1.35, 0.0), armR=(-1.35, 0.0)), 0.6), ("m:m1+0.5", "martha", dict(arms="down", sad=0.6), 0.5), ("m:m2-0.1", "martha", dict(head=(0.22, 0, 0), sad=0.8), 0.5), ("m:m2+0.4", "martha", dict(arms=(-1.30, -0.04)), 0.5),
        *place("m:worried-0.30", ("martha", "mary", "jesus", "peter", "laz"), s=0.0), *tools("m:worried-0.30", "crock", "jar", "tray"), ("m:worried-0.30", "tray", dict(hold=None, x=TB[0] + 0.12, y=TB[1] - 0.06, z=0.50, s=1.0), 0.04), ("m:worried-0.30", "jar", dict(x=-0.02, y=0.10), 0.04),
        *guests("m:one-0.35"), *tools("m:one-0.35", "crock", "jar"), ("m:one-0.35", "jesus", dict(kneel=0.0, x=1.42, y=-0.10, face=-PI2 + 0.10, arms=(-1.35, 0.0), head=(0.08, 0, 0), joy=1.0), 0.04), *martha("m:one-0.35", 0.60, -0.10, PI2 - 0.10, sad=0.6, arms=(-1.30, -0.04), head=(-0.05, 0, 0)), ("m:one-0.35", "glow", dict(s=1.0, lit=0.6), 1.2), ("m:one+0.9", "martha", dict(sad=0.0, head=(-0.12, 0, 0)), 0.6),
        ("m:mary-0.35", "martha", dict(s=0.0), 0.04), ("m:mary-0.35", "jesus", dict(kneel=0.62, x=JX, y=JY, face=-PI2 + 0.12, arms="down"), 0.04), ("m:mary-0.35", "mary", dict(head=(-0.20, 0, 0.0), arms="pray", joy=0.8), 0.04), ("m:mary+0.3", "mary", dict(head=(-0.28, 0, 0.10)), 0.6),
        # not for the dinner
        *place("b9-0.06", ("mary", "jesus", "peter", "laz"), s=0.0), *tools("b9-0.06", "crock", "jar", "tray"),
        *guests("m:came-0.35", face=-0.10, arms=(-0.45, 0.65), kneel=0.0), ("m:came-0.35", "jesus", dict(x=0.80, y=0.42, joy=1.0, head=(0.05, 0, 0)), 0.04), ("m:came-0.35", "mary", dict(x=0.10, y=0.26, kneel=0.0, face=0.55, arms="pray", head=(-0.05, 0, 0.2)), 0.04), *martha("m:came-0.35", 1.50, 0.26, -0.55, sad=0.2, arms="pray", head=(-0.05, 0, -0.2)), ("m:came-0.35", "peter", dict(x=1.72, y=1.12), 0.04), ("m:came-0.35", "laz", dict(x=-0.35), 0.04), *tools("m:came-0.35", "crock"), ("m:came+0.2", "martha", dict(sad=0.0, joy=1.0), 0.6),
        # she puts down her spoon
        *guests("b10-0.06"), *tools("b10-0.06", "crock", "ladle"), ("b10-0.06", "glow", dict(s=0.02, lit=0.0), 0.04), *martha("b10-0.06", -0.52, -0.02, PI2 - 0.35, armR="down", armL=(-1.15, -0.10), head=(0.22, 0, 0), sad=0.15), ("b10-0.06", "ladle", dict(rx=0.0, hold="martha.L"), 0.04), ("m:spoon-0.75", "martha", dict(kneel=0.55, lean=-0.20), 0.6), ("m:spoon+0.05", "ladle", dict(hold=None, x=-0.14, y=-0.28, z=0.045, rx=-PI2, rz=1.15), 0.30), ("m:spoon+0.35", "martha", dict(armL=(-0.5, 0.1)), 0.4),
        ("m:sat-0.55", "mary", dict(head=(-0.24, 0, 0)), 0.04), ("m:sat-0.55", "jesus", dict(x=1.14, face=-PI2 + 0.40), 0.04), *martha("m:sat-0.55", -0.95, 0.02, PI2, joy=0.6), ("m:sat-0.50", "martha", dict(x=-0.24, y=0.10), 0.7), ("m:sat+0.10", "martha", dict(kneel=1.0, face=PI2 - 0.10, arms="pray", head=(-0.24, 0, 0), joy=1.0), 0.55), ("m:next-0.1", "mary", dict(head=(-0.05, 0, -0.95), joy=1.0), 0.4), ("m:next+0.3", "martha", dict(head=(-0.05, 0, 0.75)), 0.4), ("m:next+1.0", "mary", dict(head=(-0.24, 0, 0)), 0.45), ("m:next+1.0", "martha", dict(head=(-0.24, 0, 0)), 0.45),
        # the dishes can wait
        ("b11-0.1", "pip", dict(s=0.80, x=-0.72, y=-0.80, face=0.75, look=0.5), 0.04), ("b11-0.1", "tray", dict(vis=1.0, hold=None, x=0.02, y=-0.86, z=0.0, s=1.1), 0.04), ("m:sit-0.1", "jesus", dict(armR=(-0.9, 0.45), head=(0.05, 0, 0.1), joy=1.0), 0.6), ("m:dishes-0.2", "pip", dict(face=1.35, look=0.0), 0.6), ("m:wait+0.4", "pip", dict(face=0.10, look=0.9), 0.6), ("m:wait+0.6", "martha", dict(head=(-0.1, 0, 0.35), eyes=1.0), 0.6),
    ],
    shots=[
        ("m:lost-0.72", (0.35, 0.3, 0.92), -90, 6, 5.4, 45, 0.10),
        ("b1-0.06", (-0.30, -0.1, 0.98), -90, 2, 2.6, 47, 0.22),
        ("m:swept-0.45", (-0.10, -0.1, 0.80), -90, 5, 3.6, 46, 0.08),
        ("m:chopped-0.35", (0.52, 0.0, 0.62), -90, 9, 3.4, 46, 0.06),
        ("m:stirred-0.30", (TB[0] + 0.02, TB[1] + 0.2, 0.74), -90, 14, 2.9, 46, 0.08),
        ("m:baked-0.30", (POT[0] + 0.06, POT[1] + 0.2, 0.68), -90, 12, 2.9, 46, 0.08),
        ("m:poured-0.32", (-1.22, -0.1, 0.42), -90, 10, 2.5, 46, 0.08),
        ("m:carried-0.40", (1.56, 0.0, 0.66), -90, 7, 2.7, 46, 0.08),
        ("b2-0.08", [("m:carried-0.36", (-0.70, 0.1, 0.80)), ("m:carried+1.3", (0.30, 0.1, 0.80))], -90, 6, 3.9, 45, 0.04),
        ("m:sitting-1.35", (-0.40, -0.1, 0.92), -90, 3, 2.6, 47, 0.08),
        ("m:listening-0.62", (MX + 0.10, MY, 0.52), -90, 5, 2.4, 47, 0.10),
        ("b3-0.10", (0.84, 0.45, 0.66), -90, 6, 4.2, 46, 0.08),
        ("b4-0.05", (TB[0] - 0.16, TB[1] + 0.2, 0.78), -90, 9, 3.0, 46, 0.06),
        ("b5-0.10", (0.82, 0.45, 0.60), -90, 5, 3.8, 46, 0.06),
        ("m:louder+0.75", (0.72, 0.2, 0.68), -90, 8, 4.0, 45, 0.05),
        ("b6-0.10", (0.82, 0.4, 0.54), -90, 6, 3.6, 46, 0.05),
        ("m:lord-0.50", [("b6", (-1.05, -0.1, 0.82)), ("m:lord-0.7", (0.40, -0.1, 0.82))], -90, 4, 3.5, 45, 0.05),
        ("m:tell-0.15", (0.88, 0.1, 0.82), -90, 5, 4.0, 45, 0.08),
        ("b7-0.05", (0.72, 0.3, 0.98), -90, 5, 4.3, 45, 0.05),
        ("m:quiet-0.05", (0.66, 0.4, 0.92), -90, 5, 3.6, 45, 0.10),
        ("b8-0.08", (1.04, 1.1, 1.03), -80, 1, 2.4, 47, 0.10),
        ("m:m1-0.55", (JX - 0.04, JY, 0.82), -106, 2, 2.2, 48, 0.08),
        ("m:worried-0.30", (1.01, -0.1, 0.92), -90, 3, 3.0, 47, 0.10),
        ("m:worried+1.15", (POT[0], POT[1], 0.50), -90, 14, 2.1, 47, 0.10),
        ("m:one-0.35", (TB[0] + 0.02, TB[1], 0.66), -84, 10, 2.3, 47, 0.10),
        ("m:mary-0.35", (0.86, -0.1, 0.98), -80, 3, 2.5, 48, 0.10),
        ("b9-0.06", (MX + 0.16, MY, 0.56), -88, 3, 2.0, 48, 0.10),
        ("m:came-0.35", (-0.50, 0.5, 0.60), -88, 12, 3.6, 46, 0.06),
        ("b10-0.06", (0.80, 0.2, 0.88), -90, 4, 3.9, 45, 0.10),
        ("m:sat-0.55", (-0.32, -0.1, 0.44), -88, 9, 2.5, 47, 0.08),
        ("b11-0.1", (0.42, 0.3, 0.70), -90, 6, 4.9, 45, 0.10),
        (None, (0.24, -0.1, 0.80), -90, 7, 5.7, 45, 0.06),
    ],
    sfx=[("m:lost-0.3", "squeak.wav", 0.06), ("b1+0.15", "boing.wav", 0.05), ("m:baked+0.3", "squeak.wav", 0.06), ("m:loudly-0.03", "clonk.wav", 0.55), ("m:louder-0.05", "clonk_big.wav", 0.80), ("b6", "stomp.wav", 0.40), ("m:tell+0.66", "slide-down.wav", 0.05), ("m:tell+1.26", "squeak.wav", 0.10), ("m:quiet+1.0", "puff.wav", 0.12), ("m:one-0.2", "sparkle.wav", 0.10), ("m:spoon+0.33", "clink.wav", 0.12), ("m:next", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
