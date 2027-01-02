"""Little Lamb Stories EP125: "out came this calf" (Exodus 32). Family-friendly: the punishment is left out, the climb back up the mountain is told."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tnA", "tnB"), mount=("sin",), out=())
WHO = ("mos", "aar", "w1", "m1", "m2", "pip")
RINGS = tuple(f"r{i}" for i in range(7))
THINGS = ("calf", "folk", "fireA", "potA", "goldA", "tab1", "beamL", "stfM") + RINGS
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])
    if st.state["fireA"]["vis"] > 0.5:
        for i, o in enumerate(x for x in st.family(st.A["fireA"]["root"]) if x.type == "MESH" and "_t" in x.name):
            if "z0" not in o:
                o["z0"] = o.scale.z
            o.scale.z = o["z0"] * (1.0 + 0.15 * math.sin(9.0 * t + 2.1 * i))
            o.rotation_euler.y = 0.09 * math.sin(6.0 * t + 1.7 * i)


def camp(t):
    return thing(t, "tnA", -1.12, 3.0, 0.22, 0.80) + thing(t, "tnB", 1.18, 3.2, -0.22, 0.80)


def mount(t):
    return thing(t, "sin", 0.35, 3.3)


def pop(t, x, y, s=0.62, z=0.0):
    """A calf jumps out of the fire, all by itself."""
    return thing(t, "calf", x, y, 0.0, 0.02, z) + [(f"{t}+0.03", "calf", dict(s=s * 1.12, z=z + 0.55), 0.20), (f"{t}+0.25", "calf", dict(s=s, z=z), 0.18), (f"{t}+0.45", "calf", dict(sz=0.90), 0.08), (f"{t}+0.55", "calf", dict(sz=1.0), 0.10)]


EP = dict(
    slug="excuse", title="THE WORST EXCUSE EVER", ref="Exodus 32",
    verse=["\u201cThen I cast it into the fire,", "and there came out this calf.\u201d"],
    verse_ref="EXODUS 32:24 (KJV)",
    vo=dict(
        text=("This might be the worst excuse in the whole Bible.\n"
              "Moses was up on a mountain, talking with God. And he was gone for forty days.\n"
              "And the people got tired of waiting. \"Make us a god,\" they told his brother, Aaron. \"One that we can see.\"\n"
              "So Aaron said, \"Give me your gold earrings.\" And he melted them. And he made a calf, out of gold.\n"
              "And they danced around it! \"This is the god who saved us!\"\n"
              "And then... Moses came down. And he saw it. And he asked his brother, \"What did they do to you, that you did this?\"\n"
              "And Aaron said, \"Well... they gave me the gold. And I threw it in the fire. And... out came this calf.\"\n"
              "Out came this calf! All by itself!\n"
              "And Moses was so angry. But the next day, he climbed back up that mountain. And he asked God to forgive them.\n"
              "What's the worst excuse that you ever used?"),
        beats=["This might be the", "Moses was up on", "And the people got", "So Aaron said, \"Give", "And they danced around", "And then... Moses came", "And Aaron said, \"Well...", "Out came this calf!", "And Moses was so", "What's the worst excuse"],
        marks={"whole": "in the whole", "forty": "And he was gone", "make": "\"Make us", "one": "\"One that we", "give": "\"Give me your", "melt": "And he melted", "calf": "And he made", "god": "\"This is the god", "came": "Moses came down", "saw": "And he saw", "asked": "And he asked his", "what": "\"What did", "well": "\"Well", "threw": "And I threw", "out": "out came this calf.\"", "itself": "All by itself", "next": "But the next day", "forgive": "And he asked God", "used": "that you ever"},
        hold=3.6),
    music=dict(sad="m:came", resolve="m:next"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:next-0.12", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:forty+0.2", "b2-0.15", "40 DAYS")],
    clip_ok=[(n, "*") for n in THINGS + ("tnA", "tnB", "sin")],
    touch=[("m1", "w1"), ("m2", "w1"), ("m1", "m2")],
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        mos=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), s=0.0), aar=dict(preset="elder", robe=(0.36, 0.46, 0.60), cloth=(0.92, 0.88, 0.78), s=0.0), w1=dict(preset="woman1", s=0.0), m1=dict(preset="man4", robe=(0.56, 0.36, 0.24), s=0.0), m2=dict(preset="man3", robe=(0.44, 0.48, 0.34), beard=False, s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tnA=dict(kind="camptent", vis=0.0), tnB=dict(kind="camptent", vis=0.0, args=dict(col=(0.30, 0.27, 0.24))), sin=dict(kind="sinai", vis=0.0), calf=dict(kind="goldcalf", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6), (0.88, 5)), s=0.76, gap=0.50)),
        fireA=dict(kind="fire", vis=0.0, args=dict(spots=((0, 0, 0.46), (-0.16, 0.05, 0.34), (0.16, 0.04, 0.36), (0.02, -0.10, 0.26)))), potA=dict(kind="cookpot", vis=0.0, args=dict(food=False)), goldA=dict(kind="fill", vis=0.0, args=dict(r=0.185, mat="gold")), tab1=dict(kind="tablet", vis=0.0), stfM=dict(kind="staff", vis=0.0),
        beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.55, r1=0.24, power=46.0, a=0.10)), **{n: dict(kind="earring", vis=0.0) for n in RINGS}, fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the worst excuse in the whole Bible
        *place("0", "camp", "aar", things=("calf",)), *camp("0"), *who("0", "aar", -0.42, 0.0, 0.10, arms=(-0.55, 0.85)), *thing("0", "calf", 0.55, 0.20, -0.15, 0.85), ("0.6", "aar", dict(head=(0, 0, 0.7)), 0.3), ("1.4", "aar", dict(head=(0, 0, 0)), 0.3), ("m:whole-0.1", "aar", dict(arms=(-0.75, 1.10), z=0.04), 0.25), ("m:whole+0.5", "aar", dict(z=0.0), 0.2),
        # up on the mountain, forty days
        *place("b1-0.10", "mount", "mos", things=("beamL", "stfM")), *mount("b1-0.10"), *who("b1-0.10", "mos", -0.10, 0.0, PI - 0.25, head=(-0.22, 0, 0)), *held("b1-0.10", "stfM", "mos.R", 0.0, -0.02, 0.0, 0.85), *thing("b1-0.10", "beamL", 0.35, 2.0, 0.0, 1.0), ("b1+0.4", "mos", dict(armL=(-1.5, 0.4)), 0.4),
        # the people got tired of waiting
        *place("b2-0.10", "camp", "aar", "w1", "m1", "m2"), *camp("b2-0.10"), *who("b2-0.10", "aar", 0.62, -0.10, -PI2 + 0.55), *who("b2-0.10", "m1", -0.30, 0.0, PI2 - 0.5, sad=0.6, arms="hips"), *who("b2-0.10", "w1", -0.78, 0.22, PI2 - 0.6, sad=0.6), *who("b2-0.10", "m2", 0.16, 0.85, PI2 - 0.9, sad=0.6), ("m:make-0.05", "m1", dict(armL=(-1.6, 0.2), armR="down"), 0.25), ("m:make+0.2", "w1", dict(armL=(-2.0, 0.3)), 0.25), ("m:one-0.05", "m1", dict(face=0.55, head=(0, 0, 0.40), armL=(-2.30, 0.10)), 0.25), ("m:one+0.1", "aar", dict(x=0.72, arms=(-0.9, 0.5), head=(0, 0, 0.2)), 0.3),
        # give me your gold earrings
        *place("b3-0.10", "camp", "aar", things=("fireA", "potA", "goldA") + RINGS), *camp("b3-0.10"), *who("b3-0.10", "aar", 0.0, 0.62, 0.0, arms=(-1.35, 0.35)), *thing("b3-0.10", "potA", 0.0, 0.0, 0.0, 1.25), *thing("b3-0.10", "fireA", 0.0, 0.05, 0.0, 0.80), *thing("b3-0.10", "goldA", 0.0, 0.0, 0.0, 1.25, 0.10),
        *[k for i, n in enumerate(RINGS) for k in thing("b3-0.10", n, (-1.6 if i % 2 else 1.6), -0.10, 0.0, 1.5, 0.75 + 0.05 * i) + [(f"m:give+{0.05 + 0.22 * i:.2f}", n, dict(x=(-0.45 if i % 2 else 0.45), z=1.02, ry=2.0 + i), 0.26), (f"m:give+{0.32 + 0.22 * i:.2f}", n, dict(x=0.03 * (i % 3 - 1), y=0.0, z=0.52, ry=4.0 + i), 0.20), (f"m:give+{0.53 + 0.22 * i:.2f}", n, dict(vis=0.0), 0.02)]],
        ("m:melt-0.3", "goldA", dict(z=0.500), 0.7), ("m:melt+0.0", "aar", dict(arms=(-1.1, -0.1)), 0.3),
        *place("m:calf-0.12", "camp", "aar", things=("calf",)), *camp("m:calf-0.12"), *who("m:calf-0.12", "aar", -0.60, 0.18, 0.45, arms=(-1.35, 0.10)), *thing("m:calf-0.12", "calf", 0.30, 0.0, -0.10, 0.05), ("m:calf+0.2", "calf", dict(s=0.95), 0.45), ("m:calf+0.8", "aar", dict(arms=(-1.6, 0.7), joy=0.6), 0.3),
        # and they danced around it
        *place("b4-0.10", "camp", things=("calf", "folk")), *camp("b4-0.10"), *thing("b4-0.10", "calf", 0.0, -0.25, 0.0, 1.05), *thing("b4-0.10", "folk", 0.0, 0.62), ("b4+0.0", "folk", dict(look=1.5), 0.2),
        # Moses came down
        *place("b5-0.10", "mount", "mos", things=("tab1",)), *mount("b5-0.10"), *who("b5-0.10", "mos", 0.15, 1.35, 0.0, armL=(-0.95, -0.15)), *held("b5-0.10", "tab1", "mos.L", -0.12, -0.12, -0.12, 0.95), ("b5+0.0", "mos", dict(y=0.0, x=0.0), 1.9), ("m:saw-0.05", "mos", dict(head=(-0.05, 0, 0.0), armR=(-2.05, -0.42)), 0.25),
        *place("m:asked-0.12", "camp", "mos", "aar", things=("calf",)), *camp("m:asked-0.12"), *who("m:asked-0.12", "mos", -0.45, 0.0, PI2 - 0.45), *who("m:asked-0.12", "aar", 0.45, 0.05, -PI2 + 0.55, head=(0.18, 0, 0)), *thing("m:asked-0.12", "calf", 0.05, 1.05, 0.0, 0.85), ("m:what-0.05", "mos", dict(armL=(-1.55, 0.25), lean=0.06), 0.3), ("m:what+1.6", "aar", dict(head=(0.12, 0, 0.5)), 0.35),
        # well...
        *place("b6-0.10", "camp", "aar"), *camp("b6-0.10"), *who("b6-0.10", "aar", 0.0, 0.0, 0.0, head=(0.10, 0, -0.55), sad=0.3), ("m:well+0.3", "aar", dict(head=(0.05, 0, 0.55)), 0.35), ("m:well+0.9", "aar", dict(head=(0, 0, 0), arms=(-0.8, 0.45)), 0.3),
        *place("m:threw-0.12", "camp", "aar", things=("fireA",) + RINGS[:3]), *camp("m:threw-0.12"), *who("m:threw-0.12", "aar", -0.55, 0.10, 0.70, armR=(-2.60, 0.10)), *thing("m:threw-0.12", "fireA", 0.45, 0.0, 0.0, 1.10), ("m:threw+0.06", "aar", dict(armR=(-2.85, 0.10)), 0.16), ("m:threw+0.24", "aar", dict(armR=(-1.25, 0.10)), 0.20),
        # he holds them up in his fist, swings, and only then do they fly
        *[k for i, n in enumerate(RINGS[:3]) for k in held("m:threw-0.12", n, "aar.R", 0.025 * (i - 1), -0.05, 0.045 + 0.02 * (i % 2), 1.5) + [(f"m:threw+{0.34 + 0.03 * i:.2f}", n, dict(hold=None, x=-0.13, y=-0.06, z=0.95 + 0.03 * i), 0.02), (f"m:threw+{0.37 + 0.05 * i:.2f}", n, dict(x=0.16, y=-0.03, z=1.16 + 0.06 * i, ry=3.0), 0.20), (f"m:threw+{0.58 + 0.05 * i:.2f}", n, dict(x=0.45, y=0.0, z=0.28, ry=5.0), 0.22), (f"m:threw+{0.81 + 0.05 * i:.2f}", n, dict(vis=0.0), 0.02)]],
        ("m:threw+1.0", "aar", dict(head=(0, 0, 0.3)), 0.3), *pop("m:out-0.02", 0.45, -0.14, 0.62, 0.10), ("m:out+0.3", "aar", dict(arms=(-0.75, 1.0), face=0.2, z=0.04), 0.25), ("m:out+0.9", "aar", dict(z=0.0), 0.2),
        # all by itself!
        *place("b7-0.10", "camp", things=("calf", "fireA")), *camp("b7-0.10"), *thing("b7-0.10", "fireA", 0.0, 0.40, 0.0, 1.25), *thing("b7-0.10", "calf", 0.0, 0.0, 0.0, 1.10), *[(f"m:itself+{0.0 + 0.36 * i:.2f}", "calf", dict(z=0.16, rz=0.25 if i % 2 else -0.25), 0.17) for i in range(4)], *[(f"m:itself+{0.18 + 0.36 * i:.2f}", "calf", dict(z=0.0), 0.15) for i in range(4)],
        # he was so angry; but the next day he climbed back up
        *place("b8-0.10", "camp", "mos", "aar"), *camp("b8-0.10"), *who("b8-0.10", "mos", -0.42, 0.0, PI2 - 0.55, arms="hips", sad=0.8), *who("b8-0.10", "aar", 0.48, 0.05, -0.35, head=(0.35, 0, 0), sad=0.8), *shake("b8+0.3", "mos", 4, 0.22, 0.14),
        *place("m:next-0.12", "mount", "mos", things=("beamL", "stfM")), *mount("m:next-0.12"), *who("m:next-0.12", "mos", -0.20, -0.35, PI - 0.25), *held("m:next-0.12", "stfM", "mos.R", 0.0, -0.02, 0.0, 0.85), *thing("m:next-0.12", "beamL", 0.35, 2.0, 0.0, 1.0), ("m:next-0.05", "mos", dict(x=0.05, y=0.75), 1.8),
        *place("m:forgive-0.12", "mount", "mos", things=("beamL",)), *mount("m:forgive-0.12"), *who("m:forgive-0.12", "mos", 0.0, 0.0, 0.35, kneel=1.0, arms="pray", head=(-0.22, 0, 0)), *thing("m:forgive-0.12", "beamL", 0.0, 0.60, 0.0, 1.0),
        # your worst excuse
        *place("b9-0.10", "camp", "pip", things=("calf",)), *camp("b9-0.10"), *thing("b9-0.10", "calf", 0.48, 0.20, -0.20, 0.72), *pip("b9-0.10", -0.38, -0.25, 0.15, s=0.70), ("m:used-0.3", "pip", dict(face=0.75), 0.25), ("m:used+0.5", "pip", dict(face=0.0), 0.3), *nod("m:used+1.0", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.0, 0.98), -90, 5, 4.4, 45, 0.08),
        ("b2-0.10", (0.10, 0.6, 1.30), -90, 4, 5.9, 45, 0.10),
        ("b3-0.10", (0.0, 0.1, 0.98), -90, 5, 4.9, 45, 0.06),
        ("m:calf-0.12", (0.0, 0.0, 0.86), -90, 8, 4.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.0, 0.90), -90, 5, 4.2, 45, 0.05),
        ("b5-0.10", (0.0, 0.2, 0.92), -90, 6, 5.2, 45, 0.10),
        ("m:asked-0.12", (0.10, 0.6, 1.20), -90, 4, 5.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.96), -90, 5, 4.0, 45, 0.06),
        ("m:threw-0.12", (0.0, 0.0, 1.00), -90, 3, 3.1, 45, 0.05),
        ("b7-0.10", (0.0, 0.0, 0.90), -90, 6, 4.3, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.80), -90, 5, 3.8, 45, 0.08),
        ("m:next-0.12", (0.0, 0.0, 0.96), -90, 5, 4.0, 45, 0.05),
        ("m:forgive-0.12", (0.10, 0.6, 1.25), -90, 4, 5.6, 45, 0.06),
        ("b9-0.10", (0.0, 0.0, 0.96), -90, 4, 4.4, 45, 0.06),
        (None, (0.0, 0.0, 0.66), -90, 6, 4.2, 45, 0.06),
    ],
    sfx=[("m:give+0.4", "clink.wav", 0.05), ("m:give+0.9", "clink.wav", 0.05), ("m:give+1.4", "clink.wav", 0.05), ("m:calf+0.3", "sparkle.wav", 0.05), ("b4+0.0", "crowd_shout.wav", 0.06), ("m:saw+0.0", "clonk.wav", 0.05), ("m:out+0.0", "boing.wav", 0.09), ("m:itself+0.0", "boing.wav", 0.06), ("m:itself+0.36", "boing.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
