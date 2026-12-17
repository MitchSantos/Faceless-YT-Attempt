"""The sets of Cubópolis: plain data (no Blender), shared by the writer, the stager, the timeline and the director.

Every set keeps the same acting area around the origin (the speaker slots in gauntlet/stage.py) and an open
front (-Y) for cameras. Places are named spots characters can walk or hop to.
"""
from __future__ import annotations

DEFAULT = "square"

SETS = {
    "island": {
        "desc": "the original test island: grass blocks, two trees, Pip's little workshop behind",
        "places": {"door": (1.6, 4.2), "center": (0.4, 0.8)},
    },
    "square": {
        "desc": "the town square, in daylight: Bento's shop (the door), a fountain, lamp posts, benches, colourful houses",
        "places": {"door": (3.4, 4.6), "center": (0.4, 0.8), "fountain": (-2.9, 4.4), "bench": (-4.6, 1.6)},
    },
    "workshop": {
        "desc": "inside Pip's lopsided workshop: workbench, gears on the wall, blueprints, a half-built robot, crates",
        "places": {"door": (0.6, 4.0), "center": (0.4, 0.8), "bench": (-2.8, 3.0), "robot": (3.6, 2.6)},
    },
    "edge": {
        "desc": "the Edge, at golden hour: the island ends at a cliff and the clouds begin; the Tall Tree with Moss's lookout",
        "places": {"edge": (0.6, 4.4), "center": (0.4, 0.8), "tree": (-3.4, 2.6)},
    },
    "glitch": {
        "desc": "the Glitch Zone: grey, colourless blocks, floating broken cubes, holes in the ground, a flickering cyan rift",
        "places": {"rift": (2.4, 3.4), "center": (0.4, 0.8)},
    },
}

WRITABLE = [k for k in SETS if k != "island"]   # sets a writer may choose


def get(name: str | None) -> dict:
    return SETS.get(name or DEFAULT, SETS[DEFAULT])


def places(name: str | None) -> dict:
    return get(name)["places"]


def menu() -> str:
    """For prompts: one line per set with its places."""
    return "\n".join(f"- {k}: {v['desc']} (places: {', '.join(v['places'])})" for k, v in SETS.items() if k in WRITABLE)
