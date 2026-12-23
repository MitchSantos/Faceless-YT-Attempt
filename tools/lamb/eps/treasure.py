"""Little Lamb Stories EP42: the treasure hidden in a field (Matthew 13:44). Family-friendly."""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import stage  # noqa: E402

PI2, PI = math.pi / 2, math.pi
PX, PY = 0.36, -0.30                         # the hole in the field
TOP = 1.45                                   # the ground on top of the slice through the field
SETS = dict(field=(), home=("house",), cut=("under",), hill=())
WHO = ("tom", "n1", "n2", "n3", "rich", "jesus", "boy", "girl", "man", "pip")
THINGS = ("sign", "sold", "pit", "pile", "clods", "spade", "hoard", "shut", "gold", "donkey", "bed", "purse", "hat", "jar")


def arm(d, ch):
    """`arms` sets both; a single armL or armR wins over it."""
    a = ch.get("arms", d.pop("arms", "down"))
    q = dict(d, **ch)
    q.pop("arms", None)
    return dict(q, armL=ch.get("armL", a), armR=ch.get("armR", a))


def who(t, n, x, y, face=0.0, s=0.92, **ch):
    return [(t, n, arm(dict(x=x, y=y, z=0.0, s=s, face=face, kneel=0.0, lean=0.0, lie=0.0, arms="down", head=(0, 0, 0), joy=0.0, sad=0.0, eyes=0.0, proud=0.0, wave=0.0), ch), 0.04)]


def thing(t, n, x, y, rz=0.0, s=1.0, z=0.0, **ch):
    return [(t, n, {**dict(vis=1.0, x=x, y=y, z=z, rz=rz, rx=0.0, ry=0.0, s=s, sz=1.0, hold=None), **ch}, 0.04)]


def pip(t, x, y, face=0.0, s=0.62, **ch):
    return [(t, "pip", dict(dict(s=s, x=x, y=y, z=0.0, face=face, look=0.0), **ch), 0.04)]


def wear(t, n, on=1.0, kneel=0.0):
    """The straw hat on somebody's head."""
    return [(t, "hat", dict(vis=on, hold=f"{n}.robe", x=0.0, y=0.045, z=1.105 - 0.433 * kneel, rx=-0.24, ry=0.0, s=1.0), 0.04)]


def place(t, where, *people, **more):
    """Cut to one of the places; everybody and everything that is not named goes."""
    up = set(SETS[where]) | set(more.get("things", ()))
    q = [(t, n, dict(vis=1.0 if n in up else 0.0), 0.04) for n in {n for v in SETS.values() for n in v} | set(THINGS)]
    q += [(t, n, dict(s=0.0), 0.04) for n in WHO if n not in people]
    return q + (wear(t, more["hat"]) if more.get("hat") else []) + (thing(t, "spade", 0.0, -0.02, 0.0, 1.0, 0.02, hold="tom.R") if more.get("spade") else [])


def shake(t, n, k=6, a=0.30, dt=0.13):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(0.03, 0, a if i % 2 == 0 else -a)), dt) for i in range(k)] + [(f"{t}+{dt * k:.2f}", n, dict(head=(0, 0, 0)), dt)]


def nod(t, n, k=6, a=0.20, dt=0.12):
    return [(f"{t}+{dt * i:.2f}", n, dict(head=(a if i % 2 == 0 else -0.05, 0, 0)), dt) for i in range(k)]


def hop(t, n, k=4, h=0.10, dt=0.16, z=0.0):
    return [(f"{t}+{dt * i:.2f}", n, dict(z=z + (h if i % 2 == 0 else 0.0)), dt) for i in range(2 * k)]


def each_of(names, fn):
    return [k for i, n in enumerate(names) for k in fn(i, n)]


