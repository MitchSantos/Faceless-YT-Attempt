"""Little Lamb Stories EP75: shipwreck, snake, sticks (Acts 27:14-28:6). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(sea=("sea", "ship"), beach=("sea", "ship"), water=("sea",), camp=("palmA",), out=())
WHO = ("paul", "sold", "sail", "sail2", "isa", "isb", "isc", "pip")
THINGS = ("rain", "chain", "viper", "fire", "stk", "stk2", "stkP", "pl1", "pl2", "pl3", "guests", "splA", "splB", "wvA", "wvB", "nl", "gleam", "lightn", "helm")
place = places(SETS, WHO, THINGS)
CREW = ("paul", "sold", "sail", "sail2")
SX, SY, SZ, DZ = 0.0, 0.55, 0.05, 0.480


def kids(o):
    return [o] + [q for c in o.children for q in kids(c)]


def machinery(st, t):
    M, T = stage.Matrix, st.T
    c = st.state["ship"]
    if c["vis"] >= 0.5:
        roll, bob = c["lean"] * math.sin(1.9 * t), abs(c["lean"]) * 0.55 * math.sin(1.35 * t + 1)
        r = st.A["ship"]["root"]
        st.P.ship_pose(r, c["look"], roll)
        r.location.z = c["z"] + bob
        R = M.Translation((c["x"], c["y"], c["z"] + bob)) @ M.Rotation(roll, 4, "X") @ M.Translation((-c["x"], -c["y"], -c["z"]))
        for n in CREW:                                       # whoever stands on her deck rolls with her
            if st.state[n]["s"] > 0.05 and c["wave"] >= 0.5:
                q = st.A[n]["root"]
                q.matrix_world = R @ q.matrix_basis
    c = st.state["fire"]
    if c["vis"] >= 0.5:
        for i, o in enumerate(q for q in kids(st.A["fire"]["root"]) if "_t" in q.name and q.type == "MESH"):
            o.scale = (1 + 0.06 * math.sin(9 * t + i), 1, 0.92 + 0.16 * math.sin(11 * t + 1.7 * i))
    c = st.state["viper"]
    if c["vis"] >= 0.5:
        r = st.A["viper"]["root"]
        if c["look"] < 0.5:                                  # out of the sticks
            u = c["sad"]
            pts = [(0.075 * math.cos(0.42 * k), 0.075 * math.sin(0.42 * k), 0.03 + 0.0011 * k) for k in range(44)]
            pts += [(0.075 * math.cos(18.1) * (1 - q) + 0.02 * math.sin(5 * q + 3 * t), 0.075 * math.sin(18.1) * (1 - q) - 0.10 * u * q, 0.08 + 0.42 * u * q) for q in [i / 12 for i in range(1, 13)]]
            st.P.viper_pose(r, pts, (0, -1, 0.05))
        elif c["look"] < 1.5:                                # holding on to his hand
            w = st.A["paul"]["sh"]["L" if c["wave"] < 0.5 else "R"].matrix_world @ M.Translation((0, 0, -0.375))
            r.matrix_world = M.Translation(w.translation + stage.Vector((0, -0.035, -0.03)))
            a = 0.10 + 0.10 * c["sad"]
            st.P.viper_pose(r, [(a * (1 - q) * math.sin(7 * q + 6 * t), 0.02 * math.sin(5 * q), -0.60 * (1 - q)) for q in [i / 24 for i in range(25)]], (0, -0.45, 1))
        else:                                                # through the air
            s = 7 * t
            st.P.viper_pose(r, [((q - 0.5) * 0.5 * math.cos(s) + 0.07 * math.sin(9 * q) * math.sin(s), 0.0, (q - 0.5) * 0.5 * math.sin(s) - 0.07 * math.sin(9 * q) * math.cos(s)) for q in [i / 24 for i in range(25)]], (math.cos(s), -0.6, math.sin(s)))


def ship(t, amp=0.07, broken=0.0, crew=0.0, x=SX, y=SY, **ch):
    return thing(t, "sea", -0.6, 0.0, 0.0, 1.0, 0.05) + thing(t, "ship", x, y, 0.0, 1.0, SZ, look=broken, lean=amp, wave=crew, **ch)


def deck(t, n, x, face=0.0, y=0.0, **ch):
    return who(t, n, SX + x, SY + y, face, s=0.36, **{**dict(z=DZ), **ch})


def storm(t, k=1.0):
    return [(t, "rain", dict(vis=1.0), 0.04), (t, "nl", dict(vis=1.0, lit=k), 0.04)]


def shiver(t, n, d, a=0.035):
    return [(f"{t}+{0.10 * i:.2f}", n, dict(rz=a if i % 2 == 0 else -a), 0.09) for i in range(int(d / 0.10))] + [(f"{t}+{d:.2f}", n, dict(rz=0.0), 0.1)]


def shore(t, x=0.75, y=3.0):
    """The beach: the sea behind them, and what is left of the ship."""
    return thing(t, "sea", -0.6, 5.75, 0.0, 1.0, 0.02) + thing(t, "ship", x, y, -0.35, 0.95, -0.02, look=1.0, lean=0.015, wave=0.0)


def camp(t, lit=1.0):
    return thing(t, "palmA", -1.45, 1.9, 0.0, 1.05)


EP = dict(
    slug="viper", title="SHIPWRECK. THEN A SNAKE.", ref="Acts 28",
    verse=["\u201cAnd he shook off the beast", "into the fire\u2026\u201d"],
    verse_ref="ACTS 28:5 (KJV)",
    vo=dict(
        text=("He made it out of a shipwreck. And then a snake bit him.\n"
              "Paul was a prisoner on a ship, and the storm wouldn't stop. Two whole weeks. Everybody gave up.\n"
              "And Paul said, \"Cheer up! God told me we're going to lose the ship. But not one of you.\"\n"
              "And the ship hit the sand, and it broke in pieces. So they swam. They held on to boards. Two hundred and seventy-six people. And every single one made it to the beach!\n"
              "It was cold. It was raining. So the people on the island made a fire. And Paul went to get some sticks. And a snake came out, and bit his hand.\n"
              "\"He must be a bad man!\" the people said. \"The sea didn't get him, so the snake did!\"\n"
              "And Paul shook it off. And they watched him. And they waited. And... nothing. He was fine.\n"
              "And guess who was out in the rain, picking up sticks for everybody? The prisoner.\n"
              "Who in your family always goes out to get the sticks?"),
        beats=["He made it out", "Paul was a prisoner", "And Paul said, \"Cheer", "And the ship hit", "It was cold. It", "\"He must be a", "And Paul shook it", "And guess who was", "Who in your family"],
        marks={"snake": "And then a snake", "storm": "and the storm", "weeks": "Two whole weeks", "gave": "Everybody gave up", "cheer": "Cheer up", "lose": "we're going to lose", "not": "But not one", "broke": "and it broke", "swam": "So they swam", "boards": "They held on", "two": "Two hundred and", "every": "And every single", "beach": "to the beach", "rain": "It was raining", "fire": "So the people on", "sticks": "And Paul went", "out": "And a snake came", "bit": "and bit", "bad": "He must be", "said": "the people said", "sea": "The sea didn't", "shook": "shook it off", "watch": "And they watched", "wait": "And they waited", "noth": "And... nothing", "fine": "He was fine", "picking": "picking up", "pris": "The prisoner", "always": "always goes"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:fine"),
    endcard_at="b8-0.1",
    push=False, hands=False, each=machinery,
    flash=[("m:storm+0.3", 0.06, 0.35, 0.45), ("m:weeks+0.5", 0.06, 0.35, 0.45), ("m:broke-0.1", 0.06, 0.4, 0.5)],
    mood=[("0", "story", 0.04), ("m:snake-0.12", "dusk", 0.04), ("b1-0.10", "storm", 0.04), ("m:swam-0.12", "dusk", 0.04), ("m:every-0.12", "firstlight", 0.04), ("b4-0.10", "storm", 0.04), ("m:fire-0.12", "dusk", 0.04), ("m:fine-0.10", "firstlight", 0.3), ("b7-0.10", "storm", 0.04), ("b8-0.10", "story", 0.04)],
    labels=[("m:weeks-0.05", "m:gave-0.12", "2 WEEKS"), ("m:two-0.05", "m:every-0.15", "276 PEOPLE")],
    clip_ok=[(n, "*") for n in THINGS + ("sea", "ship", "palmA")],
    set=dict(desert=True, road=False, hills=0, stones=5, trees=[], sun=None, clouds=[], clear=[(-2.9, 2.9, -3.0, 3.4)]),
    cast=dict(
        paul=dict(preset="man4", robe=(0.34, 0.42, 0.50), hair=(0.34, 0.24, 0.17), beard=True, brows=True, s=0.0), sold=dict(preset="man4", robe=(0.46, 0.26, 0.20), brows=True, s=0.0), sail=dict(preset="man3", robe=(0.62, 0.52, 0.34), brows=True, s=0.0), sail2=dict(preset="man2", robe=(0.36, 0.46, 0.42), brows=True, s=0.0),
        isa=dict(preset="man1", robe=(0.76, 0.44, 0.22), brows=True, s=0.0), isb=dict(preset="woman3", robe=(0.30, 0.52, 0.50), cloth=(0.92, 0.74, 0.40), s=0.0), isc=dict(preset="man3", robe=(0.52, 0.28, 0.40), brows=True, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        sea=dict(kind="sea", x=-0.6, y=0.0, z=0.05, vis=0.0, loop=(1.2, 0.0, 2.6)), ship=dict(kind="cargoship", vis=0.0), palmA=dict(kind="palm", vis=0.0), rain=dict(kind="rain", x=0.0, y=0.75, vis=0.0, loop=(-0.22, -1.0, 0.25)), chain=dict(kind="ironchain", vis=0.0, args=dict(L=0.30)), viper=dict(kind="viper", vis=0.0),
        fire=dict(kind="fire", vis=0.0, args=dict(spots=((-0.11, 0.02, 0.44), (0.10, 0.05, 0.52), (0.0, -0.06, 0.36)))), stk=dict(kind="sticks", vis=0.0, args=dict(count=9)), stk2=dict(kind="sticks", vis=0.0, args=dict(count=9)), stkP=dict(kind="sticks", vis=0.0, args=dict(count=7)), pl1=dict(kind="driftplank", vis=0.0), pl2=dict(kind="driftplank", vis=0.0), pl3=dict(kind="driftplank", vis=0.0),
        guests=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 6), (0.42, 7), (0.84, 7)), s=0.66, gap=0.46)), splA=dict(kind="splash", vis=0.0), splB=dict(kind="splash", vis=0.0), wvA=dict(kind="wave", vis=0.0), wvB=dict(kind="wave", vis=0.0), helm=dict(kind="helmet", vis=0.0),
        nl=dict(kind="glow", x=0.5, y=-1.8, z=2.4, vis=0.0, args=dict(power=36.0, r=0.01, count=0, size=0.9)), lightn=dict(kind="glow", x=-1.0, y=2.0, z=3.4, vis=0.0, args=dict(power=60.0, r=0.01, count=0, size=0.9)), gleam=dict(kind="glow", vis=0.0, args=dict(power=10.0, r=0.6, count=46, size=0.4)),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=13.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # out of a shipwreck, and then a snake
        *place("0", "beach", "paul", "sail"), *shore("0"), *who("0", "paul", 0.0, -0.10, 0.0, lean=0.05, arms=(-0.6, 0.5)), *who("0", "sail", -0.80, 0.55, 0.35, s=0.84, kneel=0.85, arms=(-0.9, 0.1)), ("0.3", "paul", dict(arms=(-1.3, 0.8), head=(-0.15, 0, 0)), 0.4), ("1.0", "paul", dict(arms=(-0.4, 0.3), head=(0.1, 0, 0), joy=0.6), 0.5),
        *place("m:snake-0.12", "camp", "paul", things=("viper", "fire", "stk", "nl")), *camp("m:snake-0.12"), ("m:snake-0.12", "nl", dict(vis=1.0, lit=0.35), 0.04), *thing("m:snake-0.12", "fire", 0.80, 0.25), *thing("m:snake-0.12", "stk", 0.80, 0.20, 0.3, 1.0, 0.02), *who("m:snake-0.12", "paul", -0.05, -0.25, -0.10, armL=(-1.75, 0.45), armR=(-0.9, 0.7), head=(0.0, 0, -0.45), sad=0.3), *thing("m:snake-0.12", "viper", 0.0, 0.0, look=1.0, sad=1.0), *[(f"m:snake+{0.5 + 0.11 * i:.2f}", "paul", dict(armL=(-1.95 if i % 2 == 0 else -1.6, 0.45)), 0.10) for i in range(14)],
        # a prisoner on a ship, in a storm
        *place("b1-0.10", "sea", *CREW, things=("rain", "nl", "wvA", "wvB", "chain")), *ship("b1-0.10", 0.09, crew=1.0), *storm("b1-0.10"), *deck("b1-0.10", "paul", 0.46, 0.1), *deck("b1-0.10", "sold", 0.72, -0.2, 0.05), *deck("b1-0.10", "sail", -0.12, 0.2), *deck("b1-0.10", "sail2", -0.30, 0.4, 0.12), *held("b1-0.10", "chain", "paul.R", 0.0, -0.02, 0.0, 0.36), ("b1-0.05", "paul", dict(armR=(-1.2, 0.0)), 0.04), *thing("b1-0.10", "wvA", -1.05, -0.55, 0.0, 1.1), *thing("b1-0.10", "wvB", 1.10, -0.40, 0.4, 1.2), *[(f"b1+{0.7 * i:.2f}", w, dict(z=0.10 if (i + q) % 2 == 0 else -0.10, x=x + (0.18 if (i + q) % 2 else -0.05)), 0.7) for q, (w, x) in enumerate((("wvA", -1.05), ("wvB", 1.10))) for i in range(12)],
        ("m:gave+0.0", "sail", dict(head=(0.45, 0, 0), kneel=0.5, sad=1.0), 0.5), ("m:gave+0.15", "sail2", dict(head=(0.45, 0, 0), kneel=0.5, sad=1.0), 0.5), ("m:gave+0.3", "sold", dict(head=(0.45, 0, 0), sad=1.0), 0.5),
        # cheer up!
        ("b2-0.10", "paul", dict(face=0.0, x=SX + 0.42, y=SY - 0.10, armR=(-0.5, 0.2), head=(0.40, 0, 0)), 0.04), ("b2+0.25", "paul", dict(head=(0.0, 0, 0)), 0.35), ("m:cheer-0.1", "chain", dict(vis=0.0), 0.04), ("m:cheer-0.08", "paul", dict(arms=(-2.65, 0.45), joy=1.0), 0.22), ("m:cheer+0.3", "sail", dict(head=(-0.1, 0, -0.7), sad=0.3), 0.35), ("m:cheer+0.4", "sail2", dict(head=(-0.1, 0, -0.8), sad=0.3), 0.35), ("m:cheer+0.5", "sold", dict(head=(-0.1, 0, 0.8), sad=0.3), 0.35), ("m:cheer+1.4", "paul", dict(arms=(-0.6, 0.3), joy=0.5), 0.35), ("m:lose-0.1", "paul", dict(armL=(-1.2, 0.7), armR=(-1.2, 0.7), joy=0.0), 0.3), ("m:lose+0.6", "sail", dict(sad=1.0, arms=(-1.9, -0.4)), 0.25), ("m:lose+0.7", "sail2", dict(sad=1.0, arms=(-1.9, -0.4)), 0.25), ("m:not-0.1", "paul", dict(armR=(-1.6, 0.35), armL=(-0.5, 0.2), joy=0.9), 0.3), ("m:not+0.6", "sail", dict(sad=0.0, arms=(-0.4, 0.2), kneel=0.0), 0.4), ("m:not+0.7", "sail2", dict(sad=0.0, arms=(-0.4, 0.2), kneel=0.0), 0.4),
        # the ship broke in pieces
        *place("b3-0.10", "sea", things=("rain", "nl", "wvA", "wvB", "splA", "splB", "pl1", "pl2")), *ship("b3-0.10", 0.07), *storm("b3-0.10"), *thing("b3-0.10", "wvA", -1.05, -0.35, 0.0, 1.2), *thing("b3-0.10", "wvB", 1.10, -0.30, 0.4, 1.2), ("b3-0.05", "ship", dict(x=0.12), 1.1), ("b3+1.05", "ship", dict(ry=0.0, x=0.16, lean=0.02), 0.1), *[(f"b3-0.10", n, dict(s=0.0), 0.04) for n in ("splA", "splB", "pl1", "pl2")], ("m:broke-0.05", "ship", dict(look=1.0), 0.6), *[k for n, x, d in (("splA", 0.12, 0.05), ("splB", 0.45, 0.30)) for k in ((f"m:broke+{d:.2f}", n, dict(x=x, y=0.10, z=0.06, s=0.4, sz=1.0), 0.04), (f"m:broke+{d + 0.04:.2f}", n, dict(s=1.5), 0.25), (f"m:broke+{d + 0.35:.2f}", n, dict(s=0.8, sz=0.05), 0.4), (f"m:broke+{d + 0.8:.2f}", n, dict(s=0.0), 0.04))], ("m:broke+0.3", "pl1", dict(x=0.0, y=-0.25, z=0.06, s=1.0, rz=0.3), 0.04), ("m:broke+0.34", "pl1", dict(x=-0.55, y=-0.75, rz=0.9), 1.8), ("m:broke+0.4", "pl2", dict(x=0.3, y=-0.25, z=0.06, s=0.8, rz=-0.3), 0.04), ("m:broke+0.44", "pl2", dict(x=0.62, y=-0.70, rz=-0.8), 1.8),
        # so they swam
        *place("m:swam-0.12", "water", "paul", "sold", "sail", things=("pl1", "pl2", "pl3", "nl")), *thing("m:swam-0.12", "sea", -0.6, 0.0, 0.0, 1.0, 0.05), ("m:swam-0.12", "nl", dict(vis=1.0, lit=0.5), 0.04), *[k for i, (n, p) in enumerate((("paul", "pl1"), ("sold", "pl2"), ("sail", "pl3"))) for k in who("m:swam-0.12", n, (-0.10, 0.66, -0.80)[i], (-0.35, 0.25, 0.30)[i], PI2 - 0.55, z=-0.62, arms=(-1.45, 0.05), joy=(0.5, 0.0, 0.0)[i]) + thing("m:swam-0.12", p, (-0.10, 0.66, -0.80)[i] + 0.21, (-0.35, 0.25, 0.30)[i] - 0.13, 0.55, 1.05, 0.075) + [(f"m:swam+{0.45 * j - 0.05:.2f}", n, dict(z=-0.58 if (i + j) % 2 == 0 else -0.65), 0.44) for j in range(15)] + [("m:swam-0.05", n, dict(x=(-0.10, 0.66, -0.80)[i] + 0.22), 6.0), ("m:swam-0.05", p, dict(x=(-0.10, 0.66, -0.80)[i] + 0.43), 6.0)]],
        *place("m:every-0.12", "beach", "paul", things=("guests", "gleam")), *shore("m:every-0.12", 0.95, 3.4), *thing("m:every-0.12", "guests", 0.0, 0.35), *who("m:every-0.12", "paul", 0.0, -0.45, 0.0, joy=0.8), *thing("m:every-0.12", "gleam", 0.0, 0.0, 0.0, 1.3, 1.6, lit=0.4), ("m:beach-0.2", "paul", dict(arms=(-2.6, 0.45), joy=1.0), 0.25), *hop("m:beach-0.1", "paul", 5, 0.10, 0.13),
        # cold, and raining; and a fire
        *place("b4-0.10", "camp", "paul", "sail", things=("rain", "nl")), *camp("b4-0.10"), *storm("b4-0.10", 0.9), *who("b4-0.10", "paul", -0.38, -0.25, 0.15, arms=(-1.5, -0.40), sad=0.5, kneel=0.15), *who("b4-0.10", "sail", 0.38, -0.20, -0.15, arms=(-1.5, -0.40), sad=0.7, kneel=0.15), *shiver("b4+0.0", "paul", 3.0), *shiver("b4+0.05", "sail", 3.0),
        *place("m:fire-0.12", "camp", "isa", "isb", "sail", things=("fire", "stk", "nl")), *camp("m:fire-0.12"), ("m:fire-0.12", "nl", dict(vis=1.0, lit=0.35), 0.04), *thing("m:fire-0.12", "stk", 0.0, -0.45, 0.2, 1.1, 0.02), *thing("m:fire-0.12", "fire", 0.0, -0.42, 0.0, 0.05, 0.03), ("m:fire+0.5", "fire", dict(s=1.15), 0.5), *who("m:fire-0.12", "isa", -0.76, -0.25, PI2 - 0.45, arms=(-1.2, 0.05), joy=0.5), *who("m:fire-0.12", "isb", 0.76, -0.25, -PI2 + 0.45, arms=(-1.2, 0.05), joy=0.5), *who("m:fire-0.12", "sail", 0.0, 0.45, 0.0, arms=(-1.35, 0.05)), ("m:fire+1.2", "sail", dict(joy=1.0), 0.4),
        *place("m:sticks-0.12", "camp", "paul", "isa", things=("fire", "stk", "stkP", "nl")), *camp("m:sticks-0.12"), ("m:sticks-0.12", "nl", dict(vis=1.0, lit=0.35), 0.04), *thing("m:sticks-0.12", "stk", 0.42, -0.35, 0.2, 1.1, 0.02), *thing("m:sticks-0.12", "fire", 0.42, -0.32, 0.0, 1.15, 0.03), *who("m:sticks-0.12", "isa", 1.02, 0.15, -PI2 + 0.5, joy=0.4), *who("m:sticks-0.12", "paul", -1.02, -0.40, PI2 - 0.40, arms=(-1.35, -0.05)), *thing("m:sticks-0.12", "stkP", 0.0, -0.36, 0.0, 1.1, 0.80, hold="paul.robe"), ("m:sticks-0.05", "paul", dict(x=-0.42), 1.9),
        *place("m:out-0.12", "camp", "paul", things=("fire", "stk", "stk2", "viper", "nl")), *camp("m:out-0.12"), ("m:out-0.12", "nl", dict(vis=1.0, lit=0.35), 0.04), *thing("m:out-0.12", "fire", 0.72, 0.30, 0.0, 1.15, 0.03), *thing("m:out-0.12", "stk", 0.72, 0.25, 0.2, 1.1, 0.02), *thing("m:out-0.12", "stk2", 0.28, -0.42, 0.25, 1.15, 0.02), *who("m:out-0.12", "paul", -0.40, -0.10, 0.75, kneel=0.70, lean=-0.18, armL=(-1.05, 0.10), armR=(-0.7, 0.2), head=(0.1, 0, 0)), *thing("m:out-0.12", "viper", 0.28, -0.46, 0.0, 1.0, 0.0, look=0.0, sad=0.0), ("m:out-0.05", "viper", dict(sad=1.0), 0.7), ("m:out+0.4", "paul", dict(lean=0.05, head=(0.05, 0, 0.1)), 0.2),
        ("m:bit-0.10", "viper", dict(look=1.0, sad=1.0, z=0.0), 0.04), ("m:bit-0.10", "paul", dict(kneel=0.0, lean=0.10, armL=(-1.85, 0.35), armR=(-1.0, 0.8), sad=0.4, head=(0, 0, 0.1), face=0.30), 0.18), *hop("m:bit+0.05", "paul", 2, 0.09, 0.12),
        # he must be a bad man!
        *place("b5-0.10", "camp", "isa", "isb", "paul", things=("viper", "nl")), *camp("b5-0.10"), ("b5-0.10", "nl", dict(vis=1.0, lit=0.45), 0.04), *who("b5-0.10", "paul", 0.05, 1.35, 0.0, armL=(-1.85, 0.45), head=(0, 0, -0.3)), *thing("b5-0.10", "viper", 0.0, 0.0, look=1.0, sad=0.6), *who("b5-0.10", "isa", -0.44, -0.30, PI2 - 0.75, armL=(-2.35, -0.10), sad=0.3), *who("b5-0.10", "isb", 0.44, -0.30, -PI2 + 0.75, arms=(-1.7, -0.35), sad=0.5), ("m:said+0.0", "isa", dict(head=(0, 0, 0.6)), 0.3), *nod("m:said+0.2", "isb", 5), ("m:sea-0.1", "isb", dict(armR=(-1.5, 0.6), armL=(-0.5, 0.2)), 0.3), *shake("m:sea+0.2", "isa", 4, 0.25, 0.14), ("m:sea+1.2", "isa", dict(armR=(-1.6, 0.6), armL=(-0.4, 0.2)), 0.3), *nod("m:sea+1.5", "isb", 5),
        # he shook it off
        *place("b6-0.10", "camp", "paul", things=("viper", "fire", "stk", "nl")), *camp("b6-0.10"), ("b6-0.10", "nl", dict(vis=1.0, lit=0.35), 0.04), *thing("b6-0.10", "fire", 0.62, -0.15, 0.0, 1.15, 0.03), *thing("b6-0.10", "stk", 0.62, -0.20, 0.2, 1.1, 0.02), *who("b6-0.10", "paul", -0.38, -0.20, 0.35, armL=(-1.85, 0.35), head=(0, 0, 0.1)), *thing("b6-0.10", "viper", 0.0, 0.0, look=1.0, sad=0.6), ("m:shook-0.25", "paul", dict(armL=(-2.6, 0.25)), 0.2), ("m:shook-0.02", "paul", dict(armL=(-0.9, 0.45)), 0.12), ("m:shook+0.06", "viper", dict(look=2.0, x=-0.66, y=-0.62, z=0.76), 0.02), ("m:shook+0.09", "viper", dict(x=0.36, y=-0.45, z=1.25), 0.24), ("m:shook+0.31", "viper", dict(x=0.62, y=-0.15, z=0.25, s=0.7), 0.26), ("m:shook+0.60", "viper", dict(vis=0.0), 0.02), ("m:shook+0.58", "fire", dict(s=1.6), 0.12), ("m:shook+0.75", "fire", dict(s=1.15), 0.4), ("m:shook+0.5", "paul", dict(armL=(-0.4, 0.2), head=(0.1, 0, 0.3)), 0.4),
        *place("m:watch-0.12", "camp", "isa", "isb", "isc", things=("nl",)), *camp("m:watch-0.12"), ("m:watch-0.12", "nl", dict(vis=1.0, lit=0.5), 0.04), *who("m:watch-0.12", "isa", -0.60, -0.35, 0.20, lean=-0.10, head=(0.05, 0, 0)), *who("m:watch-0.12", "isb", 0.0, -0.25, 0.0, lean=-0.10, head=(0.05, 0, 0)), *who("m:watch-0.12", "isc", 0.60, -0.35, -0.20, lean=-0.10, head=(0.05, 0, 0)), ("m:watch+0.1", "isa", dict(y=-0.62, lean=-0.22), 1.2), ("m:watch+0.2", "isb", dict(y=-0.52, lean=-0.22), 1.2), ("m:watch+0.1", "isc", dict(y=-0.62, lean=-0.22), 1.2),
        *place("m:wait-0.12", "camp", "paul", "isa", "isb", things=("nl", "fire", "stk")), *camp("m:wait-0.12"), ("m:wait-0.12", "nl", dict(vis=1.0, lit=0.45), 0.04), *thing("m:wait-0.12", "fire", 0.0, 0.75, 0.0, 1.0, 0.03), *thing("m:wait-0.12", "stk", 0.0, 0.70, 0.2, 1.0, 0.02), *who("m:wait-0.12", "paul", 0.0, -0.20, 0.0), *who("m:wait-0.12", "isa", -0.80, -0.35, PI2 - 0.30, lean=-0.20), *who("m:wait-0.12", "isb", 0.80, -0.35, -PI2 + 0.30, lean=-0.20), ("m:wait+0.5", "paul", dict(head=(0, 0, -0.7)), 0.3), ("m:wait+1.2", "paul", dict(head=(0, 0, 0.7)), 0.3), ("m:noth+0.3", "paul", dict(head=(0, 0, 0)), 0.3), ("m:noth+0.9", "isa", dict(lean=0.0, head=(0, 0.25, 0)), 0.3), ("m:noth+1.0", "isb", dict(lean=0.0, head=(0, -0.25, 0)), 0.3), ("m:fine-0.05", "paul", dict(arms=(-1.2, 0.85), joy=1.0, head=(0, 0.15, 0)), 0.25), *hop("m:fine+0.1", "paul", 2, 0.06, 0.13),
        # who was out in the rain, picking up sticks?
        *place("b7-0.10", "camp", "paul", things=("rain", "nl", "stk", "stk2")), *camp("b7-0.10"), *storm("b7-0.10", 1.0), *thing("b7-0.10", "stk", 0.26, -0.53, 0.95, 1.0, 0.02), *thing("b7-0.10", "stk2", -0.85, 0.35, -0.5, 1.0, 0.02), *who("b7-0.10", "paul", -0.60, -0.35, PI2 - 0.45, head=(0.2, 0, 0)), ("b7+0.1", "paul", dict(x=-0.12), 1.3), ("m:picking-0.35", "paul", dict(kneel=0.85, lean=-0.35, armL=(-0.75, 0.0), armR=(-0.75, 0.0), head=(0.1, 0, 0)), 0.4), ("m:picking+0.15", "stk", dict(hold="paul.robe", x=0.0, y=-0.46, z=0.022, rz=-0.17, s=1.087), 0.001), ("m:picking+0.16", "stk", dict(y=-0.43, z=0.42, rz=0.0, s=1.05), 0.28), ("m:picking+0.16", "paul", dict(arms=(-1.35, -0.05)), 0.28), ("m:picking+0.48", "stk", dict(y=-0.36, z=0.80), 0.5), ("m:picking+0.48", "paul", dict(kneel=0.0, lean=0.0, head=(0, 0, 0)), 0.5), ("m:picking+1.1", "paul", dict(face=0.25), 0.4),
        *place("m:pris-0.12", "camp", "paul", things=("rain", "nl", "stk", "chain")), *camp("m:pris-0.12"), *storm("m:pris-0.12", 1.0), *who("m:pris-0.12", "paul", 0.0, -0.30, 0.10, arms=(-1.35, -0.05), joy=0.7), *thing("m:pris-0.12", "stk", 0.0, -0.36, 0.0, 1.05, 0.80, hold="paul.robe"), *held("m:pris-0.12", "chain", "paul.L", 0.03, 0.02, -0.02, 0.75), ("m:pris+0.3", "paul", dict(head=(0, 0.15, 0)), 0.3),
        # who in your family goes out to get the sticks?
        *place("b8-0.10", "camp", "pip", things=("fire", "stk", "stk2")), *camp("b8-0.10"), *thing("b8-0.10", "fire", 0.55, -0.05, 0.0, 1.0, 0.03), *thing("b8-0.10", "stk", 0.55, -0.10, 0.2, 1.0, 0.02), *thing("b8-0.10", "stk2", -0.62, -0.55, -0.4, 1.0, 0.02), *pip("b8-0.10", -0.10, -0.35, PI2 - 0.5, s=0.72), ("m:always-0.5", "pip", dict(face=0.10, look=0.2), 0.45), *hop("m:always+0.5", "pip", 2, 0.06, 0.13),
    ],
    shots=[
        ("m:snake-0.12", (0.05, 0.4, 0.86), -90, 7, 5.2, 45, 0.10),
        ("b1-0.10", (0.12, -0.1, 0.92), -90, 4, 3.5, 45, 0.08),
        ("m:storm-0.60", (0.42, SY, 0.72), -90, 8, 2.6, 45, 0.05),
        ("m:gave-0.12", (0.0, 0.3, 0.86), -90, 8, 5.8, 45, 0.12),
        ("b2-0.10", (0.05, SY, 0.70), -90, 7, 3.1, 45, 0.06),
        ("m:lose-0.12", (0.40, SY, 0.76), -90, 5, 2.5, 45, 0.06),
        ("m:not-0.12", (0.05, 0.3, 0.88), -90, 7, 5.0, 45, 0.06),
        ("b3-0.10", (0.10, SY, 0.72), -90, 6, 3.0, 45, 0.06),
        ("m:swam-0.12", (0.05, 0.2, 0.82), -90, 8, 5.8, 45, 0.10),
        ("m:every-0.12", (0.08, 0.0, 0.52), -90, 8, 4.6, 45, 0.08),
        ("b4-0.10", (0.0, 0.2, 0.90), -90, 7, 5.4, 45, 0.10),
        ("m:fire-0.12", (0.0, -0.1, 0.78), -90, 5, 4.2, 45, 0.06),
        ("m:sticks-0.12", (0.0, -0.1, 0.74), -90, 7, 5.0, 45, 0.08),
        ("m:out-0.12", (-0.05, -0.1, 0.76), -90, 6, 5.0, 45, 0.06),
        ("m:bit-0.12", (0.02, -0.2, 0.52), -90, 9, 3.4, 45, 0.08),
        ("b5-0.10", (-0.05, -0.1, 0.90), -90, 4, 3.6, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.96), -90, 5, 4.3, 45, 0.08),
        ("m:watch-0.12", (0.10, -0.1, 0.80), -90, 5, 4.6, 45, 0.05),
        ("m:wait-0.12", (0.0, -0.3, 0.98), -90, 2, 4.0, 45, 0.14),
        ("b7-0.10", (0.0, -0.1, 0.80), -90, 5, 5.0, 45, 0.08),
        ("m:pris-0.12", (0.0, -0.1, 0.74), -90, 7, 4.6, 45, 0.08),
        ("b8-0.10", (0.0, -0.2, 0.90), -90, 3, 3.2, 45, 0.06),
        (None, (0.06, -0.2, 0.52), -90, 9, 3.8, 45, 0.08),
    ],
    sfx=[("0.3", "splash.wav", 0.05), ("m:snake+0.1", "boing.wav", 0.08), ("b1+0.0", "rain_long.wav", 0.05), ("m:storm+0.0", "wind_mighty.wav", 0.10), ("m:cheer-0.05", "sparkle.wav", 0.07), ("m:broke-0.05", "wall_fall.wav", 0.12), ("m:broke+0.1", "splash.wav", 0.12), ("m:beach-0.2", "crowd_shout.wav", 0.09), ("m:rain-0.8", "rain_short.wav", 0.07), ("m:fire+0.5", "fire_roar.wav", 0.06), ("m:bit-0.1", "boing.wav", 0.10), ("m:shook-0.05", "slide-down.wav", 0.07), ("m:shook+0.55", "fire_roar.wav", 0.09), ("m:fine-0.05", "sparkle.wav", 0.09), ("b7+0.0", "rain_short.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
