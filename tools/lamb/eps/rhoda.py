"""Little Lamb Stories EP35: Rhoda leaves Peter at the door (Acts 12:1-17). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2 = math.pi / 2
PI = math.pi
HX, HY = -0.95, 0.55                         # the friends' house, open at the front; its right wall is at x = 0.65
DX, DY = 0.65, 0.365                         # the middle of the door in that wall
OUT = 1.13                                   # where Peter stands to knock
SHUT, OPEN = -PI2, -PI2 - 1.32
CX, CY = -0.86, 0.46                        # the lamp they kneel round
F = dict(f1=(CX - 0.66, CY - 0.24, PI2 - 0.30), f2=(CX - 0.40, CY + 0.52, 0.62), f3=(CX + 0.40, CY + 0.56, -0.50), f4=(CX + 0.66, CY - 0.22, -PI2 + 0.30))      # round the lamp, on their knees
SETS = dict(house=("house", "door", "lampx", "table", "tlamp", "tfl"), cell=("cell", "ch1", "ch2", "torch"), gate=("gate", "gl", "gr"), king=("hall", "throne"))
L = 1.02                                     # the length of a chain


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, s=0.95, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=0.0, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0), ch), 0.04)]


def place(t, on, *people):
    """Cut to one of the places; everybody who is not named goes."""
    q = [(t, n, dict(vis=1.0 if k == on else 0.0), 0.04) for k, v in SETS.items() for n in v]
    q += [(t, n, dict(s=0.0), 0.04) for n in ("peter", "rhoda", "f1", "f2", "f3", "f4", "king", "g1", "g2", "angel") if n not in people]
    return q + [(t, n, dict(vis=0.0), 0.04) for n in ("bars", "z1", "z2", "sq1", "sq2", "sq3", "sq4")] + [(t, "aura", dict(s=0.02, lit=0.0), 0.04), (t, "door", dict(rz=SHUT), 0.04), (t, "beyond", dict(s=0.02, lit=0.0), 0.04)]


def friends(t, *names, **ch):
    """On their knees round the lamp, praying."""
    return [q for n in names or F for q in who(t, n, F[n][0], F[n][1], face=F[n][2], **dict(dict(kneel=1.0, arms="pray", eyes=1.0, head=(0.20, 0, 0)), **ch))]


def shake(t, n, k=5, w=0.12, dt=0.10, head=(0.0, 0, 0)):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(head[0], 0, w * (-1) ** i) if i < k - 1 else head), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=h if i % 2 == 0 else 0.0), dt) for i in range(2 * k)]


def knock(t, k=3, dt=0.17, a=-0.92, b=-1.32):
    """Peter's knuckles on the door, k times."""
    return [(f"{t}{dt * i - 0.10:+.2f}", "peter", dict(armR=(a if i % 2 == 0 else b, 0.02)), 0.09 if i % 2 else dt * 0.9) for i in range(2 * k)]


def outside(t, x=OUT, **ch):
    return who(t, "peter", x, 0.47, face=-PI2 + 0.45, **ch)


def night(st, t):
    """The two chains: from the rings in the wall to his wrists; at the right moment they let go."""
    T = st.T
    if st.state["cell"]["vis"] < 0.5:
        return
    if not hasattr(st, "C"):
        st.C = []
        for n in ("ch1", "ch2"):
            fam = st.family(st.A[n]["root"])
            st.C.append((sorted((o for o in fam if "_link" in o.name), key=lambda o: o.name), next(o for o in fam if "_cuff" in o.name)))
    p = st.A["peter"]
    g = T("m:fell") - 0.06
    for i, (links, cuff) in enumerate(st.C):
        sh = p["sh"]["L" if i == 0 else "R"].matrix_world
        k = min(1.0, max(0.0, (t - g - 0.10 * i) / 0.34))
        w = sh @ stage.Vector((0, 0, -0.325))
        if k >= 1.0 or st.state["peter"]["s"] < 0.1:
            w = stage.Vector(((-0.30, 0.30)[i], 1.0, 0.4))
        st.P.chain_pose(links, cuff, ((-0.44, 0.44)[i], 1.640, 0.80), w, L, k, side=(-1.0, 1.0)[i], hand=sh.to_quaternion())

