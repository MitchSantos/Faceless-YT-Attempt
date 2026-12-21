"""Narration for a Nightmare Minutes episode (same method as tools/lamb/vo.py, other voice and folder).
    python tools/horror/vo.py lantern
"""
import importlib.util
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load(name, f):
    s = importlib.util.spec_from_file_location(name, f)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


vo = load("lamb_vo", HERE.parent / "lamb/vo.py")
vo.OUT = HERE.parents[1] / "assets/horror"
vo.NARRATOR = {"voice_id": "iP95p4xoKVk53GoZ742B", "name": "Chris (down-to-earth, American)",
               "model_id": "eleven_multilingual_v2",
               "voice_settings": {"stability": 0.42, "similarity_boost": 0.8, "style": 0.15, "speed": 0.9}}


def spec(ep):
    v = dict(load("ep_" + ep, HERE / "eps" / f"{ep}.py").EP["vo"])
    v.setdefault("hold", 2.6)
    return v


vo.spec = spec
if __name__ == "__main__":
    vo.main(sys.argv[1])
