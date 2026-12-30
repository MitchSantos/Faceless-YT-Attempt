"""Little Lamb Stories EP79: the boy king (2 Kings 11-12). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(temple=("tmp", "lampA"), palace=("hall", "throne"), old=("floorA", "colA", "colB", "brk", "rub"), out=())
WHO = ("joash", "joashB", "queen", "aunt", "priest", "sA", "sB", "sC", "w1", "m1", "m2", "g1", "pip")
THINGS = ("crown", "circ", "baby", "cradle", "coat", "spA", "spB", "spC", "hA", "hB", "hC", "guests", "gleam", "roomL", "box", "coA", "coB", "coC", "coD", "nl", "stars")
place = places(SETS, WHO, THINGS)
HEADS = dict(crown=("joash", 0.262, 1.0), circ=("queen", 0.215, 1.0))
TY = 1.75


def machinery(st, t):
    M = stage.Matrix
    c = st.state["crown"]
    if c["vis"] >= 0.5 and c["wave"] >= 0.5:                 # on somebody's head: 1 the boy, 2 the grown king
        n = "joash" if c["wave"] < 1.5 else "joashB"
        st.A["crown"]["root"].matrix_world = st.A[n]["head"].matrix_world @ M.Translation((0, 0.03, 0.262 + c["look"]))
    if st.state["circ"]["vis"] >= 0.5:
        st.A["circ"]["root"].matrix_world = st.A["queen"]["head"].matrix_world @ M.Translation((0, 0.02, 0.205))
    c = st.state["guests"]
    if c["vis"] >= 0.5:
        st.P.guests_pose(st.A["guests"]["root"], t, c["look"])


def temple(t, y=TY, k=0.5):
    return thing(t, "tmp", 0.0, y) + thing(t, "lampA", 0.62, y - 0.30, 0.0, 1.0, 1.05) + [(t, "roomL", dict(vis=1.0, lit=k), 0.04)]


def guard(t, n, x, y, face=0.0, **ch):
    q = dict(sA=("spA", "hA"), sB=("spB", "hB"), sC=("spC", "hC"))[n]
    return who(t, n, x, y, face, **{**dict(armR=(-1.05, 0.12)), **ch}) + held(t, q[0], f"{n}.R", 0.0, -0.03, 0.0, 0.95) + thing(t, q[1], 0.0, 0.0, 0.0, 1.0, 1.205, hold=f"{n}.robe")


GA = ("spA", "hA")
GB = ("spB", "hB")
GC = ("spC", "hC")


def crowned(t, who_=1.0, **ch):
    return thing(t, "crown", 0.0, 0.0, 0.0, 0.80 if who_ < 1.5 else 1.0, wave=who_, look=0.0, **ch)


def drop(t, n, x, y, z=1.02):
    """A coin from a hand, over the lid, and in."""
    return [(t, n, dict(vis=1.0, hold=None, x=x, y=y, z=z, s=1.0, rz=0.0), 0.04), (f"{t}+0.05", n, dict(x=x * 0.45, z=z + 0.16), 0.16), (f"{t}+0.21", n, dict(x=0.0, y=BY, z=0.44), 0.24), (f"{t}+0.45", n, dict(z=0.34, s=0.6), 0.08), (f"{t}+0.54", n, dict(vis=0.0), 0.04)]


BY = -0.50

EP = dict(
    slug="joash", title="KING AT SEVEN", ref="2 Kings 11",
    verse=["\u201cThey clapped their hands, and", "said, God save the king.\u201d"],
    verse_ref="2 KINGS 11:12 (KJV)",
    vo=dict(
        text=("He was seven years old. And they put a crown on his head.\n"
              "When Joash was a baby, his own grandmother wanted the throne. And she got rid of every prince she could find.\n"
              "But his aunt picked him up, and ran. And she hid him in God's house, the temple.\n"
              "He was in there for six years. And outside, everybody thought there was nobody left.\n"
              "Then one day, the soldiers came. They stood all around him, with King David's own spears. And the priest brought him out.\n"
              "He put the crown on him. And the people clapped their hands, and shouted, \"Long live the king!\"\n"
              "The queen came running in. \"Treason!\" she yelled. \"Treason!\" And nobody listened to her anymore.\n"
              "And do you know what he did, when he grew up? The house that hid him was falling apart. So he put out a box, with a hole in the lid. And everybody dropped in a coin.\n"
              "And he fixed it.\n"
              "Who took care of you, when you were little?"),
        beats=["He was seven years", "When Joash was a", "But his aunt picked", "He was in there", "Then one day, the", "He put the crown", "The queen came running", "And do you know", "And he fixed it.", "Who took care of"],
        marks={"crown": "And they put", "own": "his own grandmother", "rid": "And she got rid", "ran": "and ran", "hid": "And she hid him", "years": "for six years", "outside": "And outside", "stood": "They stood", "out": "And the priest", "clap": "And the people", "long": "Long live", "treason": "Treason!\" she", "treason2": "Treason!\" And", "nobody": "And nobody", "grew": "when he grew", "house": "The house that", "box": "So he put", "every": "And everybody", "fixed": "And he fixed", "care": "Who took care", "little": "when you were little"},
        hold=3.6),
    music=dict(sad="b1", resolve="b5"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b1-0.10", "dusk", 0.04), ("b2-0.10", "night", 0.04), ("b3-0.10", "story", 0.04), ("m:outside-0.12", "dusk", 0.04), ("b4-0.10", "firstlight", 0.04), ("b5-0.10", "story", 0.04), ("b7-0.10", "story", 0.04), ("m:house-0.12", "dusk", 0.04), ("m:box-0.12", "story", 0.04), ("b8-0.10", "firstlight", 0.04)],
    labels=[("0.35", "m:crown-0.12", "7 YEARS OLD"), ("m:years-0.05", "m:outside-0.15", "6 YEARS")],
    clip_ok=[(n, "*") for n in THINGS + ("tmp", "lampA", "hall", "throne", "floorA", "colA", "colB", "brk", "rub")], touch=[("aunt", "joash"), ("priest", "joash")],
    set=dict(road=False, hills=0, stones=4, trees=[(-3.7, 3.0, 1.0), (3.8, 3.1, 1.0)], sun=None, clouds=[(-1.6, 4.0, 4.3, 0.8), (1.7, 4.1, 4.9, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.75), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 3.95), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.7), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        joash=dict(preset="boy", robe=(0.92, 0.80, 0.52), hair=(0.30, 0.18, 0.10), s=0.0), joashB=dict(preset="man4", robe=(0.46, 0.26, 0.48), hair=(0.30, 0.18, 0.10), sash=(0.88, 0.70, 0.32), brows=True, s=0.0), queen=dict(preset="woman2", robe=(0.34, 0.12, 0.24), cloth=(0.24, 0.22, 0.28), brows=True, s=0.0), aunt=dict(preset="woman1", robe=(0.36, 0.52, 0.62), cloth=(0.94, 0.88, 0.76), s=0.0),
        priest=dict(preset="elder", robe=(0.90, 0.86, 0.78), cloth=(0.40, 0.52, 0.70), beard_col=(0.88, 0.86, 0.82), sash=(0.70, 0.28, 0.24), brows=True, s=0.0), sA=dict(preset="man4", robe=(0.46, 0.26, 0.20), brows=True, s=0.0), sB=dict(preset="man4", robe=(0.46, 0.26, 0.20), hair=(0.12, 0.08, 0.06), brows=True, s=0.0), sC=dict(preset="man3", robe=(0.46, 0.26, 0.20), brows=True, s=0.0),
        w1=dict(preset="woman3", robe=(0.60, 0.40, 0.50), cloth=(0.92, 0.80, 0.70), s=0.0), m1=dict(preset="man1", robe=(0.40, 0.50, 0.36), brows=True, s=0.0), m2=dict(preset="man2", robe=(0.70, 0.48, 0.28), s=0.0), g1=dict(preset="girl", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tmp=dict(kind="temple", vis=0.0, args=dict(cols=4, span=3.0, depth=0.9, h=1.75)), lampA=dict(kind="torch", vis=0.0, args=dict(power=9.0)), hall=dict(kind="hall", vis=0.0, args=dict(w=3.8, d=4.7, h=2.75)), throne=dict(kind="throne", vis=0.0), floorA=dict(kind="floorslab", vis=0.0), colA=dict(kind="column", vis=0.0, args=dict(h=1.9)), colB=dict(kind="column", vis=0.0, args=dict(h=1.9)), brk=dict(kind="brokencolumn", vis=0.0), rub=dict(kind="rubble", vis=0.0),
        crown=dict(kind="crown", vis=0.0), circ=dict(kind="circlet", vis=0.0, args=dict(r=0.204)), baby=dict(kind="baby", vis=0.0), cradle=dict(kind="cradle", vis=0.0), coat=dict(kind="coat", vis=0.0), guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.42, 7), (0.84, 6)), s=0.76, gap=0.48)), box=dict(kind="moneybox", vis=0.0),
        **{k: dict(kind="spear", vis=0.0) for k in ("spA", "spB", "spC")}, **{k: dict(kind="helmet", vis=0.0) for k in ("hA", "hB", "hC")}, **{k: dict(kind="coin", vis=0.0) for k in ("coA", "coB", "coC", "coD")}, stars=dict(kind="stars", vis=0.0),
        gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)), roomL=dict(kind="glow", x=0.3, y=0.2, z=1.8, vis=0.0, args=dict(power=26.0, r=0.01, count=0, size=0.5)), nl=dict(kind="glow", x=0.5, y=-1.8, z=2.3, vis=0.0, args=dict(power=30.0, r=0.01, count=0, size=0.9)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # seven years old
        *place("0", "temple", "joash", "priest", things=("crown", "roomL", "gleam")), *temple("0"), *who("0", "joash", 0.10, -0.42, 0.0, s=0.66), *who("0", "priest", -0.52, -0.02, 0.55, arms=(-1.5, 0.0)), *thing("0", "crown", -0.33, -0.36, 0.0, 0.70, 0.81, wave=0.0), ("0.6", "joash", dict(head=(0, 0, -0.5)), 0.35), ("1.3", "joash", dict(head=(0, 0, 0)), 0.3), ("m:crown-0.1", "priest", dict(x=-0.20, y=-0.02, face=0.68, arms=(-1.95, -0.02)), 0.5), ("m:crown-0.1", "crown", dict(x=0.06, y=-0.36, z=0.99), 0.5), ("m:crown+0.5", "crown", dict(x=0.10, y=-0.40, z=0.82), 0.4), ("m:crown+0.60", "crown", dict(look=0.31), 0.04), ("m:crown+0.92", "crown", dict(wave=1.0), 0.04), ("m:crown+0.95", "crown", dict(look=0.0), 0.13), *hop("m:crown+1.0", "joash", 2, 0.05, 0.13), ("m:crown+0.95", "joash", dict(joy=1.0), 0.2), *thing("0", "gleam", 0.1, -0.2, 0.0, 0.9, 1.0, lit=0.1), ("m:crown+0.9", "gleam", dict(lit=0.6), 0.3),
        # his own grandmother
        *place("b1-0.10", "palace", "queen", things=("circ", "baby", "cradle", "coat")), *thing("b1-0.10", "hall", 0.0, -0.55), *thing("b1-0.10", "throne", 0.0, 0.88), *thing("b1-0.10", "circ", 0.0, 0.0), *who("b1-0.10", "queen", 0.62, -0.05, -0.35), *thing("b1-0.10", "cradle", -0.45, -0.45, 0.0, 1.15, 0.14), *thing("b1-0.10", "coat", -0.45, -0.45, 0.0, 1.15, 0.14), *thing("b1-0.10", "baby", -0.45, -0.45, 0.0, 1.30, 0.17), *[(f"b1+{0.45 * i:.2f}", "cradle", dict(rz=0.10 if i % 2 == 0 else -0.10), 0.43) for i in range(7)], ("m:own-0.1", "queen", dict(face=PI - 0.4, head=(0, 0, 0)), 0.4), ("m:own+0.4", "queen", dict(x=0.42, y=0.30, arms=(-1.4, 0.3)), 0.9),
        *place("m:rid-0.12", "palace", "queen", "sA", "sB", things=("circ",) + GA + GB), *thing("m:rid-0.12", "hall", 0.0, -0.55), *thing("m:rid-0.12", "throne", 0.0, 0.88), *thing("m:rid-0.12", "circ", 0.0, 0.0), *who("m:rid-0.12", "queen", 0.0, 0.93, 0.0, kneel=0.62, z=0.18, arms=(-0.95, 0.12)), *guard("m:rid-0.12", "sA", -0.76, -0.05, PI - 0.75), *guard("m:rid-0.12", "sB", 0.76, -0.05, PI + 0.75), ("m:rid+0.1", "queen", dict(armR=(-1.6, 0.35), lean=-0.10, head=(0.1, 0, 0)), 0.3), ("m:rid+0.9", "sA", dict(face=0.3), 0.35), ("m:rid+0.9", "sB", dict(face=-0.3), 0.35), ("m:rid+1.3", "sA", dict(x=-0.95, y=-1.6), 1.6), ("m:rid+1.3", "sB", dict(x=0.95, y=-1.6), 1.6),
        # his aunt picked him up, and ran
        *place("b2-0.10", "palace", "aunt", things=("baby", "cradle", "coat", "nl")), *thing("b2-0.10", "hall", 0.0, -0.55), *thing("b2-0.10", "throne", 0.0, 0.88), ("b2-0.10", "throne", dict(vis=0.0), 0.04), ("b2-0.10", "nl", dict(vis=1.0, lit=0.5), 0.04), *who("b2-0.10", "aunt", -0.10, -0.05, 0.10, head=(0.25, 0, 0)), *thing("b2-0.10", "cradle", -0.10, -0.55, 0.0, 1.15, 0.14), *thing("b2-0.10", "coat", -0.10, -0.55, 0.0, 1.15, 0.14), *thing("b2-0.10", "baby", -0.10, -0.55, 0.0, 1.30, 0.17), ("b2+0.0", "aunt", dict(lean=-0.35, arms=(-0.75, -0.05)), 0.4), ("b2+0.5", "baby", dict(hold="aunt.robe", x=0.0, y=-0.30, z=0.62, rz=0.0), 0.04), ("b2+0.5", "aunt", dict(lean=0.0, arms=(-1.05, -0.20)), 0.35), ("m:ran-0.35", "aunt", dict(head=(0, 0, 0.8)), 0.2),
        *place("m:ran-0.12", "out", "aunt", things=("baby", "nl", "stars")), ("m:ran-0.12", "nl", dict(vis=1.0, lit=1.0), 0.04), ("m:ran-0.12", "stars", dict(vis=1.0, x=0.0, y=3.4, z=0.0, s=1.0), 0.04), *thing("m:ran-0.12", "baby", 0.0, -0.30, 0.0, 1.30, 0.62, hold="aunt.robe"), *who("m:ran-0.12", "aunt", -1.25, -0.15, PI2 - 0.45, arms=(-1.05, -0.20)), *run("m:ran-0.05", "aunt", -1.25, -0.15, 0.95, -0.15, 1.6), ("m:ran+0.0", "aunt", dict(face=PI2 - 0.45), 0.1),
        *place("m:hid-0.12", "temple", "aunt", things=("baby", "roomL", "nl", "stars")), *temple("m:hid-0.12", k=0.9), ("m:hid-0.12", "nl", dict(vis=1.0, lit=0.5), 0.04), ("m:hid-0.12", "stars", dict(vis=1.0, x=0.0, y=3.4, z=0.6, s=1.0), 0.04), *who("m:hid-0.12", "aunt", -0.95, 0.10, PI2 - 0.55, arms=(-1.05, -0.20)), *thing("m:hid-0.12", "baby", 0.0, -0.30, 0.0, 1.30, 0.62, hold="aunt.robe"), ("m:hid-0.05", "aunt", dict(x=0.0, y=0.30), 1.4), ("m:hid+1.35", "aunt", dict(face=0.0, head=(0.35, 0, 0), joy=0.6), 0.4), *[(f"m:hid+{1.9 + 0.35 * i:.2f}", "aunt", dict(lean=0.05 if i % 2 == 0 else -0.03), 0.34) for i in range(8)],
        # six years
        *place("b3-0.10", "temple", "joash", "aunt", "priest", things=("roomL",)), *temple("b3-0.10", k=0.8), *who("b3-0.10", "joash", 0.0, -0.40, 0.0, s=0.34), *who("b3-0.10", "aunt", -0.66, -0.05, 0.45, head=(0.3, 0, 0.1)), *who("b3-0.10", "priest", 0.66, -0.05, -0.45, head=(0.3, 0, -0.1)), *[(f"b3+{0.20 + 0.27 * i:.2f}", "joash", dict(s=0.34 + 0.053 * (i + 1)), 0.12) for i in range(6)], *[(f"b3+{0.20 + 0.27 * i:.2f}", "joash", dict(z=0.09), 0.10) for i in range(6)], *[(f"b3+{0.31 + 0.27 * i:.2f}", "joash", dict(z=0.0), 0.10) for i in range(6)], ("b3+1.85", "joash", dict(joy=1.0, arms=(-2.4, 0.4)), 0.25),
        *place("m:outside-0.12", "temple", "m1", "w1", "m2", things=("nl",)), *thing("m:outside-0.12", "tmp", 0.0, TY + 0.5), ("m:outside-0.12", "lampA", dict(vis=0.0), 0.04), ("m:outside-0.12", "nl", dict(vis=1.0, lit=0.6), 0.04), *who("m:outside-0.12", "m1", -0.70, -0.35, 0.35, sad=0.9), *who("m:outside-0.12", "w1", 0.0, -0.15, 0.0, sad=0.9, head=(0.25, 0, 0)), *who("m:outside-0.12", "m2", 0.70, -0.35, -0.35, sad=0.9), *shake("m:outside+0.5", "m1", 5, 0.22, 0.2), ("m:outside+0.9", "m2", dict(arms=(-0.9, 0.75), head=(0, 0.2, 0)), 0.3), *shake("m:outside+1.2", "m2", 4, 0.2, 0.2), ("m:outside+2.4", "m2", dict(arms=(-0.2, 0.1), head=(0.25, 0, 0)), 0.4),
        # then one day, the soldiers came
        *place("b4-0.10", "temple", "sA", "sB", "sC", things=("roomL",) + GA + GB + GC), *temple("b4-0.10"), *[k for i, (n, x, y) in enumerate((("sA", -0.72, -0.10), ("sB", 0.0, 0.15), ("sC", 0.72, -0.10))) for k in guard("b4-0.10", n, x, y + 0.6, 0.0) + [("b4-0.05", n, dict(y=y), 1.7)] + [(f"b4+{0.25 * j:.2f}", n, dict(z=0.05 if j % 2 == 0 else 0.0), 0.23) for j in range(7)]],
        *place("m:stood-0.12", "temple", "joash", "sA", "sB", "sC", things=("roomL",) + GA + GB + GC), *temple("m:stood-0.12"), *who("m:stood-0.12", "joash", 0.0, -0.45, 0.0, s=0.66), *guard("m:stood-0.12", "sA", -0.74, -0.40, 0.25), *guard("m:stood-0.12", "sB", 0.0, 0.45, 0.0), *guard("m:stood-0.12", "sC", 0.74, -0.40, -0.25), ("m:stood+0.7", "joash", dict(head=(-0.15, 0, -0.7)), 0.35), ("m:stood+1.6", "joash", dict(head=(-0.15, 0, 0.7)), 0.4), ("m:stood+2.6", "joash", dict(head=(0, 0, 0)), 0.3),
        *place("m:out-0.12", "temple", "joash", "priest", "sA", "sC", things=("roomL",) + GA + GC), *temple("m:out-0.12"), *who("m:out-0.12", "priest", -0.34, 0.55, 0.0, armL=(-0.5, 0.25)), *who("m:out-0.12", "joash", 0.16, 0.45, 0.0, s=0.66, armR=(-1.2, 0.45)), *guard("m:out-0.12", "sA", -0.95, -0.25, 0.35), *guard("m:out-0.12", "sC", 0.92, -0.25, -0.35), ("m:out-0.05", "priest", dict(y=-0.15), 1.6), ("m:out-0.05", "joash", dict(y=-0.25), 1.6), *[(f"m:out+{0.24 * j:.2f}", n, dict(z=0.05 if (j + q) % 2 == 0 else 0.0), 0.22) for q, n in enumerate(("priest", "joash")) for j in range(7)],
        # long live the king!
        *place("b5-0.10", "temple", "joash", "priest", things=("crown", "roomL", "gleam")), *temple("b5-0.10"), *who("b5-0.10", "joash", 0.10, -0.42, 0.0, s=0.66), *who("b5-0.10", "priest", -0.20, -0.02, 0.68, arms=(-1.95, -0.02)), *thing("b5-0.10", "crown", 0.06, -0.36, 0.0, 0.70, 0.99, wave=0.0), ("b5+0.25", "crown", dict(x=0.10, y=-0.40, z=0.82), 0.6), ("b5+0.60", "crown", dict(look=0.31), 0.04), ("b5+0.87", "crown", dict(wave=1.0), 0.04), ("b5+0.90", "crown", dict(look=0.0), 0.13), ("b5+0.9", "joash", dict(joy=1.0), 0.2), ("b5+0.95", "priest", dict(arms=(-0.6, 0.3), joy=0.8), 0.4), *thing("b5-0.10", "gleam", 0.05, -0.2, 0.0, 0.9, 1.0, lit=0.2),
        *place("m:clap-0.12", "temple", "joash", things=("crown", "roomL", "guests", "gleam")), *temple("m:clap-0.12", TY + 0.75), ("m:clap-0.12", "lampA", dict(vis=0.0), 0.04), *thing("m:clap-0.12", "guests", 0.0, 0.25, look=0.7), *who("m:clap-0.12", "joash", 0.0, -0.65, 0.0, s=0.70, joy=0.8), *crowned("m:clap-0.12"), *thing("m:clap-0.12", "gleam", 0.0, -0.1, 0.0, 1.3, 1.6, lit=0.3), ("m:long-0.1", "guests", dict(look=1.3), 0.3), ("m:long-0.05", "joash", dict(arms=(-2.4, 0.45), joy=1.0), 0.25), *hop("m:long+0.1", "joash", 5, 0.09, 0.13),
        # treason!
        *place("b6-0.10", "temple", "queen", things=("circ", "roomL")), *temple("b6-0.10"), *thing("b6-0.10", "circ", 0.0, 0.0), *who("b6-0.10", "queen", 1.35, -0.20, -PI2 + 0.45), *run("b6-0.05", "queen", 1.35, -0.20, 0.05, -0.25, 1.4), ("b6+0.0", "queen", dict(face=-PI2 + 0.45), 0.1), ("m:treason-0.12", "queen", dict(face=0.0, arms=(-2.5, 0.45), lean=0.08, sad=0.6), 0.2), *hop("m:treason+0.05", "queen", 3, 0.09, 0.14), *hop("m:treason2+0.0", "queen", 4, 0.11, 0.14), ("m:treason2-0.1", "queen", dict(arms=(-2.1, 0.8)), 0.15), ("m:treason2+0.35", "queen", dict(arms=(-2.6, 0.45)), 0.15),
        *place("m:nobody-0.12", "temple", "queen", "joash", "m1", "w1", "priest", things=("circ", "roomL", "crown")), *temple("m:nobody-0.12"), *thing("m:nobody-0.12", "circ", 0.0, 0.0), *who("m:nobody-0.12", "queen", 0.82, -0.75, -PI2 + 0.55, arms=(-0.9, 0.7), sad=0.8), *who("m:nobody-0.12", "joash", -0.28, -0.05, 0.0, s=0.70, joy=1.0), *crowned("m:nobody-0.12"), *who("m:nobody-0.12", "m1", -0.92, -0.30, PI2 + 0.4, arms=(-1.6, -0.30), joy=0.8), *who("m:nobody-0.12", "w1", 0.36, 0.10, -PI2 + 0.1, arms=(-1.6, -0.30), joy=0.8), *who("m:nobody-0.12", "priest", -0.55, 0.60, 0.2, joy=0.8), *[(f"m:nobody+{0.18 * i:.2f}", n, dict(arms=(-1.6, -0.30 if i % 2 == 0 else -0.10)), 0.16) for i in range(12) for n in ("m1", "w1")], ("m:nobody+0.7", "queen", dict(arms=(-0.2, 0.1), head=(0.35, 0, 0), sad=1.0), 0.5), ("m:nobody+1.3", "queen", dict(face=PI2 - 0.4), 0.4),
        # when he grew up
        *place("b7-0.10", "temple", "joashB", things=("crown", "roomL")), *temple("b7-0.10"), *who("b7-0.10", "joashB", 0.0, -0.30, 0.0, s=0.70, armR=(-0.6, 0.3)), *crowned("b7-0.10", 2.0), ("m:grew-0.1", "joashB", dict(s=0.95), 0.25), *hop("m:grew+0.15", "joashB", 2, 0.06, 0.13),
        *place("m:house-0.12", "old", "joashB", things=("crown", "nl")), ("m:house-0.12", "nl", dict(vis=1.0, lit=0.5), 0.04), *thing("m:house-0.12", "floorA", 0.0, 0.9), *thing("m:house-0.12", "colA", -0.95, 1.25, 0.0, 1.0, 0.0), *thing("m:house-0.12", "colB", 1.05, 1.35, 0.0, 1.0, 0.0, ry=0.16), *thing("m:house-0.12", "brk", 0.52, 0.55, 0.3, 1.15), *thing("m:house-0.12", "rub", 0.0, 1.0), *who("m:house-0.12", "joashB", -0.42, -0.25, PI - 0.6, s=0.95), *crowned("m:house-0.12", 2.0), ("m:house+0.6", "joashB", dict(head=(-0.2, 0, 0.5)), 0.4), ("m:house+1.2", "joashB", dict(face=0.35, head=(0.1, 0, 0), armL=(-1.4, 0.3), sad=0.5), 0.5), *[(f"m:house+{0.5 + 0.12 * i:.2f}", "colB", dict(ry=0.17 if i % 2 == 0 else 0.15), 0.11) for i in range(10)],
        # a box with a hole in the lid
        *place("m:box-0.12", "temple", "joashB", things=("crown", "roomL", "box")), *temple("m:box-0.12"), *who("m:box-0.12", "joashB", 0.0, 0.02, 0.0, s=0.95, arms=(-0.8, 0.10), head=(0.2, 0, 0)), *crowned("m:box-0.12", 2.0), *thing("m:box-0.12", "box", 0.0, BY, 0.0, 0.2), ("m:box+0.1", "box", dict(s=1.08), 0.18), ("m:box+0.28", "box", dict(s=1.0), 0.12), ("m:box+1.2", "joashB", dict(armL=(-1.05, -0.08), joy=0.6), 0.35),
        *place("m:every-0.12", "temple", "m1", "w1", "g1", "m2", things=("roomL", "box", "coA", "coB", "coC", "coD")), *temple("m:every-0.12"), *thing("m:every-0.12", "box", 0.0, BY), *who("m:every-0.12", "m1", -0.68, -0.30, PI2 - 0.30, armL=(-1.6, 0.05)), *who("m:every-0.12", "w1", 0.68, -0.30, -PI2 + 0.30, armR=(-1.6, 0.05)), *who("m:every-0.12", "g1", -0.22, 0.12, 0.10, s=0.74, armL=(-1.9, 0.10), joy=0.7), *who("m:every-0.12", "m2", 0.32, 0.25, -0.10, armR=(-1.6, 0.0), joy=0.5), *[(f"m:every-0.12", n, dict(vis=0.0), 0.04) for n in ("coA", "coB", "coC", "coD")], *drop("m:every+0.0", "coA", -0.30, -0.38), *drop("m:every+0.45", "coB", 0.30, -0.38), *drop("m:every+0.9", "coC", -0.18, -0.25, 0.90), *drop("m:every+1.35", "coD", 0.28, -0.12), *[(f"m:every+{0.45 * (i + 1) - 0.05:.2f}", "box", dict(sz=0.95), 0.05) for i in range(4)], *[(f"m:every+{0.45 * (i + 1):.2f}", "box", dict(sz=1.0), 0.09) for i in range(4)],
        # and he fixed it
        *place("b8-0.10", "temple", "joashB", things=("crown", "roomL", "gleam")), *temple("b8-0.10"), *who("b8-0.10", "joashB", 0.0, -0.30, 0.0, s=0.95, joy=1.0, arms=(-2.4, 0.45)), *crowned("b8-0.10", 2.0), *thing("b8-0.10", "gleam", 0.0, 0.2, 0.0, 1.4, 1.5, lit=0.8), *hop("b8+0.0", "joashB", 4, 0.07, 0.13),
        # who took care of you?
        *place("b9-0.10", "temple", "pip", things=("roomL", "box", "coA")), *temple("b9-0.10"), *thing("b9-0.10", "box", 0.52, -0.05, -0.2, 0.9), *pip("b9-0.10", -0.14, -0.35, PI2 - 0.4, s=0.72, look=0.4), ("m:care+0.1", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:little+0.2", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("b1-0.10", (0.0, -0.1, 0.72), -90, 6, 4.0, 45, 0.10),
        ("m:rid-0.12", (0.05, 0.1, 0.80), -90, 8, 4.9, 45, 0.10),
        ("b2-0.10", (0.0, 0.2, 0.92), -90, 6, 5.2, 45, 0.10),
        ("m:ran-0.12", (0.0, 0.0, 0.76), -90, 7, 4.4, 45, 0.06),
        ("m:hid-0.12", (0.0, 0.0, 0.86), -90, 5, 4.8, 45, 0.05),
        ("b3-0.10", (0.0, 0.4, 0.92), -90, 5, 4.8, 45, 0.14),
        ("m:outside-0.12", (0.0, -0.1, 0.78), -90, 6, 4.8, 45, 0.08),
        ("b4-0.10", (0.0, 0.1, 0.86), -90, 5, 5.0, 45, 0.08),
        ("m:stood-0.12", (0.0, 0.2, 0.94), -90, 4, 5.0, 45, 0.06),
        ("m:out-0.12", (0.0, -0.1, 0.86), -90, 5, 5.0, 45, 0.10),
        ("b5-0.10", (0.0, 0.0, 0.90), -90, 5, 5.2, 45, 0.08),
        ("m:clap-0.12", (0.0, -0.1, 0.80), -90, 5, 3.9, 45, 0.10),
        ("b6-0.10", (0.0, 0.0, 0.80), -90, 8, 4.6, 45, 0.10),
        ("m:nobody-0.12", (0.02, 0.0, 0.90), -90, 5, 4.6, 45, 0.08),
        ("b7-0.10", (0.0, 0.0, 0.82), -90, 6, 5.2, 45, 0.08),
        ("m:house-0.12", (0.0, 0.0, 0.84), -90, 5, 4.4, 45, 0.06),
        ("m:box-0.12", (0.05, 0.2, 0.92), -90, 5, 5.0, 45, 0.10),
        ("m:every-0.12", (0.0, -0.1, 0.70), -90, 20, 4.4, 45, 0.10),
        ("b8-0.10", (0.0, 0.0, 0.70), -90, 17, 4.7, 45, 0.06),
        ("b9-0.10", (0.0, 0.1, 0.94), -90, 5, 4.8, 45, 0.05),
        (None, (0.06, -0.3, 0.50), -90, 8, 3.9, 45, 0.08),
    ],
    sfx=[("m:crown+0.9", "sparkle.wav", 0.08), ("m:ran-0.05", "zip-up.wav", 0.05), ("b3+0.25", "boing.wav", 0.04), ("b3+0.75", "boing.wav", 0.04), ("b3+1.55", "boing.wav", 0.05), ("b4+0.0", "crowd_walk.wav", 0.09), ("b5+0.85", "sparkle.wav", 0.08), ("m:clap-0.05", "crowd_shout.wav", 0.08), ("m:long-0.05", "crowd_shout.wav", 0.10), ("m:treason-0.05", "stomp.wav", 0.07), ("m:grew-0.1", "zip-up.wav", 0.05), ("m:house+0.5", "quake.wav", 0.05), ("m:box+0.1", "clonk.wav", 0.08), *[(f"m:every+{0.45 * (i + 1) - 0.03:.2f}", "clink.wav", 0.10) for i in range(4)], ("b8-0.05", "sparkle.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
