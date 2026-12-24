"""Little Lamb Stories EP36: the coin in the fish's mouth (Matthew 17:24-27). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
HX, HY = -1.35, 0.55                         # the friends' house, open at the front; its doorway is in the right wall (x = 0.05)
DX, DY = 0.045, 0.745                        # the hinge of its door
SHUT, OPEN = -PI2, -PI2 - 1.45
SHORE = (-0.78, -0.42)                       # where Peter stands at the lake
CORK = (0.50, 0.06)
NOSE = 0.205                                 # from the middle of the fish to its mouth
SETS = dict(home=("house", "door", "rug", "bowl", "loaves"), lake=("lake", "reeds", "reeds2", "rocks"), hall=("hall", "throne"), boat=("lake", "boat", "reeds", "reeds2"))
WHO = ("jesus", "peter", "t1", "t2", "king", "prince", "pip")


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.96, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0), ch), 0.04)]


def place(t, on, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[on]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | {"tray", "roll", "box", "heap", "coin", "fish", "cork", "ring", "splash", "glow"}]
    return q + [(t, n, dict(s=0.0), 0.04) for n in WHO if n not in people] + [(t, "fish", dict(hold=None, look=0.0, rx=0.0, ry=0.0, rz=0.0), 0.04), (t, "coin", dict(hold=None), 0.04), (t, "door", dict(rz=SHUT), 0.04)]


def shake(t, n, k=5, w=0.16, dt=0.13, head=(0.0, 0, 0)):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(head[0], 0, w * (-1) ** i) if i < k - 1 else head), dt) for i in range(k)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=h if i % 2 == 0 else 0.0), dt) for i in range(2 * k)]


def tap(t, n, k=6, dt=0.17):
    """An impatient little rock from foot to foot."""
    return [(f"{t}+{dt * i:.2f}", n, dict(ry=0.0, head=(0.04 if i % 2 else -0.05, 0, 0)), dt) for i in range(k)]


def held(t, by="peter", x=0.0, y=-0.44, z=0.62, face=-0.75, s=1.0, **ch):
    """The fish in somebody's hands, its nose towards us."""
    return [(t, "fish", dict(dict(vis=1.0, hold=by + ".robe", x=x, y=y, z=z, face=face, s=s), **ch), 0.04)]


def nose(x=0.0, y=-0.44, z=0.62, face=-0.75, out=0.0, s=1.0):
    r = (NOSE + out) * s
    return dict(x=x + r * math.cos(face), y=y + r * math.sin(face), z=z - 0.014 * s)


def machinery(st, t):
    """The fish's mouth (its `look`), and the line from Peter's hand to the cork, or to the fish."""
    P, T, bpy, V = st.P, st.T, stage.bpy, stage.Vector
    if not hasattr(st, "lips"):
        st.lips = {n: [o for o in st.family(st.A[n]["root"]) if "_lips" in o.name or "_gape" in o.name] for n in ("fish", "fish2")}
        cu = bpy.data.curves.new("fishline", "CURVE")
        cu.dimensions, cu.bevel_depth = "3D", 0.0055
        cu.splines.new("POLY").points.add(23)
        cu.materials.append(stage.W.M("linem", (0.95, 0.92, 0.84), rough=0.6))
        st.line = bpy.data.objects.new("fishline", cu)
        bpy.context.collection.objects.link(st.line)
    for n, o in st.lips.items():
        P.fish_mouth(o, st.state[n]["look"])
    a, b, z = T("m:threw-0.05"), T("m:one-0.02"), T("m:opened-0.55")
    on = a <= t < z
    st.line.hide_render = st.line.hide_viewport = not on
    if on:
        p = st.A["peter"]["hands"]["L"].matrix_world.to_translation()
        if t < b:
            c = st.state["cork"]
            q, slack = V((c["x"], c["y"], c["z"] + 0.03)), 0.16 if t < T("m:tug") else 0.01
        else:
            q, slack = st.A["fish"]["root"].matrix_world @ V((NOSE, 0, 0.02)), 0.03
        for i, pt in enumerate(st.line.data.splines[0].points):
            k = i / 23
            w = p.lerp(q, k) - V((0, 0, slack * 4 * k * (1 - k)))
            pt.co = (*w, 1)


