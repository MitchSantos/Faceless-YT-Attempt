"""Little Lamb Stories EP135: five sisters say it out loud (Numbers 27:1-7). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(camp=("tnA", "tnB"), out=())
SIS = ("s1", "s2", "s3", "s4", "s5")
WHO = SIS + ("mos", "prs", "l1", "l2", "m1", "m2", "gA", "gB", "gC", "pip")
PL = ("pl1", "pl2", "pl3", "pl4", "pl5")
THINGS = PL + ("stfM", "beamL", "folk", "tab1", "nope")
place = places(SETS, WHO, THINGS)
POS = ((-0.86, 0.10, 0.18), (-0.44, 0.42, 0.10), (0.0, 0.05, 0.0), (0.44, 0.42, -0.10), (0.86, 0.10, -0.18))


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])


def camp(t):
    return thing(t, "tnA", -1.45, 3.6, 0.15, 0.95) + thing(t, "tnB", 1.50, 3.9, -0.15, 0.95)


def sis(t, dx=0.0, dy=0.0, turn=0.0, k=1.0, **ch):
    return [q for n, (x, y, f) in zip(SIS, POS) for q in who(t, n, dx + x * k, dy + y, f + turn, **ch)]


def mos(t, x, y, face, **ch):
    return who(t, "mos", x, y, face, **ch) + held(t, "stfM", "mos.R", 0.0, -0.02, 0.0, 0.95)


EP = dict(
    slug="sisters", title="THAT'S NOT FAIR", ref="Numbers 27",
    verse=["\u201cThe daughters of", "Zelophehad speak right.\u201d"],
    verse_ref="NUMBERS 27:7 (KJV)",
    vo=dict(
        text=("Five sisters stood up, in front of everybody. And they said, \"That's not fair.\"\n"
              "Their names were Mahlah, Noah, Hoglah, Milcah, and Tirzah. Yes. In this story, Noah is a girl.\n"
              "Their father had died. And soon, every family was going to get some land. But it went to the sons. And he didn't have any sons.\n"
              "So they would get nothing.\n"
              "And they didn't whisper about it. They went to Moses. And the priest. And all the leaders. And everybody was watching.\n"
              "\"Why should our father's name disappear, just because he had no sons? Give us land, too!\"\n"
              "And Moses didn't know what to say. So he asked God.\n"
              "And God said... \"They're right.\"\n"
              "And he made a new rule. Not just for the five of them. For every girl like them.\n"
              "When did you stand up and say, \"That's not fair\"?"),
        beats=["Five sisters stood up,", "Their names were Mahlah,", "Their father had died.", "So they would get", "And they didn't whisper", "\"Why should our father's", "And Moses didn't know", "And God said... \"They're", "And he made a", "When did you stand"],
        marks={"said": "And they said", "fair": "\"That's not", "names": "Mahlah", "noah": "Noah,", "hog": "Hoglah", "mil": "Milcah", "tir": "and Tirzah", "yes": "Yes.", "girl": "Noah is a girl", "soon": "And soon", "sons": "But it went", "didnt": "And he didn't have", "went": "They went to", "priest": "And the priest", "leaders": "And all the", "watching": "And everybody was", "dis": "disappear", "give": "Give us land", "asked": "So he asked", "right": "\"They're right", "rule": "And he made a", "five": "Not just for", "every": "For every girl", "fair2": "and say, \"That's"},
        hold=3.6),
    music=dict(sad="b2", resolve="m:right"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("b3-0.10", "dusk", 0.04), ("b4-0.10", "story", 0.04), ("m:asked-0.12", "dusk", 0.04), ("b8-0.10", "morning", 0.04), ("b9-0.10", "story", 0.04)],
    labels=[("m:names-0.05", "m:noah-0.05", "MAHLAH"), ("m:noah-0.02", "m:hog-0.05", "NOAH"), ("m:hog-0.02", "m:mil-0.05", "HOGLAH"), ("m:mil-0.02", "m:tir-0.05", "MILCAH"), ("m:tir+0.0", "m:yes-0.10", "TIRZAH")],
    clip_ok=[(n, "*") for n in THINGS + ("tnA", "tnB")],
    touch=[(a, b) for i, a in enumerate(SIS) for b in SIS[i + 1:]] + [("mos", "prs"), ("l1", "l2"), ("l1", "prs"), ("l2", "mos"), ("m1", "m2")],
    set=dict(desert=True, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        s1=dict(preset="woman1", robe=(0.60, 0.17, 0.13), brows=True, s=0.0), s2=dict(preset="woman2", robe=(0.16, 0.32, 0.52), cloth=(0.86, 0.76, 0.56), brows=True, s=0.0), s3=dict(preset="woman3", robe=(0.16, 0.40, 0.28), brows=True, s=0.0), s4=dict(preset="woman1", robe=(0.44, 0.22, 0.46), cloth=(0.80, 0.70, 0.60), brows=True, s=0.0), s5=dict(preset="woman2", robe=(0.72, 0.50, 0.14), brows=True, s=0.0),
        mos=dict(preset="elder", robe=(0.52, 0.33, 0.22), cloth=(0.80, 0.70, 0.52), skin=(0.60, 0.41, 0.27), beard_col=(0.86, 0.83, 0.77), sash=(0.30, 0.18, 0.11), brows=True, s=0.0), prs=dict(preset="elder", robe=(0.36, 0.46, 0.60), cloth=(0.92, 0.88, 0.78), beard_col=(0.30, 0.20, 0.12), brows=True, s=0.0), l1=dict(preset="man1", brows=True, s=0.0), l2=dict(preset="man3", brows=True, s=0.0), m1=dict(preset="man4", robe=(0.34, 0.42, 0.30), brows=True, s=0.0), m2=dict(preset="man2", brows=True, s=0.0),
        gA=dict(preset="girl", h=0.72, s=0.0), gB=dict(preset="girl", h=0.72, robe=(0.20, 0.42, 0.52), hair=(0.10, 0.07, 0.06), s=0.0), gC=dict(preset="girl", h=0.72, robe=(0.62, 0.20, 0.16), hair=(0.42, 0.22, 0.10), s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        tnA=dict(kind="camptent", vis=0.0), tnB=dict(kind="camptent", vis=0.0, args=dict(col=(0.42, 0.30, 0.22))), stfM=dict(kind="staff", vis=0.0), beamL=dict(kind="beam", vis=0.0, args=dict(h=4.4, r0=0.62, r1=0.26, power=46.0, a=0.10)), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.76, gap=0.50)), tab1=dict(kind="scroll", vis=0.0), nope=dict(kind="heart", vis=0.0), **{p: dict(kind="landplot", vis=0.0, args=dict(gold=i % 2 == 1)) for i, p in enumerate(PL)}, fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # five sisters stood up
        *place("0", "camp", *SIS), *camp("0"), *sis("0", 0.0, 0.0, kneel=0.75), *[k for i, n in enumerate(SIS) for k in [(f"{0.10 + 0.16 * i:.2f}", n, dict(kneel=0.0), 0.35)]], ("m:said-0.05", "s3", dict(y=-0.25), 0.4), ("m:fair-0.05", "s3", dict(armL=(-1.6, 0.45)), 0.25), ("m:fair+0.05", "s1", dict(armL="hips"), 0.3), ("m:fair+0.10", "s5", dict(armR="hips"), 0.3), *nod("m:fair+0.3", "s2", 3), *nod("m:fair+0.35", "s4", 3),
        # their names
        *place("b1-0.10", "camp", *SIS), *camp("b1-0.10"), *sis("b1-0.10"), *[k for a, n in (("names", "s1"), ("noah", "s2"), ("hog", "s3"), ("mil", "s4"), ("tir", "s5")) for k in [(f"m:{a}-0.05", n, dict(armL=(-2.85, 0.02), z=0.08, joy=0.8), 0.18), (f"m:{a}+0.16", n, dict(z=0.0), 0.14), (f"m:{a}+0.70", n, dict(armL=(0.1, 0.16)), 0.25)]],
        *place("m:yes-0.12", "camp", "s2"), *camp("m:yes-0.12"), *who("m:yes-0.12", "s2", 0.0, 0.0, 0.0, s=1.05), *nod("m:yes+0.0", "s2", 3), ("m:girl-0.6", "s2", dict(arms="hips", head=(0, 0.14, 0), joy=0.6), 0.3),
        # the land went to the sons
        *place("b2-0.10", "camp", *SIS), *camp("b2-0.10"), *sis("b2-0.10", sad=1.0, head=(0.28, 0, 0)), ("b2+0.8", "s3", dict(arms="pray"), 0.4),
        *place("m:soon-0.12", "camp", "m1", "m2", things=("pl1", "pl2", "pl3")), *camp("m:soon-0.12"), *thing("m:soon-0.12", "pl1", -0.60, 0.10, 0.0, 1.05), *thing("m:soon-0.12", "pl2", 0.60, 0.10, 0.0, 1.05), *thing("m:soon-0.12", "pl3", 0.0, 1.15, 0.0, 1.05), *who("m:soon-0.12", "m1", -0.60, 0.15, 0.2, z=0.03, joy=0.6), *who("m:soon-0.12", "m2", 0.60, 0.15, -0.2, z=0.03, joy=0.6), ("m:sons-0.05", "m1", dict(arms=(-2.5, 0.4), joy=1.0), 0.3), ("m:sons+0.1", "m2", dict(arms=(-2.5, 0.4), joy=1.0), 0.3),
        *place("m:didnt-0.12", "camp", *SIS), *camp("m:didnt-0.12"), *sis("m:didnt-0.12", sad=0.7), *[(f"m:didnt+{0.1 + 0.08 * i:.2f}", n, dict(arms=(-0.95, 0.10)), 0.3) for i, n in enumerate(("s1", "s3", "s5"))], ("m:didnt+0.4", "s2", dict(head=(0, 0, 0.4)), 0.3), ("m:didnt+0.4", "s4", dict(head=(0, 0, -0.4)), 0.3),
        # so they would get nothing
        *place("b3-0.10", "camp", "s3", "s1", "s5", things=("pl1",)), *camp("b3-0.10"), *who("b3-0.10", "s3", 0.0, 0.62, 0.0, sad=1.0, head=(0.35, 0, 0)), *who("b3-0.10", "s1", -0.66, 0.40, 0.35, sad=1.0, head=(0.3, 0, 0.1)), *who("b3-0.10", "s5", 0.66, 0.40, -0.35, sad=1.0, head=(0.3, 0, -0.1)), *thing("b3-0.10", "pl1", 0.0, -0.35, 0.0, 1.1), ("b3+0.45", "pl1", dict(s=0.0), 0.35),
        # they didn't whisper about it
        *place("b4-0.10", "camp", *SIS), *camp("b4-0.10"), *sis("b4-0.10", -0.9, 0.0, PI2 - 0.5), *[(f"b4-0.05", n, dict(x=0.35 + x), 3.0) for n, (x, y, f) in zip(SIS, POS)],
        *place("m:went-0.12", "camp", "mos", things=("stfM",)), *camp("m:went-0.12"), *mos("m:went-0.12", 0.0, 0.0, 0.0), *who("m:went-0.12", "prs", -2.2, 0.35, 0.25), *run("m:priest-0.35", "prs", -2.2, 0.35, -0.62, 0.35, 0.48, 0.08, 0.12), *who("m:went-0.12", "l1", 2.2, 0.35, -0.2), *run("m:leaders-0.35", "l1", 2.2, 0.35, 0.60, 0.35, 0.48, 0.08, 0.12), *who("m:went-0.12", "l2", 2.9, 0.70, -0.3), *run("m:leaders-0.15", "l2", 2.9, 0.70, 0.98, 0.70, 0.50, 0.08, 0.12),
        *place("m:watching-0.12", "camp", *SIS, "mos", "prs", things=("folk", "stfM")), *camp("m:watching-0.12"), *thing("m:watching-0.12", "folk", 0.0, 2.1), *sis("m:watching-0.12", 0.70, -0.10, -PI2 + 0.55, 0.82), *mos("m:watching-0.12", -0.80, 0.10, PI2 - 0.55), *who("m:watching-0.12", "prs", -1.16, 0.55, PI2 - 0.55),
        # give us land, too!
        *place("b5-0.10", "camp", "s3", "s2", "s4"), *camp("b5-0.10"), *who("b5-0.10", "s3", 0.0, -0.10, -0.25, s=1.02), *who("b5-0.10", "s2", -0.62, 0.42, 0.0), *who("b5-0.10", "s4", 0.62, 0.42, -0.3), ("b5+0.3", "s3", dict(arms=(-0.8, 0.8)), 0.3), ("m:dis-0.1", "s3", dict(armL=(-2.05, -0.25), armR="down", sad=0.6), 0.35), ("m:give-0.1", "s3", dict(armL=(-1.6, 0.35), sad=0.0, face=0.0), 0.25), *nod("m:give+0.1", "s2", 4), *nod("m:give+0.15", "s4", 4),
        # Moses asked God
        *place("b6-0.10", "camp", "mos", "prs", things=("stfM",)), *camp("b6-0.10"), *mos("b6-0.10", -0.05, 0.0, 0.0, armL=(-2.05, -0.20), head=(0, 0.12, 0)), *who("b6-0.10", "prs", 0.66, 0.40, -0.7), *shake("b6+0.7", "prs", 3, 0.22, 0.14),
        *place("m:asked-0.12", "camp", "mos", things=("beamL",)), *camp("m:asked-0.12"), *who("m:asked-0.12", "mos", -0.10, 0.0, 0.2, kneel=0.8, head=(-0.28, 0, 0), arms="pray"), *thing("m:asked-0.12", "beamL", 0.10, 0.55, 0.0, 1.0), ("m:right-0.1", "mos", dict(kneel=0.0, arms=(-0.7, 0.7), head=(-0.1, 0, 0)), 0.5), *nod("m:right+0.5", "mos", 3),
        # a new rule, for every girl like them
        *place("b8-0.10", "camp", *SIS, things=PL), *camp("b8-0.10"), *[k for i, (n, p) in enumerate(zip(SIS, PL)) for k in thing("b8-0.10", p, *((-0.98, 0.95), (-0.52, -0.05), (0.0, 1.05), (0.52, -0.05), (0.98, 0.95))[i], 0.0, 0.94) + who("b8-0.10", n, *((-0.98, 1.0), (-0.52, 0.0), (0.0, 1.1), (0.52, 0.0), (0.98, 1.0))[i], 0.0, z=0.03, joy=1.0) + [(f"b8+{0.2 + 0.12 * i:.2f}", n, dict(arms=(-2.5, 0.4)), 0.3)]],
        *place("m:every-0.12", "camp", "gA", "gB", "gC", "s3"), *camp("m:every-0.12"), *who("m:every-0.12", "s3", 0.0, 0.55, 0.0, joy=0.8, arms=(-0.8, 0.8)), *who("m:every-0.12", "gA", -0.58, -0.05, 0.1, joy=1.0), *who("m:every-0.12", "gB", 0.0, -0.20, 0.0, joy=1.0), *who("m:every-0.12", "gC", 0.58, -0.05, -0.1, joy=1.0), *hop("m:every+0.1", "gA", 3, 0.09, 0.16), *hop("m:every+0.25", "gC", 3, 0.09, 0.16), *hop("m:every+0.4", "gB", 3, 0.09, 0.16),
        # when did you stand up?
        *place("b9-0.10", "camp", "pip"), *camp("b9-0.10"), *pip("b9-0.10", 0.0, -0.30, 0.6, s=0.75), ("b9+0.5", "pip", dict(face=0.0), 0.3), *hop("m:fair2+0.1", "pip", 2, 0.10, 0.16),
    ],
    shots=[
        ("b1-0.10", (0.0, 0.1, 0.96), -90, 6, 5.4, 45, 0.08),
        ("m:yes-0.12", (0.0, 0.1, 0.98), -90, 6, 5.4, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.96), -90, 4, 3.6, 45, 0.05),
        ("m:soon-0.12", (0.0, 0.1, 0.90), -90, 7, 5.2, 45, 0.05),
        ("m:didnt-0.12", (0.0, 0.3, 0.78), -90, 13, 5.4, 45, 0.05),
        ("b3-0.10", (0.0, 0.1, 0.92), -90, 6, 5.2, 45, 0.05),
        ("b4-0.10", (0.0, 0.1, 0.80), -90, 10, 4.4, 45, 0.05),
        ("m:went-0.12", (0.0, 0.1, 0.94), -90, 6, 5.4, 45, 0.05),
        ("m:watching-0.12", (0.10, 0.1, 0.96), -90, 6, 5.0, 45, 0.05),
        ("b5-0.10", (0.14, 0.2, 1.00), -90, 8, 6.7, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 4, 3.9, 45, 0.05),
        ("m:asked-0.12", (0.10, 0.0, 0.94), -90, 5, 4.0, 45, 0.05),
        ("b8-0.10", (0.05, 0.2, 1.08), -90, 5, 4.6, 45, 0.05),
        ("m:every-0.12", (0.0, 0.4, 0.80), -90, 12, 5.8, 45, 0.05),
        ("b9-0.10", (0.0, 0.1, 0.80), -90, 6, 4.4, 45, 0.05),
        (None, (0.0, 0.0, 0.62), -90, 7, 4.1, 45, 0.06),
    ],
    sfx=[("m:names-0.02", "ding.wav", 0.05), ("m:noah-0.02", "ding.wav", 0.05), ("m:hog-0.02", "ding.wav", 0.05), ("m:mil-0.02", "ding.wav", 0.05), ("m:tir-0.02", "ding.wav", 0.05), ("b3+0.45", "puff.wav", 0.06), ("m:right+0.0", "sparkle.wav", 0.09), ("b8+0.1", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
