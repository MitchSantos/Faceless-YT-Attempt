"""Little Lamb Stories EP31: Elijah and the whisper (1 Kings 19:1-18). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi

WIND, HUSH1 = "b7-0.05", "m:notwind-0.45"
QUAKE, HUSH2 = "b8-0.05", "m:notquake-0.45"
FIRE, HUSH3 = "b9-0.05", "m:notfire-0.40"
SETS = ("tree", "bread", "jar", "steam", "palace", "sinai", "cave", "view")


def scene(t, *on):
    return [(t, n, dict(vis=1.0 if n in on else 0.0), 0.04) for n in SETS]


def eli(t, x=0.0, y=0.0, face=0.0, **ch):
    d = dict(x=x, y=y, z=0.0, s=1.0, face=face, kneel=0.0, lie=0.0, lean=0.0, eyes=0.0, sad=0.0, joy=0.0, head=(0, 0, 0), arms="down", walk=None)
    d.update(ch)
    return [(t, "elijah", d, 0.04)]


ASLEEP = dict(x=0.56, y=0.10, z=0.02, face=PI2 + 0.45, lie=1.0, kneel=0.0, lean=0.0, eyes=1.0, sad=0.0, joy=0.0, head=(0.10, 0, 0.45), arms=(-0.12, 0.05))
AWAKE = dict(x=0.02, y=0.10, z=0.0, face=0.0, lie=0.0, kneel=1.0, lean=0.0, eyes=0.0, arms="down", head=(0, 0, 0))


def flop(t):
    """Down he goes, asleep before he lands."""
    return [(t, "elijah", dict(ASLEEP), 0.42)]


def angel(t, x, y, face=0.0, on=True, **ch):
    d = dict(x=x, y=y, s=1.08 if on else 0.0, face=face, kneel=0.0, lean=0.0, arms="down", head=(0.05, 0, 0), joy=0.7)
    d.update(ch)
    return [(t, "angel", d, 0.04), (t, "aura", dict(s=1.0 if on else 0.02, lit=1.0 if on else 0.0), 0.04)]


def staff(t, on=True):
    return [(t, "staff", dict(vis=1.0 if on else 0.0), 0.04)]


def peek(t):
    """He looks out of the cave: left, right, nobody there."""
    return [*scene(t, "cave"), *eli(t, 0.0, 1.30, sad=0.3), (f"{t}+0.05", "elijah", dict(y=0.66), 0.55), (f"{t}+0.15", "elijah", dict(head=(0.02, 0, -0.70)), 0.35), (f"{t}+0.75", "elijah", dict(head=(0.02, 0, 0.70)), 0.45), (f"{t}+1.35", "elijah", dict(head=(0.12, 0, 0.0), sad=0.7), 0.35)]


def crowd(t, on=True, **ch):
    spots = {"c1": (-0.95, 0.75), "c2": (-0.34, 1.30), "c3": (0.24, 1.36), "c4": (0.82, 1.05), "c5": (1.30, 0.60), "c6": (-1.40, 1.35), "c7": (0.52, 0.52)}
    return [(t, n, dict(x=x, y=y, s=0.92 if on else 0.0, face=0.0 - 0.25 * x, **ch), 0.04) for n, (x, y) in spots.items()]


def drop(p, v, u, floor, g=6.5):
    """Where something thrown is after u seconds: it falls, bounces twice and lies still."""
    x, y, z = p
    vx, vy, vz = v
    for k in range(3):
        T = (vz + math.sqrt(max(0.0, vz * vz + 2 * g * max(0.0, z - floor)))) / g
        if u <= T:
            return x + vx * u, y + vy * u, z + vz * u - g * u * u / 2
        x, y, z, u = x + vx * T, y + vy * T, floor, u - T
        vx, vy, vz = vx * 0.55, vy * 0.55, (g * T - vz) * 0.32
    return x, y, floor


def machinery(st, t):
    """Steam, wind, falling rocks and fire."""
    if not hasattr(st, "K"):
        kids = lambda n, q: sorted((o for o in st.family(st.A[n]["root"]) if q in o.name), key=lambda o: o.name)    # noqa: E731
        st.K = dict(bits=kids("wind", "_bit"), rk=kids("rocks", "_rk"), wisp=kids("steam", "_wisp"), fire=[o for o in kids("fire", "_t") if o.type == "MESH"])
    K, T = st.K, st.T
    for o in K["wisp"]:
        u = (0.42 * t + o["ph"]) % 1.0
        o.location = (o["x"] + 0.035 * math.sin(5 * u + 9 * o["ph"]), o["y"], 0.17 + 0.42 * u)
        o.scale = (max(1e-3, (0.5 + 1.5 * u) * min(1.0, 6 * u) * (1 - u) ** 0.6),) * 3
    a, b = T(WIND), T(HUSH1)
    for o in K["bits"]:
        on = a <= t < b
        u = (o["ph"] + (t - a) * o["v"] * 0.95) % 1.0
        o.location = (-3.4 + 6.8 * u, o["y"], o["z"] + 0.10 * math.sin(9 * u + 20 * o["ph"])) if on else (0, 0, -6)
        o.rotation_euler = (0, 12 * u * o["s"], 0.10 * math.sin(9 * o["ph"]))
    rk = K["rk"]
    stack = [(0.86, 1.55, 0.20), (0.50, 1.45, 0.18), (1.19, 1.75, 0.18), (0.74, 1.50, 0.56), (1.09, 1.65, 0.54), (0.88, 1.55, 0.92), (0.94, 1.62, 1.26)]
    for i, o in enumerate(rk):
        r = o["r"]
        if a <= t < b:                                       # the wind breaks a tower of rock
            if i >= len(stack):
                o.location = (0, 0, -6)
                continue
            u = t - T("m:broke") + 0.02
            p = stack[i]
            if u <= 0:
                j = 0.012 * math.sin(31 * t + 2 * i) * min(1.0, (t - a) / 1.2) * (p[2] > 0.3)
                o.location, o.rotation_euler = (p[0] + j, p[1], p[2]), (0.3 * i, 0.2 * i, i)
            else:
                k = 0.25 + p[2]
                o.location = drop(p, (-1.5 * k - 0.25 * (i % 3), -0.25 * (i % 2), 0.9 * k), u, r * 0.85)
                w = min(1.0, u / 1.9)
                o.rotation_euler = (0.3 * i + 2.5 * w * (2 - w), 0.2 * i - 4.5 * w * (2 - w), i)
        elif T(QUAKE) <= t < T(HUSH2):                       # the earthquake shakes them off the mountain
            u = t - T(QUAKE) - 0.35 - 0.21 * i
            if u <= 0:
                o.location = (0, 0, -6)
            else:
                x = (-1) ** i * (0.18 + 0.27 * ((i * 5) % 7) / 2)
                o.location = drop((x, 0.95 + 0.28 * ((i * 3) % 5), 3.4), (0.30 * (-1) ** (i // 2), 0.10, -1.2), u, r * 0.85)
                w = min(1.0, u / 2.2)
                o.rotation_euler = (4 * w * (2 - w) + i, 3 * w * (2 - w), i)
        else:
            o.location = (0, 0, -6)
    a, b = T(FIRE), T(HUSH3)
    for i, o in enumerate(K["fire"]):
        j = i // 2
        q = math.sin(t * (6.3 + 0.7 * (j % 5)) + j * 1.9) * 0.55 + math.sin(t * (10.7 + 0.9 * (j % 3)) + j * 0.7) * 0.45
        g = stage.smooth(min(1.0, max(0.0, (t - a - 0.06 * j) / 0.55)))
        o.scale = (1 - 0.06 * q, 1 - 0.06 * q, max(1e-3, g * (1 + 0.17 * q)))
        o.location.z = 0.0 if a <= t < b else -6.0
        o.rotation_euler = (0.05 * math.sin(t * 5.1 + j), 0.10 * math.sin(t * (4.3 + 0.5 * (j % 4)) + j * 2.3), 0)


def shake(st, t):
    """The ground moves: the camera with it."""
    T = st.T
    a, b = T(QUAKE), T(HUSH2)
    k = min(1.0, max(0.0, (t - a) / 0.3)) * min(1.0, max(0.0, (b - t) / 0.4)) if a <= t < b else 0.0
    u = t - T("m:broke")
    k = max(k, 0.7 * math.exp(-3.5 * u) if 0 <= u < 1.6 else 0.0)
    if k > 0.005:
        st.cam.location.x += k * (0.034 * math.sin(41 * t) + 0.020 * math.sin(67 * t + 1))
        st.cam.location.z += k * (0.040 * math.sin(47 * t + 2) + 0.018 * math.sin(73 * t))
        st.cam.rotation_euler.y += k * 0.010 * math.sin(37 * t)


EP = dict(
    slug="elijah", title="THE WHISPER", ref="1 Kings 19:1-18",
    verse=['\u201cAnd after the fire', 'a still small voice.\u201d'],
    verse_ref="1 KINGS 19:12 (KJV)",
    vo=dict(
        text=('Elijah told God, "I can\'t do this anymore." And God... let him take a nap.\n'
              'Elijah was a prophet. And a very angry queen wanted him gone. So he ran. All the way into the desert.\n'
              'He sat down under a little tree, all alone. "I\'ve had enough, Lord," he said. And he fell asleep.\n'
              'Then somebody touched his arm. An angel! "Get up. Eat."\n'
              'There was warm bread, and a jar of water. So he ate... and he went right back to sleep.\n'
              'The angel came again. "Eat some more. It\'s a long way to go."\n'
              'So he walked. Forty days, to the mountain of God. And he hid inside a cave.\n'
              "A wind came, so strong it broke the rocks! But God wasn't in the wind.\n"
              "Then an earthquake! But God wasn't in the earthquake.\n"
              "Then a fire! But God wasn't in the fire.\n"
              'And after the fire... a whisper. "Elijah... what are you doing here?"\n'
              'God wasn\'t angry. "Go back," he said. "You\'re not alone."\n'
              "So if you're tired today... eat something. Get some rest. And listen. He still whispers."),
        beats=['Elijah told', 'Elijah was', 'He sat', 'Then somebody', 'There was warm', 'The angel came', 'So he walked', 'A wind', 'Then an earth', 'Then a fire', 'And after', "God wasn't angry", 'So if'],
        marks={'cant': "I can't", 'nap': 'a nap', 'prophet': 'a prophet', 'queen': 'queen', 'ran': 'he ran', 'desert': 'the desert', 'tree': 'little tree', 'alone': 'all alone', 'enough': "I've had", 'asleep': 'fell asleep', 'touched': 'touched', 'angel': 'An angel', 'getup': 'Get up', 'bread': 'warm bread', 'water': 'jar of', 'ate': 'he ate', 'back': 'back to sleep', 'again': 'came again', 'more': 'Eat some', 'long': 'long way', 'walked': 'he walked', 'forty': 'Forty', 'mountain': 'the mountain', 'cave': 'a cave', 'wind': 'A wind', 'broke': 'broke the', 'notwind': 'in the wind', 'quake': 'earthquake!', 'notquake': 'in the earthquake', 'fire': 'a fire!', 'notfire': 'in the fire', 'after': 'after the', 'whisper': 'a whisper', 'elijah': 'Elijah... what', 'here': 'doing here', 'goback': 'Go back', 'notalone': "You're not", 'tired': 'tired today', 'eat2': 'eat something', 'rest': 'some rest', 'listen': 'And listen', 'still': 'He still'},
        ),
    music=dict(sad="b1", resolve="b10"),
    endcard_at="m:rest-0.1", push=False, each=machinery, after=shake,
    tags=[("m:prophet-0.7", "m:queen-0.5", "elijah", "ELIJAH")],
    labels=[("m:nap+0.35", "b1-0.1", "Z z z"), ("m:back+0.35", "b5-0.1", "Z z z"), ("b6", "b6+0.62", "DAY 1"), ("b6+0.62", "b6+1.24", "DAY 9"), ("b6+1.24", "b6+1.86", "DAY 26"), ("b6+1.86", "m:mountain-0.35", "DAY 40")],
    mood=[("0", "story", 0.04), ("m:queen-0.45", "dusk", 0.04), ("m:ran-0.35", "story", 0.04), ("b3-0.05", "dusk", 0.04), ("b5-0.05", "firstlight", 0.04), ("b6-0.05", "story", 0.04), ("b6+0.62", "night", 0.04), ("b6+1.24", "firstlight", 0.04), ("b6+1.86", "dusk", 0.04), ("m:mountain-0.35", "dusk", 0.04), ("b7-0.05", "storm", 0.04), ("b9-0.05", "night", 0.04), ("m:whisper-0.2", "firstlight", 3.0), ("m:notalone-0.35", "story", 0.04)],
    clip_ok=[("aura", "*"), ("wings", "angel"), ("elijah", "steam"), ("fire", "*"), ("wind", "*"), ("glowin", "*"), ("wings", "elijah"), ("loaf", "elijah"), ("rocks", "rocks"), ("fire", "rocks")],
    set=dict(road=False, desert=True, hills=6, stones=12, trees=[], sun=(-1.7, 4.4, 3.4), clear=[(-1.8, 1.8, -4.4, 2.4)]),
    cast=dict(
        elijah=dict(preset="elder", robe=(0.36, 0.25, 0.19), cloth=(0.34, 0.40, 0.56), skin=(0.62, 0.43, 0.29), hair=(0.40, 0.35, 0.32), beard_col=(0.44, 0.39, 0.36), sash=(0.26, 0.15, 0.09), brows=True, s=1.0),
        angel=dict(preset="woman3", robe=(0.93, 0.90, 0.84), cloth=(0.95, 0.92, 0.86), sash="gold", skin=(0.62, 0.42, 0.28), s=0.0),
        queen=dict(preset="woman1", robe=(0.44, 0.12, 0.36), cloth=None, hair=(0.10, 0.06, 0.06), sash="gold", necklace="gold", brows=True, s=0.0),
        c1=dict(preset="man3", s=0.0), c2=dict(preset="woman2", s=0.0), c3=dict(preset="man2", s=0.0), c4=dict(preset="woman1", s=0.0), c5=dict(preset="man4", s=0.0), c6=dict(preset="man1", s=0.0), c7=dict(preset="girl", s=0.0),
        pip=dict(kind="pip", x=0.0, y=-1.1, face=-0.3, s=0.0),
    ),
    props=dict(
        tree=dict(kind="broom", x=0.78, y=1.00), bread=dict(kind="bakestone", x=0.52, y=-0.66, vis=0.0), jar=dict(kind="jar", x=0.93, y=-0.42, s=0.40, vis=0.0), steam=dict(kind="steam", x=0.52, y=-0.66, vis=0.0),
        palace=dict(kind="lookup", vis=0.0), crown=dict(kind="crown", hold="queen.robe", x=0.0, y=0.03, z=1.12, s=0.92), sinai=dict(kind="sinai", x=0.45, y=3.3, vis=0.0),
        cave=dict(kind="cavemouth", x=0.0, y=0.95, vis=0.0), view=dict(kind="caveview", x=0.0, y=0.0, vis=0.0),
        wind=dict(kind="windbits"), rocks=dict(kind="tumble"), fire=dict(kind="fire", y=1.35, args=dict(spots=((-1.25, 0.10, 1.60), (-0.94, -0.10, 1.25), (-0.62, 0.20, 1.95), (-0.30, -0.05, 1.45), (0.02, 0.22, 2.15), (0.34, -0.05, 1.50), (0.66, 0.18, 1.90), (0.98, -0.10, 1.30), (1.28, 0.12, 1.65), (-1.10, -0.42, 0.70), (-0.78, -0.50, 0.55), (-0.46, -0.44, 0.75), (0.18, -0.46, 0.62), (0.50, -0.52, 0.80), (0.82, -0.44, 0.60), (1.12, -0.46, 0.72)))),
        staff=dict(kind="staff", hold="elijah.R", x=0.0, y=-0.02, z=-0.62, vis=0.0), loaf=dict(kind="loaves", hold="elijah.R", x=0.0, y=-0.035, z=0.0, s=0.0), loaf2=dict(kind="loaves", hold="angel.R", x=0.0, y=-0.05, z=0.02, s=0.0),
        wings=dict(kind="wings", hold="angel.robe", x=0.0, y=0.10, z=0.02), aura=dict(kind="glow", hold="angel.robe", x=0.0, y=0.40, z=0.95, s=0.02, lit=0.0, args=dict(power=9.0, r=0.50, count=30)),
        glowin=dict(kind="glow", x=0.0, y=0.9, z=1.55, s=0.02, lit=0.0, args=dict(power=30.0, r=0.42, count=70)), firelight=dict(kind="glow", x=0.0, y=0.65, z=0.9, s=0.02, lit=0.0, args=dict(power=42.0, r=0.02, count=1, size=0.6)),
    ),
    keys=[
        # the hook: the prophet who had enough
        *scene("0", "tree"), *eli("0", 0.0, 0.10, kneel=1.0, sad=1.0, head=(-0.35, 0, 0.0), arms=(-0.8, 0.5)), ("0.25", "elijah", dict(arms=(-2.3, 0.7)), 0.7), ("m:cant+0.2", "elijah", dict(head=(-0.15, 0, 0.18)), 0.3), ("m:cant+0.6", "elijah", dict(head=(-0.15, 0, -0.18)), 0.3), ("m:cant+1.1", "elijah", dict(arms="down", head=(0.35, 0, 0)), 0.6), *flop("m:nap-0.30"),
        # a prophet, and a queen
        *scene("b1-0.05"), *eli("b1-0.05", 0.0, 0.0, -0.15, armR=(-0.95, 0.25), head=(-0.05, 0, 0)), *staff("b1-0.05"), ("m:prophet-0.5", "elijah", dict(armL=(-1.5, 0.35)), 0.5),
        *scene("m:queen-0.45", "palace"), *eli("m:queen-0.45", s=0.0), *staff("m:queen-0.45", False), ("m:queen-0.45", "queen", dict(s=1.05, x=0.0, y=0.10, sad=-0.9, armL=(-0.4, 0.6), armR=(-0.3, 0.3)), 0.04), ("m:queen-0.05", "queen", dict(armR=(-1.62, 0.10), lean=-0.12, head=(0.12, 0, 0.10), face=0.85), 0.25), *[(f"m:queen+{0.35 + 0.22 * k:.2f}", "queen", dict(armR=(-1.75 if k % 2 else -1.40, 0.15)), 0.2) for k in range(7)],
        *scene("m:ran-0.35"), ("m:ran-0.35", "queen", dict(s=0.0), 0.04), *eli("m:ran-0.35", -1.55, 0.0, PI2, lean=-0.42, sad=1.0, walk=1.7, arms=(-0.7, 0.35)), ("m:ran-0.33", "elijah", dict(x=1.45), 2.35), ("m:ran+0.8", "elijah", dict(head=(0, 0, -0.9)), 0.3), ("m:ran+1.4", "elijah", dict(head=(0, 0, 0)), 0.3),
        *eli("m:desert-0.55", -1.0, 1.0, PI2 + 0.35, s=0.60, lean=-0.15, sad=1.0), ("m:desert-0.50", "elijah", dict(x=0.35, y=1.35), 2.0),
        # the little tree
        *scene("b2-0.05", "tree"), *eli("b2-0.05", -1.15, 0.10, PI2, sad=1.0, lean=-0.20, head=(0.25, 0, 0)), ("b2", "elijah", dict(x=0.0), 1.75), ("m:tree+0.35", "elijah", dict(face=0.0, kneel=1.0, lean=0.0), 0.55), ("m:alone+0.2", "elijah", dict(head=(0.35, 0, 0)), 0.6),
        ("m:enough-0.25", "elijah", dict(head=(-0.40, 0, 0.0), arms=(-0.9, 0.35)), 0.6), ("m:enough+1.2", "elijah", dict(head=(0.25, 0, 0), arms="down", eyes=0.4), 0.7), *flop("m:asleep-0.45"),
        # somebody touches his arm
        *eli("b3-0.05", **ASLEEP), *angel("b3-0.05", -0.50, 0.44, 0.25, kneel=1.0, lean=-0.10, armR=(-0.4, 0.2), armL=(-0.4, 0.2)), ("m:touched-0.55", "angel", dict(lean=-0.42, armL=(-1.05, 0.05), head=(0.25, 0, 0)), 0.55), ("m:touched+0.45", "elijah", dict(eyes=0.0), 0.10), ("m:touched+0.9", "elijah", dict(head=(0.0, 0, -0.2)), 0.3),
        ("m:angel-0.15", "elijah", dict(AWAKE, x=0.36, y=-0.05, face=-0.75, sad=0.0, head=(-0.20, 0, -0.55), arms=(-1.2, 0.6)), 0.35), ("m:angel-0.10", "angel", dict(lean=0.0, armL=(-0.5, 0.35), head=(0.08, 0, 0.35)), 0.5), ("m:getup-0.1", "angel", dict(armL=(-1.5, -0.15)), 0.4), ("m:getup+0.9", "angel", dict(armR=(-1.15, 0.35), armL="down"), 0.5), ("m:getup+0.2", "elijah", dict(arms="down"), 0.5),
        # warm bread and a jar of water
        *scene("b4-0.05", "tree", "bread", "jar", "steam"), *angel("b4-0.05", 0, 0, on=False), *eli("b4-0.05", **dict(AWAKE, x=0.02, joy=0.6, head=(0.28, 0, 0.55))),
        ("m:ate-0.40", "loaf", dict(s=0.95), 0.04), ("m:ate-0.40", "elijah", dict(head=(0.05, 0, 0.0), armR=(-1.75, -0.42), joy=1.0), 0.3), *[(f"m:ate+{0.24 * k:.2f}", "elijah", dict(head=(0.16 if k % 2 else -0.02, 0, 0.0), armR=(-1.95 if k % 2 else -1.70, -0.42)), 0.2) for k in range(7)], ("m:back-0.45", "loaf", dict(s=0.0), 0.10), *flop("m:back-0.35"),
        # and again
        *scene("b5-0.05", "tree"), *eli("b5-0.05", **dict(ASLEEP)), *angel("b5-0.05", -0.95, 0.42, 0.9, kneel=0.0, armR=(-1.25, 0.05)), ("b5-0.05", "loaf2", dict(s=1.05), 0.04), ("b5+0.35", "angel", dict(lean=-0.18, armR=(-1.35, 0.0)), 0.5), ("m:again-0.1", "elijah", dict(eyes=0.0), 0.10), ("m:again+0.35", "elijah", dict(AWAKE, x=0.10, face=-1.0, joy=0.8, head=(-0.10, 0, -0.1), arms=(-1.1, 0.2)), 0.45), ("m:more-0.35", "loaf2", dict(s=0.0), 0.15), ("m:more-0.30", "loaf", dict(s=0.95), 0.12), ("m:more-0.30", "elijah", dict(armR=(-1.6, -0.35)), 0.25), *[(f"m:more+{0.05 + 0.22 * k:.2f}", "elijah", dict(armR=(-1.95 if k % 2 else -1.65, -0.42), head=(0.16 if k % 2 else -0.02, 0, 0.0)), 0.2) for k in range(5)],
        *scene("m:long-0.45", "sinai"), ("m:long-0.45", "loaf", dict(s=0.0), 0.04), *eli("m:long-0.45", 0.32, -0.30, PI - 0.75, head=(-0.08, 0, 0)), *staff("m:long-0.45"), ("m:long-0.45", "elijah", dict(armR=(-0.95, 0.25)), 0.04), *angel("m:long-0.45", -0.50, -0.10, PI2 + 0.35, armR="down"), ("m:long-0.25", "angel", dict(armL=(-1.85, 0.0)), 0.45),
        # forty days
        *scene("b6-0.05"), *angel("b6-0.05", 0, 0, on=False), *eli("b6-0.05", -0.15, 0.6, 0.12, walk=1.0, armR=(-0.95, 0.25), joy=0.4), ("b6", "elijah", dict(y=0.0), 2.6), ("b6+0.62", "elijah", dict(head=(0.12, 0, 0.1), joy=0.0), 0.04), ("b6+1.24", "elijah", dict(head=(0.0, 0, -0.1)), 0.04), ("b6+1.86", "elijah", dict(head=(0.25, 0, 0), sad=0.5, lean=-0.14), 0.04),
        *scene("m:mountain-0.35", "sinai"), ("m:mountain-0.35", "sinai", dict(s=1.45, x=0.10, y=3.6), 0.04), *eli("m:mountain-0.35", 0.05, -0.5, PI, s=0.62, armR=(-0.95, 0.25)), ("m:mountain-0.30", "elijah", dict(y=0.55), 2.2),
        *scene("m:cave-0.55", "cave"), *eli("m:cave-0.55", 0.10, 0.0, PI, armR=(-0.95, 0.25)), ("m:cave-0.50", "elijah", dict(x=0.0, y=1.35), 1.5),
        # wind
        *scene("b7-0.05", "view"), *staff("b7-0.05", False), *eli("b7-0.05", -0.12, -0.42, PI, arms=(-1.5, 0.35), lean=0.10), ("m:broke", "elijah", dict(arms=(-2.4, 0.2), lean=0.28), 0.2), *peek(HUSH1),
        # earthquake
        *scene("b8-0.05", "view"), *eli("b8-0.05", -0.12, -0.42, PI, arms=(-1.0, 0.9)), *[(f"b8+{0.18 * k:.2f}", "elijah", dict(x=-0.12 + (0.06 if k % 2 else -0.06), lean=0.14 if k % 2 else -0.10, arms=(-1.2, 1.1 if k % 2 else 0.6)), 0.17) for k in range(15)], *peek(HUSH2),
        # fire
        *scene("b9-0.05", "view"), *eli("b9-0.05", -0.12, -0.55, PI, arms=(-0.4, 0.3)), ("b9+0.1", "elijah", dict(arms=(-2.1, 0.0), lean=0.22, y=-0.85), 0.5), ("b9", "firelight", dict(s=1.0, lit=1.0), 0.4), (HUSH3, "firelight", dict(s=0.02, lit=0.0), 0.04), *peek(HUSH3),
        # a whisper
        *scene("b10-0.05", "view"), *eli("b10-0.05", 0.0, -0.80, PI, head=(0.25, 0, 0)), ("m:whisper-0.25", "glowin", dict(s=1.0, lit=1.0), 1.6), ("m:whisper+0.15", "elijah", dict(head=(-0.12, 0, 0)), 0.7), ("m:whisper+0.6", "elijah", dict(y=-0.30), 1.3),
        *scene("m:elijah-0.15", "cave"), *eli("m:elijah-0.15", 0.0, 0.66, eyes=0.0, sad=0.4, head=(-0.10, 0, 0.0)), ("m:elijah-0.15", "glowin", dict(x=-0.55, y=-0.55, z=1.75, s=0.8, lit=0.35), 0.04), ("m:elijah+0.8", "elijah", dict(head=(-0.16, 0, -0.30)), 0.9), ("m:here+0.2", "elijah", dict(sad=0.9, head=(0.18, 0, -0.1)), 0.7),
        # not angry
        *eli("b11-0.05", 0.0, 0.50, sad=0.5, head=(0.15, 0, -0.1)), ("b11+0.1", "elijah", dict(kneel=1.0, arms=(-1.0, 0.45), head=(-0.20, 0, -0.25), joy=0.5), 0.8), ("m:goback+0.5", "elijah", dict(kneel=0.0, arms="down", joy=1.0, sad=0.0), 0.7),
        *scene("m:notalone-0.35"), ("m:notalone-0.35", "glowin", dict(s=0.02, lit=0.0), 0.04), *crowd("m:notalone-0.35", joy=1.0), *eli("m:notalone-0.35", -0.10, -0.55, PI, arms="down"), ("m:notalone+0.1", "elijah", dict(arms=(-2.3, 0.6)), 0.4), *[("m:notalone-0.1", n, dict(armR=(-2.6, 0.4), wave=1.0), 0.4) for n in ("c1", "c3", "c5", "c7")], *[("m:notalone+0.1", n, dict(arms=(-2.5, 0.5)), 0.4) for n in ("c2", "c4", "c6")],
        # so if you're tired
        *crowd("b12-0.05", on=False), *scene("b12-0.05", "tree", "bread", "jar", "steam"), *eli("b12-0.05", **dict(AWAKE, x=0.10, sad=0.4, eyes=0.45, head=(0.10, 0, 0))), ("b12-0.05", "pip", dict(s=0.78, x=1.02, y=-0.24, face=-0.50, look=0.5), 0.04), ("b12-0.05", "jar", dict(x=0.17, y=-0.82), 0.04),
        ("m:eat2-0.30", "loaf", dict(s=0.95), 0.12), ("m:eat2-0.35", "elijah", dict(eyes=0.0, sad=0.0, joy=1.0, armR=(-1.70, -0.42)), 0.35), *[(f"m:eat2+{0.05 + 0.24 * k:.2f}", "elijah", dict(armR=(-1.95 if k % 2 else -1.65, -0.42), head=(0.16 if k % 2 else -0.02, 0, 0.0)), 0.2) for k in range(6)], ("m:rest-0.35", "loaf", dict(s=0.0), 0.12), *flop("m:rest-0.25"), ("m:listen-0.2", "glowin", dict(x=-0.35, y=0.10, z=0.75, s=0.55, lit=0.16), 1.2), ("m:listen", "pip", dict(look=1.0), 0.5),
    ],
    shots=[
        ("b1-0.05", (0.06, 0.1, 0.62), -90, 10, 4.3, 46, 0.10),
        ("m:queen-0.45", (0.0, 0, 0.92), -90, 0, 3.6, 46, 0.10),
        ("m:ran-0.35", (0.0, 0.1, 0.98), -90, -3, 3.3, 46, 0.12),
        ("m:desert-0.55", "@elijah", -90, 3, 4.2, 46, 0.02),
        ("b2-0.05", (-0.30, 1.1, 0.72), -90, 7, 5.8, 42, 0.05),
        ("m:enough-0.35", (0.10, 0.4, 0.86), -90, 4, 5.4, 44, 0.10),
        ("m:asleep-0.55", (0.0, 0.10, 0.70), -88, 3, 2.6, 47, 0.10),
        ("b3-0.05", (0.08, 0.1, 0.52), -90, 15, 4.2, 46, 0.08),
        ("m:angel-0.20", (-0.24, -0.02, 0.42), -90, 24, 2.9, 47, 0.08),
        ("b4-0.05", (0.10, 0.3, 0.72), -90, 5, 4.2, 46, 0.08),
        ("m:ate-0.45", (0.60, -0.50, 0.24), -92, 15, 2.2, 47, 0.12),
        ("m:back-0.45", (0.16, 0.0, 0.60), -90, 6, 3.1, 47, 0.08),
        ("b5-0.05", (0.08, 0.05, 0.50), -90, 14, 4.2, 46, 0.05),
        ("m:long-0.45", (-0.30, 0.2, 0.68), -90, 6, 4.2, 46, 0.10),
        ("b6-0.05", (0.0, 0.0, 1.02), -90, 4, 4.4, 44, 0.08),
        ("m:mountain-0.35", (0.0, 0.0, 0.80), -90, 2, 3.8, 46, 0.02),
        ("m:cave-0.55", (0.05, 0.4, 1.25), -90, 3, 6.4, 42, 0.06),
        ("b7-0.05", (0.0, 0.5, 0.92), -90, 5, 4.6, 45, 0.08),
        (HUSH1, (0.0, 0.0, 1.02), -90, 2, 4.4, 42, 0.05),
        ("b8-0.05", (0.0, 0.6, 0.98), -90, 2, 3.4, 46, 0.05),
        (HUSH2, (0.0, 0.0, 1.02), -90, 2, 4.4, 42, 0.05),
        ("b9-0.05", (0.0, 0.6, 0.98), -90, 2, 3.4, 46, 0.05),
        (HUSH3, (0.0, 0.0, 1.02), -90, 2, 4.4, 42, 0.05),
        ("b10-0.05", (0.0, 0.6, 0.98), -90, 2, 3.4, 46, 0.05),
        ("m:elijah-0.15", (0.0, 0.0, 1.02), -90, 2, 4.4, 42, 0.12),
        ("b11-0.05", (0.0, 0.62, 1.14), -88, 1, 2.0, 47, 0.12),
        ("m:notalone-0.35", (0.0, 0.5, 0.84), -90, 4, 3.9, 46, 0.08),
        ("b12-0.05", (0.0, 0.5, 0.92), -90, 9, 5.0, 44, 0.08),
        (None, (0.13, 0.1, 0.74), -90, 7, 5.0, 45, 0.05),
    ],
    sfx=[("m:nap-0.05", "puff.wav", 0.10), ("m:ran-0.3", "zip-up.wav", 0.05), ("m:angel-0.15", "sparkle.wav", 0.13), ("m:back-0.1", "puff.wav", 0.10), ("b5", "sparkle.wav", 0.08), ("b7", "wind_mighty.wav", 0.20), ("m:broke-0.05", "wall_fall.wav", 0.13), ("b8", "quake.wav", 0.22), ("b9", "fire_roar.wav", 0.20), ("m:whisper-0.1", "sparkle.wav", 0.06), ("m:rest-0.05", "puff.wav", 0.07)],
)

if __name__ == "__main__":
    stage.main(EP)