EP = dict(
    slug="taxfish", title="HE PAID WITH A FISH", ref="Matthew 17:24-27",
    verse=['“That take, and give unto them', 'for me and thee.”'],
    verse_ref="MATTHEW 17:27 (KJV)",
    vo=dict(
        text=("Jesus once paid his taxes... with a fish.\n"
              "One day, the tax collectors stopped Peter at the door. \"Doesn't your teacher pay the temple tax?\"\n"
              "\"Of course he does!\" said Peter. And he hurried inside.\n"
              "But before he could say one word... Jesus already knew.\n"
              "\"Peter, do kings collect taxes from their own children?\" \"No,\" said Peter. \"Then the children are free.\"\n"
              "\"But let's not upset them. Go down to the lake, and throw in a line. Take the first fish you catch. Open its mouth... and you'll find a coin.\"\n"
              "Now, Peter had been a fisherman all his life. He had seen a lot of fish. But never one with money.\n"
              "He went anyway. He threw in one line... and he waited.\n"
              "Then, a tug! One fish. Peter opened its mouth...\n"
              "And there it was. One silver coin. Exactly enough for two.\n"
              "\"Pay them,\" Jesus had said. \"For me... and for you.\"\n"
              "So what are you worried about today... that he already knows?"),
        beats=['Jesus once', 'One day', '"Of course', 'But before', '"Peter, do', '"But let\'s', 'Now, Peter', 'He went', 'Then, a tug', 'And there', '"Pay them', 'So what'],
        marks={'taxes': 'his taxes', 'fish': 'with a fish', 'stopped': 'stopped', 'doesnt': "Doesn't", 'tax': 'temple tax', 'course': 'Of course', 'hurried': 'hurried', 'before': 'before', 'word': 'one word', 'knew': 'already knew', 'kings': 'do kings', 'children': 'own children', 'no': 'No', 'free': 'the children are free', 'upset': 'upset', 'go': 'Go down', 'throw': 'throw in', 'take': 'Take the', 'first': 'first fish', 'open': 'Open its', 'coin': 'find a coin', 'fisherman': 'a fisherman', 'seen': 'He had seen', 'lot': 'a lot', 'never': 'But never', 'money': 'with money', 'went': 'He went', 'threw': 'He threw', 'waited': 'he waited', 'tug': 'a tug', 'one': 'One fish', 'opened': 'opened its', 'was': 'And there', 'silver': 'One silver', 'exactly': 'Exactly', 'two': 'for two', 'pay': 'Pay them', 'me': 'For me', 'you': 'for you', 'worried': 'worried', 'knows': 'already knows'},
        hold=3.6),
    music=dict(sad="b1", resolve="m:was"),
    endcard_at="b11-0.1",
    each=machinery, push=False, hands=False,
    labels=[("m:coin+0.25", "b6-0.1", "A... WHAT?"), ("m:exactly-0.05", "b10-0.12", "JESUS + PETER")],
    clip_ok=[("fish", "*"), ("coin", "*"), ("box", "t2"), ("roll", "t1"), ("tray", "t1"), ("cork", "*"), ("ring", "*"), ("splash", "*"), ("glow", "*"), ("heap", "peter"), ("fish2", "*"), ("jesus", "rug")],
    near={("king", "prince"): 0.40, ("jesus", "peter"): 0.44},
    set=dict(road=False, hills=8, stones=8, trees=[(-3.7, 2.4, 1.0), (3.7, 2.2, 0.9), (2.4, 3.0, 0.8)], sun=(2.6, 4.4, 3.3), clouds=[(1.3, 4.1, 4.9, 0.8), (-1.6, 4.1, 5.2, 0.8)], clear=[(-3.0, 4.0, -1.3, 2.4)]),
    cast=dict(
        jesus=dict(preset="jesus"), peter=dict(preset="man3", hair=(0.20, 0.13, 0.08), brows=True), t1=dict(preset="man1", robe=(0.25, 0.36, 0.42), cloth=(0.90, 0.82, 0.62), sash=(0.80, 0.56, 0.22), brows=True, s=0.0),
        t2=dict(preset="man2", robe=(0.52, 0.28, 0.24), cloth=(0.84, 0.76, 0.60), beard=True, sash=(0.80, 0.56, 0.22), s=0.0), king=dict(preset="king", s=0.0), prince=dict(preset="boy", robe=(0.80, 0.56, 0.24), s=0.0), pip=dict(kind="pip", x=-1.35, y=-0.62, face=0.3, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", x=HX, y=HY, args=dict(w=2.9, d=2.15, h=1.78, hole=False, jamb=0.50)), door=dict(kind="doorleaf", x=DX, y=DY, rz=SHUT, args=dict(w=0.76, h=1.56)),
        rug=dict(kind="mat", x=HX - 0.30, y=0.45, rz=PI2, z=0.02), bowl=dict(kind="vessel", x=HX - 0.42, y=0.02, z=0.045, args=dict(shape="bowl", h=0.13, col=(0.52, 0.52, 0.34))), loaves=dict(kind="loaves", x=HX - 0.02, y=0.0, z=0.09),
        lake=dict(kind="lake", x=0.9, y=0.78, args=dict(rx=2.9, ry=1.25)), reeds=dict(kind="reeds", x=-1.75, y=1.35), reeds2=dict(kind="reeds", x=1.75, y=1.75, s=1.1), rocks=dict(kind="rocks", x=1.75, y=-0.95, args=dict(r=0.40, count=4)),
        boat=dict(kind="boat", x=0.35, y=0.72, vis=0.0, args=dict(length=1.10, width=0.42)), hall=dict(kind="hall", x=0.0, y=0.95, vis=0.0), throne=dict(kind="throne", x=-0.38, y=1.25, vis=0.0),
        crown=dict(kind="crown", hold="king.robe", x=0.0, y=0.03, z=1.185), circlet=dict(kind="circlet", hold="prince.robe", x=0.0, y=0.02, z=0.895),
        fish=dict(kind="tilapia", vis=0.0), fish2=dict(kind="tilapia", vis=0.0, args=dict(col=(0.52, 0.62, 0.52), dark=(0.33, 0.40, 0.33))), heap=dict(kind="fishheap", vis=0.0), coin=dict(kind="stater", vis=0.0),
        cork=dict(kind="cork", vis=0.0), ring=dict(kind="ripple", vis=0.0), splash=dict(kind="splash", vis=0.0), box=dict(kind="taxbox", vis=0.0), roll=dict(kind="billroll", vis=0.0), tray=dict(kind="bill", vis=0.0),
        glow=dict(kind="glow", vis=0.0, s=0.3, args=dict(power=9.0, r=0.16, count=26, size=0.2)), fill=dict(kind="glow", x=0.9, y=-2.4, z=1.9, args=dict(power=26.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: a fish jumps into Peter's arms, and there is money in it
        *place("0", "lake", "jesus", "peter", things=("fish", "coin")), *who("0", "peter", *SHORE, face=0.30, arms=(-1.0, 0.30), head=(-0.15, 0, 0.3)), *who("0", "jesus", -1.47, -0.28, 0.35, armR=(-1.35, 0.25), joy=0.8, head=(0, 0, 0.2)),
        ("0", "fish", dict(x=0.32, y=0.02, z=-0.30, face=PI, ry=0.9, vis=1.0), 0.04), ("0.25", "fish", dict(z=1.50), 0.52), ("0.25", "fish", dict(x=-0.62, y=-0.80), 1.05), ("0.45", "fish", dict(ry=-0.6), 0.75), ("0.77", "fish", dict(z=0.66), 0.50),
        ("0.22", "splash", dict(vis=1.0, x=0.30, y=0.04, z=0.0, s=0.4), 0.04), ("0.24", "splash", dict(s=0.95), 0.22), ("0.48", "splash", dict(s=0.0), 0.35),
        *held("1.30"), ("1.30", "peter", dict(arms=(-1.10, 0.16), head=(0.25, 0, 0)), 0.04), ("1.30", "peter", dict(z=0.0), 0.04), ("1.34", "peter", dict(lean=0.16), 0.12), ("1.5", "peter", dict(lean=0.0), 0.3), ("m:fish-0.65", "coin", dict(vis=0.0), 0.04),
        ("m:fish-0.32", "fish", dict(look=1.0), 0.22), ("m:fish-0.12", "coin", dict(vis=1.0, hold="peter.robe", s=0.72, **nose(out=-0.012)), 0.04), ("m:fish-0.08", "coin", dict(s=1.0, **nose(out=0.055)), 0.30), ("m:fish+0.05", "peter", dict(joy=1.0, head=(0.12, 0, 0.1)), 0.3),
        # the collectors at the door
        *place("b1-0.08", "home", "peter", "t1", "t2", things=("box", "roll")), *who("b1-0.08", "peter", 1.05, -0.34, -PI2, arms="down"), ("b1-0.04", "peter", dict(x=0.60, y=-0.16), 1.1), *who("b1-0.08", "t1", 2.05, -0.30, -PI2, armL=(-1.0, 0.0)), *who("b1-0.08", "t2", 2.85, 0.08, -PI2, arms=(-1.02, -0.02)),
        ("b1+0.55", "t1", dict(x=1.32, y=-0.30), 1.05), ("b1+0.65", "t2", dict(x=1.98, y=0.12), 1.15), ("b1-0.08", "box", dict(vis=1.0, hold="t2.robe", x=0.0, y=-0.44, z=0.50), 0.04), ("b1-0.08", "roll", dict(vis=1.0, hold="t1.R", x=0.0, y=0.0, z=0.02), 0.04), ("m:stopped-0.05", "t1", dict(armL=(-1.45, 0.10)), 0.3),
        ("m:stopped+0.15", "peter", dict(face=PI2 - 0.45, head=(0, 0, 0)), 0.45), ("m:doesnt-0.1", "t1", dict(face=-PI2 + 0.30, head=(0.05, 0.12, 0)), 0.4), ("m:tax-0.15", "t2", dict(arms=(-1.30, -0.04)), 0.35), ("m:tax-0.15", "box", dict(z=0.66, y=-0.48), 0.35), ("m:tax+0.4", "t1", dict(armL=(-1.2, 0.5)), 0.35),
        # of course he does!
        ("m:course-0.10", "peter", dict(proud=1.0, joy=1.0, arms=(-0.55, 0.75), face=0.20), 0.25), *nod("m:course+0.15", "peter", 8), ("m:course-0.10", "t1", dict(armL="down", face=-PI2), 0.3), ("m:course+1.45", "peter", dict(joy=0.0, proud=0.0, sad=1.0, head=(0.0, 0, 0), arms=(-0.2, 0.25)), 0.35), ("m:course+1.75", "peter", dict(head=(0, 0, -0.55)), 0.25), ("m:course+2.1", "peter", dict(head=(0, 0, 0.0)), 0.25),
        ("m:hurried-0.40", "door", dict(rz=OPEN), 0.35), ("m:hurried-0.20", "peter", dict(face=-PI2, lean=-0.18, x=-0.02, y=0.30), 0.45), ("m:hurried+0.25", "peter", dict(x=-1.05, y=0.08), 0.55), ("m:hurried+0.75", "door", dict(rz=SHUT), 0.22), ("m:hurried+1.0", "t1", dict(head=(0, 0, 0.5)), 0.3), ("m:hurried+1.1", "t2", dict(head=(0, 0, -0.4)), 0.3),
        # before he could say one word
        *place("b3-0.10", "home", "peter", "jesus"), *who("b3-0.10", "jesus", HX - 0.42, 0.52, 0.55, kneel=0.75, arms=(-0.7, 0.05), joy=0.6), *who("b3-0.10", "peter", -0.55, 0.40, -PI2, lean=-0.15, arms=(-0.4, 0.5), sad=0.7), ("b3-0.06", "peter", dict(x=-0.92, y=0.24, lean=0.0), 0.6), ("m:word-0.45", "peter", dict(armL=(-2.35, 0.15), armR=(-0.3, 0.2), head=(-0.18, 0, 0)), 0.35),
        ("m:knew-0.95", "jesus", dict(armR=(-1.65, 0.15), head=(-0.10, 0, 0.35)), 0.35), ("m:knew-0.1", "peter", dict(armL=(-1.2, 0.15), head=(0.10, 0.10, 0)), 0.5), ("m:knew+0.6", "peter", dict(armL="down"), 0.4), ("m:knew+0.4", "jesus", dict(joy=1.0), 0.4),
        # whose children pay a king's taxes?
        ("b4+0.1", "jesus", dict(armR=(-1.0, 0.35), head=(-0.05, 0.10, 0.35)), 0.4), ("b4+0.4", "peter", dict(sad=0.2, head=(0.18, 0, 0)), 0.4),
        *place("m:kings-0.12", "hall", "king", "prince", "t2", things=("box",)), *who("m:kings-0.12", "king", -0.38, 0.72, 0.35, armL="hips", armR=(-0.6, 0.3), proud=0.6), *who("m:kings-0.12", "prince", 0.10, 0.12, PI2 - 0.55, s=1.0, arms="down"), *who("m:kings-0.12", "t2", 0.98, -0.18, -PI2 - 0.10, arms=(-1.02, -0.02)), ("m:kings-0.08", "t2", dict(x=0.82, y=-0.06, lean=-0.22), 0.7),
        ("m:kings-0.12", "box", dict(vis=1.0, hold="t2.robe", x=0.0, y=-0.46, z=0.44), 0.04), ("m:kings+0.85", "prince", dict(arms=(-0.85, 1.05), head=(-0.15, 0, 0.55)), 0.35), ("m:children-0.05", "king", dict(armR=(-1.75, 0.10), head=(0.05, 0, 0.35), proud=0.2), 0.3), *[(f"m:children+{0.28 + 0.16 * i:.2f}", "king", dict(armR=(-1.75, 0.38 if i % 2 == 0 else -0.10)), 0.16) for i in range(6)],
        ("m:children+0.5", "t2", dict(lean=0.0, x=0.92, y=-0.14, sad=0.6), 0.5),
        *place("m:no-0.12", "home", "peter", "jesus"), *who("m:no-0.12", "jesus", HX - 0.42, 0.52, 0.55, kneel=0.75, armR=(-0.7, 0.2), joy=0.7, head=(-0.05, 0, 0.35)), *who("m:no-0.12", "peter", -0.92, 0.24, -PI2 + 0.35, arms="down", sad=0.0), *shake("m:no-0.02", "peter", 6, 0.32, 0.13), ("m:no+1.0", "peter", dict(armL=(-1.0, 0.1), head=(0.1, 0, 0)), 0.5),
        *place("m:free-0.45", "hall", "king", "prince", "t2", things=()), *who("m:free-0.45", "king", -0.38, 0.72, 0.30, arms=(-0.9, 0.55), joy=1.0), *who("m:free-0.45", "prince", 0.26, 0.10, 0.10, s=1.0, arms=(-2.6, 0.45), joy=1.0), *hop("m:free-0.40", "prince", 6, 0.14, 0.15), *who("m:free-0.45", "t2", 0.98, -0.28, PI2 - 0.2, sad=0.5), ("m:free-0.2", "t2", dict(x=2.3, y=-0.48), 2.4),
        # they are still outside
        *place("m:upset-1.05", "home", "t1", "t2", things=("box", "roll")), *who("m:upset-1.05", "t1", 0.72, -0.16, -PI2 + 0.55, armL="hips", armR=(-0.9, 0.1)), *who("m:upset-1.05", "t2", 1.62, 0.16, -PI2 + 0.45, arms=(-1.02, -0.02)), ("m:upset-1.05", "box", dict(vis=1.0, hold="t2.robe", x=0.0, y=-0.44, z=0.50), 0.04), ("m:upset-1.05", "roll", dict(vis=1.0, hold="t1.R", x=0.0, y=0.0, z=0.02), 0.04), *tap("m:upset-0.95", "t1", 14, 0.15),
        ("m:upset-0.2", "t2", dict(head=(-0.15, 0, -0.45)), 0.35), ("m:upset+0.55", "t2", dict(head=(0.10, 0, 0.35)), 0.35),
        # go down to the lake
        *place("m:go-0.22", "home", "peter", "jesus"), *who("m:go-0.22", "jesus", HX - 0.36, 0.40, PI2 - 0.55, armR=(-1.4, 0.35), joy=0.7), *who("m:go-0.22", "peter", -0.84, 0.18, -PI2 + 0.55, arms="down"), ("m:go+0.3", "jesus", dict(armR=(-1.45, 0.75)), 0.4), ("m:throw-0.1", "jesus", dict(armR=(-2.3, 0.30)), 0.3), ("m:throw+0.25", "jesus", dict(armR=(-1.05, 0.15)), 0.22), *nod("m:throw+0.55", "peter", 6, 0.22, 0.13),
        ("m:take-0.05", "jesus", dict(arms=(-1.05, 0.30)), 0.3), ("m:first+0.1", "jesus", dict(arms=(-1.05, 0.05)), 0.3), ("m:take+0.2", "peter", dict(arms=(-1.05, 0.30)), 0.35), *nod("m:first+0.35", "peter", 6, 0.22, 0.13),
        ("m:open-0.1", "jesus", dict(armR=(-1.65, -0.05), armL=(-0.75, -0.05)), 0.45), ("m:open+0.35", "peter", dict(armL=(-1.65, -0.05), armR=(-0.75, -0.05), head=(0.12, 0, 0)), 0.45), ("m:open+1.2", "jesus", dict(head=(-0.05, 0, 0.2), joy=1.0), 0.4),
        ("m:coin-0.10", "peter", dict(head=(0, 0, 0)), 0.2), ("m:coin+0.30", "peter", dict(head=(0.0, 0.32, 0.0)), 0.7), ("m:coin+1.35", "peter", dict(head=(0.0, -0.26, 0.0), arms=(-0.45, 0.35)), 0.5),
        # a fisherman all his life
        *place("b6-0.08", "boat", "peter"), *who("b6-0.08", "peter", 0.42, 0.72, 0.10, z=0.085, kneel=0.0, armR="hips", armL=(-0.4, 0.45), proud=1.0, joy=0.6), ("b6-0.08", "boat", dict(vis=1.0), 0.04), *[(f"b6+{0.85 * i - 0.04:.2f}", "boat", dict(rx=0.05 if i % 2 == 0 else -0.05, z=0.02 if i % 2 == 0 else -0.02), 0.85) for i in range(6)], *[(f"b6+{0.85 * i - 0.04:.2f}", "peter", dict(z=0.105 if i % 2 == 0 else 0.065), 0.85) for i in range(5)],
        ("b6-0.08", "fish2", dict(vis=1.0, x=1.55, y=0.10, z=-0.35, face=PI, ry=1.0, look=0.3), 0.04), ("b6+0.6", "fish2", dict(z=0.85), 0.42), ("b6+0.6", "fish2", dict(x=0.75, ry=-1.0), 0.92), ("b6+1.02", "fish2", dict(z=-0.40), 0.48), ("b6+1.0", "peter", dict(head=(0.05, 0, 0.6)), 0.3), ("b6+1.9", "peter", dict(head=(0, 0, 0)), 0.4),
        *place("m:seen-0.12", "lake", "peter", things=("heap",)), ("m:seen-0.12", "fish2", dict(vis=0.0), 0.04), *who("m:seen-0.12", "peter", -0.75, -0.18, 0.05, kneel=0.35, arms=(-0.6, 0.65), head=(0.15, 0, 0)), ("m:seen-0.12", "heap", dict(vis=1.0, x=-0.72, y=-0.86, s=0.2), 0.04), ("m:seen-0.08", "heap", dict(s=1.08), 0.35), ("m:seen+0.3", "heap", dict(s=1.0), 0.2), ("m:lot-0.1", "peter", dict(head=(-0.05, 0, 0.0), arms=(-0.5, 0.95), proud=0.6), 0.4),
        ("m:never-0.10", "fish2", dict(vis=1.0, hold="peter.robe", x=0.0, y=-0.44, z=0.74, face=-0.75, look=0.0, rx=0.0, ry=0.0), 0.04), ("m:never-0.10", "heap", dict(y=-1.06, s=0.86), 0.04), ("m:never-0.10", "peter", dict(kneel=0.0, arms=(-1.10, 0.16), head=(0.25, 0, 0.0), proud=0.0, y=-0.25), 0.04), ("m:never+0.12", "fish2", dict(look=1.0), 0.25), ("m:never+0.35", "peter", dict(head=(0.42, 0, 0.25), lean=-0.16), 0.4), ("m:money+0.1", "peter", dict(lean=0.0, head=(0.05, 0, 0)), 0.35), *shake("m:money+0.45", "peter", 5, 0.25, 0.13), ("m:money+0.6", "fish2", dict(look=0.15), 0.3),
        # one line, and he waited
        *place("b7-0.10", "lake", "peter", "pip"), ("b7-0.10", "fish2", dict(vis=0.0, hold=None), 0.04), *who("b7-0.10", "peter", -1.22, -0.38, PI2, arms="down"), ("b7-0.06", "peter", dict(x=SHORE[0], y=SHORE[1], face=PI2 + 0.25), 1.35), ("b7-0.10", "pip", dict(s=0.62, x=-1.50, y=-0.94, face=PI2 + 0.1, look=0.2), 0.04), ("m:threw-0.45", "peter", dict(armL=(-2.7, 0.1), lean=0.14), 0.30), ("m:threw-0.05", "peter", dict(armL=(-1.20, 0.05), lean=-0.06), 0.25),
        ("m:threw-0.06", "cork", dict(vis=1.0, x=-0.70, y=-0.30, z=1.45), 0.04), ("m:threw-0.02", "cork", dict(x=CORK[0], y=CORK[1]), 0.62), ("m:threw-0.02", "cork", dict(z=1.65), 0.22), ("m:threw+0.20", "cork", dict(z=0.02), 0.40), ("m:threw+0.60", "ring", dict(vis=1.0, x=CORK[0], y=CORK[1], z=0.025, s=0.2), 0.04), ("m:threw+0.62", "ring", dict(s=1.3), 0.7), ("m:threw+1.35", "ring", dict(s=0.0), 0.3), ("m:threw+0.9", "peter", dict(lean=0.0, armL=(-1.0, 0.05)), 0.5),
        *[(f"m:threw+{0.7 + 0.42 * i:.2f}", "cork", dict(z=0.045 if i % 2 == 0 else 0.015), 0.42) for i in range(10)], ("m:waited+0.15", "peter", dict(head=(0.10, 0, 0.0)), 0.5), ("m:waited+0.2", "pip", dict(look=-0.3), 0.5), ("m:waited+0.9", "peter", dict(head=(0.05, 0.0, -0.5)), 0.4), ("m:waited+0.9", "pip", dict(face=PI2 + 0.7, look=0.4), 0.4), ("m:waited+1.6", "peter", dict(head=(0.10, 0.0, 0.0)), 0.3),
        # a tug
        ("m:tug-0.15", "cork", dict(z=-0.22), 0.10), ("m:tug-0.15", "ring", dict(vis=1.0, s=0.3), 0.04), ("m:tug-0.12", "ring", dict(s=1.5), 0.6), ("m:tug-0.05", "peter", dict(armL=(-1.55, 0.02), lean=-0.30, head=(-0.15, 0, 0)), 0.14), ("m:tug+0.25", "peter", dict(x=SHORE[0] + 0.12), 0.2), ("m:tug+0.45", "peter", dict(lean=0.32, arms=(-1.35, 0.0), x=SHORE[0] - 0.06), 0.35), ("m:tug+0.85", "peter", dict(lean=0.12), 0.25), ("m:tug+1.1", "peter", dict(lean=0.36), 0.25),
        *[(f"m:tug+{0.05 + 0.24 * i:.2f}", "ring", dict(x=CORK[0] + (0.12 if i % 2 else -0.10), s=1.2 if i % 2 else 0.8), 0.24) for i in range(5)], ("m:tug-0.05", "pip", dict(look=0.3), 0.2),
        ("m:one-0.12", "cork", dict(vis=0.0), 0.04), ("m:one-0.10", "ring", dict(vis=0.0), 0.04), ("m:one-0.06", "fish", dict(vis=1.0, hold=None, x=0.46, y=0.02, z=-0.30, face=PI, ry=0.9, look=0.35), 0.04), ("m:one-0.02", "fish", dict(z=1.42), 0.48), ("m:one-0.02", "fish", dict(x=-0.52, y=-0.72), 0.98), ("m:one+0.15", "fish", dict(ry=-0.5), 0.75), ("m:one+0.46", "fish", dict(z=0.66), 0.50), ("m:one-0.05", "splash", dict(vis=1.0, x=0.46, y=0.04, z=0.0, s=0.4), 0.04), ("m:one-0.02", "splash", dict(s=1.0), 0.22), ("m:one+0.24", "splash", dict(s=0.0), 0.35),
        ("m:one+0.35", "peter", dict(lean=0.10, face=0.45, arms=(-1.10, 0.20), head=(-0.15, 0, 0.3), y=-0.38), 0.35), *held("m:one+0.98"), ("m:one+0.98", "peter", dict(head=(0.22, 0, 0), face=0.30, arms=(-1.10, 0.16), joy=0.7, lean=0.0), 0.04), ("m:one+1.0", "peter", dict(lean=0.14), 0.12), ("m:one+1.2", "peter", dict(lean=0.0), 0.3), ("m:one+1.05", "pip", dict(face=PI2 + 0.75), 0.3),
        # he opened its mouth
        *held("m:opened-0.42", z=0.66), ("m:opened-0.42", "peter", dict(x=-0.72, y=-0.38, face=0.10, joy=0.0, head=(0.28, 0, 0.12)), 0.04), ("m:opened-0.42", "pip", dict(s=0.0), 0.04), ("m:opened+0.25", "fish", dict(look=0.35), 0.5), ("m:opened+0.95", "fish", dict(look=1.0), 0.75), ("m:opened+0.6", "peter", dict(head=(0.40, 0, 0.22), lean=-0.14), 0.8),
        ("m:was-0.02", "coin", dict(vis=1.0, hold="peter.robe", s=0.80, **nose(z=0.66, out=-0.012)), 0.04), ("m:was+0.10", "coin", dict(s=1.0, **nose(z=0.66, out=0.050)), 0.55), ("m:was-0.05", "glow", dict(vis=1.0, x=-0.55, y=-0.98, z=0.66, s=0.02, lit=0.0), 0.04), ("m:was", "glow", dict(s=0.55, lit=0.5), 0.5), ("m:was+0.15", "peter", dict(lean=0.10, head=(0.05, 0, 0.1), joy=1.0), 0.25),
        # one silver coin
        *who("m:silver-0.30", "peter", -0.72, -0.38, 0.0, armR=(-1.62, -0.28), armL=(-0.80, 0.14), joy=1.0, head=(0.05, 0, 0.0)), *held("m:silver-0.30", x=-0.30, y=-0.36, z=0.52, face=PI + 0.35, look=0.5), ("m:silver-0.30", "coin", dict(hold="peter.robe", x=0.10, y=-0.50, z=0.93, s=1.35), 0.04), ("m:silver-0.30", "glow", dict(x=-0.62, y=-0.86, z=0.92, s=0.35, lit=0.25), 0.04), ("m:silver+0.2", "coin", dict(face=0.6), 0.5), ("m:silver+0.75", "coin", dict(face=-0.4), 0.6), ("m:silver+1.35", "coin", dict(face=0.0), 0.4),
        *who("m:exactly-0.12", "jesus", -1.28, -0.26, 0.30, s=0.0), ("m:exactly-0.05", "peter", dict(armR=(-0.95, -0.45), head=(0.15, 0, 0)), 0.3), ("m:exactly-0.05", "coin", dict(x=0.02, y=-0.40, z=0.66), 0.3), ("m:two-0.10", "peter", dict(armR=(-1.55, 0.30), head=(-0.05, 0, 0.1)), 0.3), ("m:two-0.10", "coin", dict(x=0.25, y=-0.47, z=0.90), 0.3), ("m:exactly-0.12", "glow", dict(vis=0.0), 0.04), *hop("m:two+0.15", "peter", 3, 0.08, 0.15),
        # pay them
        *place("b10-0.10", "home", "peter", "t1", "t2", "jesus", things=("box", "coin", "fish")), *who("b10-0.10", "t1", 1.48, 0.16, -PI2 + 0.75, arms="down"), *who("b10-0.10", "t2", 1.18, -0.42, -PI2 + 0.30, arms=(-1.02, -0.02)), ("b10-0.10", "box", dict(vis=1.0, hold="t2.robe", x=0.0, y=-0.44, z=0.50), 0.04), *who("b10-0.10", "peter", 0.36, -0.46, PI2 - 0.30, armR=(-1.45, 0.0), armL=(-0.75, 0.10), joy=0.8),
        *held("b10-0.10", x=-0.28, y=-0.34, z=0.48, face=PI + 0.55, look=0.3), ("b10-0.10", "coin", dict(vis=1.0, hold=None, x=0.745, y=-0.55, z=0.98, s=1.15), 0.04), ("m:pay+0.12", "coin", dict(z=0.70), 0.24), ("m:pay+0.36", "coin", dict(vis=0.0), 0.04), ("m:pay+0.40", "box", dict(z=0.47), 0.10), ("m:pay+0.52", "box", dict(z=0.50), 0.15), ("m:pay+0.35", "peter", dict(armR=(-0.6, 0.2)), 0.4), *who("b10-0.10", "jesus", -0.34, -0.30, PI2 - 0.45, s=0.0),
        ("m:pay+0.55", "t2", dict(head=(0.35, 0, 0)), 0.3), ("m:pay+0.55", "t1", dict(head=(0.25, 0, -0.3)), 0.3), ("m:pay+1.15", "t2", dict(head=(-0.05, 0, 0.0)), 0.3), ("m:pay+1.2", "t1", dict(head=(-0.05, 0, 0.0)), 0.3), ("m:pay+1.35", "fish", dict(look=1.0), 0.15), ("m:pay+1.45", "t2", dict(lean=0.22, x=1.28), 0.18), ("m:pay+1.45", "t1", dict(lean=0.22, x=1.60, arms=(-0.9, 0.8)), 0.18), ("m:pay+1.75", "fish", dict(look=0.2), 0.2),
        # for me, and for you
        *place("m:me-0.30", "home", "peter", "jesus", things=("fish",)), *[("m:me-0.30", n, dict(vis=0.0), 0.04) for n in ("bowl", "loaves", "rug")], *who("m:me-0.30", "jesus", -1.62, 0.02, PI2 - 0.75, armR=(-0.95, -0.42), joy=1.0), *who("m:me-0.30", "peter", -0.98, 0.0, -PI2 + 0.75, armR=(-0.80, 0.14), joy=0.4), *held("m:me-0.30", x=0.28, y=-0.36, z=0.50, face=-0.35, look=0.25), ("m:you-0.45", "jesus", dict(armR=(-0.2, 0.2), armL=(-1.42, -0.05)), 0.45), ("m:you-0.05", "peter", dict(joy=1.0, head=(-0.10, 0, 0.1)), 0.4),
        # what are you worried about?
        *place("b11-0.12", "lake", "jesus", "peter", "pip", things=("fish",)), *who("b11-0.12", "peter", -0.72, -0.40, PI2 - 0.45, arms=(-1.10, 0.16), joy=0.8, head=(0.15, 0, 0)), *who("b11-0.12", "jesus", -1.30, -0.28, PI2 - 0.75, joy=0.8, armL=(-0.9, 0.2)), *held("b11-0.12", face=-0.40, look=0.2), ("m:knows+0.50", "peter", dict(s=0.0), 0.04), ("m:knows+0.50", "jesus", dict(s=0.0), 0.04), ("b11-0.12", "pip", dict(s=0.66, x=-0.12, y=-1.06, face=PI2 + 0.75, look=0.1), 0.04),
        ("b11+0.55", "peter", dict(arms=(-0.75, 0.16), lean=0.05), 0.25), ("b11+0.85", "peter", dict(arms=(-1.9, 0.30), lean=-0.12), 0.22), ("b11+0.98", "fish", dict(hold=None, x=-0.28, y=-0.36, z=0.95, face=0.35, ry=-0.7), 0.04), ("b11+1.02", "fish", dict(x=0.66, y=0.02), 0.72), ("b11+1.02", "fish", dict(z=1.30), 0.26), ("b11+1.28", "fish", dict(z=-0.35, ry=1.0), 0.46), ("b11+1.5", "splash", dict(vis=1.0, x=0.64, y=0.02, z=0.0, s=0.4), 0.04), ("b11+1.54", "splash", dict(s=1.0), 0.22), ("b11+1.8", "splash", dict(s=0.0), 0.35),
        ("b11+1.5", "peter", dict(arms="down", lean=0.0, face=0.45, head=(0, 0, 0)), 0.5), ("b11+1.6", "peter", dict(wave=1.0, armR=(-2.4, 0.4)), 0.4), ("b11+3.2", "peter", dict(wave=0.0, armR="down"), 0.4), ("b11+1.9", "jesus", dict(face=0.45), 0.5), ("b11+1.6", "pip", dict(look=0.3), 0.4),
        # and Pip looks into it too
        ("m:knows+0.55", "ring", dict(vis=1.0, x=0.76, y=-0.22, z=0.03, s=0.2), 0.04), ("m:knows+0.6", "ring", dict(s=1.0), 0.5), ("m:knows+0.65", "fish", dict(vis=1.0, x=0.76, y=-0.24, z=-0.35, face=-PI2 - 0.55, ry=-0.55, look=0.0), 0.04), ("m:knows+0.7", "fish", dict(z=0.24), 0.35), ("m:knows+1.15", "fish", dict(look=1.0), 0.25), ("m:knows+0.55", "pip", dict(x=0.02, y=-0.96), 0.6), ("m:knows+1.35", "pip", dict(x=0.17, y=-0.88, look=-0.25), 0.4), ("m:knows+2.35", "fish", dict(look=0.0), 0.10), ("m:knows+2.37", "pip", dict(z=0.14, x=0.04, y=-0.98, look=0.5), 0.14), ("m:knows+2.53", "pip", dict(z=0.0), 0.14), ("m:knows+2.75", "fish", dict(z=-0.35), 0.35),
    ],
    shots=[
        ("m:fish-0.62", (-0.62, -0.2, 0.78), -90, 6, 4.8, 45, 0.10),
        ("b1-0.08", (-0.58, -0.86, 0.72), -84, 5, 1.85, 48, 0.10),
        ("m:doesnt-0.20", (1.22, -0.1, 0.80), -90, 5, 4.5, 45, 0.06),
        ("m:course-0.10", (1.62, -0.1, 0.92), -122, 4, 2.9, 47, 0.10),
        ("m:hurried-0.45", (0.64, -0.16, 0.98), -84, 3, 2.3, 48, 0.12),
        ("b3-0.10", (0.62, 0.0, 0.78), -90, 6, 4.3, 45, 0.04),
        ("m:kings-0.12", (-1.28, 0.3, 0.76), -90, 6, 3.6, 46, 0.10),
        ("m:no-0.12", (0.20, 0.3, 0.84), -90, 5, 4.2, 45, 0.06),
        ("m:free-0.45", (-0.98, 0.2, 0.96), -84, 3, 2.2, 48, 0.08),
        ("m:upset-1.05", (0.18, 0.3, 0.78), -90, 5, 3.9, 45, 0.06),
        ("m:go-0.22", (1.00, -0.1, 0.80), -90, 4, 3.6, 46, 0.06),
        ("m:take-0.10", (-1.26, 0.2, 0.80), -90, 5, 3.6, 46, 0.10),
        ("m:open-0.15", (-0.86, 0.15, 1.00), -106, 2, 2.0, 49, 0.10),
        ("m:coin-0.12", (-1.28, 0.2, 0.86), -90, 4, 2.9, 47, 0.08),
        ("b6-0.08", (-0.86, 0.18, 0.99), -70, 2, 1.75, 50, 0.14),
        ("m:seen-0.12", (0.55, 0.6, 0.76), -90, 7, 4.9, 45, 0.08),
        ("m:never-0.10", (-0.72, -0.4, 0.62), -90, 9, 3.7, 46, 0.08),
        ("b7-0.10", (-0.62, -0.62, 0.80), -84, 4, 1.95, 48, 0.12),
        ("m:waited-0.10", (-0.38, 0.0, 0.76), -90, 7, 4.9, 45, 0.08),
        ("m:tug-0.55", (-0.98, -0.5, 0.62), -78, 5, 3.3, 46, 0.10),
        ("m:one-0.12", (CORK[0], CORK[1], 0.10), -96, 15, 2.3, 47, 0.12),
        ("m:opened-0.42", (-0.44, -0.2, 0.80), -90, 6, 4.6, 45, 0.06),
        ("m:silver-0.30", (-0.56, -0.82, 0.74), -86, 4, 1.75, 50, 0.22),
        ("b10-0.10", (-0.70, -0.5, 0.86), -90, 4, 2.7, 47, 0.10),
        ("m:me-0.30", (0.84, -0.2, 0.74), -90, 7, 3.9, 45, 0.08),
        ("b11-0.12", (-1.30, 0.0, 0.84), -90, 4, 3.0, 47, 0.10),
        ("m:knows+0.50", (-0.42, -0.2, 0.86), -90, 7, 5.4, 45, 0.06),
        (None, (0.28, -0.6, 0.56), -90, 7, 3.7, 46, 0.06),
    ],
    sfx=[("0.22", "splash.wav", 0.12), ("m:fish-0.32", "boing.wav", 0.06), ("m:fish-0.05", "sparkle.wav", 0.10), ("m:hurried+0.90", "clonk.wav", 0.25), ("m:knew-0.95", "ding.wav", 0.05), ("m:free-0.40", "squeak.wav", 0.05), ("m:coin+0.30", "slide-down.wav", 0.05), ("b6+0.62", "splash.wav", 0.08), ("b6+1.45", "splash.wav", 0.08), ("m:never+0.15", "boing.wav", 0.05),
         ("m:threw+0.55", "drip.wav", 0.30), ("m:tug-0.15", "drip.wav", 0.35), ("m:tug-0.02", "zip-up.wav", 0.08), ("m:one-0.04", "splash.wav", 0.14), ("m:opened+0.95", "squeak.wav", 0.05), ("m:was", "sparkle.wav", 0.14), ("m:silver-0.2", "clink.wav", 0.14), ("m:pay+0.34", "clink.wav", 0.26), ("m:pay+1.36", "boing.wav", 0.06), ("b11+1.5", "splash.wav", 0.12), ("m:knows+0.66", "splash.wav", 0.06), ("m:knows+2.36", "clonk.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)
