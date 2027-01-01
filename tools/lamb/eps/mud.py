"""Little Lamb Stories EP130: mud on his eyes (John 9). Family-friendly and gentle."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402
from acts import each_of, held, hop, nod, pip, places, run, shake, thing, who  # noqa: E402, F401

PI2, PI = math.pi / 2, math.pi
SETS = dict(town=("hA", "hB"), road=("ol", "rk"), pool=("pl",), out=())
WHO = ("man", "jes", "n1", "n2", "n3", "l1", "l2", "mam", "pip")
THINGS = ("mudE", "mudP", "spl", "stf", "sunb", "bA", "heartA", "folk", "mudH")
place = places(SETS, WHO, THINGS)


def machinery(st, t):
    if st.state["folk"]["vis"] > 0.5:
        st.P.guests_pose(st.A["folk"]["root"], t, st.state["folk"]["look"])
    c = st.state["mudE"]
    if c["vis"] > 0.5:
        from mathutils import Matrix, Vector             # the mud sits on his eyes, whatever his head does
        e = st.A["man"]["eyes"]
        a, b = e[0].matrix_world, e[1].matrix_world
        k = st.A["man"]["root"].matrix_world.to_scale().x
        r = e[0].parent.matrix_world.to_3x3().normalized().to_4x4()
        mid = (a.translation + b.translation) / 2
        st.A["mudE"]["root"].matrix_world = Matrix.Translation(mid + r.to_3x3() @ Vector((0, -0.035 * k, 0))) @ r @ Matrix.Scale(max(1e-4, k * c["s"]), 4)


def town(t):
    return thing(t, "hA", -1.25, 2.4, 0.22, 1.4) + thing(t, "hB", 1.30, 2.7, -0.25, 1.35)


def road(t):
    return thing(t, "ol", 1.15, 1.7, 0.0, 1.15) + thing(t, "rk", -1.35, 1.8, 0.0, 0.9)


def man(t, x, y, face, shut=True, **ch):
    return who(t, "man", x, y, face, **dict(dict(eyes=1.0 if shut else 0.0), **ch))


EP = dict(
    slug="mud", title="MUD ON HIS EYES", ref="John 9",
    verse=["\u201cOne thing I know, that,", "whereas I was blind,", "now I see.\u201d"],
    verse_ref="JOHN 9:25 (KJV)",
    vo=dict(
        text=("Jesus put mud on a blind man's eyes. On purpose.\n"
              "The man was born blind. He had never seen anything. Not the sky. Not even his mother's face.\n"
              "And Jesus spit on the ground, and he made some mud. And he put it on the man's eyes. \"Now go to the pool, and wash.\"\n"
              "So he walked all the way there, with mud on his face.\n"
              "And he washed it off. And he could see!\n"
              "And his neighbors said, \"Is that him?\" \"No, it just looks like him.\" \"It's me!\" he said.\n"
              "And the leaders asked him, again and again. \"How did he do it? We know that he's a bad man!\"\n"
              "And he said, \"I don't know about that. But I know one thing. I was blind. And now I see.\"\n"
              "He didn't have all the answers. He only had one.\n"
              "What's the one thing that you know for sure?"),
        beats=["Jesus put mud on", "The man was born", "And Jesus spit on", "So he walked all", "And he washed it", "And his neighbors said,", "And the leaders asked", "And he said, \"I", "He didn't have all", "What's the one thing"],
        marks={"purpose": "On purpose", "never": "He had never", "sky": "Not the sky", "mother": "Not even his", "made": "and he made some mud", "put": "And he put it", "go": "\"Now go", "with": "with mud on", "could": "And he could see", "him": "\"Is that him", "no": "\"No, it just", "me": "\"It's me", "how": "\"How did", "bad": "We know that", "dont": "\"I don't know", "one": "But I know one", "blind": "I was blind.", "now": "And now I see", "only": "He only had", "sure": "that you know"},
        hold=3.6),
    music=dict(sad="m:never", resolve="m:could"),
    endcard_at="b9-0.1",
    push=False, hands=False, each=machinery,
    mood=[("0", "story", 0.04), ("m:could-0.12", "morning", 0.04), ("b5-0.10", "story", 0.04)],
    flash=[("m:could+0.02", 0.12, 0.60, 0.45)],
    clip_ok=[(n, "*") for n in THINGS + ("hA", "hB", "ol", "rk", "pl")],
    touch=[("man", "jes"), ("man", "mam"), ("n1", "n2")],
    near={("man", "jes"): 0.46},
    set=dict(road=False, hills=0, stones=0, trees=[(-3.7, 3.2, 1.0), (3.8, 3.3, 1.0)], sun=None, clouds=[(-1.6, 4.4, 4.9, 0.8), (1.7, 4.5, 5.3, 0.7)], clear=[(-2.9, 2.9, -3.0, 3.2)],
             decor=[("mound", dict(at=(-2.0, 3.95), w=2.3, d=0.85, h=0.62)), ("mound", dict(at=(0.1, 4.10), w=2.0, d=0.8, h=0.50)), ("mound", dict(at=(2.1, 3.9), w=2.2, d=0.85, h=0.66))]),
    cast=dict(
        man=dict(preset="man4", robe=(0.44, 0.40, 0.56), hair=(0.18, 0.11, 0.07), beard=False, brows=True, s=0.0), jes=dict(preset="jesus", s=0.0), n1=dict(preset="man1", s=0.0), n2=dict(preset="woman1", s=0.0), n3=dict(preset="man2", s=0.0), l1=dict(preset="elder", robe=(0.24, 0.22, 0.36), cloth=(0.88, 0.84, 0.74), brows=True, s=0.0), l2=dict(preset="man1", robe=(0.36, 0.20, 0.24), brows=True, s=0.0), mam=dict(preset="woman2", s=0.0), pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        hA=dict(kind="house", vis=0.0), hB=dict(kind="house", vis=0.0), ol=dict(kind="olive", vis=0.0), rk=dict(kind="rocks", vis=0.0), pl=dict(kind="porchpool", vis=0.0), mudE=dict(kind="mudeyes", vis=0.0), mudP=dict(kind="mud", vis=0.0, args=dict(r=0.22)), mudH=dict(kind="claylump", vis=0.0, args=dict(r=0.05)), spl=dict(kind="splash", vis=0.0), stf=dict(kind="staff", vis=0.0), sunb=dict(kind="sunball", vis=0.0), bA=dict(kind="bird", vis=0.0), heartA=dict(kind="heart", vis=0.0), folk=dict(kind="guests", vis=0.0, args=dict(rows=((0.0, 5), (0.44, 6)), s=0.74, gap=0.50)), fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=15.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # mud on a blind man's eyes
        *place("0", "town", "man", "jes"), *town("0"), *man("0", -0.12, 0.0, 0.0, s=0.94, kneel=0.30), *who("0", "jes", 0.50, 0.10, -1.05, s=1.10, armR=(-1.35, 0.05)), ("0.5", "jes", dict(armR=(-1.74, -0.10)), 0.4), *thing("0.95", "mudE", 0.0, 0.0, 0.0, 0.4), ("1.0", "mudE", dict(s=1.0), 0.25), ("m:purpose-0.35", "jes", dict(armR=(-0.9, 0.4), x=0.58), 0.35), ("m:purpose+0.0", "man", dict(head=(0, 0.16, 0)), 0.3),
        # he had never seen anything
        *place("b1-0.10", "road", "man", things=("stf",)), *road("b1-0.10"), *man("b1-0.10", 0.0, 0.0, 0.0), *held("b1-0.10", "stf", "man.R", 0.0, -0.02, 0.0, 0.80), ("b1+0.6", "man", dict(head=(-0.10, 0, 0.3)), 0.5),
        *place("m:sky-0.12", "road", "man", things=("sunb", "bA", "stf")), *road("m:sky-0.12"), *man("m:sky-0.12", -0.25, 0.0, 0.2, head=(-0.30, 0, 0)), *held("m:sky-0.12", "stf", "man.R", 0.0, -0.02, 0.0, 0.80), *thing("m:sky-0.12", "sunb", 0.72, 3.4, 0.0, 1.0, 2.75), *thing("m:sky-0.12", "bA", -1.4, 1.6, PI2, 1.6, 1.95), ("m:sky+0.0", "bA", dict(x=1.6, z=2.15), 2.2),
        *place("m:mother-0.12", "town", "man", "mam", things=("stf",)), *town("m:mother-0.12"), *man("m:mother-0.12", -0.30, 0.0, 0.75, sad=0.5), *held("m:mother-0.12", "stf", "man.R", 0.0, -0.02, 0.0, 0.80), *who("m:mother-0.12", "mam", 0.36, 0.0, -0.95, armR=(-1.6, 0.0), sad=0.4), ("m:mother+0.5", "man", dict(armL=(-1.3, 0.0)), 0.4),
        # he made some mud
        *place("b2-0.10", "town", "jes", things=("mudP",)), *town("b2-0.10"), *who("b2-0.10", "jes", 0.0, 0.15, 0.0, kneel=1.0, head=(0.35, 0, 0), arms=(-0.75, -0.05)), *thing("b2-0.10", "mudP", 0.0, -0.32, 0.0, 0.05, 0.004), ("b2+0.4", "mudP", dict(s=0.6), 0.3), ("m:made+0.0", "mudP", dict(s=1.0), 0.4), *[(f"m:made+{0.2 * i:.2f}", "jes", dict(armL=(-0.75 - 0.18 * (i % 2), -0.05), armR=(-0.93 + 0.18 * (i % 2), -0.05)), 0.18) for i in range(7)],
        *place("m:put-0.12", "town", "man", "jes"), *town("m:put-0.12"), *man("m:put-0.12", -0.12, 0.0, 0.0, s=0.94, kneel=0.30), *who("m:put-0.12", "jes", 0.50, 0.10, -1.05, s=1.10, armR=(-1.35, 0.05)), ("m:put+0.1", "jes", dict(armR=(-1.74, -0.10)), 0.35), *thing("m:put+0.45", "mudE", 0.0, 0.0, 0.0, 0.4), ("m:put+0.5", "mudE", dict(s=1.0), 0.25), ("m:go-0.1", "jes", dict(armR="down", armL=(-1.4, 0.75), x=0.60), 0.35), *nod("m:go+0.9", "man", 3),
        # all the way there, with mud on his face
        *place("b3-0.10", "road", "man", "n1", "n2", things=("stf", "mudE")), *road("b3-0.10"), *man("b3-0.10", -0.95, 0.0, PI2 - 0.80, armL=(-1.2, 0.25)), *held("b3-0.10", "stf", "man.R", 0.0, -0.02, 0.0, 0.80), *thing("b3-0.10", "mudE", 0.0, 0.0), ("b3-0.05", "man", dict(x=0.42), 4.2), *who("b3-0.10", "n1", 0.10, 1.05, -0.6), *who("b3-0.10", "n2", 0.60, 1.15, -0.7), ("m:with-0.2", "n1", dict(face=0.5, armL=(-1.6, 0.4)), 0.4), ("m:with+0.0", "n2", dict(face=0.2, arms=(-2.2, -0.30)), 0.4),
        # he washed it off
        *place("b4-0.10", "pool", "man", things=("mudE", "spl")), *thing("b4-0.10", "pl", 0.0, 0.0), *man("b4-0.10", 0.0, -0.92, PI, lean=0.45, arms=(-1.5, -0.10), head=(0.35, 0, 0)), *thing("b4-0.10", "mudE", 0.0, 0.0), *thing("b4-0.10", "spl", 0.0, -0.30, 0.0, 0.0, 0.10), *[(f"b4+{0.1 + 0.36 * i:.2f}", "man", dict(arms=(-1.2 if i % 2 == 0 else -2.0, -0.12)), 0.18) for i in range(4)], *[(f"b4+{0.12 + 0.36 * i:.2f}", "spl", dict(s=0.40 if i % 2 == 0 else 0.15), 0.18) for i in range(4)],
        *place("m:could-0.12", "pool", "man"), *thing("m:could-0.12", "pl", 0.0, 0.55), *man("m:could-0.12", 0.0, -0.30, 0.0, shut=False, s=1.0, arms=(-1.4, 0.6), head=(0.05, 0, 0)), ("m:could+0.35", "man", dict(arms=(-2.4, 0.5), joy=1.0, z=0.06), 0.25), ("m:could+0.7", "man", dict(z=0.0), 0.15), ("m:could+1.1", "man", dict(head=(-0.20, 0, 0.5)), 0.4),
        # is that him?
        *place("b5-0.10", "town", "n1", "n2", "n3"), *town("b5-0.10"), *who("b5-0.10", "n1", -0.62, 0.0, 0.7), *who("b5-0.10", "n2", 0.0, 0.35, 0.3), *who("b5-0.10", "n3", 0.62, 0.0, -0.5), ("m:him-0.05", "n1", dict(armL=(-1.6, 0.3), face=0.3), 0.3), ("m:him+0.3", "n2", dict(head=(0, 0, 0.3)), 0.3), *shake("m:no+0.0", "n3", 4, 0.28, 0.13), ("m:no+0.1", "n3", dict(armR=(-0.8, 0.8)), 0.3),
        *place("m:me-0.12", "town", "man"), *town("m:me-0.12"), *man("m:me-0.12", 0.0, 0.0, 0.0, shut=False, s=1.05, joy=1.0, arms=(-2.4, 0.5)), *hop("m:me+0.0", "man", 3, 0.08, 0.14),
        # the leaders asked him, again and again
        *place("b6-0.10", "town", "man", "l1", "l2"), *town("b6-0.10"), *man("b6-0.10", 0.62, 0.0, -PI2 + 0.55, shut=False), *who("b6-0.10", "l1", -0.30, 0.0, PI2 - 0.55, sad=0.8), *who("b6-0.10", "l2", -0.80, 0.35, PI2 - 0.6, sad=0.8, arms=(-1.2, -0.30)), ("m:how-0.05", "l1", dict(armL=(-1.5, 0.2)), 0.25), ("m:how+0.8", "l1", dict(armL=(-0.8, 0.5)), 0.25), ("m:bad-0.05", "l2", dict(face=0.75, arms="hips"), 0.25), ("m:bad+0.20", "l2", dict(head=(0, 0, 0.28)), 0.18), ("m:bad+0.40", "l2", dict(head=(0, 0, -0.22)), 0.22), ("m:bad+0.64", "l2", dict(head=(0, 0, 0.28)), 0.22), ("m:bad+0.90", "l2", dict(head=(0, 0, 0.10)), 0.22), ("m:bad+0.6", "man", dict(head=(0, 0.18, 0)), 0.3),
        # one thing
        *place("b7-0.10", "town", "man"), *town("b7-0.10"), *man("b7-0.10", 0.0, 0.0, -0.25, shut=False, s=1.0, arms=(-0.7, 0.8)), ("m:one-0.1", "man", dict(arms="down", armL=(-2.35, -0.20), face=0.0), 0.35), ("m:blind-0.05", "man", dict(eyes=1.0, armL="down", armR=(-1.95, -0.35)), 0.3), ("m:now-0.1", "man", dict(eyes=0.0, armR=(-0.7, 0.7), armL=(-0.7, 0.7), joy=1.0), 0.25), ("m:now+0.4", "man", dict(head=(-0.12, 0, 0)), 0.3),
        # he only had one answer
        *place("b8-0.10", "town", "man", "jes"), *town("b8-0.10"), *man("b8-0.10", -0.32, 0.0, 0.85, shut=False, joy=0.8), *who("b8-0.10", "jes", 0.36, 0.0, -0.85, joy=0.6, armR=(-1.2, 0.05)), ("m:only+0.0", "man", dict(armL=(-1.3, 0.0)), 0.35),
        # what do you know for sure?
        *place("b9-0.10", "road", "pip", things=("mudP",)), *road("b9-0.10"), *thing("b9-0.10", "mudP", 0.42, -0.15, 0.0, 1.0, 0.004), *pip("b9-0.10", -0.05, -0.30, 0.9, s=0.72), ("b9+0.8", "pip", dict(face=0.0), 0.35), *nod("m:sure+0.3", "pip", 3),
    ],
    shots=[
        ("b1-0.10", (0.18, 0.0, 0.96), -90, 3, 3.5, 45, 0.05),
        ("m:sky-0.12", (0.0, 0.0, 0.92), -90, 5, 3.8, 45, 0.06),
        ("m:mother-0.12", (0.10, 0.2, 1.24), -90, 3, 5.0, 45, 0.05),
        ("b2-0.10", (0.0, 0.0, 0.92), -90, 5, 3.8, 45, 0.05),
        ("m:put-0.12", (0.0, 0.0, 0.52), -90, 13, 3.8, 45, 0.05),
        ("b3-0.10", (0.18, 0.0, 0.92), -90, 4, 3.6, 45, 0.05),
        ("b4-0.10", (0.05, 0.2, 0.92), -90, 5, 4.6, 45, 0.05),
        ("m:could-0.12", (0.0, 0.0, 0.94), -90, 9, 5.0, 45, 0.05),
        ("b5-0.10", (0.0, 0.0, 0.92), -90, 5, 4.0, 45, 0.06),
        ("m:me-0.12", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.05),
        ("b6-0.10", (0.0, 0.0, 0.94), -90, 5, 3.8, 45, 0.06),
        ("b7-0.10", (0.0, 0.0, 0.94), -90, 5, 4.4, 45, 0.05),
        ("b8-0.10", (0.0, 0.0, 0.92), -90, 4, 3.4, 45, 0.06),
        ("b9-0.10", (0.0, 0.0, 0.92), -90, 5, 3.8, 45, 0.05),
        (None, (0.05, 0.0, 0.58), -90, 8, 4.0, 45, 0.06),
    ],
    sfx=[("b2+0.2", "splash.wav", 0.03), ("b4+0.1", "splash.wav", 0.06), ("m:could+0.02", "sparkle.wav", 0.09), ("m:me+0.0", "ding.wav", 0.05), ("m:now+0.0", "sparkle.wav", 0.05)],
)

if __name__ == "__main__":
    stage.main(EP)