def dig(m, x=0.0, y=0.0):
    """One spadeful at time `m`: down, up, and the earth flies onto the pile."""
    o = [(m, "tom", dict(armR=(-0.42, 0.05), armL=(-0.35, -0.15), lean=-0.24), 0.22), (f"{m}+0.34", "tom", dict(armR=(-1.20, 0.10), armL=(-1.0, -0.10), lean=0.0), 0.28)]
    return o + [(f"{m}+0.38", "clods", dict(vis=1.0, hold=None, x=PX, y=PY, z=0.20), 0.04), (f"{m}+0.42", "clods", dict(x=PX + 0.24, z=0.52), 0.16), (f"{m}+0.58", "clods", dict(x=PX + 0.46, z=0.14), 0.17), (f"{m}+0.76", "clods", dict(vis=0.0), 0.04)]


EP = dict(
    slug="treasure", title="THE EMPTY FIELD", ref="Matthew 13:44",
    verse=["\u201cFor joy thereof goeth", "and selleth all that he hath,", "and buyeth that field.\u201d"],
    verse_ref="MATTHEW 13:44 (KJV)",
    vo=dict(
        text=("A man sold everything he owned... to buy an empty field.\n"
              "His neighbors thought he had lost his mind.\n"
              "But a few days before, he was digging in that field. It wasn't even his. And his shovel hit something. Clunk.\n"
              "It was a treasure. More than he had ever seen in his life.\n"
              "So he covered it up again. And he ran all the way home... laughing.\n"
              "He sold his donkey. He sold his bed. He even sold his hat.\n"
              "\"Poor man,\" people said. \"He's losing everything.\"\n"
              "But he couldn't stop smiling. Because he knew what was in that field.\n"
              "And Jesus said, \"That's what the kingdom of heaven is like.\"\n"
              "He didn't give it all up because he was sad. He gave it all up because he found something better.\n"
              "What would you let go of... if you knew what was in the field?"),
        beats=["A man sold", "His neighbors", "But a few", "It was a treasure", "So he covered", "He sold his donkey", "\"Poor man", "But he couldn't", "And Jesus", "He didn't", "What would"],
        marks={"everything": "everything he", "empty": "empty field", "mind": "lost his mind", "digging": "digging", "wasnt": "wasn't", "shovel": "shovel", "clunk": "Clunk", "treasure": "a treasure", "more": "More than", "covered": "covered", "ran": "ran all", "laughing": "laughing", "donkey": "his donkey", "bed": "his bed", "hat": "his hat", "poor": "Poor", "losing": "losing", "smiling": "smiling", "knew": "knew what was in that",
               "jesus": "Jesus", "kingdom": "kingdom", "sad": "was sad", "gave": "He gave", "better": "better", "letgo": "let go", "field2": "the field?"},
        hold=3.6),
    music=dict(sad="b6", resolve="m:smiling"),
    endcard_at="b10-0.1",
    push=False, hands=False,
    mood=[("0", "story", 0.04), ("b2-0.10", "firstlight", 0.04), ("b4-0.10", "story", 0.04), ("m:knew-0.55", "dusk", 0.04), ("b8-0.10", "story", 0.04), ("m:better-0.95", "dusk", 0.04), ("b10-0.10", "story", 0.04)],
    labels=[("m:everything-0.45", "m:everything+0.05", "SOLD!"), ("m:everything+0.10", "m:everything+0.60", "SOLD!"), ("m:everything+0.65", "m:everything+1.25", "SOLD!"), ("m:clunk-0.05", "m:clunk+0.70", "CLUNK"), ("m:donkey+0.35", "m:donkey+1.20", "SOLD!"), ("m:bed+0.35", "m:bed+1.20", "SOLD!"), ("m:hat+0.25", "b6-0.15", "SOLD!")],
    clip_ok=[(n, "*") for n in ("pit", "pile", "clods", "spade", "gold", "hat", "purse", "hoard", "shut", "under", "jar")] + [("bed", "n2"), ("donkey", "n2")],
    set=dict(road=False, hills=8, stones=6, trees=[(-3.5, 2.6, 0.9), (3.7, 2.4, 0.9)], sun=(-2.1, 4.4, 3.2), clouds=[(1.3, 4.1, 4.9, 0.8), (-1.6, 4.1, 5.4, 0.8)], clear=[(-2.6, 2.6, -2.4, 2.4)]),
    cast=dict(
        tom=dict(preset="man4", robe=(0.27, 0.43, 0.52), hair=(0.30, 0.17, 0.08), skin=(0.64, 0.44, 0.30), beard=False, brows=True, sash=(0.80, 0.60, 0.28)),
        n1=dict(preset="woman1", robe=(0.56, 0.32, 0.36), s=0.0), n2=dict(preset="man1", robe=(0.46, 0.50, 0.32), brows=True, s=0.0), n3=dict(preset="woman3", robe=(0.44, 0.36, 0.54), s=0.0), rich=dict(preset="rich", beard=True, s=0.0),
        jesus=dict(preset="jesus", s=0.0), boy=dict(preset="boy", brows=True, s=0.0), girl=dict(preset="girl", s=0.0), man=dict(preset="man2", beard=True, s=0.0),
        pip=dict(kind="pip", x=0.9, y=-0.8, face=0.0, s=0.0),
    ),
    props=dict(
        sign=dict(kind="signpost", x=-0.78, y=0.75, vis=0.0), sold=dict(kind="signpost", x=-0.78, y=0.75, vis=0.0, args=dict(text="SOLD", size=0.15, col=(0.62, 0.10, 0.07))), house=dict(kind="wedhouse", x=-0.35, y=0.95, vis=0.0, args=dict(w=2.4, d=1.35, h=1.62, garland=False)), under=dict(kind="undercut", x=0.0, y=0.30, z=TOP, vis=0.0),
        pit=dict(kind="pit", x=PX, y=PY, vis=0.0, args=dict(r=0.34)), pile=dict(kind="dirtpile", x=PX + 0.50, y=PY + 0.06, vis=0.0), clods=dict(kind="clods", vis=0.0), spade=dict(kind="spade", hold="tom.R", vis=0.0),
        hoard=dict(kind="hoard", x=PX, y=PY, vis=0.0), shut=dict(kind="shutchest", x=PX, y=PY, vis=0.0), gold=dict(kind="glow", x=PX, y=PY - 0.05, z=0.45, vis=0.0, args=dict(power=16.0, r=0.24, count=26, size=0.30)),
        donkey=dict(kind="donkey", vis=0.0), bed=dict(kind="lowbed", vis=0.0), purse=dict(kind="purse", vis=0.0), hat=dict(kind="strawhat", hold="tom.robe", y=0.03, z=1.085), jar=dict(kind="jar", vis=0.0, s=0.8),
        fill=dict(kind="glow", x=0.3, y=-2.6, z=1.9, args=dict(power=22.0, r=0.01, count=0, size=0.9)),
    ),
    keys=[
        # the hook: everything he owned... for an empty field
        *place("0", "home", "tom", things=("donkey", "bed", "jar"), hat="tom"), *who("0", "tom", 0.0, -0.55, 0.0, arms=(-0.9, 0.85), joy=1.0), *thing("0", "donkey", -0.82, -0.15, 0.7, 0.92), *thing("0", "bed", 0.98, 0.05, 0.25, 0.85), *thing("0", "jar", 0.72, -0.75, 0.0, 0.8),
        ("m:everything-0.42", "donkey", dict(x=-2.60), 0.40), ("m:everything+0.13", "bed", dict(x=2.70), 0.40), ("m:everything+0.68", "hat", dict(z=2.65), 0.35), ("m:everything+0.68", "jar", dict(x=2.60), 0.35), ("m:everything-0.40", "tom", dict(head=(0, 0, -0.5)), 0.2), ("m:everything+0.15", "tom", dict(head=(0, 0, 0.5)), 0.2), ("m:everything+0.72", "tom", dict(head=(-0.2, 0, 0), arms=(-1.6, 0.6)), 0.2),
        *place("m:empty-0.55", "field", "tom", things=("sold",)), *who("m:empty-0.55", "tom", 0.10, -0.25, 0.0, arms=(-0.6, 0.3), joy=0.6), ("m:empty+0.05", "tom", dict(arms=(-2.5, 0.65), joy=1.0, head=(-0.15, 0, 0)), 0.25), *hop("m:empty+0.15", "tom", 4, 0.10, 0.16),
        # he had lost his mind
        *place("b1-0.10", "field", "n1", "n2", "tom", things=("sold",)), *who("b1-0.10", "tom", -0.10, 1.75, 0.0, arms=(-2.4, 0.6), joy=1.0), *hop("b1+0.1", "tom", 8, 0.10, 0.17), *who("b1-0.10", "n1", -0.52, -0.62, PI2 - 0.55, armL=(-1.9, -0.35), lean=-0.10), *who("b1-0.10", "n2", 0.30, -0.62, -PI2 + 0.75, arms=(-0.3, 0.05)), ("b1+0.4", "n2", dict(head=(0, 0, 0.55)), 0.3), ("m:mind-0.35", "n2", dict(armR=(-2.55, 0.45), wave=1.0, head=(0.05, 0.12, -0.1)), 0.25), *nod("m:mind-0.1", "n1", 6, 0.22),
        # a few days before
        *place("b2-0.10", "field", "tom", things=("pit", "pile", "sign"), hat="tom", spade=True), *thing("b2-0.10", "sign", 0.86, 1.15), *who("b2-0.10", "tom", 0.0, 0.0, 0.5, armR=(-1.20, 0.10), armL=(-1.0, -0.10)), *thing("b2-0.10", "pit", PX, PY), *thing("b2-0.10", "pile", PX + 0.50, PY + 0.06, 0.0, 0.8), *dig("b2+0.35"), *dig("b2+1.40"), *dig("b2+2.45"),
        ("m:wasnt-0.85", "rich", arm(dict(x=-1.55, y=-0.32, z=0.0, s=0.92, face=PI2 - 0.45, proud=0.8, head=(0, 0, 0)), dict(armL=(-0.5, 0.1), armR="hips")), 0.04), ("m:wasnt-0.80", "rich", dict(x=-0.86), 0.8), ("m:wasnt+0.20", "rich", dict(armL=(-1.55, 0.20)), 0.3), ("m:wasnt-0.3", "tom", dict(head=(0.05, 0, -0.9)), 0.3), *nod("m:wasnt+0.55", "tom", 4, 0.2),
        *place("m:shovel-0.65", "field", "tom", "pip", things=("pit", "pile", "sign"), hat="tom", spade=True), *thing("m:shovel-0.65", "sign", 0.86, 1.15), *who("m:shovel-0.65", "tom", 0.0, 0.0, 0.5, armR=(-1.20, 0.10), armL=(-1.0, -0.10)), *pip("m:shovel-0.65", 1.02, -0.72, -PI2 + 0.3), *dig("m:shovel-0.25"),
        ("m:clunk-0.24", "tom", dict(armR=(-0.42, 0.05), armL=(-0.35, -0.15), lean=-0.24), 0.20), ("m:clunk-0.02", "tom", dict(armR=(-0.75, 0.05), lean=-0.10), 0.08), *[(f"m:clunk+{0.06 + 0.06 * i:.2f}", "tom", dict(x=0.014 if i % 2 else -0.014), 0.06) for i in range(9)], *hop("m:clunk+0.0", "pip", 1, 0.16, 0.13), ("m:clunk+0.62", "tom", dict(x=0.0, head=(0.30, 0, 0.15), lean=-0.22), 0.25),
        # a treasure
        *place("b3-0.10", "field", "tom", "pip", things=("pit", "pile", "shut", "sign"), hat="tom"), *thing("b3-0.10", "sign", 0.95, 1.15), *wear("b3-0.10", "tom", 1.0, 0.8), *who("b3-0.10", "tom", PX - 0.02, PY + 0.55, 0.0, kneel=0.8, arms=(-0.9, -0.05), head=(0.28, 0, 0)), *thing("b3-0.10", "shut", PX, PY, 0.0, 1.0, -0.05), *pip("b3-0.10", 1.18, -0.74, -PI2 + 0.3), ("m:treasure-0.05", "shut", dict(vis=0.0), 0.04), *thing("m:treasure-0.05", "hoard", PX, PY, 0.0, 1.0, -0.05), *thing("m:treasure-0.05", "gold", PX, PY - 0.05, 0.0, 0.3, 0.30), ("m:treasure+0.0", "gold", dict(s=1.0, z=0.50), 0.5),
        ("m:treasure-0.05", "tom", dict(arms=(-1.5, 0.75), head=(0.05, 0, 0), joy=0.5), 0.2), ("m:more+0.1", "tom", dict(arms=(-2.35, -0.25), joy=1.0, head=(0.10, 0, 0)), 0.3), ("m:more+0.9", "tom", dict(arms=(-1.1, 0.35), head=(0.32, 0, 0)), 0.4), ("m:treasure+0.4", "pip", dict(x=1.04, look=-0.2), 0.6), ("m:more+0.7", "pip", dict(look=0.8), 0.4),
        # he covered it up again
        *place("b4-0.10", "field", "tom", "pip", things=("pile", "sign"), hat="tom", spade=True), *thing("b4-0.10", "sign", 0.86, 1.15), *who("b4-0.10", "tom", 0.0, 0.0, 0.5, armR=(-1.20, 0.10), armL=(-1.0, -0.10)), *thing("b4-0.10", "pile", PX, PY, 0.0, 1.25), *pip("b4-0.10", 1.02, -0.72, -PI2 + 0.3), *[(f"b4+{0.05 + 0.22 * i:.2f}", "tom", dict(armR=(-0.75, 0.05) if i % 2 == 0 else (-1.20, 0.10), lean=-0.16 if i % 2 == 0 else 0.0), 0.2) for i in range(5)], *[(f"b4+{0.24 + 0.44 * i:.2f}", "pile", dict(sz=0.80 - 0.10 * i), 0.10) for i in range(3)],
        ("m:covered+0.65", "tom", dict(head=(0, 0, -0.9), lean=0.0), 0.2), ("m:covered+1.00", "tom", dict(head=(0, 0, 0.55)), 0.25), ("m:covered+1.25", "tom", dict(armL=(-2.35, -0.42), head=(0.12, 0, 0.45)), 0.25),
        *place("m:ran-0.35", "hill", "tom", hat="tom"), *who("m:ran-0.35", "tom", -1.55, -0.45, PI2 - 0.12, arms=(-2.6, 0.45), joy=1.0, lean=-0.12), ("m:ran-0.31", "tom", dict(x=1.60, y=-0.65), 1.75), *[(f"m:ran+{-0.30 + 0.17 * i:.2f}", "tom", dict(z=0.11 if i % 2 == 0 else 0.0), 0.16) for i in range(10)],
        *place("m:laughing-0.70", "home", "tom", hat="tom"), *who("m:laughing-0.70", "tom", 1.45, -0.45, -PI2 + 0.12, arms=(-2.6, 0.45), joy=1.0, lean=-0.12), ("m:laughing-0.66", "tom", dict(x=-0.05, y=-0.45), 0.95), *[(f"m:laughing+{-0.65 + 0.16 * i:.2f}", "tom", dict(z=0.10 if i % 2 == 0 else 0.0), 0.15) for i in range(6)], ("m:laughing+0.35", "tom", dict(face=0.0, z=0.0, lean=0.10, head=(-0.22, 0, 0), arms=(-0.7, -0.35)), 0.25), *[(f"m:laughing+{0.45 + 0.11 * i:.2f}", "tom", dict(z=0.025 if i % 2 == 0 else 0.0), 0.10) for i in range(6)],
        # he sold his donkey, his bed, his hat
        *place("b5-0.10", "home", "tom", "n2", things=("donkey",), hat="tom"), *who("b5-0.10", "tom", -0.95, -0.55, PI2 - 0.55, arms=(-1.2, 0.05), joy=1.0), *who("b5-0.10", "n2", 0.92, -0.60, PI2 - 0.55, armR=(-1.0, 0.45)), *thing("b5-0.10", "donkey", 0.05, -0.35, PI2 - 0.35, 0.92), ("m:donkey+0.1", "n2", dict(x=1.40, face=PI2 - 0.15), 1.1), ("m:donkey+0.1", "donkey", dict(x=0.48), 1.1), ("m:donkey+0.1", "tom", dict(armL=(-2.4, 0.3), wave=1.0), 0.3),
        *place("m:bed-0.55", "home", "tom", "n2", things=("bed",), hat="tom"), *thing("m:bed-0.55", "bed", 0.30, -0.35, 0.0, 1.0), *who("m:bed-0.55", "tom", -0.74, -0.50, PI2 - 0.55, arms=(-0.8, 0.5), joy=1.0), *who("m:bed-0.55", "n2", 0.32, -0.92, 0.0, armR="hips"), ("m:bed+0.0", "n2", dict(armR=(-2.6, 0.2), joy=0.8), 0.25), *hop("m:bed+0.1", "tom", 3, 0.09, 0.16),
        *place("m:hat-0.85", "home", "tom", "n3", hat="tom"), *who("m:hat-0.85", "tom", -0.42, -0.50, PI2 - 0.70, arms=(-0.5, 0.2), joy=1.0), *who("m:hat-0.85", "n3", 0.46, -0.50, -PI2 + 0.70, armL="down", armR=(-1.2, 0.05)), ("m:hat-0.30", "tom", dict(arms=(-2.75, 0.10)), 0.25), ("m:hat-0.02", "hat", dict(z=1.40), 0.22), ("m:hat+0.22", "hat", dict(hold="n3.robe", z=1.45), 0.04), ("m:hat+0.24", "hat", dict(z=1.12), 0.22), ("m:hat+0.26", "tom", dict(arms=(-0.8, 0.6), head=(-0.10, 0, 0)), 0.3), ("m:hat+0.45", "n3", dict(joy=1.0, head=(0.05, 0.12, 0)), 0.25),
        # poor man
        *place("b6-0.10", "home", "tom", "n1", "n2", "n3", hat="n3"), ("b6-0.10", "hat", dict(z=1.12), 0.04), *who("b6-0.10", "tom", 0.0, -0.72, 0.0, kneel=1.0, joy=1.0, arms=(-0.5, 0.05)), *who("b6-0.10", "n1", -0.86, -0.28, 0.75, head=(0.10, 0, 0.2), sad=0.8, arms="pray"), *who("b6-0.10", "n2", 0.05, 0.10, 0.0, head=(0.30, 0, 0), sad=0.8), *who("b6-0.10", "n3", 0.90, -0.28, -0.75, head=(0.10, 0, -0.2), sad=0.8, armR=(-1.6, -0.35)),
        *shake("m:poor+0.3", "n1", 9, 0.22, 0.18), *shake("m:poor+0.6", "n3", 9, 0.22, 0.18), *shake("m:losing-0.2", "n2", 7, 0.22, 0.18), ("m:losing-0.9", "tom", dict(head=(-0.05, 0, 0.5)), 0.4), ("m:losing+0.2", "tom", dict(head=(-0.05, 0, -0.5)), 0.5), ("m:losing+1.2", "tom", dict(head=(-0.05, 0.10, 0.0)), 0.4),
        # but he could not stop smiling
        *place("b7-0.10", "hill", "tom"), *who("b7-0.10", "tom", 0.0, -0.60, 0.12, joy=1.0, arms=(-0.5, 0.05), head=(0.02, 0, 0)), ("m:smiling-0.3", "tom", dict(arms=(-2.25, -0.32), head=(0.08, 0.08, 0)), 0.3), *[(f"m:smiling+{0.05 + 0.11 * i:.2f}", "tom", dict(z=0.018 if i % 2 == 0 else 0.0), 0.10) for i in range(8)],
        *place("m:knew-0.55", "cut", "tom"), *who("m:knew-0.55", "tom", 0.0, 0.40, 0.0, z=TOP, joy=1.0, arms=(-0.6, 0.5), s=0.80), *thing("m:knew-0.55", "gold", 0.0, -0.16, 0.0, 0.8, 0.72), ("m:knew+0.35", "tom", dict(armR=(-0.75, 0.05), head=(0.38, 0, 0)), 0.4), *hop("m:knew+0.8", "tom", 4, 0.08, 0.16, TOP),
        # and Jesus said
        *place("b8-0.10", "hill", "jesus", "boy", "girl", "man"), *who("b8-0.10", "jesus", 0.0, -0.10, 0.0, s=0.96, arms=(-0.8, 0.45), joy=0.8), *who("b8-0.10", "boy", -0.70, -0.55, PI - 0.85, s=0.95), *who("b8-0.10", "girl", 0.68, -0.62, PI + 0.80, s=0.95), *who("b8-0.10", "man", 1.02, 0.25, -PI2 + 0.35, s=0.90, armR="hips"), ("m:jesus+0.6", "jesus", dict(armR=(-1.6, 0.55), head=(0.02, 0, 0.2)), 0.45), ("m:kingdom-0.1", "jesus", dict(arms=(-1.25, 0.75), joy=1.0, head=(-0.08, 0, 0)), 0.45), ("m:kingdom+0.9", "jesus", dict(arms=(-0.8, 0.35), head=(0.10, 0, -0.25)), 0.5), *hop("m:kingdom+0.4", "girl", 2, 0.07, 0.15),
        # not because he was sad
        *place("b9-0.10", "field", "tom", "rich", things=("purse", "sign")), *thing("b9-0.10", "sign", 0.06, 0.70), *who("b9-0.10", "tom", -0.52, -0.42, PI2 - 0.45, armL=(-0.8, 0.1), joy=1.0), *who("b9-0.10", "rich", 0.62, -0.42, -PI2 + 0.45, arms=(-0.4, 0.05)), ("b9-0.10", "purse", dict(vis=1.0, hold="tom.L", x=0.0, y=-0.03, z=-0.10, s=1.0), 0.04), *shake("b9+0.55", "tom", 5, 0.18, 0.14), ("m:sad+0.35", "tom", dict(armL=(-1.45, 0.0), lean=-0.16), 0.35), ("m:gave-0.45", "rich", dict(armR=(-1.40, 0.0)), 0.3), ("m:gave-0.10", "purse", dict(hold="rich.R"), 0.04), ("m:gave+0.15", "sign", dict(vis=0.0), 0.04), *thing("m:gave+0.15", "sold", 0.06, 0.70), ("m:gave-0.05", "tom", dict(arms=(-2.6, 0.5), lean=0.0), 0.25), *hop("m:gave+0.1", "tom", 5, 0.11, 0.16), ("m:gave+0.4", "rich", dict(head=(0.25, 0, 0)), 0.3),
        *place("m:better-0.95", "field", "tom", things=("pit", "pile", "hoard", "gold", "sold")), *who("m:better-0.95", "tom", PX, PY + 0.56, 0.0, kneel=0.6, arms=(-1.1, 0.35), joy=1.0, head=(0.25, 0, 0)), *thing("m:better-0.95", "sold", -0.78, 0.75), *thing("m:better-0.95", "pit", PX, PY), *thing("m:better-0.95", "pile", PX + 0.66, PY + 0.20, 0.0, 0.8), *thing("m:better-0.95", "hoard", PX, PY, 0.0, 1.0, -0.05), *thing("m:better-0.95", "gold", PX, PY - 0.05, 0.0, 1.0, 0.50), ("m:better-0.1", "tom", dict(arms=(-2.5, 0.60), head=(-0.18, 0, 0)), 0.35),
        # what would you let go of?
        *place("b10-0.10", "field", "tom", "pip", things=("pit", "hoard", "gold", "sold")), *who("b10-0.10", "tom", 0.0, 0.25, 0.0, joy=1.0, arms=(-0.8, 0.6)), *thing("b10-0.10", "sold", -0.78, 0.75), *thing("b10-0.10", "pit", 0.0, -0.35), *thing("b10-0.10", "hoard", 0.0, -0.35, 0.0, 1.0, -0.05), *thing("b10-0.10", "gold", 0.0, -0.40, 0.0, 0.9, 0.42), *pip("b10-0.10", 1.02, -0.62, -PI2 + 0.4), ("b10+0.4", "pip", dict(x=0.66, y=-0.52), 1.0), ("m:letgo+0.1", "tom", dict(head=(0, 0.10, 0), armL=(-1.2, 0.45)), 0.5), ("m:field2-0.4", "tom", dict(arms=(-1.0, 0.75), head=(0, 0, 0)), 0.4), ("m:field2+0.2", "pip", dict(face=-0.35, look=0.3), 0.4),
    ],
    shots=[
        ("m:empty-0.55", (0.0, -0.1, 0.70), -90, 6, 5.2, 45, 0.10),
        ("b1-0.10", (-0.12, 0.0, 0.70), -90, 5, 4.8, 45, 0.12),
        ("b2-0.10", (-0.05, -0.5, 0.86), -90, 4, 3.9, 46, 0.08),
        ("m:wasnt-0.85", (0.24, -0.1, 0.62), -90, 6, 4.7, 46, 0.10),
        ("m:shovel-0.65", (-0.10, -0.1, 0.64), -90, 5, 4.9, 46, 0.06),
        ("b3-0.10", (0.42, -0.2, 0.44), -90, 8, 4.3, 47, 0.14),
        ("m:more-0.30", (0.50, -0.1, 0.52), -90, 9, 4.3, 46, 0.10),
        ("b4-0.10", (PX + 0.06, -0.1, 0.52), -90, 8, 3.6, 47, 0.12),
        ("m:ran-0.35", (0.44, -0.1, 0.56), -90, 6, 4.7, 46, 0.06),
        ("m:laughing-0.70", (0.0, -0.4, 0.70), -90, 5, 5.0, 45, 0.04),
        ("b5-0.10", (0.0, -0.3, 0.70), -90, 5, 4.4, 45, 0.08),
        ("m:bed-0.55", (0.05, -0.3, 0.68), -90, 5, 5.6, 45, 0.06),
        ("m:hat-0.85", (0.02, -0.4, 0.66), -90, 6, 5.4, 45, 0.06),
        ("b6-0.10", (0.02, -0.5, 0.90), -90, 3, 3.3, 47, 0.06),
        ("b7-0.10", (0.0, -0.3, 0.66), -90, 5, 5.4, 46, 0.10),
        ("m:knew-0.55", (0.0, -0.6, 0.92), -90, 2, 2.3, 48, 0.12),
        ("b8-0.10", (0.0, 0.0, 1.22), -90, 3, 4.6, 45, 0.16),
        ("b9-0.10", (0.05, -0.2, 0.72), -90, 5, 5.2, 45, 0.10),
        ("m:better-0.95", (0.02, -0.4, 0.72), -90, 5, 4.0, 46, 0.08),
        ("b10-0.10", (PX, 0.0, 0.60), -90, 8, 3.5, 46, 0.12),
        (None, (0.05, -0.1, 0.62), -90, 9, 5.2, 45, 0.10),
    ],
    sfx=[("m:everything-0.42", "zip-up.wav", 0.05), ("m:everything+0.13", "zip-up.wav", 0.05), ("m:everything+0.68", "zip-up.wav", 0.05), ("m:empty+0.05", "boing.wav", 0.06), ("b2+0.38", "dig.wav", 0.16), ("b2+1.43", "dig.wav", 0.16), ("b2+2.48", "dig.wav", 0.16), ("m:shovel-0.20", "dig.wav", 0.16), ("m:clunk-0.04", "clonk_big.wav", 0.22), ("m:treasure-0.05", "squeak.wav", 0.08), ("m:treasure+0.05", "sparkle.wav", 0.15), ("b4+0.10", "dig.wav", 0.12), ("b4+0.54", "dig.wav", 0.12), ("b4+0.98", "dig.wav", 0.12),
         ("m:ran-0.30", "crowd_walk.wav", 0.06), ("m:donkey+0.33", "ding.wav", 0.06), ("m:bed+0.33", "ding.wav", 0.06), ("m:hat+0.23", "ding.wav", 0.06), ("m:knew-0.50", "sparkle.wav", 0.10), ("m:gave-0.05", "clink.wav", 0.10), ("m:better-0.90", "sparkle.wav", 0.12)],
)

if __name__ == "__main__":
    stage.main(EP)
