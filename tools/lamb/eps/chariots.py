"""Little Lamb Stories EP37: Elisha and the chariots of fire (2 Kings 6:8-23). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
NX, NY = -0.55, 0.45                         # the house of Elisha: the middle of its doorway
HINGE = (NX - 0.34, NY - 0.02)
SHUT, OPEN = 0.0, -1.95
GX, GY = 0.0, 0.75                           # the city gate
SETS = dict(open=("ridge",), tent=("wartent", "plan"), hall=("hall", "throne"), city=("ridge", "gate"), house=("ridge", "home", "leaf"), feast=("hall", "table", "stool1", "stool2"))
WHO = ("elisha", "helper", "syria", "israel", "s1", "s2", "s3", "s4", "s5", "boy")
THINGS = ("h1", "h2", "h3", "cart", "team1", "team2", "team3", "sq1", "sq2", "sq3", "fh", "fc", "fh2", "fc2", "sword", "loaf", "loaf1", "loaf2", "loaf3", "basket", "torch1", "torch2", "torch3", "glow", "warm", "host", "staff")


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.96, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, hold=None), ch), 0.04)]


def thing(t, n, x, y, rz=0.0, s=1.0, z=0.0, **ch):
    return [(t, n, dict(dict(vis=1.0, x=x, y=y, z=z, rz=rz, s=s, hold=None, look=0.0, wave=0.0), **ch), 0.04)]


def place(t, on, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[on]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | set(THINGS)]
    return q + [(t, n, dict(s=0.0, hold=None), 0.04) for n in WHO if n not in people] + [(t, "leaf", dict(rz=SHUT), 0.04)]


def shake(t, n, k=5, w=0.16, dt=0.13, head=(0.0, 0, 0)):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(head[0], 0, w * (-1) ** i) if i < k - 1 else head), dt) for i in range(k)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=h if i % 2 == 0 else 0.0), dt) for i in range(2 * k)]


def grope(t, n, k=5, dt=0.42, w=0.45):
    """Feeling about in the dark."""
    return [(f"{t}+{dt * i:.2f}", n, dict(armL=(-1.35, 0.10 + w * (i % 2)), armR=(-1.35, 0.10 + w * ((i + 1) % 2)), head=(-0.12, 0, 0.30 * (-1) ** i)), dt) for i in range(k)]


def army(t, face=0.0):
    """The king of Syria's army across the foot of the mountain, looking at us."""
    q = thing(t, "sq1", -0.05, 0.74, face) + thing(t, "sq2", 0.03, 1.26, face) + thing(t, "sq3", -0.02, 1.78, face)
    return q + thing(t, "team1", -1.62, 0.12, face + 0.16, 0.95) + thing(t, "team2", 1.64, 0.15, face - 0.16, 0.95)


ARMY = ("sq1", "sq2", "sq3", "team1", "team2")


def machinery(st, t):
    """Galloping legs, turning wheels, a horse that rears, and the mountain that catches fire."""
    P = st.P
    P.host_pose(st.A["host"]["root"], t, st.state["host"]["look"])
    for i, n in enumerate(("h1", "h2", "h3", "fh", "fh2")):
        c, r = st.state[n], st.A[n]["root"]
        up = c["wave"]
        P.horse_pose(r, t, run=c["walk"], nod=c["look"], rear=up, ph=i * 2.1)
        if up > 0.01 and not c.get("hold"):                    # up on the hind legs, about the hind hooves
            a = -0.62 * up * (1 + 0.10 * math.sin(t * 6))
            f, s = c["rz"] + c["face"], c["s"]
            r.rotation_euler.x += a
            k = 0.285 * s * (1 - math.cos(a))
            r.location.x += -math.sin(f) * k
            r.location.y += math.cos(f) * k
            r.location.z += -0.285 * s * math.sin(a)
    for n, h in (("cart", "h3"), ("fc", "fh"), ("fc2", "fh2")):
        c = st.state[h]
        f = c["rz"] + c["face"]
        P.roll_wheels(st.A[n]["root"], (c["x"] * math.sin(f) - c["y"] * math.cos(f)) / max(0.2, c["s"]))