EP = dict(
    slug="rhoda", title="NOBODY OPENED THE DOOR", ref="Acts 12:5-16",
    verse=["\u201cBut Peter", "continued knocking.\u201d"],
    verse_ref="ACTS 12:16 (KJV)",
    vo=dict(
        text=("Peter broke out of prison... and his own friends wouldn't open the door.\n"
              "The king had locked him up. Two chains. Sixteen guards. There was no way out.\n"
              "So that night, all his friends got together, and they prayed for him.\n"
              "And in the middle of the night, an angel woke Peter up. \"Quick! Get up!\" And the chains just... fell off.\n"
              "They walked right past the guards. And the big iron gate opened all by itself!\n"
              "So Peter ran to his friends' house. And he knocked.\n"
              "A girl named Rhoda went to the door. And she heard his voice. It was really him! She was so happy... that she forgot to open it.\n"
              "She ran back inside. \"Peter's at the door!\"\n"
              "And they said, \"You're out of your mind.\"\n"
              "They were praying for Peter. And they didn't believe... it was Peter.\n"
              "And Peter? He just kept knocking.\n"
              "Finally, they opened the door. And there he was!\n"
              "Sometimes God answers so fast... that we're still busy asking.\n"
              "So keep praying. And if you hear a knock... go open the door."),
        beats=["Peter broke", "The king", "So that night", "And in the middle", "They walked", "So Peter ran", "A girl", "She ran back", "And they said", "They were praying", "And Peter?", "Finally", "Sometimes", "So keep"],
        marks={"prison": "prison", "friends": "his own", "open": "wouldn't open", "locked": "locked him", "two": "Two", "sixteen": "Sixteen", "noway": "no way", "prayed": "prayed", "angel": "angel", "woke": "woke", "quick": "Quick", "getup": "Get up", "chains": "chains just", "fell": "fell off",
               "past": "past", "gate": "big iron", "opened": "opened all", "ran": "ran to", "knocked": "he knocked", "rhoda": "Rhoda", "heard": "heard", "really": "really him", "happy": "so happy", "forgot": "forgot", "back": "back inside", "atdoor": "Peter's at", "out": "out of your",
               "praying": "praying for Peter", "believe": "believe", "was": "it was Peter", "kept": "kept knocking", "finally": "Finally", "there": "there he", "answers": "answers", "asking": "asking", "keep": "keep praying", "knock": "knock...", "go": "go open"},
        hold=3.6),
    music=dict(sad="b1", resolve="m:angel"),
    endcard_at="b13-0.1",
    each=night, push=False, hands=False,
    mood=[("0", "night", 0.04)],
    labels=[("m:sixteen-0.02", "m:noway-0.30", "16 GUARDS"), ("m:out-0.10", "b9-0.12", "...HUH?"), ("b10+0.75", "m:kept-0.3", "HELLO?")],
    clip_ok=[("aura", "*"), ("beyond", "*"), ("wings", "angel"), ("ch1", "*"), ("ch2", "*"), ("sp1", "g1"), ("sp2", "g2"), ("king", "throne"), ("crown", "king"), ("z1", "*"), ("z2", "*")],
    set=dict(road=False, hills=8, stones=6, trees=[(-3.3, 2.9, 1.1), (3.4, 2.4, 1.0)], sun=(1.70, 4.3, 4.1), clouds=[(-2.0, 4.0, 4.7, 0.8)], clear=[(-3.1, 3.0, -1.4, 2.6)], decor=[("stars", dict(at=(0, 4.05, 0), count=34, x=3.0, z0=2.5, z1=5.6))]),
    cast=dict(
        peter=dict(preset="man4", robe=(0.34, 0.46, 0.42), brows=True), rhoda=dict(preset="girl", robe=(0.90, 0.64, 0.20), hair=(0.30, 0.16, 0.08), h=0.60, brows=True, locks=True),
        f1=dict(preset="woman1", robe=(0.52, 0.34, 0.44)), f2=dict(preset="elder", robe=(0.40, 0.46, 0.58), cloth=(0.88, 0.82, 0.70)), f3=dict(preset="man2", robe=(0.62, 0.36, 0.24), beard=True, hair=(0.16, 0.10, 0.06)), f4=dict(preset="woman3", robe=(0.36, 0.50, 0.46)),
        king=dict(preset="king", s=0.0), g1=dict(preset="soldier", s=0.0), g2=dict(preset="soldier", s=0.0), angel=dict(preset="woman3", robe=(0.93, 0.90, 0.84), cloth=(0.95, 0.92, 0.86), sash="gold", skin=(0.62, 0.42, 0.28), s=0.0),
        pip=dict(kind="pip", x=1.7, y=DY, face=-PI2, s=0.0),
    ),
    props=dict(
        house=dict(kind="openhouse", x=HX, y=HY, args=dict(w=3.3, d=2.15, h=1.78, hole=False, jamb=0.50)), door=dict(kind="doorleaf", x=DX, y=0.745, rz=SHUT, args=dict(w=0.76, h=1.56)), lampx=dict(kind="walllamp", x=DX + 0.02, y=-0.535, z=1.22, args=dict(power=11.0)),
        table=dict(kind="stool", x=CX, y=CY, args=dict(h=0.24)), tlamp=dict(kind="oillamp", x=CX, y=CY, z=0.288, s=1.4), tfl=dict(kind="flame", x=CX, y=CY - 0.12, z=0.325, s=1.4, args=dict(power=12.0)),
        cell=dict(kind="cell", vis=0.0), torch=dict(kind="walllamp", x=-0.92, y=1.67, z=1.36, vis=0.0, args=dict(power=16.0)), ch1=dict(kind="links", vis=0.0), ch2=dict(kind="links", vis=0.0), bars=dict(kind="bars", y=-0.30, vis=0.0, args=dict(w=2.9, h=1.95, count=11)),
        gate=dict(kind="citygate", y=1.20, vis=0.0), gl=dict(kind="gateleaf", x=-0.65, y=1.20, vis=0.0), gr=dict(kind="gateleaf", x=0.65, y=1.20, vis=0.0, args=dict(side=-1)),
        hall=dict(kind="hall", y=0.75, vis=0.0, args=dict(w=3.0, d=2.4, h=2.1)), throne=dict(kind="throne", y=1.05, vis=0.0), crown=dict(kind="crown", hold="king.robe", x=0.0, y=0.03, z=1.12, s=0.92),
        **{f"sq{i}": dict(kind="squad", y=(0.55, 0.0, -0.55, -1.10)[i - 1], vis=0.0) for i in (1, 2, 3, 4)},
        sp1=dict(kind="spear", hold="g1.R", args=dict(top=1.05, bottom=-0.47)), sp2=dict(kind="spear", hold="g2.R", args=dict(top=1.05, bottom=-0.47)), z1=dict(kind="zzz", vis=0.0), z2=dict(kind="zzz", vis=0.0),
        wings=dict(kind="wings", hold="angel.robe", x=0.0, y=0.10, z=0.02), aura=dict(kind="glow", hold="angel.robe", x=0.0, y=0.10, z=1.05, s=0.02, lit=0.0, args=dict(power=26.0, r=0.50, count=34)),
        beyond=dict(kind="glow", x=0.0, y=2.1, z=1.0, s=0.02, lit=0.0, args=dict(power=60.0, r=0.6, count=44, size=0.4)), fill=dict(kind="glow", x=0.9, y=-2.4, z=1.9, args=dict(power=34.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: he is out, and nobody opens
        ("0", "house", dict(lit=0.30), 0.04), *place("0", "house", "peter", "f1", "f2", "f3", "f4", "rhoda"), *friends("0"), *who("0", "rhoda", CX, CY + 0.80, 1.0, kneel=1.0, arms="pray", eyes=1.0), *outside("0", 1.95, arms=(-0.9, 0.3)), ("0.02", "peter", dict(x=OUT), 0.75), *knock("1.15", 3), *knock("m:friends+0.05", 4, 0.15), ("m:prison+0.75", "peter", dict(head=(0, 0, 0.95)), 0.25), ("m:friends-0.12", "peter", dict(head=(0, 0, 0)), 0.2), ("m:open+0.45", "peter", dict(armR="down", armL="down", head=(0.0, 0, 0.75)), 0.3), ("m:open+1.0", "peter", dict(arms=(-0.55, 0.85)), 0.3),
        # the king, the chains, the guards
        *place("b1-0.08", "king", "king"), *who("b1-0.08", "king", 0.0, 0.98, 1.0, z=0.12, kneel=0.55, sad=0.9, armR=(-0.7, 0.2)), ("m:locked-0.15", "king", dict(armR=(-1.50, 0.25)), 0.25), ("m:locked+0.7", "king", dict(armR=(-1.25, 0.25)), 0.2),
        *place("m:two-0.35", "cell", "peter", "g1", "g2"), *who("m:two-0.35", "peter", 0.0, 1.02, kneel=1.0, sad=0.8, arms=(-0.55, 0.45), head=(-0.05, 0, 0)), *who("m:two-0.35", "g1", -0.84, 0.66, 1.0, face=0.35, armR=(-0.62, 0.15)), *who("m:two-0.35", "g2", 0.84, 0.66, 1.0, face=-0.35, armR=(-0.62, 0.15)), ("m:two+0.1", "peter", dict(armL=(-1.25, 0.45)), 0.3), ("m:two+0.5", "peter", dict(armR=(-1.25, 0.45)), 0.3), ("m:two+0.9", "peter", dict(arms=(-0.8, 0.45), head=(0.25, 0, 0)), 0.35),
        *place("m:sixteen-0.30", "gate"), *[k for i in (1, 2, 3, 4) for k in ((f"m:sixteen{-0.30 + 0.28 * (i - 1):+.2f}", f"sq{i}", dict(vis=1.0, z=0.26), 0.04), (f"m:sixteen{-0.26 + 0.28 * (i - 1):+.2f}", f"sq{i}", dict(z=0.0), 0.16))],
        *place("m:noway-0.40", "cell", "peter"), *who("m:noway-0.40", "peter", 0.0, 0.42, sad=1.0, arms=(-1.42, 0.12), head=(0.05, 0, 0)), ("m:noway-0.40", "ch1", dict(vis=0.0), 0.04), ("m:noway-0.40", "ch2", dict(vis=0.0), 0.04), ("m:noway-0.40", "bars", dict(vis=1.0, z=2.1, y=-0.02), 0.04), ("m:noway-0.30", "bars", dict(z=0.0), 0.28), ("m:noway+0.3", "peter", dict(head=(0.15, 0, 0.30)), 0.5), ("m:noway+0.9", "peter", dict(head=(0.15, 0, -0.30)), 0.5),
        # his friends pray
        *place("b2-0.08", "house", "f1", "f2", "f3", "f4", "rhoda"), *friends("b2-0.08", kneel=0.0, eyes=0.0, head=(0.0, 0, 0), sad=0.7, arms="down"), *who("b2-0.08", "rhoda", CX, CY + 0.80, 1.0, sad=0.7, arms="pray"), *[(f"m:prayed-{1.3 - 0.14 * i:.2f}", n, dict(kneel=1.0, arms=stage.ARMS["pray"], head=(0.20, 0, 0), eyes=1.0), 0.7) if False else (f"m:prayed-{1.3 - 0.14 * i:.2f}", n, dict(kneel=1.0, armL=stage.ARMS["pray"], armR=stage.ARMS["pray"], head=(0.20, 0, 0), eyes=1.0), 0.7) for i, n in enumerate(("f2", "f4", "f1", "rhoda", "f3"))],
        # the angel
        *place("b3-0.08", "cell", "peter", "g1", "g2"), *who("b3-0.08", "peter", -0.14, 1.02, kneel=1.0, eyes=1.0, arms=(-0.45, 0.30), head=(0.32, 0.18, 0)), *who("b3-0.08", "g1", -0.98, 0.70, 1.0, face=0.35, armR=(-0.62, 0.15), eyes=1.0, head=(0.35, 0.10, 0)), *who("b3-0.08", "g2", 1.10, 0.62, 1.0, face=-0.35, armR=(-0.62, 0.15), eyes=1.0, head=(0.35, -0.10, 0)), ("b3-0.08", "z1", dict(vis=1.0, x=-0.86, y=0.56, z=1.36), 0.04), ("b3-0.08", "z2", dict(vis=1.0, x=-0.02, y=0.86, z=0.86, s=0.8), 0.04), ("b3+0.1", "z1", dict(z=1.50), 1.4), ("b3+0.1", "z2", dict(z=1.00), 1.4),
        *who("m:angel-0.30", "angel", 0.47, 0.78, 0.02, face=-PI2 - 0.15, arms="open", joy=0.6), ("m:angel-0.26", "angel", dict(s=1.0), 0.40), ("m:angel-0.26", "aura", dict(s=1.0, lit=1.0), 0.5), ("m:angel-0.05", "z2", dict(vis=0.0), 0.04), ("m:angel-0.05", "z1", dict(vis=0.0), 0.04), ("m:angel+0.15", "angel", dict(armR=(-1.05, -0.05), armL="down", lean=-0.20), 0.25), ("m:woke+0.15", "angel", dict(armR=(-0.7, 0.05)), 0.12), ("m:woke+0.30", "angel", dict(armR=(-1.1, -0.08)), 0.12), ("m:woke+0.45", "angel", dict(armR=(-0.7, 0.05)), 0.12), ("m:woke+0.60", "angel", dict(armR=(-1.1, -0.08)), 0.12),
        ("m:woke+0.70", "peter", dict(eyes=0.0, head=(-0.20, 0, 0.55)), 0.18), ("m:woke+1.0", "angel", dict(armR=(-0.5, 0.2), lean=0.0), 0.25), ("m:quick-0.25", "angel", dict(x=0.50, y=0.42, face=-PI2 - 0.45, arms=(-0.9, 0.35)), 0.04), ("m:getup-0.05", "angel", dict(arms=(-2.5, 0.45)), 0.25), ("m:getup+0.1", "peter", dict(kneel=0.0, head=(-0.1, 0, 0.4)), 0.35),
        ("m:chains-0.30", "peter", dict(arms=(-1.15, 0.30), head=(0.25, 0, 0)), 0.4), ("m:chains-0.30", "angel", dict(x=0.98, y=0.0, arms="down"), 0.04), ("m:fell+0.30", "peter", dict(arms=(-1.35, 0.20), head=(0.15, 0, 0)), 0.3), ("m:fell+0.75", "peter", dict(head=(-0.05, 0, 0.0), joy=0.8), 0.35),
        # past the guards, out of the gate
        *place("b4-0.10", "gate", "peter", "angel", "g1", "g2"), ("b4-0.10", "gate", dict(x=-1.22), 0.04), ("b4-0.10", "gl", dict(vis=0.0), 0.04), ("b4-0.10", "gr", dict(vis=0.0), 0.04), *who("b4-0.10", "g1", -0.12, 0.66, 1.0, armR=(-0.62, 0.15), eyes=1.0, head=(0.32, 0.12, 0)), *who("b4-0.10", "g2", 0.82, 0.66, 1.0, armR=(-0.62, 0.15), eyes=1.0, head=(0.35, -0.12, 0)), ("b4-0.10", "z1", dict(vis=1.0, x=0.02, y=0.50, z=1.36), 0.04), ("b4-0.10", "z2", dict(vis=1.0, x=0.96, y=0.50, z=1.36, s=1.0), 0.04), ("b4", "z1", dict(z=1.52), 2.4), ("b4", "z2", dict(z=1.52), 2.4),
        *who("b4-0.10", "angel", -0.45, -0.10, 1.0, face=PI2, joy=0.6), ("b4-0.10", "aura", dict(s=1.0, lit=0.75), 0.04), ("b4-0.06", "angel", dict(x=1.75), 2.5), *who("b4-0.10", "peter", -1.45, -0.02, face=PI2 - 0.2, arms=(-1.0, 0.25), lean=-0.12), ("b4-0.06", "peter", dict(x=-0.62), 0.95), ("b4+0.90", "peter", dict(face=PI - 0.80, armR=(-1.75, 0.10), armL="down", lean=0.0), 0.2), *[(f"b4+{1.10 + 0.13 * i:.2f}", "peter", dict(armR=(-1.75, 0.35 if i % 2 == 0 else -0.10)), 0.13) for i in range(5)], ("b4+1.78", "peter", dict(face=PI2 - 0.2, arms=(-1.0, 0.25)), 0.2), ("b4+1.85", "peter", dict(x=0.9), 1.1),
        *place("m:gate-0.40", "gate", "peter", "angel"), ("m:gate-0.40", "gate", dict(x=0.0), 0.04), *who("m:gate-0.40", "peter", -0.42, 0.02, face=PI - 0.75, arms="down"), *who("m:gate-0.40", "angel", 0.56, 0.30, 1.0, face=-2.45, joy=0.6, armL=(-1.2, 0.35)), ("m:gate-0.40", "aura", dict(s=0.9, lit=0.55), 0.04), ("m:opened-0.35", "gl", dict(rz=1.30), 1.5), ("m:opened-0.25", "gr", dict(rz=-1.30), 1.5), ("m:opened-0.35", "beyond", dict(s=1.0, lit=1.0), 1.4), ("m:opened+0.35", "peter", dict(arms=(-1.3, 0.75)), 0.35), ("m:opened+0.95", "peter", dict(head=(-0.05, 0, -0.95), joy=1.0), 0.35),
        # he runs to the house
        *place("b5-0.10", "house", "peter"), *outside("b5-0.10", 3.15, arms=(-0.9, 0.35), lean=-0.15), ("b5-0.06", "peter", dict(x=OUT), 2.35), ("b5+2.20", "peter", dict(arms="down", lean=0.0), 0.25), *knock("m:knocked", 3, 0.16),
        # Rhoda
        *place("b6-0.08", "house", "peter", "rhoda", "f1", "f2", "f3", "f4"), *friends("b6-0.08"), *outside("b6-0.08"), *who("b6-0.08", "rhoda", -0.05, -0.38, 1.0, face=PI2 + 0.5), ("b6+0.10", "rhoda", dict(x=0.36), 0.8), ("b6+0.70", "rhoda", dict(y=DY - 0.10), 0.95), ("b6+1.45", "rhoda", dict(face=PI2 + 0.1), 0.3), *knock("b6+0.55", 3, 0.17),
        ("m:heard-0.30", "rhoda", dict(face=0.55, head=(0.0, 0.22, 0.0), armL=(-1.9, 0.35), armR="down"), 0.35), ("m:heard+0.55", "rhoda", dict(head=(0.0, 0.30, -0.1)), 0.4), ("m:heard-0.2", "peter", dict(armR=(-0.6, 0.1), head=(-0.05, 0, 0)), 0.3), ("m:heard+0.1", "peter", dict(armR=(-1.75, -0.10), armL=(-1.75, -0.10), lean=-0.06), 0.3),
        ("m:really-0.35", "rhoda", dict(joy=1.0, face=0.9, head=(-0.10, 0, 0.0), arms=(-1.9, 0.20)), 0.2), *hop("m:really-0.05", "rhoda", 4, 0.11), ("m:really+0.2", "peter", dict(arms="down", head=(0, 0, 0)), 0.3),
        ("m:happy-0.35", "rhoda", dict(x=0.20, y=-0.12, face=0.0, arms=(-2.6, 0.30)), 0.25), *hop("m:happy-0.10", "rhoda", 5, 0.14, 0.15), ("m:happy", "rhoda", dict(rz=0.0), 0.04), *[(f"m:happy+{0.05 + 0.24 * i:.2f}", "rhoda", dict(face=(i + 1) * PI2), 0.24) for i in range(6)],
        ("m:forgot-0.35", "rhoda", dict(face=-PI2 + 0.25, arms=(-1.6, 0.7), z=0.0, x=0.22, y=-0.38), 0.04), ("m:forgot-0.10", "rhoda", dict(x=-1.75, y=-0.38), 1.15), ("m:forgot-0.35", "peter", dict(armR=(-1.0, 0.02), head=(0, 0, 0)), 0.04), ("m:forgot+0.45", "peter", dict(head=(0.0, 0.25, 0.35)), 0.35), ("m:forgot+1.0", "peter", dict(head=(0.0, 0, 0.95), armR=(-0.55, 0.25)), 0.35),
        # nobody believes her
        *friends("b7-0.10"), ("b7-0.10", "peter", dict(s=0.0), 0.04), *who("b7-0.10", "rhoda", 0.32, -0.34, 1.0, face=-PI2, joy=1.0, arms=(-1.6, 0.35)), ("b7-0.06", "rhoda", dict(x=-0.42, y=-0.34), 0.75), *[(f"b7+{0.55 + 0.12 * i:.2f}", n, dict(eyes=0.0, head=(-0.15, 0, 0)), 0.2) for i, n in enumerate(("f4", "f1", "f3", "f2"))],
        ("m:atdoor-0.30", "rhoda", dict(face=-0.55, armL=(-1.55, 0.95), armR=(-0.5, 0.3), z=0.0), 0.25), *hop("m:atdoor", "rhoda", 5, 0.10, 0.15), ("m:atdoor+0.8", "rhoda", dict(armL=(-1.3, 1.1)), 0.2),
        *friends("b8-0.08", "f1", "f3", "f4", eyes=0.0, head=(-0.1, 0, 0)), *who("b8-0.08", "f2", CX - 0.36, CY + 0.54, face=0.75, armR=(-0.4, 0.2)), *who("b8-0.08", "rhoda", -0.36, -0.34, 1.0, face=-PI2 - 0.4, joy=1.0, armL="down"), ("m:out-0.35", "f2", dict(armL=(-2.30, 0.42), head=(0.05, 0, 0.10)), 0.3), *[(f"m:out+{0.0 + 0.16 * i:.2f}", "f2", dict(armL=(-2.30 if i % 2 else -2.05, 0.42 if i % 4 < 2 else 0.22)), 0.16) for i in range(8)], ("m:out+0.3", "rhoda", dict(joy=0.0, sad=0.6, arms="down", head=(0.0, 0, 0.3)), 0.4), *shake("m:out+0.15", "f1", 7, 0.22, 0.16), *shake("m:out+0.25", "f3", 7, 0.22, 0.16),
        *friends("b9-0.10"), *who("b9-0.10", "rhoda", 0.14, -0.38, 1.0, face=-0.5, sad=0.7, arms="hips"), *shake("m:praying+0.6", "rhoda", 6, 0.30, 0.18), ("m:believe-0.35", "rhoda", dict(face=0.15, x=0.10, arms=(-0.6, 0.58), head=(-0.2, 0, 0)), 0.3), ("m:believe+0.5", "rhoda", dict(arms="down", head=(0.2, 0, 0)), 0.4),
        *outside("m:was-0.32", arms=(-0.45, 0.2), head=(0, 0, 0.95)), ("m:was-0.05", "peter", dict(armR=(-1.75, -0.50)), 0.3), ("m:was+0.65", "peter", dict(arms=(-0.60, 0.85), head=(-0.05, 0.15, 0.95)), 0.3),
        # he just keeps knocking
        *outside("b10-0.10", 1.07, lean=-0.10, head=(0.10, 0, 0), sad=0.6, eyes=0.6), *knock("b10+0.75", 3, 0.24, -1.0, -1.28), *knock("m:kept", 4, 0.22, -1.0, -1.28), *friends("b10-0.10"), *who("b10-0.10", "rhoda", 0.24, 0.56, 1.0, face=0.0, arms="hips", sad=0.6), *[(f"m:kept+{0.15 + 0.17 * i:.2f}", n, dict(eyes=0.0, head=(-0.1, 0, h)), 0.2) for i, (n, h) in enumerate((("f4", -0.9), ("f3", 0.8), ("f2", 0.5), ("f1", 0.0)))],
        # finally
        *place("b11-0.10", "house", "peter", "rhoda", "f1", "f2", "f3", "f4"), *outside("b11-0.10", 1.16), *who("b11-0.10", "rhoda", 0.10, -0.19, 1.0, face=PI2 + 0.45, joy=1.0, armL=(-1.4, 0.0)), *who("b11-0.10", "f1", -2.2, -0.2, 0.0), *who("b11-0.10", "f4", -0.24, 1.20, face=PI2 - 0.5, arms="pray"), *who("b11-0.10", "f2", -0.84, 1.24, face=PI2 - 0.4), *who("b11-0.10", "f3", -1.42, 1.22, face=PI2 - 0.2), ("m:finally+0.55", "door", dict(rz=OPEN), 0.75), ("m:finally+0.55", "rhoda", dict(armL="down", armR=(-1.3, 0.4)), 0.5),
        ("m:there-0.25", "peter", dict(arms=(-1.15, -0.06), joy=1.0, face=-PI2), 0.3), ("m:there-0.10", "peter", dict(x=0.62), 0.55), *[(f"m:there+{0.10 + 0.09 * i:.2f}", n, dict(arms=(-2.6, 0.45), joy=1.0), 0.25) for i, n in enumerate(("f4", "f2", "f3"))], ("m:there+0.10", "rhoda", dict(armR="down", armL=(-2.7, 0.35), joy=1.0), 0.25), *[k for n in ("rhoda", "f4") for k in hop("m:there+0.25", n, 3, 0.10, 0.17)],
        # still asking
        *place("b12-0.10", "house", "peter", "rhoda", "f1", "f2", "f3", "f4"), ("b12-0.10", "door", dict(rz=OPEN), 0.04), *who("b12-0.10", "peter", -0.40, 0.16, face=-0.2, joy=1.0, arms=(-0.7, 0.35)), *who("b12-0.10", "rhoda", 0.22, -0.12, 1.0, face=-0.7, joy=1.0, arms="up"), *who("b12-0.10", "f1", -1.08, -0.12, face=0.9, joy=1.0, arms=(-0.9, 0.4)), *who("b12-0.10", "f4", -0.10, 0.80, face=-0.3, joy=1.0, arms="up"), *who("b12-0.10", "f2", -0.88, 0.86, face=0.4, joy=1.0, arms="up"), *who("b12-0.10", "f3", -1.80, 0.26, face=0.35, kneel=1.0, arms="pray", eyes=1.0, head=(0.20, 0, 0)), *hop("b12+0.1", "rhoda", 7, 0.10, 0.16), *hop("b12+0.2", "f4", 6, 0.08, 0.17),
        ("m:answers+0.95", "f1", dict(s=0.0), 0.04), *who("m:answers+0.95", "peter", -0.55, -0.26, face=-PI2 + 0.20, joy=1.0), ("m:answers+1.0", "peter", dict(x=-1.24, y=-0.16, face=-PI2 - 0.55), 0.9), ("m:asking-0.25", "peter", dict(armR=(-1.05, 0.0), lean=-0.10), 0.25), ("m:asking+0.02", "peter", dict(armR=(-0.8, 0.05)), 0.12), ("m:asking+0.16", "peter", dict(armR=(-1.08, 0.0)), 0.12), ("m:asking+0.35", "f3", dict(eyes=0.0, head=(-0.1, 0, 0.85)), 0.15), ("m:asking+0.60", "f3", dict(z=0.12, armL=(-2.5, 0.6), armR=(-2.5, 0.6), joy=1.0), 0.14), ("m:asking+0.75", "f3", dict(z=0.0), 0.14),
        # and if you hear a knock
        *place("b13-0.10", "house", "rhoda", "f1", "f2", "f3", "f4", "peter"), *friends("b13-0.10", "f1", "f2", "f4"), *who("b13-0.10", "peter", CX, CY + 0.80, kneel=1.0, arms="pray", eyes=1.0, head=(0.2, 0, 0)), *friends("b13-0.10", "f3"), *who("b13-0.10", "rhoda", 0.10, 0.84, 1.0, face=-0.3, kneel=1.0, arms="pray", eyes=1.0, head=(0.2, 0, 0)), ("b13-0.10", "pip", dict(s=0.78, x=2.2, y=DY - 0.05, face=-PI2, look=0.0), 0.04), ("b13+0.1", "pip", dict(x=1.32), 1.7),
        *[(f"m:knock{-0.30 + 0.16 * i:+.2f}", "pip", dict(x=1.215 if i % 2 == 0 else 1.32), 0.10) for i in range(6)], ("m:knock+0.35", "rhoda", dict(eyes=0.0, head=(-0.1, 0, 0.6)), 0.2), ("m:go-0.45", "rhoda", dict(kneel=0.0, armL="down", armR="down"), 0.3), ("m:go-0.45", "rhoda", dict(x=0.36, face=0.35), 0.35), ("m:go-0.15", "rhoda", dict(y=-0.34), 0.5), ("m:go+0.10", "rhoda", dict(face=PI2 + 0.4), 0.3), ("m:go+0.12", "rhoda", dict(x=0.09), 0.3), ("m:go+0.35", "rhoda", dict(armL=(-1.3, 0.1)), 0.25), ("m:go+0.45", "door", dict(rz=OPEN), 0.7), ("m:go+1.2", "rhoda", dict(arms="open", joy=1.0, head=(0.05, 0, 0)), 0.4), ("m:go+1.0", "pip", dict(look=0.8), 0.4), *[(f"m:go+{1.0 + 0.1 * i:.2f}", n, dict(eyes=0.0, head=(-0.05, 0, h), joy=1.0), 0.25) for i, (n, h) in enumerate((("f4", -0.7), ("f3", 0.6), ("peter", 0.5), ("f2", 0.4), ("f1", 0.0)))],
    ],
    shots=[
        ("m:friends-0.12", [("0", (1.44, 0.1, 0.78)), ("0.8", (1.24, 0.1, 0.80))], -88, 4, 3.3, 46, 0.12),
        ("b1-0.08", (0.08, 0.3, 0.80), -90, 7, 7.2, 45, 0.10),
        ("m:two-0.35", (0.0, 0.6, 0.98), -90, 2, 3.2, 47, 0.14),
        ("m:sixteen-0.30", (0.0, 0.7, 0.74), -90, 7, 4.6, 46, 0.12),
        ("m:noway-0.40", (0.0, 0.2, 0.90), -90, 9, 5.3, 45, 0.06),
        ("b2-0.08", (0.0, 0.2, 0.92), -90, 3, 2.9, 47, 0.12),
        ("b3-0.08", (CX, 0.5, 0.66), -90, 10, 4.2, 45, 0.16),
        ("m:quick-0.25", (-0.10, 0.6, 0.76), -90, 6, 4.5, 46, 0.10),
        ("m:chains-0.30", (0.10, 0.6, 0.86), -90, 4, 3.6, 46, 0.08),
        ("b4-0.10", (0.0, 0.9, 0.60), -90, 12, 3.1, 47, 0.10),
        ("m:gate-0.40", [("b4", (-0.45, 0.3, 0.84)), ("b4+1.7", (-0.35, 0.3, 0.84)), ("b4+2.7", (0.15, 0.3, 0.84))], -90, 5, 4.2, 46, 0.05),
        ("b5-0.10", (0.04, 0.8, 0.98), -90, 4, 4.9, 45, 0.10),
        ("m:knocked-0.55", [("b5", (2.4, 0.1, 0.80)), ("b5+2.2", (1.10, 0.1, 0.80))], -90, 5, 4.0, 45, 0.04),
        ("b6-0.08", (0.98, 0.1, 0.86), -90, 3, 2.7, 47, 0.08),
        ("m:heard-0.35", (0.05, 0.2, 0.70), -90, 7, 4.0, 45, 0.08),
        ("m:really-0.40", (0.36, 0.2, 0.72), -90, 4, 2.3, 48, 0.10),
        ("m:happy-0.35", (0.70, 0.2, 0.74), -90, 5, 3.3, 46, 0.06),
        ("m:forgot-0.35", (0.10, 0.1, 0.72), -90, 6, 2.6, 47, 0.06),
        ("b7-0.10", (0.52, 0.2, 0.78), -90, 5, 4.6, 45, 0.06),
        ("m:atdoor-0.30", (-0.62, 0.3, 0.64), -90, 9, 4.8, 45, 0.06),
        ("b8-0.08", (-0.46, 0.0, 0.66), -90, 5, 2.7, 47, 0.08),
        ("m:out+0.95", (CX - 0.14, 0.6, 0.84), -90, 4, 3.2, 47, 0.10),
        ("b9-0.10", (-0.70, 0.3, 0.66), -90, 8, 4.8, 45, 0.06),
        ("m:believe-0.38", (-0.60, 0.3, 0.64), -90, 9, 4.8, 45, 0.08),
        ("m:was-0.32", (0.16, 0.0, 0.68), -90, 5, 2.3, 48, 0.08),
        ("b10-0.10", (1.12, 0.2, 0.92), -90, 2, 2.3, 48, 0.08),
        ("m:kept-0.35", (0.98, 0.2, 0.82), -90, 3, 2.9, 47, 0.12),
        ("b11-0.10", (-0.02, 0.3, 0.80), -90, 6, 7.2, 45, 0.06),
        ("b12-0.10", (0.45, 0.36, 0.80), -164, 6, 3.0, 45, 0.10),
        ("m:answers+0.95", (-0.74, 0.3, 0.76), -90, 7, 5.6, 45, 0.06),
        ("b13-0.10", (-1.46, 0.2, 0.62), -90, 5, 2.9, 47, 0.10),
        (None, (0.24, 0.2, 0.82), -90, 6, 6.7, 45, 0.05),
    ],
    sfx=[("1.13", "knock.wav", 0.55), ("m:friends+0.05", "knock.wav", 0.35), ("m:two-0.1", "clink.wav", 0.12), *[(f"m:sixteen{-0.15 + 0.28 * i:+.2f}", "clonk.wav", 0.16) for i in range(4)], ("m:noway-0.05", "clonk_big.wav", 0.45), ("m:angel-0.2", "sparkle.wav", 0.12), ("m:getup+0.1", "squeak.wav", 0.06), ("m:fell-0.02", "chains_fall.wav", 0.55), ("b4+1.0", "squeak.wav", 0.05), ("m:opened-0.45", "iron_gate.wav", 0.50),
         ("m:knocked", "knock.wav", 0.60), ("b6+0.55", "knock.wav", 0.35), ("m:really-0.1", "boing.wav", 0.05), ("m:happy", "ding.wav", 0.10), ("m:forgot-0.05", "zip-up.wav", 0.10), ("m:out-0.05", "slide-down.wav", 0.06), ("m:was+0.6", "squeak.wav", 0.07), ("b10+0.75", "knock.wav", 0.55), ("m:kept", "knock.wav", 0.60), ("b11-0.9", "knock.wav", 0.45), ("m:finally+0.6", "sparkle.wav", 0.08), ("m:there", "ding.wav", 0.14), ("m:asking+0.4", "boing.wav", 0.06), ("m:knock-0.22", "knock.wav", 0.55), ("m:go+0.6", "ding.wav", 0.10)],
)

if __name__ == "__main__":
    stage.main(EP)
