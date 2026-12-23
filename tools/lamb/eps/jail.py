"""Little Lamb Stories EP53: the open prison (Acts 16:19-34). Family-friendly: nobody is beaten on screen."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, shake, thing, who  # noqa: E402

PI2, PI = math.pi / 2, math.pi
SETS = dict(cell=("cell", "gl", "gr", "stocks", "c1", "c2"), out=(), yard=("wall",), room=("house",))
WHO = ("paul", "silas", "jailer", "o1", "o2", "g1", "g2", "wife", "girl", "pip")
THINGS = ("n1", "n2", "n3", "n4", "n5", "torch", "wlamp", "towel", "bowl", "table", "moonl", "aura", "bread", "burst", "hm1", "hm2")
place = places(SETS, WHO, THINGS)
L = 0.74                                     # how long the two chains are
GY = -0.58                                   # where the barred doors hang


def cell(t, open_=0.0, lid=0.0, lit=0.5, chains=True, gates=True, beam=True):
    """The cell. look of the stocks = how far their lid is up; the two leaves swing in. gates=False: we are inside with them."""
    return (thing(t, "cell", 0.0, 0.0) + thing(t, "gl", -1.33, GY, 1.75 * open_, vis=1.0 if gates else 0.0) + thing(t, "gr", 1.33, GY, -1.75 * open_, vis=1.0 if gates else 0.0)
            + thing(t, "stocks", 0.0, 0.50, look=lid, vis=1.0 if beam else 0.0) + thing(t, "c1", vis=1.0 if chains else 0.0, x=0.0, y=0.0) + thing(t, "c2", vis=1.0 if chains else 0.0, x=0.0, y=0.0) + [(t, "moonl", dict(vis=1.0, lit=lit), 0.04)])


def two(t, **ch):
    """Paul and Silas on the floor behind the beam."""
    q = dict(kneel=0.95, arms=(-0.65, 0.10))
    return who(t, "paul", -0.45, 0.90, 0.10, **{**q, **ch}) + who(t, "silas", 0.45, 0.90, -0.10, **{**q, **ch})


def others(t, **ch):
    return who(t, "o1", -1.10, 1.22, 0.5, kneel=0.95, arms=(-0.7, -0.1), **ch) + who(t, "o2", 1.10, 1.22, -0.5, kneel=0.95, arms=(-0.7, -0.1), **ch)


def machinery(st, t):
    T = st.T
    if st.state["cell"]["vis"] < 0.5:
        return
    st.P.stocks_pose(st.A["stocks"]["root"], st.state["stocks"]["look"])
    if not hasattr(st, "C"):
        st.C = []
        for n in ("c1", "c2"):
            fam = st.family(st.A[n]["root"])
            st.C.append((sorted((o for o in fam if "_link" in o.name), key=lambda o: o.name), next(o for o in fam if "_cuff" in o.name)))
    if st.state["c1"]["vis"] >= 0.5:
        for i, (n, side) in enumerate((("paul", "L"), ("silas", "R"))):
            sh = st.A[n]["sh"][side].matrix_world
            k = min(1.0, max(0.0, (t - T("m:chain+0.45") - 0.14 * i) / 0.34))
            w = sh @ stage.Vector((0, 0, -0.325))
            if k >= 1.0 or st.state[n]["s"] < 0.1:
                w = stage.Vector(((-0.62, 0.62)[i], 0.9, 0.4))
            st.P.chain_pose(*st.C[i], ((-0.44, 0.44)[i], 1.640, 0.80), w, L, k, side=(-1.0, 1.0)[i], hand=sh.to_quaternion())
    a, b = T("m:ground-0.10"), T("m:chain-0.1")
    if a <= t < b:                           # the ground shakes
        k = min(1.0, (t - a) / 0.3) * min(1.0, (b - t) / 0.6)
        st.cam.location.x += k * (0.030 * math.sin(41 * t) + 0.018 * math.sin(67 * t + 1))
        st.cam.location.z += k * (0.034 * math.sin(47 * t + 2) + 0.016 * math.sin(73 * t))


def tune(t0, i, n, x, y, z, d=1.7):
    """A note drifts up out of the song."""
    return thing(t0, n, x, y, 0.0, 0.0, z) + [(f"{t0}+0.02", n, dict(s=1.25), 0.3), (f"{t0}+0.05", n, dict(z=z + 0.62, x=x + (0.16 if i % 2 else -0.16), ry=0.3 if i % 2 else -0.3), d), (f"{t0}+{d - 0.3:.2f}", n, dict(s=0.0), 0.3)]


PRISONER = dict(robe=(0.42, 0.38, 0.34), cloth=(0.56, 0.50, 0.44))
EP = dict(
    slug="jail", title="THE OPEN PRISON", ref="Acts 16",
    verse=["\u201cBelieve on the Lord", "Jesus Christ, and thou", "shalt be saved, and", "thy house.\u201d"],
    verse_ref="ACTS 16:31 (KJV)",
    vo=dict(
        text=("Every door in the prison flew open. And nobody ran.\n"
              "Paul and Silas had done nothing wrong. But they were beaten, and locked up, with their feet in a block of wood.\n"
              "It was midnight. It was dark. So they... started singing.\n"
              "Then the ground shook! The doors flew open! And every chain fell off!\n"
              "The jailer woke up, and saw the open doors. He thought they were gone. He thought his life was over.\n"
              "And a voice came out of the dark. \"Stop! We are all here!\"\n"
              "He ran in, shaking. And he asked them one question. \"What do I have to do to be saved?\"\n"
              "\"Believe in the Lord Jesus,\" they said.\n"
              "That same night, he washed their wounds. He took them home. And he made them dinner.\n"
              "They could have walked out at midnight. But they stayed... for the man who locked them in.\n"
              "Who would you have stayed for?"),
        beats=["Every door", "Paul and", "It was midnight", "Then the", "The jailer", "And a voice", "He ran in", "\"Believe in", "That same", "They could", "Who would"],
        marks={"flew": "flew open", "nobody": "And nobody", "beaten": "But they were", "locked": "locked up", "feet": "with their feet", "dark": "It was dark", "sing": "started singing", "ground": "the ground", "doors": "The doors flew", "chain": "And every", "saw": "saw the", "thought": "He thought they", "life": "He thought his", "stop": "Stop!", "all": "all here", "asked": "And he asked", "what": "What do I", "saved": "saved?",
               "washed": "he washed", "home": "He took", "dinner": "And he made", "walked": "walked out", "stayed": "But they", "man": "for the man", "who": "Who would"},
        hold=3.6),
    music=dict(sad="b1", resolve="b7"),
    endcard_at="b10-0.1",
    push=False, hands=False,
    mood=[("0", "night", 0.04), ("b1-0.10", "story", 0.04), ("m:locked-0.15", "night", 0.04), ("b8-0.10", "night", 0.04), ("m:home-0.15", "dusk", 0.04), ("m:dinner-0.15", "story", 0.04), ("b9-0.10", "night", 0.04), ("b10-0.10", "firstlight", 0.04)],
    tags=[("b1+0.05", "m:beaten-0.15", "paul", "PAUL"), ("b1+0.45", "m:beaten-0.15", "silas", "SILAS")],
    labels=[("b2+0.05", "m:sing-0.30", "MIDNIGHT")],
    clip_ok=[(n, "*") for n in THINGS + ("cell", "gl", "gr", "stocks", "c1", "c2", "wall", "house")],
    set=dict(road=False, hills=6, stones=6, trees=[(-3.6, 2.6, 0.9), (3.6, 2.7, 0.9)], sun=None, clouds=[(-1.8, 4.2, 4.8, 0.8), (1.6, 4.2, 5.4, 0.7)], clear=[(-2.6, 2.6, -3.0, 2.4)]),
    cast=dict(
        paul=dict(preset="man4", robe=(0.34, 0.42, 0.50), beard=True, brows=True, s=0.0), silas=dict(preset="man2", robe=(0.64, 0.42, 0.26), beard=True, brows=True, s=0.0),
        jailer=dict(preset="man1", robe=(0.44, 0.22, 0.18), cloth=(0.24, 0.30, 0.40), brows=True, s=0.0), g1=dict(preset="man4", robe=(0.52, 0.24, 0.18), s=0.0), g2=dict(preset="man4", robe=(0.52, 0.24, 0.18), skin=(0.52, 0.34, 0.22), s=0.0),
        o1=dict(preset="man3", s=0.0, **PRISONER), o2=dict(preset="man1", robe=(0.36, 0.34, 0.38), cloth=(0.50, 0.46, 0.42), s=0.0),
        wife=dict(preset="woman2", s=0.0), girl=dict(preset="girl", s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        cell=dict(kind="cell", vis=0.0), gl=dict(kind="bargate", x=-1.33, y=GY, vis=0.0, args=dict(w=1.32, count=8)), gr=dict(kind="bargate", x=1.33, y=GY, vis=0.0, args=dict(w=1.32, count=8, side=-1)),
        stocks=dict(kind="stocks", vis=0.0, look=0.0), c1=dict(kind="links", vis=0.0), c2=dict(kind="links", vis=0.0), wall=dict(kind="citygate", y=1.2, vis=0.0), house=dict(kind="openhouse", x=0.0, y=0.70, vis=0.0, args=dict(w=3.7, d=2.2, h=1.86, hole=False)),
        **{f"n{i}": dict(kind="note", vis=0.0, args=dict(two=bool(i % 2))) for i in range(1, 6)},
        hm1=dict(kind="helmet", vis=0.0), hm2=dict(kind="helmet", vis=0.0), torch=dict(kind="torch", vis=0.0), wlamp=dict(kind="walllamp", x=-0.92, y=1.67, z=1.36, vis=0.0, args=dict(power=12.0)), towel=dict(kind="towel", vis=0.0), bowl=dict(kind="vessel", vis=0.0, args=dict(shape="round", h=0.22)), table=dict(kind="feast", vis=0.0, args=dict(L=1.9)), bread=dict(kind="loaf", vis=0.0),
        moonl=dict(kind="glow", x=0.55, y=-1.7, z=1.9, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.7)), aura=dict(kind="glow", vis=0.0, args=dict(power=9.0, r=0.6, count=46, size=0.4)), burst=dict(kind="glow", vis=0.0, args=dict(power=30.0, r=0.9, count=60, size=0.7)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=12.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # every door flew open; nobody ran
        *place("0", "cell", "paul", "silas", "o1", "o2", things=("moonl", "burst")), *cell("0", lit=2.2, chains=False), *two("0", head=(0.15, 0, 0)), *others("0", head=(0.2, 0, 0)), *thing("0", "burst", 0.0, -0.9, 0.0, 1.0, 1.0, lit=0.0),
        ("m:flew-0.05", "gl", dict(rz=1.75), 0.34), ("m:flew-0.02", "gr", dict(rz=-1.75), 0.34), ("m:flew+0.32", "gl", dict(rz=1.55), 0.25), ("m:flew+0.34", "gr", dict(rz=-1.55), 0.25), ("m:flew-0.05", "burst", dict(lit=1.0), 0.15), ("m:flew+0.5", "burst", dict(lit=0.35), 0.9), *[k for n in ("paul", "silas", "o1", "o2") for k in [("m:flew+0.1", n, dict(head=(-0.12, 0, 0)), 0.2)] + hop("m:flew+0.08", n, 1, 0.05, 0.1)],
        ("m:nobody-0.25", "paul", dict(head=(-0.05, 0, 0.45)), 0.3), ("m:nobody-0.15", "silas", dict(head=(-0.05, 0, -0.45)), 0.3), ("m:nobody+0.55", "paul", dict(head=(-0.05, 0, 0), joy=0.8), 0.3), ("m:nobody+0.65", "silas", dict(head=(-0.05, 0, 0), joy=0.8), 0.3),
        # they had done nothing wrong
        *place("b1-0.10", "yard", "paul", "silas", "girl", things=("bread",)), *thing("b1-0.10", "wall", 0.0, 1.35), *who("b1-0.10", "paul", -0.50, 0.0, 0.45, joy=0.9, armL=(-0.4, 0.1), armR=(-0.4, 0.1)), *who("b1-0.10", "silas", 0.58, 0.05, -0.55, joy=0.9, armL=(-1.0, 0.05)), *who("b1-0.10", "girl", 0.02, -0.42, PI2 - 0.2, joy=1.0, arms=(-1.1, -0.2)), *held("b1-0.10", "bread", "silas.L", 0.0, -0.04, 0.02), *nod("b1+1.3", "silas", 4, 0.14, 0.15), ("b1+1.6", "paul", dict(armR=(-1.0, 0.5)), 0.3),
        # marched off, locked up
        *place("m:beaten-0.15", "yard", "paul", "silas", "g1", "g2", things=("hm1", "hm2")), *held("m:beaten-0.15", "hm1", "g1.robe", 0.0, 0.0, 1.205), *held("m:beaten-0.15", "hm2", "g2.robe", 0.0, 0.0, 1.205), *thing("m:beaten-0.15", "wall", 0.0, 1.35), *who("m:beaten-0.15", "g1", -1.10, -0.05, PI2, armR=(-0.4, 0.1), armL=(-0.7, 0.2)), *who("m:beaten-0.15", "paul", -0.42, -0.12, PI2, sad=1.0, lean=-0.10, head=(0.35, 0, 0), arms=(0.40, -0.06)), *who("m:beaten-0.15", "silas", 0.24, -0.12, PI2, sad=1.0, lean=-0.10, head=(0.35, 0, 0), arms=(0.40, -0.06)), *who("m:beaten-0.15", "g2", 0.92, -0.05, PI2, armL=(-1.25, 0.1)), *[(("m:beaten-0.10"), n, dict(x=x + 0.62), 1.7) for n, x in (("g1", -1.10), ("paul", -0.42), ("silas", 0.24), ("g2", 0.92))],
        *place("m:locked-0.15", "cell", "jailer", "paul", "silas", things=("moonl",)), *cell("m:locked-0.15", 0.75, chains=False), *two("m:locked-0.15", sad=0.8, head=(0.1, 0, 0)), ("m:locked-0.10", "gl", dict(rz=0.0), 0.34), ("m:locked-0.10", "gr", dict(rz=0.0), 0.34), *who("m:locked-0.15", "jailer", 0.62, -1.15, PI - 0.4, armR=(-1.2, 0.1), armL=(-0.3, 0.1)), ("m:locked+0.35", "jailer", dict(armR=(-1.2, -0.25)), 0.2),
        # the block of wood
        *place("m:feet-0.15", "cell", "paul", "silas", things=("moonl",)), *cell("m:feet-0.15", 0.0, 0.75, lit=1.6, chains=False, gates=False), *two("m:feet-0.15", sad=0.9, head=(0.30, 0, 0)), ("m:feet+0.45", "stocks", dict(look=0.0), 0.36), *hop("m:feet+0.62", "paul", 1, 0.04, 0.08), *hop("m:feet+0.62", "silas", 1, 0.04, 0.08),
        # midnight; they sing
        *place("b2-0.10", "cell", "paul", "silas", "o1", "o2", things=("moonl",)), *cell("b2-0.10", 0.0, lit=2.4, chains=False), *two("b2-0.10", sad=0.6, head=(0.28, 0, 0)), *others("b2-0.10", sad=0.8, head=(0.35, 0, 0)), ("m:dark+0.4", "paul", dict(head=(0.0, 0, 0.5)), 0.4), ("m:dark+0.7", "silas", dict(head=(0.0, 0, -0.5)), 0.4),
        *place("m:sing-0.30", "cell", "paul", "silas", "o1", "o2", things=("moonl", "n1", "n2", "n3", "n4", "n5", "aura")), *cell("m:sing-0.30", 0.0, lit=1.4, chains=False, gates=False), *[("m:sing-0.30", f"n{i}", dict(s=0.0), 0.04) for i in range(1, 6)], *two("m:sing-0.30", joy=1.0, head=(-0.28, 0.12, 0)), *others("m:sing-0.30", head=(0.0, 0, 0.2)), *thing("m:sing-0.30", "aura", 0.0, 0.62, 0.0, 1.0, 0.95, lit=0.4), ("m:sing-0.2", "aura", dict(lit=1.0), 1.0),
        *[k for i, (x, y, z) in enumerate(((-0.62, 0.55, 0.92), (0.62, 0.55, 0.92), (-0.22, 0.55, 0.95), (0.28, 0.55, 0.98), (-0.60, 0.55, 0.92))) for k in tune(f"m:sing+{0.02 + 0.26 * i:.2f}", i, f"n{i + 1}", x, y, z, 1.45)],
        *[(f"m:sing+{-0.1 + 0.32 * i:.2f}", n, dict(head=(-0.28, s * (0.16 if i % 2 else -0.16), 0)), 0.30) for i in range(6) for n, s in (("paul", 1), ("silas", -1))],
        # the ground shook, the doors, the chains
        *place("b3-0.10", "cell", "paul", "silas", "o1", "o2", things=("moonl",)), *cell("b3-0.10", 0.0, lit=2.2), *two("b3-0.10", arms=(-0.8, 0.45)), *others("b3-0.10"), *[(f"m:ground+{0.13 * i:.2f}", n, dict(ry=0.0, head=(-0.1, 0.12 if (i + j) % 2 else -0.12, 0.2 if i % 2 else -0.2)), 0.12) for i in range(9) for j, n in enumerate(("paul", "silas", "o1", "o2"))], *[(f"m:ground+{0.09 * i:.2f}", n, dict(rz=0.05 if i % 2 else 0.0), 0.08) for i in range(14) for n in ("gl",)], *[(f"m:ground+{0.09 * i:.2f}", "gr", dict(rz=0.0 if i % 2 else -0.05), 0.08) for i in range(14)],
        *place("m:doors-0.15", "cell", "paul", "silas", "o1", "o2", things=("moonl", "burst")), *cell("m:doors-0.15", 0.0, lit=0.8), *two("m:doors-0.15", arms=(-0.8, 0.45), head=(-0.1, 0, 0)), *others("m:doors-0.15"), *thing("m:doors-0.15", "burst", 0.0, -1.0, 0.0, 1.0, 1.0, lit=0.0), ("m:doors+0.42", "gl", dict(rz=1.75), 0.30), ("m:doors+0.46", "gr", dict(rz=-1.75), 0.30), ("m:doors+0.42", "burst", dict(lit=1.0), 0.15), ("m:doors+0.9", "burst", dict(lit=0.4), 0.9), *[k for n in ("paul", "silas", "o1", "o2") for k in hop("m:doors+0.55", n, 1, 0.06, 0.1)],
        *place("m:chain-0.12", "cell", "paul", "silas", things=("moonl",)), *cell("m:chain-0.12", 1.0, lit=1.3), *two("m:chain-0.12", arms=(-1.0, 0.45), head=(0.05, 0, 0)), ("m:chain+0.95", "stocks", dict(look=1.0), 0.42), ("m:chain+0.85", "paul", dict(arms=(-1.35, 0.30), head=(0.15, 0, 0.1), joy=0.7), 0.35), ("m:chain+0.95", "silas", dict(arms=(-1.35, 0.30), head=(0.15, 0, -0.1), joy=0.7), 0.35),
        # the jailer wakes
        *place("b4-0.10", "cell", "jailer", things=("moonl",)), *cell("b4-0.10", 1.0, 1.0, lit=0.7, chains=False), *who("b4-0.10", "jailer", 0.35, -1.25, PI2, lie=1, z=0.115, eyes=1.0), ("m:saw-0.95", "jailer", dict(eyes=0.0), 0.10), ("m:saw-0.75", "jailer", dict(lie=0.0, z=0.0, kneel=0.6), 0.40), ("m:saw-0.2", "jailer", dict(kneel=0.0, face=PI - 0.35, arms=(-0.5, 0.6)), 0.35), *hop("m:saw+0.25", "jailer", 1, 0.08, 0.10),
        *place("m:thought-0.20", "out", "jailer", things=("torch",)), *who("m:thought-0.20", "jailer", 0.0, -0.45, 0.25, sad=1.0, arms=(-2.45, -0.30), head=(0.10, 0, 0)), *shake("m:thought-0.05", "jailer", 7, 0.30, 0.15), *thing("m:thought-0.20", "torch", 0.95, 0.25, 0.0, 1.0, 1.25, lit=0.8), ("m:life-0.15", "jailer", dict(kneel=0.9, arms=(-1.25, -0.50), head=(0.45, 0, 0), eyes=1.0), 0.6),
        # a voice out of the dark
        *place("b5-0.10", "cell", "jailer"), *cell("b5-0.10", 1.0, 0.85, chains=False), ("b5-0.10", "moonl", dict(lit=0.10), 0.04), *who("b5-0.10", "jailer", 0.0, -1.25, 0.15, kneel=0.9, sad=1.0, arms=(-1.2, -0.45), head=(0.45, 0, 0), eyes=1.0), ("b5+0.55", "jailer", dict(eyes=0.0, head=(-0.05, 0, 0)), 0.25), ("b5+1.0", "jailer", dict(face=PI2 + 0.35, head=(-0.1, 0, 0.5)), 0.45),
        *place("m:stop-0.12", "cell", "paul", "silas", "o1", "o2", things=("wlamp", "moonl")), *cell("m:stop-0.12", 1.0, 1.0, lit=1.3, chains=False, beam=False), *who("m:stop-0.12", "paul", -0.42, 0.95, 0.10, armR=(-2.5, 0.45), armL=(-0.6, 0.3), joy=0.3), *who("m:stop-0.12", "silas", 0.42, 0.98, -0.10, arms=(-0.5, 0.3), joy=0.4), *who("m:stop-0.12", "o1", -1.05, 1.12, 0.3), *who("m:stop-0.12", "o2", 1.05, 1.12, -0.3), *hop("m:stop-0.05", "paul", 1, 0.06, 0.1), ("m:all-0.15", "paul", dict(armR=(-1.0, 0.65), armL=(-1.0, 0.65)), 0.3), *[k for i, n in enumerate(("silas", "o1", "o2")) for k in [(f"m:all+{0.1 * i:.1f}", n, dict(armL=(-2.4, 0.5)), 0.25)]],
        # he ran in, shaking
        *place("b6-0.10", "cell", "paul", "silas", "jailer", things=("wlamp", "moonl", "torch")), *cell("b6-0.10", 1.0, 1.0, lit=0.7, chains=False), *who("b6-0.10", "paul", -0.40, 1.05, 0.35), *who("b6-0.10", "silas", 0.40, 1.05, 0.10), *thing("b6-0.10", "stocks", 0.0, 1.42, vis=0.0), *who("b6-0.10", "jailer", -1.20, -1.30, PI - 0.6, armR=(-1.3, 0.2), sad=0.8), *held("b6-0.10", "torch", "jailer.R", 0.0, -0.03, -0.10, 0.8), ("b6-0.05", "jailer", dict(x=0.10, y=0.05), 1.15), ("b6+1.1", "jailer", dict(kneel=0.95, face=PI, armR=(-1.2, 0.35), armL=(-1.1, -0.35)), 0.35), *[(f"b6+{1.4 + 0.09 * i:.2f}", "jailer", dict(ry=0.0, head=(0.1, 0.06 if i % 2 else -0.06, 0)), 0.09) for i in range(28)], ("b6+1.2", "paul", dict(head=(0.30, 0, 0.0)), 0.4), ("b6+1.2", "silas", dict(head=(0.30, 0, -0.3)), 0.4),
        *place("m:what-0.20", "cell", "jailer", things=("wlamp", "torch")), *cell("m:what-0.20", 1.0, 0.85, chains=False), *thing("m:what-0.20", "stocks", vis=0.0, x=0.0, y=1.4), ("m:what-0.20", "moonl", dict(vis=1.0, lit=1.0), 0.04), *who("m:what-0.20", "jailer", 0.0, 0.20, 0.35, kneel=0.9, sad=0.9, arms=(-1.35, -0.42), head=(-0.30, 0, 0)), *thing("m:what-0.20", "torch", 0.55, 0.55, 0.0, 0.9, 0.95, lit=0.6), ("m:saved-0.2", "jailer", dict(arms=(-1.1, 0.35), head=(-0.35, 0, 0.1)), 0.35),
        # believe
        *place("b7-0.10", "cell", "paul", "silas", "jailer", things=("wlamp", "aura", "moonl")), *cell("b7-0.10", 1.0, 1.0, lit=1.2, chains=False), *thing("b7-0.10", "stocks", vis=0.0, x=0.0, y=1.4), *who("b7-0.10", "paul", -0.36, 0.35, PI2 - 0.45, kneel=0.75, joy=0.8, armL=(-1.15, -0.05), armR=(-0.5, 0.2)), *who("b7-0.10", "jailer", 0.38, 0.35, -PI2 + 0.45, kneel=0.9, arms=(-1.1, -0.42), head=(-0.15, 0, 0), sad=0.5), *who("b7-0.10", "silas", -0.95, 0.85, 0.65, joy=0.8), *thing("b7-0.10", "aura", 0.0, 0.75, 0.0, 1.2, 1.35, lit=0.0), ("b7+0.4", "aura", dict(lit=1.0), 1.2), ("b7+1.4", "jailer", dict(sad=0.0, joy=0.9, head=(-0.25, 0, 0)), 0.5),
        # he washed their wounds
        *place("b8-0.10", "cell", "paul", "silas", "jailer", things=("wlamp", "towel", "bowl", "moonl")), *cell("b8-0.10", 1.0, 1.0, lit=1.1, chains=False), *thing("b8-0.10", "stocks", vis=0.0, x=0.0, y=1.4), *who("b8-0.10", "paul", -0.40, 0.35, PI2 - 0.55, kneel=0.7, joy=0.6, armL=(-1.25, 0.05), armR=(-0.3, 0.1)), *who("b8-0.10", "jailer", 0.42, 0.30, -PI2 + 0.55, kneel=0.75, arms=(-1.0, -0.10), head=(0.20, 0, 0)), *who("b8-0.10", "silas", -1.02, 0.90, 0.65, joy=0.7), *thing("b8-0.10", "bowl", 0.02, -0.12, 0.0, 1.0), *held("b8-0.10", "towel", "jailer.R", 0.0, -0.02, 0.0, 0.7), *[(f"b8+{0.2 + 0.32 * i:.2f}", "jailer", dict(armR=(-1.22, -0.05) if i % 2 else (-0.95, -0.16)), 0.30) for i in range(9)],
        # home, and dinner
        *place("m:home-0.15", "room", "jailer", "paul", "silas", "wife", "girl"), *thing("m:home-0.15", "house", 0.0, 0.70, lit=1.2), *who("m:home-0.15", "wife", -0.80, 0.25, PI2 - 0.4, joy=0.8, arms=(-1.2, 0.35)), *who("m:home-0.15", "girl", -0.34, -0.42, PI2 - 0.2, joy=1.0, arms=(-2.4, 0.4)), *hop("m:home-0.1", "girl", 5, 0.08, 0.14), *who("m:home-0.15", "jailer", 0.55, 0.05, -PI2 + 0.4, joy=0.9, armR=(-1.1, 0.35)), *who("m:home-0.15", "paul", 1.08, 0.30, -PI2 + 0.3, joy=0.9), *who("m:home-0.15", "silas", 1.75, 0.38, -PI2 + 0.3, joy=0.9), ("m:home-0.10", "jailer", dict(x=0.24), 1.2), ("m:home-0.10", "paul", dict(x=0.72), 1.2), ("m:home-0.10", "silas", dict(x=1.36), 1.2),
        *place("m:dinner-0.15", "room", "jailer", "paul", "silas", "wife", "girl", things=("table",)), *thing("m:dinner-0.15", "house", 0.0, 0.70, lit=1.2), *thing("m:dinner-0.15", "table", 0.0, -0.42, 0.0, 1.0), *who("m:dinner-0.15", "paul", -0.62, 0.08, 0.2, kneel=0.55, joy=1.0, armL=(-1.0, 0.0)), *who("m:dinner-0.15", "jailer", 0.0, 0.14, 0.0, joy=1.0, arms=(-1.1, 0.55), kneel=0.35), *who("m:dinner-0.15", "silas", 0.62, 0.08, -0.2, kneel=0.55, joy=1.0, armR=(-1.0, 0.0)), *who("m:dinner-0.15", "wife", -1.22, 0.35, 0.5, joy=0.9), *who("m:dinner-0.15", "girl", 1.15, -0.05, -0.5, joy=1.0), *hop("m:dinner+0.1", "girl", 4, 0.07, 0.15),
        # they could have walked out
        *place("b9-0.10", "cell", "paul", "silas", "o1", "o2", things=("moonl",)), *cell("b9-0.10", 1.0, 1.0, lit=1.4, chains=False, beam=False), *who("b9-0.10", "paul", -0.40, 0.98, 0.1), *who("b9-0.10", "silas", 0.40, 0.98, -0.1), *others("b9-0.10"), ("m:walked-0.2", "paul", dict(armR=(-1.2, 0.35), head=(0, 0, -0.2)), 0.35), *shake("m:walked+0.45", "silas", 5, 0.25, 0.13),
        *place("m:stayed-0.10", "cell", "paul", "silas", "jailer", things=("wlamp", "moonl")), *cell("m:stayed-0.10", 1.0, 1.0, lit=1.2, chains=False), *thing("m:stayed-0.10", "stocks", vis=0.0, x=0.0, y=1.4), *who("m:stayed-0.10", "paul", -0.60, 0.50, PI2 - 0.55, joy=0.8, armL=(-1.1, 0.05)), *who("m:stayed-0.10", "silas", 0.62, 0.55, -PI2 + 0.55, joy=0.8, armR=(-1.1, 0.05)), *who("m:stayed-0.10", "jailer", 0.02, 0.18, 0.0, kneel=0.9, sad=0.6, arms=(-1.2, -0.48), head=(0.3, 0, 0)), ("m:man-0.1", "jailer", dict(kneel=0.0, sad=0.0, joy=1.0, head=(-0.05, 0, 0), arms=(-0.5, 0.2)), 0.7),
        # who would you have stayed for
        *place("b10-0.10", "yard", "pip"), *thing("b10-0.10", "wall", 0.0, 1.35), *pip("b10-0.10", 0.05, -0.62, 0.30, s=0.70), ("m:who+0.1", "pip", dict(face=-0.30, look=0.3), 0.5), *hop("b10+1.3", "pip", 3, 0.05, 0.14),
    ],
    shots=[
        ("m:nobody-0.25", (0.0, 0.2, 0.95), -90, 6, 4.9, 45, 0.10),
        ("b1-0.10", (0.0, 0.8, 0.62), -90, 6, 3.4, 45, 0.10),
        ("m:beaten-0.15", (0.04, -0.1, 0.80), -90, 5, 3.9, 45, 0.08),
        ("m:locked-0.15", (0.10, 0.0, 0.78), -90, 5, 4.4, 45, 0.08),
        ("m:feet-0.15", (0.0, 0.0, 0.92), -90, 5, 4.9, 45, 0.08),
        ("b2-0.10", (0.0, 0.35, 0.36), -90, 14, 2.7, 45, 0.10),
        ("m:sing-0.30", (0.0, 0.5, 0.80), -90, 7, 4.3, 45, 0.30),
        ("b3-0.10", (0.0, 0.7, 0.86), -90, 4, 3.6, 45, 0.10),
        ("m:doors-0.15", (0.0, 0.6, 0.76), -90, 7, 4.3, 45, 0.06),
        ("m:chain-0.12", (0.0, 0.1, 0.95), -90, 6, 4.9, 45, 0.12),
        ("b4-0.10", (0.0, 0.8, 0.56), -90, 8, 3.2, 45, 0.08),
        ("m:thought-0.20", (0.20, -0.6, 0.78), -90, 6, 4.6, 45, 0.08),
        ("b5-0.10", (0.0, -0.4, 0.74), -90, 4, 3.0, 46, 0.14),
        ("m:stop-0.12", (0.0, -0.4, 0.80), -90, 5, 4.2, 45, 0.10),
        ("b6-0.10", (0.0, 0.8, 0.92), -90, 5, 4.3, 45, 0.08),
        ("m:what-0.20", (-0.05, 0.1, 0.78), -90, 6, 4.6, 45, 0.08),
        ("b7-0.10", (0.0, 0.1, 0.72), -90, 4, 2.6, 46, 0.12),
        ("b8-0.10", (-0.12, 0.4, 0.78), -90, 5, 3.7, 45, 0.10),
        ("m:home-0.15", (-0.12, 0.3, 0.64), -90, 7, 3.6, 45, 0.08),
        ("m:dinner-0.15", (0.10, 0.2, 0.78), -90, 6, 4.5, 45, 0.08),
        ("b9-0.10", (-0.14, 0.0, 0.72), -90, 8, 4.4, 45, 0.08),
        ("m:stayed-0.10", (0.0, 0.2, 0.92), -90, 6, 5.0, 45, 0.08),
        ("b10-0.10", (0.0, 0.4, 0.80), -90, 5, 3.8, 45, 0.10),
        (None, (0.0, -0.5, 0.46), -90, 8, 3.3, 45, 0.08),
    ],
    sfx=[("m:flew-0.02", "iron_gate.wav", 0.12), ("m:locked+0.1", "iron_gate.wav", 0.13), ("m:feet+0.60", "clonk_big.wav", 0.10), ("m:ground-0.1", "quake.wav", 0.20), ("m:doors+0.42", "iron_gate.wav", 0.16), ("m:chain+0.45", "chains_fall.wav", 0.16), ("m:chain+0.95", "clonk_big.wav", 0.08), ("m:life-0.05", "clonk.wav", 0.05), ("b7+0.5", "sparkle.wav", 0.10), ("b8+0.3", "splash.wav", 0.04), ("m:dinner-0.05", "ding.wav", 0.08)],
    each=machinery,
)

if __name__ == "__main__":
    stage.main(EP)