EP = dict(
    slug="chariots", title="MORE WITH US", ref="2 Kings 6:8-23",
    verse=['“They that be with us are more', 'than they that be with them.”'],
    verse_ref="2 KINGS 6:16 (KJV)",
    vo=dict(
        text=("An army came to catch one old man... and he gave them lunch.\n"
              "Every time the king of Syria made a secret plan, God told Elisha. And Elisha told the king of Israel.\n"
              "So one night, they came for him. Horses. Chariots. Soldiers, all around the city.\n"
              "In the morning, his helper opened the door. \"Oh no! What are we going to do?\"\n"
              "\"Don't be afraid,\" said Elisha. \"There are more with us than with them.\"\n"
              "The helper looked around. He counted... two.\n"
              "So Elisha prayed. \"Lord, open his eyes.\"\n"
              "And then he saw it. The whole mountain was full of horses, and chariots of fire!\n"
              "Elisha prayed again, and the soldiers couldn't see a thing. \"Follow me,\" he said. And he led them right into the king's own city.\n"
              "\"Should I strike them down?\" asked the king. \"No,\" said Elisha. \"Give them something to eat.\"\n"
              "So the enemies sat down to a great big feast. Then they went home... and they never came back.\n"
              "When you feel outnumbered... who is standing with you that you can't see?"),
        beats=['An army', 'Every time', 'So one night', 'In the morning', '"Don\'t be', 'The helper', 'So Elisha', 'And then he', 'Elisha prayed again', '"Should I', 'So the enemies', 'When you'],
        marks={'army': 'An army', 'old': 'one old man', 'lunch': 'gave them lunch', 'secret': 'secret plan', 'god': 'God told', 'told': 'Elisha told', 'night': 'one night', 'horses': 'Horses.', 'chariots': 'Chariots.', 'soldiers': 'Soldiers, all', 'around': 'all around', 'morning': 'the morning', 'opened': 'opened', 'ohno': 'Oh no', 'do': 'to do', 'afraid': "Don't", 'more': 'There are more', 'them': 'with them', 'looked': 'looked', 'counted': 'He counted', 'two': 'two.', 'prayed': 'prayed', 'open': 'open his', 'eyes': 'eyes', 'saw': 'saw it', 'mountain': 'whole mountain', 'fhorses': 'horses, and', 'fire': 'chariots of fire', 'again': 'prayed again', 'thing': 'a thing', 'follow': 'Follow', 'led': 'he led', 'city': 'own city', 'strike': 'strike', 'no': 'No,', 'give': 'Give them', 'eat': 'to eat', 'feast': 'a great', 'home': 'went home', 'never': 'never came', 'feel': 'you feel', 'who': 'who is', 'see': "can't see?"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:saw"),
    endcard_at="b11-0.1",
    each=machinery, push=False, hands=False,
    mood=[("0", "story", 0.04), ("m:god-0.15", "night", 0.04), ("m:told-0.15", "story", 0.04), ("b2-0.08", "night", 0.04), ("b3-0.08", "firstlight", 0.04), ("m:afraid-0.1", "story", 0.04), ("m:open-0.2", "dusk", 1.2), ("b8-0.05", "story", 0.04), ("b11-0.10", "dusk", 0.04)],
    labels=[("m:them-0.1", "m:looked-0.25", "THEM: A WHOLE ARMY"), ("m:two-0.05", "b6-0.12", "US: 2")],
    clip_ok=[("gate", "ridge")] + [(n, "*") for n in ("glow", "warm", "host", "sword", "loaf", "loaf1", "loaf2", "loaf3", "basket", "cart", "fc", "fc2", "helm1", "helm2", "helm3", "helm4", "helm5", "crownS", "crownI", "staff")] + [("s5", "cart")],
    set=dict(road=False, hills=0, stones=7, trees=[], sun=(-2.3, 4.55, 4.7), clouds=[(1.5, 4.5, 5.0, 0.8), (-0.4, 4.6, 5.9, 0.8)], clear=[(-3.0, 3.4, -2.6, 2.0)]),
    cast=dict(
        elisha=dict(preset="elder", robe=(0.56, 0.40, 0.27), cloth=(0.90, 0.84, 0.72), sash=(0.38, 0.24, 0.15), s=0.0),
        helper=dict(preset="man4", robe=(0.28, 0.46, 0.44), hair=(0.15, 0.09, 0.05), beard=False, brows=True, sash=(0.82, 0.62, 0.30), s=0.0),
        syria=dict(preset="king", robe=(0.20, 0.17, 0.26), mantle=(0.50, 0.12, 0.12), hair=(0.08, 0.06, 0.06), s=0.0), israel=dict(preset="king", s=0.0),
        s1=dict(preset="soldier", cloth=None, hair=(0.12, 0.08, 0.05), s=0.0), s2=dict(preset="soldier", cloth=None, skin=(0.52, 0.34, 0.22), hair=(0.08, 0.05, 0.04), beard=False, s=0.0), s3=dict(preset="soldier", cloth=None, skin=(0.66, 0.46, 0.31), hair=(0.34, 0.18, 0.09), s=0.0),
        s4=dict(preset="soldier", cloth=None, skin=(0.56, 0.37, 0.24), hair=(0.10, 0.07, 0.05), s=0.0), s5=dict(preset="soldier", cloth=None, hair=(0.20, 0.13, 0.08), beard=False, s=0.0),
        boy=dict(preset="boy", robe=(0.30, 0.44, 0.60), brows=True, s=0.0),
    ),
    props=dict(
        ridge=dict(kind="ridge"), host=dict(kind="firehost", vis=0.0), home=dict(kind="wedhouse", x=NX, y=NY, vis=0.0, args=dict(w=2.6, d=1.35, h=1.62, garland=False)), leaf=dict(kind="doorleaf", x=HINGE[0], y=HINGE[1], vis=0.0, args=dict(w=0.68, h=1.28)),
        gate=dict(kind="gate", x=GX, y=GY, vis=0.0), wartent=dict(kind="warlord", y=0.35, vis=0.0), plan=dict(kind="plan", x=0.0, y=0.15, vis=0.0), hall=dict(kind="hall", x=0.0, y=0.95, vis=0.0), throne=dict(kind="throne", x=-0.38, y=1.25, vis=0.0),
        table=dict(kind="feast", x=0.0, y=0.05, vis=0.0, args=dict(L=2.3, w=0.50, h=0.42)), stool1=dict(kind="stool", vis=0.0, x=-3.5, y=2.0), stool2=dict(kind="stool", vis=0.0, x=-3.5, y=2.4),
        h1=dict(kind="horse", vis=0.0), h2=dict(kind="horse", vis=0.0, args=dict(coat="grey")), h3=dict(kind="horse", vis=0.0, args=dict(coat="black")), cart=dict(kind="chariot", vis=0.0),
        team1=dict(kind="warteam", vis=0.0), team2=dict(kind="warteam", vis=0.0, args=dict(coat="grey")), team3=dict(kind="warteam", vis=0.0, args=dict(coat="black")),
        sq1=dict(kind="squad", vis=0.0, args=dict(count=5, gap=0.52)), sq2=dict(kind="squad", vis=0.0, args=dict(count=5, gap=0.52)), sq3=dict(kind="squad", vis=0.0, args=dict(count=6, gap=0.52)),
        fh=dict(kind="horse", vis=0.0, args=dict(fire=True)), fc=dict(kind="chariot", vis=0.0, args=dict(fire=True)), fh2=dict(kind="horse", vis=0.0, args=dict(fire=True)), fc2=dict(kind="chariot", vis=0.0, args=dict(fire=True)),
        crownS=dict(kind="crown", hold="syria.robe", x=0.0, y=0.03, z=1.185), crownI=dict(kind="crown", hold="israel.robe", x=0.0, y=0.03, z=1.185),
        **{f"helm{i}": dict(kind="helmet", hold=f"s{i}.robe", x=0.0, y=0.02, z=1.115) for i in range(1, 6)},
        sword=dict(kind="royalsword", vis=0.0), loaf=dict(kind="loaf", vis=0.0), loaf1=dict(kind="loaf", vis=0.0), loaf2=dict(kind="loaf", vis=0.0), loaf3=dict(kind="loaf", vis=0.0), basket=dict(kind="basket", vis=0.0, args=dict(fish=0)),
        torch1=dict(kind="torch", vis=0.0, args=dict(power=9.0)), torch2=dict(kind="torch", vis=0.0, args=dict(power=9.0)), torch3=dict(kind="torch", vis=0.0, args=dict(power=9.0)),
        glow=dict(kind="glow", vis=0.0, args=dict(power=16.0, r=0.20, count=26, size=0.25)), warm=dict(kind="glow", vis=0.0, args=dict(power=60.0, r=0.01, count=0, size=0.8)), staff=dict(kind="staff", vis=0.0, args=dict(top=0.45, bottom=-0.75)),
    ),
    keys=[
        # the hook: a whole army for one old man... and lunch
        *place("0", "open", "elisha", things=(*ARMY, "h1")), *army("0"), *thing("0", "h1", 0.66, -0.30, -0.45, 0.95), *who("0", "elisha", -0.18, -1.02, 0.0, armR="down", armL=(-0.5, 0.25), joy=0.5), ("0.15", "h1", dict(wave=1.0), 0.45), ("0.95", "h1", dict(wave=0.0), 0.40),
        ("m:old-0.25", "elisha", dict(head=(0.0, 0, 0.75), face=0.45), 0.35), ("m:old+0.35", "elisha", dict(head=(0.0, 0, -0.55), face=-0.25), 0.40), ("m:old+0.9", "elisha", dict(head=(0, 0, 0), face=0.0, wave=1.0, armR=(-2.2, 0.35), joy=1.0), 0.30),
        *place("m:lunch-0.45", "feast", "elisha", "s1", "s2", "s3", things=("loaf", "loaf1", "loaf2")), *who("m:lunch-0.45", "s1", -0.72, 0.52, 0.10, arms=(-1.25, 0.10), joy=1.0), *who("m:lunch-0.45", "s2", 0.0, 0.52, 0.0, arms=(-1.25, 0.10), joy=1.0), *who("m:lunch-0.45", "s3", 0.72, 0.52, -0.15, arms=(-2.5, 0.4), joy=1.0),
        *who("m:lunch-0.45", "elisha", -1.05, -0.42, PI2 - 0.45, arms=(-1.10, 0.16), joy=1.0), *thing("m:lunch-0.45", "loaf", 0.0, -0.47, 0.0, 1.5, 0.66, hold="elisha.robe"), *thing("m:lunch-0.45", "loaf1", 0.0, -0.43, 0.0, 1.1, 0.72, hold="s1.robe"), *thing("m:lunch-0.45", "loaf2", 0.0, -0.43, 0.0, 1.1, 0.72, hold="s2.robe"),
        ("m:lunch-0.40", "elisha", dict(x=-0.62, y=-0.46), 0.9), *nod("m:lunch+0.1", "s1", 8, 0.22, 0.12), *nod("m:lunch+0.2", "s2", 8, 0.22, 0.12), *hop("m:lunch-0.1", "s3", 4, 0.07, 0.17),
        # the king of Syria's secret plan
        *place("b1-0.08", "tent", "syria", "s1", "s2"), *who("b1-0.08", "syria", -0.12, 0.74, 0.10, armR=(-0.95, -0.25), armL=(-0.75, 0.20), lean=0.18, head=(0.30, 0, 0)), *who("b1-0.08", "s1", 0.78, 0.62, -0.55, armL="hips"), *who("b1-0.08", "s2", -0.92, 0.58, 0.55),
        ("b1+0.5", "syria", dict(armR=(-1.15, 0.45)), 0.5), ("b1+1.05", "syria", dict(armR=(-1.05, -0.30)), 0.4), ("m:secret-0.45", "syria", dict(lean=0.0, head=(0.0, 0, 0.75), armR=(-1.95, -0.33), armL="down"), 0.35), ("m:secret+0.2", "syria", dict(head=(0.0, 0, -0.75)), 0.35), ("m:secret+0.62", "syria", dict(head=(0.05, 0, 0.0), proud=0.5), 0.25),
        ("m:secret-0.1", "s1", dict(head=(0.25, 0, 0)), 0.3), ("m:secret+0.1", "s2", dict(head=(0.25, 0, 0)), 0.3),
        # but God told Elisha
        *place("m:god-0.15", "house", "elisha", things=("glow",)), *who("m:god-0.15", "elisha", 0.62, -0.45, -0.25, arms="pray", kneel=0.0, head=(0.15, 0, 0), eyes=1.0), ("m:god-0.15", "leaf", dict(rz=OPEN), 0.04), *thing("m:god-0.15", "glow", 0.36, -0.75, 0.0, 0.2, 2.15), ("m:god-0.05", "glow", dict(s=1.0, z=1.72), 0.9),
        ("m:god+0.45", "elisha", dict(eyes=0.0, head=(-0.28, 0, -0.15), arms=(-0.8, 0.30)), 0.35), ("m:god+1.0", "elisha", dict(joy=1.0, head=(0.05, 0, 0), armR=(-1.7, -0.05)), 0.4), *nod("m:god+1.35", "elisha", 5, 0.16),
        # and Elisha told the king of Israel
        *place("m:told-0.15", "hall", "elisha", "israel"), *who("m:told-0.15", "israel", -0.22, 0.50, 0.15, armL="hips"), *who("m:told-0.15", "elisha", 1.02, 0.18, -PI2 + 0.10, lean=0.0), ("m:told-0.10", "elisha", dict(x=0.44, y=0.40), 0.75), ("m:told+0.6", "elisha", dict(lean=-0.12, armL=(-1.75, -0.22)), 0.3),
        ("m:told+0.65", "israel", dict(head=(0.05, 0.10, 0.70)), 0.3), ("m:told+1.45", "israel", dict(arms=(-1.6, 0.65), head=(-0.15, 0, 0.1), joy=1.0), 0.22), *hop("m:told+1.45", "israel", 2, 0.06, 0.13), ("m:told+1.55", "elisha", dict(lean=0.0, armL="down", joy=1.0), 0.3),
        # so one night they came for him
        *place("b2-0.08", "city", "s1", "s2", "s3", things=("torch1", "torch2", "torch3")), *who("b2-0.08", "s1", -1.00, -0.62, PI2 + 0.3, armL=(-1.2, 0.2)), *who("b2-0.08", "s2", -1.60, -0.95, PI2 + 0.3, armL=(-1.2, 0.2)), *who("b2-0.08", "s3", -2.20, -0.55, PI2 + 0.3, armL=(-1.2, 0.2)),
        *[(f"b2-0.05", f"s{i}", dict(x=x, y=y), 2.6) for i, x, y in ((1, 0.55, -0.35), (2, 0.02, -0.75), (3, -0.55, -0.35))], *[("b2-0.08", f"torch{i}", dict(vis=1.0, hold=f"s{i}.L", x=0.0, y=0.0, z=0.05, s=0.85), 0.04) for i in (1, 2, 3)],
        ("m:night+0.95", "s1", dict(head=(0, 0, -0.9)), 0.3), ("m:night+1.35", "s1", dict(armR=(-1.95, -0.30)), 0.3),
        *place("m:horses-0.12", "city", things=("h1", "h2", "h3", "torch1")), *thing("m:horses-0.12", "h1", 0.10, -0.55, PI2 - 0.75, 1.0), *thing("m:horses-0.12", "h2", -0.78, -0.10, PI2 - 0.65, 1.0), *thing("m:horses-0.12", "h3", 0.66, -0.02, PI2 - 0.85, 1.0), *thing("m:horses-0.12", "torch1", 0.95, -0.72, 0.0, 1.0, 0.95),
        ("m:horses+0.05", "h1", dict(look=0.30), 0.22), ("m:horses+0.35", "h1", dict(look=-0.15), 0.22), ("m:horses+0.15", "h2", dict(look=-0.20), 0.3),
        *place("m:chariots-0.12", "city", "s5", things=("h3", "cart", "torch1")), *thing("m:chariots-0.12", "h3", -0.95, -0.70, PI2 - 0.10, 0.95), *thing("m:chariots-0.12", "cart", 0.0, 0.0, 0.0, 1.0, hold="h3.robe"), *who("m:chariots-0.12", "s5", 0.0, 1.10, 0.0, z=0.455, s=0.98, arms=(-0.95, -0.10), hold="h3.robe"), ("m:chariots-0.10", "h3", dict(x=1.55, y=-0.92), 1.45),
        *thing("m:chariots-0.12", "torch1", 0.35, -0.05, 0.0, 1.0, 1.05),
        *place("m:soldiers-0.12", "city", things=(*ARMY, "team3", "torch1", "torch2", "torch3")), *thing("m:soldiers-0.12", "sq1", -0.10, -0.42, PI), *thing("m:soldiers-0.12", "sq2", 0.16, -0.98, PI), *thing("m:soldiers-0.12", "sq3", -0.06, -1.56, PI), *thing("m:soldiers-0.12", "team1", -1.72, -0.52, PI - 0.5, 0.9), *thing("m:soldiers-0.12", "team2", 1.80, -0.55, PI + 0.5, 0.9),
        *thing("m:soldiers-0.12", "team3", 2.62, -0.75, PI + 0.3, 0.9), *thing("m:soldiers-0.12", "torch1", -1.44, -0.70, 0.0, 1.0, 1.15), *thing("m:soldiers-0.12", "torch2", 1.48, -0.68, 0.0, 1.0, 1.15), *thing("m:soldiers-0.12", "torch3", 0.32, -1.28, 0.0, 1.0, 1.15),
        # in the morning his helper opened the door
        *place("b3-0.08", "house", "helper"), *who("b3-0.08", "helper", NX, NY + 0.52, 0.0, eyes=0.6, armR=(-2.75, 0.10), armL=(-2.6, 0.12), head=(-0.2, 0, 0)), ("m:opened-0.55", "leaf", dict(rz=OPEN), 0.55), ("m:opened-0.05", "helper", dict(y=NY - 0.42), 0.75), ("m:opened+0.35", "helper", dict(arms="down", eyes=0.0, head=(0, 0, 0)), 0.25),
        *place("m:opened+0.72", "open", things=ARMY), *army("m:opened+0.72"),
        *place("m:ohno-0.12", "house", "helper", "elisha"), ("m:ohno-0.12", "leaf", dict(rz=OPEN), 0.04), *who("m:ohno-0.12", "helper", 0.10, -0.50, 0.0, arms=(-2.15, -0.12), sad=1.0, head=(0.0, 0, 0)), *shake("m:ohno-0.05", "helper", 9, 0.28, 0.12), *who("m:ohno-0.12", "elisha", NX, NY + 0.40, 0.0),
        ("m:ohno+0.95", "elisha", dict(y=NY - 0.38, x=NX + 0.0), 0.8), ("m:do-0.55", "helper", dict(face=-PI2 + 0.55, x=0.28, y=-0.46, arms=(-1.2, 0.55)), 0.3), *hop("m:do-0.35", "helper", 5, 0.08, 0.13), ("m:do-0.4", "elisha", dict(face=PI2 - 0.5), 0.4),
        # don't be afraid
        *place("b4-0.10", "house", "helper", "elisha"), ("b4-0.10", "leaf", dict(rz=OPEN), 0.04), *who("b4-0.10", "helper", 0.55, -0.50, -PI2 + 0.50, arms=(-1.05, -0.20), sad=1.0), *who("b4-0.10", "elisha", -0.24, -0.50, PI2 - 0.45, armL="down", joy=0.6), ("m:afraid+0.1", "elisha", dict(armR=(-1.30, 0.30)), 0.4), ("m:afraid+1.2", "helper", dict(sad=0.4, arms="down"), 0.5),
        ("m:more-0.1", "elisha", dict(armR="down", armL=(-1.9, 0.75), face=0.10, head=(-0.22, 0, -0.25)), 0.5), ("m:more+0.9", "elisha", dict(head=(-0.22, 0, 0.35)), 0.8), ("m:more+0.5", "helper", dict(head=(-0.10, 0, -0.35)), 0.4), ("m:them-0.15", "elisha", dict(armL="down", armR=(-1.3, 0.35), head=(0, 0, 0.2), joy=1.0), 0.5), ("m:them+0.5", "helper", dict(sad=0.3, head=(0.05, 0.30, 0.0)), 0.35),
        # he counted: two
        *place("b5-0.10", "open", "helper", "elisha"), *who("b5-0.10", "helper", 0.30, -0.55, 0.0, arms="down", sad=0.3), *who("b5-0.10", "elisha", -0.38, -0.45, 0.15, joy=0.8, armL="hold"), ("m:looked-0.25", "helper", dict(face=-0.55, head=(0, 0, -0.65), armR=(-1.9, -0.1)), 0.35), ("m:looked+0.4", "helper", dict(face=0.55, head=(0, 0, 0.65)), 0.45),
        ("m:counted-0.15", "helper", dict(face=0.0, head=(0.30, 0, 0), armR=(-1.05, -0.42)), 0.28), ("m:counted+0.45", "helper", dict(face=-0.45, head=(0.05, 0, -0.35), armR="down", armL=(-1.35, -0.05)), 0.3), ("m:two+0.05", "helper", dict(face=0.0, armL="down", head=(0.05, 0, 0), sad=1.0), 0.35), ("m:two+0.30", "elisha", dict(head=(0, 0, 0.55), joy=1.0), 0.35),
        # Lord, open his eyes
        *place("b6-0.10", "open", "helper", "elisha", things=("glow",)), *who("b6-0.10", "elisha", -0.34, -0.50, 0.30, arms="pray", eyes=1.0, head=(0.12, 0, 0)), *who("b6-0.10", "helper", 0.40, -0.55, -0.20, arms="pray", eyes=1.0, sad=0.4, head=(0.10, 0, 0)), *thing("b6-0.10", "glow", 0.02, -0.60, 0.0, 0.1, 2.10, lit=0.6), ("m:open-0.3", "glow", dict(s=1.0, z=1.75), 1.4),
        ("m:open-0.5", "elisha", dict(head=(-0.25, 0, 0), arms=(-1.9, 0.45)), 0.5), *who("m:eyes-0.12", "helper", 0.0, -0.55, 0.0, s=0.96, arms="down", eyes=1.0, sad=0.0, head=(0.10, 0, 0)), ("m:eyes-0.12", "elisha", dict(s=0.0), 0.04), ("m:eyes-0.12", "glow", dict(vis=0.0), 0.04), *thing("m:eyes-0.12", "warm", 0.0, -2.1, 0.0, 1.0, 1.6, lit=0.0),
        ("m:eyes+0.10", "warm", dict(lit=1.0), 0.9), ("m:eyes+0.30", "helper", dict(eyes=0.0, head=(-0.12, 0, 0)), 0.30), ("m:eyes+0.65", "helper", dict(joy=1.0, head=(-0.30, 0, 0), arms=(-0.7, 0.45)), 0.5),
        # the mountain full of horses and chariots of fire
        *place("m:saw-0.15", "open", "helper", "elisha", things=(*ARMY, "host")), *army("m:saw-0.15"), *who("m:saw-0.15", "helper", 0.36, -1.75, PI - 0.10, arms="down"), *who("m:saw-0.15", "elisha", -0.36, -1.70, PI + 0.15), ("m:saw-0.15", "host", dict(look=0.0), 0.04), ("m:saw-0.10", "host", dict(look=1.0), 2.6),
        ("m:saw+0.55", "helper", dict(arms=(-1.3, 0.85), lean=0.10, head=(-0.25, 0, 0)), 0.5), ("m:mountain+0.5", "elisha", dict(head=(0, 0, -0.6)), 0.5), ("m:mountain+0.7", "helper", dict(head=(-0.2, 0, 0.55)), 0.4),
        *place("m:fhorses-0.12", "open", things=("fh", "host", "fh2")), ("m:fhorses-0.12", "host", dict(look=1.0), 0.04), *thing("m:fhorses-0.12", "fh", 0.10, -0.60, 0.55, 1.0), *thing("m:fhorses-0.12", "fh2", -0.98, 0.95, 0.75, 0.9), ("m:fhorses-0.08", "fh", dict(wave=1.0), 0.40), ("m:fhorses+0.62", "fh", dict(wave=0.0), 0.35), ("m:fhorses+0.2", "fh2", dict(look=-0.3), 0.3),
        *place("m:fire-0.22", "open", "helper", things=("fh", "fc", "fh2", "fc2", "host")), ("m:fire-0.22", "host", dict(look=1.0), 0.04), *thing("m:fire-0.22", "fh", -1.75, -0.35, PI2, 0.95), *thing("m:fire-0.22", "fc", 0.0, 0.0, hold="fh.robe"), *thing("m:fire-0.22", "fh2", -3.6, 0.55, PI2, 0.95), *thing("m:fire-0.22", "fc2", 0.0, 0.0, hold="fh2.robe"),
        ("m:fire-0.20", "fh", dict(x=2.7), 1.55), ("m:fire-0.20", "fh2", dict(x=2.1), 2.15), *who("m:fire-0.22", "helper", 0.05, -1.35, PI - 0.4, arms=(-2.6, 0.45), joy=1.0), *hop("m:fire+0.1", "helper", 5, 0.10, 0.16), ("m:fire+1.2", "helper", dict(face=PI2 - 0.9), 0.4),
        # they couldn't see a thing
        *place("b8-0.10", "open", "elisha", "s1", "s2", "s3"), *who("b8-0.10", "elisha", -0.62, -0.80, PI2 - 0.6, arms="pray", eyes=1.0, head=(0.1, 0, 0)), *who("b8-0.10", "s1", 0.10, 0.10, -0.2, armL=(-1.2, 0.1)), *who("b8-0.10", "s2", 0.78, 0.05, -0.3, armL=(-1.2, 0.1)), *who("b8-0.10", "s3", 0.45, 0.72, -0.2, armL=(-1.2, 0.1)),
        ("m:again+0.6", "elisha", dict(head=(-0.2, 0, 0), arms=(-1.7, 0.4), eyes=0.0), 0.5), *[(f"m:again+{1.2 + 0.12 * i:.2f}", f"s{i}", dict(eyes=1.0, head=(0, 0, 0)), 0.2) for i in (1, 2, 3)],
        *place("m:thing-1.05", "open", "s1", "s2", "s3", "s4", things=("h1",)), *who("m:thing-1.05", "s1", -1.15, -0.60, PI2 - 0.45, eyes=1.0), *who("m:thing-1.05", "s2", 0.42, -0.50, -PI2 + 0.45, eyes=1.0), *who("m:thing-1.05", "s3", -0.78, 0.75, 0.2, eyes=1.0), *who("m:thing-1.05", "s4", 0.28, 0.62, PI2 - 0.1, eyes=1.0), *thing("m:thing-1.05", "h1", 1.44, 0.62, -PI2 + 0.10, 0.95),
        *grope("m:thing-1.0", "s1", 6), *grope("m:thing-0.9", "s2", 6), *grope("m:thing-0.8", "s3", 6), ("m:thing-1.0", "s1", dict(x=-0.62, y=-0.52), 1.3), ("m:thing-1.0", "s2", dict(x=0.10, y=-0.50), 1.3), ("m:thing-0.95", "s4", dict(arms=(-1.75, -0.02)), 0.6), ("m:thing-0.30", "h1", dict(look=0.35), 0.3), ("m:thing+0.1", "h1", dict(look=-0.10), 0.3), ("m:thing+0.32", "s1", dict(x=-0.72, lean=0.12), 0.16), ("m:thing+0.32", "s2", dict(x=0.21, lean=0.12), 0.16),
        # follow me
        *place("m:follow-0.12", "open", "elisha", "s1", "s2"), *who("m:follow-0.12", "elisha", 0.42, -0.50, -0.25, joy=1.0, armR=(-1.6, 0.30)), *who("m:follow-0.12", "s1", -0.42, -0.42, PI2 - 0.25, eyes=1.0, arms=(-1.25, 0.15)), *who("m:follow-0.12", "s2", -1.10, -0.20, PI2 - 0.1, eyes=1.0, arms=(-1.35, 0.10)), ("m:follow+0.35", "elisha", dict(face=0.15, head=(0, 0, 0.2), wave=1.0, armR=(-2.2, 0.35)), 0.3),
        ("m:follow+0.9", "elisha", dict(wave=0.0, armR=(0.55, 0.35), face=PI2 - 0.25), 0.4), *[(f"m:follow+0.6", n, dict(head=(0, 0, 0.35)), 0.3) for n in ("s1", "s2")],
        *place("m:led-0.12", "open", "elisha", "s1", "s2", "s3", "s4", "s5"), *who("m:led-0.12", "elisha", -0.10, -0.40, PI2, joy=1.0, armR=(-0.4, 0.2)), *[k for i in range(5) for k in who("m:led-0.12", f"s{i + 1}", -0.76 - 0.62 * i, -0.40, PI2, eyes=1.0, arms=(-1.42, 0.0), head=(-0.10, 0, 0))], ("m:led-0.10", "elisha", dict(x=1.12), 2.05), *[("m:led-0.10", f"s{i + 1}", dict(x=0.46 - 0.62 * i), 2.05) for i in range(5)],
        *place("m:city-0.12", "city", "elisha", "s1", "s2", "s3"), *who("m:city-0.12", "elisha", 0.0, 0.05, PI, joy=1.0), *[k for i in range(3) for k in who("m:city-0.12", f"s{i + 1}", 0.0, -0.62 - 0.60 * i, PI, eyes=1.0, arms=(-1.42, 0.0))], ("m:city-0.10", "elisha", dict(y=1.35), 1.9), *[("m:city-0.10", f"s{i + 1}", dict(y=0.68 - 0.60 * i), 1.9) for i in range(3)],
        # should I strike them down?
        *place("b9-0.10", "hall", "israel", "elisha", "s1", "s2", "s3", things=("sword",)), *who("b9-0.10", "s1", 0.42, 0.75, -0.45, arms=(-2.5, 0.30), sad=1.0), *who("b9-0.10", "s2", 1.02, 0.60, -0.75, arms=(-2.5, 0.12), sad=1.0), *who("b9-0.10", "s3", 0.98, 1.22, -0.45, arms=(-2.5, 0.30), sad=1.0), *who("b9-0.10", "israel", -0.42, 0.20, 0.55, armR=(-1.6, 0.18), proud=0.6), *who("b9-0.10", "elisha", -1.0, 0.55, PI2 - 0.4),
        ("b9-0.10", "sword", dict(vis=1.0, hold="israel.R", x=0.0, y=0.0, z=0.02, s=0.92), 0.04), ("m:strike-0.3", "israel", dict(armR=(-2.45, 0.22), joy=0.5), 0.3), *[(f"m:strike+{0.02 + 0.22 * i:.2f}", "israel", dict(lean=0.08 if i % 2 else -0.05), 0.22) for i in range(6)], *shake("m:strike-0.2", "s1", 14, 0.10, 0.10), *shake("m:strike-0.1", "s3", 14, 0.10, 0.10),
        ("m:strike+1.2", "israel", dict(head=(0, 0, -0.75), lean=0.0), 0.35),
        *place("m:no-0.30", "hall", "israel", "elisha", things=("sword",)), *who("m:no-0.30", "israel", 0.36, 0.25, -PI2 + 0.55, armR=(-2.2, 0.22)), *who("m:no-0.30", "elisha", -0.34, 0.22, PI2 - 0.45, armL=(-1.0, 0.45)), ("m:no-0.30", "sword", dict(vis=1.0, hold="israel.R", x=0.0, y=0.0, z=0.02, s=0.92), 0.04), *shake("m:no-0.12", "elisha", 8, 0.26, 0.13), ("m:no+0.3", "israel", dict(armR=(-0.85, 0.70), head=(0, 0.22, 0)), 0.5),
        ("m:give-0.25", "elisha", dict(joy=1.0, armL=(-1.15, 0.0), armR=(-1.15, 0.0)), 0.35), ("m:give-0.22", "loaf", dict(vis=1.0, hold="elisha.robe", x=0.0, y=-0.45, z=0.62, s=0.3, rz=0.0), 0.04), ("m:give-0.18", "loaf", dict(s=1.45), 0.25), ("m:eat-0.15", "sword", dict(vis=0.0), 0.04), ("m:eat-0.15", "loaf", dict(hold="israel.robe", x=0.0, y=-0.46, z=0.66), 0.04), ("m:eat-0.17", "israel", dict(arms=(-1.15, 0.06), head=(0.35, 0, 0)), 0.04),
        ("m:eat-0.1", "elisha", dict(arms="down", armR=(-1.3, 0.2)), 0.3), ("m:eat+0.45", "israel", dict(head=(-0.05, 0.25, -0.45)), 0.4),
        # a great big feast
        *place("b10-0.10", "feast", "israel", "s1", "s2", "s3", "s4", "elisha", things=("loaf1", "loaf2", "h1", "basket")), *[k for i, x in enumerate((-0.84, -0.28, 0.28, 0.84)) for k in who("b10-0.10", f"s{i + 1}", x, 0.55, -0.12 * (i - 1.5), arms=(-1.25, -0.02), joy=1.0)], *who("b10-0.10", "israel", -1.02, -0.45, PI2 - 0.55, arms=(-1.10, 0.10), joy=1.0), *who("b10-0.10", "elisha", 1.02, -0.42, -0.6, joy=1.0, s=0.0),
        *thing("b10-0.10", "basket", 0.0, -0.46, 0.0, 0.9, 0.50, hold="israel.robe"), *thing("b10-0.10", "loaf1", 0.0, -0.43, 0.0, 1.1, 0.72, hold="s1.robe"), *thing("b10-0.10", "loaf2", 0.0, -0.43, 0.0, 1.1, 0.72, hold="s3.robe"), ("b10-0.05", "israel", dict(x=-0.62, y=-0.50), 1.2), *thing("b10-0.10", "h1", 1.80, -0.36, -PI2 - 0.18, 0.95),
        ("b10+0.6", "h1", dict(look=0.55, x=1.52), 0.6), *[(f"b10+{1.3 + 0.3 * i:.2f}", "h1", dict(look=0.55 if i % 2 else 0.38), 0.3) for i in range(8)], *nod("b10+0.2", "s1", 26, 0.20, 0.13), *nod("b10+0.3", "s3", 26, 0.20, 0.13), ("b10+0.4", "s2", dict(armR=(-2.6, 0.35)), 0.4), *hop("b10+0.4", "s2", 5, 0.06, 0.17), ("m:feast+0.3", "s4", dict(head=(0.1, 0, 0.7), face=0.5), 0.4), ("m:feast+1.0", "s4", dict(arms=(-2.4, 0.3)), 0.3),
        # home, and they never came back
        *place("m:home-0.55", "open", "s1", "s2", "s3", "helper", things=("loaf1", "loaf2", "h1")), *who("m:home-0.55", "helper", -0.46, -0.72, PI - 0.9, armL=(-2.4, 0.4), wave=1.0, joy=1.0), *who("m:home-0.55", "s1", 0.05, 0.35, PI2 + 0.35, arms=(-1.10, 0.12), joy=1.0), *who("m:home-0.55", "s2", 0.72, 0.62, PI2 + 0.35, joy=1.0), *who("m:home-0.55", "s3", 0.62, -0.02, PI2 + 0.1, arms=(-1.10, 0.12), joy=1.0),
        *thing("m:home-0.55", "loaf1", 0.0, -0.45, 0.0, 1.3, 0.62, hold="s1.robe"), *thing("m:home-0.55", "loaf2", 0.0, -0.45, 0.0, 1.3, 0.62, hold="s3.robe"), *thing("m:home-0.55", "h1", -0.65, 0.95, PI2 + 0.1, 0.95), ("m:home-0.50", "s1", dict(x=0.85, y=0.62), 1.9), ("m:home-0.50", "s2", dict(x=1.60, y=0.90), 1.9), ("m:home-0.50", "s3", dict(x=1.5, y=0.12), 1.9), ("m:home-0.50", "h1", dict(x=0.10, y=1.05), 1.9), ("m:home+0.1", "s2", dict(armL=(-2.4, 0.4), head=(0, 0, -0.9)), 0.4),
        *place("m:never-0.40", "tent", "syria", "s1", "s2", things=("loaf1", "loaf2")), *who("m:never-0.40", "syria", -0.05, 0.74, 0.0, armR=(-1.05, -0.25), armL="hips", head=(0, 0, 0.65)), *who("m:never-0.40", "s1", 0.80, 0.58, -0.50, arms=(-1.12, 0.12)), *who("m:never-0.40", "s2", -0.88, 0.56, 0.50, arms=(-1.12, 0.12)), *thing("m:never-0.40", "loaf1", 0.0, -0.44, 0.0, 1.2, 0.66, hold="s1.robe"), *thing("m:never-0.40", "loaf2", 0.0, -0.44, 0.0, 1.2, 0.66, hold="s2.robe"),
        *shake("m:never-0.05", "s1", 11, 0.32, 0.14), *shake("m:never+0.0", "s2", 11, 0.32, 0.14), ("m:never+0.35", "syria", dict(head=(0, 0, -0.65)), 0.35), ("m:never+0.9", "syria", dict(head=(0.35, 0, 0), sad=1.0, armR="down"), 0.35),
        # who is standing with you?
        *place("b11-0.10", "open", "boy", things=("host",)), ("b11-0.10", "host", dict(look=0.0), 0.04), *who("b11-0.10", "boy", 0.0, -1.15, 0.0, s=1.0, sad=1.0, arms="down", head=(0.18, 0, 0)), ("m:feel+0.6", "boy", dict(head=(0.15, 0, 0.45)), 0.5), ("m:feel+1.2", "boy", dict(head=(0.15, 0, -0.45)), 0.5), ("m:who-0.2", "boy", dict(head=(0.05, 0, 0)), 0.4),
        ("m:who-0.1", "host", dict(look=1.0), 3.0), ("m:see+0.45", "boy", dict(head=(-0.05, 0, 0.6), sad=0.0), 0.35), ("m:see+0.95", "boy", dict(face=PI - 0.35, head=(-0.25, 0, 0)), 0.6), ("m:see+1.6", "boy", dict(arms=(-2.3, 0.55), joy=1.0), 0.4), *hop("m:see+1.75", "boy", 4, 0.09, 0.17), ("m:see+3.2", "boy", dict(face=0.0, arms=(-0.4, 0.4), head=(0, 0, 0)), 0.5),
    ],
    shots=[
        ("m:lunch-0.45", (0.0, 0.0, 0.92), -90, 5, 5.2, 45, 0.10),
        ("b1-0.08", (0.0, 0.0, 0.76), -90, 7, 4.9, 45, 0.06),
        ("m:secret-0.50", (0.0, 0.2, 0.86), -90, 8, 4.8, 45, 0.06),
        ("m:god-0.15", (-0.10, 0.6, 1.02), -84, 4, 2.3, 47, 0.12),
        ("m:told-0.15", (0.22, -0.2, 0.98), -90, 4, 4.4, 45, 0.08),
        ("b2-0.08", (0.10, 0.4, 0.92), -90, 4, 3.4, 46, 0.10),
        ("m:horses-0.12", (0.0, 0.0, 1.05), -90, 6, 5.4, 45, 0.08),
        ("m:chariots-0.12", (0.12, -0.6, 0.95), -84, 4, 3.6, 46, 0.12),
        ("m:soldiers-0.12", (-0.20, -0.6, 0.84), -88, 5, 4.8, 45, 0.04),
        ("b3-0.08", (0.0, -0.1, 0.80), -90, 21, 7.8, 45, 0.12),
        ("m:opened+0.72", (NX + 0.05, 0.2, 0.82), -90, 5, 4.4, 45, 0.10),
        ("m:ohno-0.12", (0.0, 0.8, 0.95), -90, 6, 5.6, 45, 0.14),
        ("m:do-0.62", (0.10, -0.5, 0.98), -90, 2, 2.2, 48, 0.12),
        ("b4-0.10", (-0.12, -0.2, 0.80), -90, 5, 4.1, 45, 0.04),
        ("m:more-0.15", (0.10, -0.5, 0.94), -90, 3, 3.0, 47, 0.10),
        ("b5-0.10", (0.0, -0.4, 1.02), -88, 1, 3.7, 46, 0.06),
        ("b6-0.10", (0.0, -0.4, 0.86), -90, 5, 4.4, 45, 0.10),
        ("m:eyes-0.12", (0.0, -0.4, 1.02), -90, 4, 3.8, 46, 0.12),
        ("m:saw-0.15", (0.0, -0.6, 1.08), -90, 1, 1.75, 50, 0.16),
        ("m:fhorses-0.12", (0.0, 0.8, 1.42), -90, 7, 6.9, 45, 0.06),
        ("m:fire-0.22", (0.0, -0.3, 0.98), -86, 1, 3.6, 45, 0.10),
        ("b8-0.10", (0.0, 0.2, 1.16), -90, 4, 5.4, 45, 0.05),
        ("m:thing-1.05", (0.04, -0.2, 0.86), -90, 5, 4.5, 45, 0.08),
        ("m:follow-0.12", (-0.10, -0.2, 0.80), -90, 6, 5.0, 45, 0.06),
        ("m:led-0.12", (0.0, -0.4, 0.94), -90, 3, 3.6, 46, 0.08),
        ("m:city-0.12", (0.02, -0.3, 0.80), -90, 6, 5.6, 45, 0.06),
        ("b9-0.10", (0.0, 0.2, 1.10), -90, 8, 5.4, 45, 0.10),
        ("m:no-0.30", (0.05, 0.3, 0.90), -90, 5, 4.7, 45, 0.08),
        ("m:eat-0.17", (0.0, 0.1, 0.96), -90, 3, 3.2, 47, 0.06),
        ("b10-0.10", (0.30, 0.2, 1.02), -96, 2, 2.4, 48, 0.10),
        ("m:home-0.55", (0.12, 0.1, 0.80), -90, 8, 5.2, 45, 0.08),
        ("m:never-0.40", (0.20, 0.2, 0.84), -90, 6, 5.5, 45, 0.05),
        ("b11-0.10", (0.0, 0.2, 0.86), -90, 7, 4.4, 45, 0.08),
        ("m:who-0.25", (0.0, -1.0, 0.66), -90, 4, 2.7, 47, 0.10),
        (None, (0.0, 0.4, 1.36), -90, 5, 6.6, 45, 0.08),
    ],
    sfx=[("0.30", "stomp.wav", 0.10), ("m:lunch-0.1", "ding.wav", 0.05), ("m:god+0.1", "sparkle.wav", 0.10), ("m:chariots", "crowd_walk.wav", 0.12), ("m:soldiers", "stomp.wav", 0.14), ("m:opened-0.5", "clonk.wav", 0.10), ("m:opened+0.75", "stomp.wav", 0.18), ("m:two", "boing.wav", 0.05), ("m:saw-0.05", "fire_roar.wav", 0.16),
         ("m:fhorses", "fire_roar.wav", 0.10), ("m:thing+0.32", "clonk.wav", 0.16), ("m:follow+0.3", "ding.wav", 0.05), ("m:give-0.2", "ding.wav", 0.06), ("m:who-0.1", "fire_roar.wav", 0.14), ("m:never+0.9", "slide-down.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
