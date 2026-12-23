"""Narration for a Little Lamb episode: ElevenLabs text-to-speech with timestamps -> mp3 + beat/mark times.

    python tools/lamb/vo.py ruler            # writes assets/lamb/ruler_vo.mp3 and assets/lamb/ruler_vo.json
The key is injected by the network proxy; nothing secret is stored here.
"""
from __future__ import annotations

import base64
import json
import sys
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "assets/lamb"
NARRATOR = {"voice_id": "pqHfZKP75CvOlQylNhV4", "name": "Bill (wise, mature, American)",
            "model_id": "eleven_multilingual_v2",
            "voice_settings": {"stability": 0.55, "similarity_boost": 0.8, "style": 0.2}}

EPISODES = {
    "ruler": dict(
        text=("This man had everything... and he still ran to Jesus with one question.\n"
              "He was young. Rich. Important. He fell on his knees and asked, \"Good Teacher, what must I do to have "
              "eternal life?\"\n"
              "Jesus said, \"You know the commandments. Do not steal. Do not lie. Honor your father and mother.\"\n"
              "\"I have kept all of these since I was a boy.\"\n"
              "And then... Jesus looked at him, and loved him.\n"
              "\"One thing you lack. Go, sell what you have, and give to the poor... Then come, follow me.\"\n"
              "His face fell. He walked away sad... because he owned so much.\n"
              "He came asking how to gain everything... but he could not let go of what he had.\n"
              "So what would be the hardest thing for you to let go?"),
        beats=["This man", "He was young", "Jesus said", "\"I have kept", "And then", "\"One thing", "His face",
               "He came", "So what"],
        marks={"steal": "steal", "lie": "lie.", "honor": "Honor", "sell": "sell", "poor": "poor", "follow": "follow"},
        hold=3.6),
}


def spec(ep):
    if ep in EPISODES:
        return EPISODES[ep]
    import importlib.util
    f = Path(__file__).resolve().parent / "eps" / f"{ep}.py"
    m = importlib.util.spec_from_file_location("ep_" + ep, f)
    mod = importlib.util.module_from_spec(m)
    m.loader.exec_module(mod)
    return mod.EP["vo"]


def remark(ep):
    """New beats and marks for a narration that is already recorded: `vo.py <slug> --marks` (no credits used)."""
    E, f = spec(ep), OUT / f"{ep}_vo.json"
    v = json.loads(f.read_text())
    text, at_ = "", []
    for w in v["words"]:
        at_ += [w["s"] + (w["e"] - w["s"]) * i / max(1, len(w["w"])) for i in range(len(w["w"]))] + [w["e"]]
        text += w["w"] + " "
    assert text.split() == E["text"].split(), "the words changed: record it again"
    pos, beats, marks = 0, [], {}
    for b in E["beats"]:
        pos = text.index(b, pos)
        beats.append(round(at_[pos], 3))
    beats[0], pos = 0.0, 0
    for k, m in E["marks"].items():
        pos = text.index(m, pos)
        marks[k] = round(at_[pos], 3)
    v.update(beats=beats, marks=marks, end=round(v["words"][-1]["e"] + E.get("hold", 3.6), 2))
    f.write_text(json.dumps(v, indent=1))
    print(ep, "end", v["end"], "beats", beats, "marks", marks)


def guess(ep):
    """Timings without a recording, from the narrator's measured pace: `vo.py <slug> --guess`. The scenes can be built and
    checked with them; the real recording later replaces the file (same words, same beats and marks)."""
    import re
    f = OUT / f"{ep}_vo.json"
    if f.exists() and not json.loads(f.read_text()).get("guess"):
        sys.exit(f"{f} is a real recording, nothing written")
    pace = [0, 0.05, 0.105, 0.162, 0.267, 0.348, 0.406, 0.46, 0.555, 0.60, 0.72]
    words, t = [], 0.1
    for w in spec(ep)["text"].split():
        n = len(re.sub(r"\W", "", w))
        d = 1.12 * (pace[min(n, 10)] + 0.07 * max(0, n - 10))
        words.append({"w": w, "s": round(t, 3), "e": round(t + d, 3)})
        m = re.search(r"(\.\.\.|[.,!?:;])[\"']*$", w)
        t += d + 1.12 * ({",": 0.25, ":": 0.45, ";": 0.4}.get(m.group(1), 0.58) if m else 0.062)
    f.write_text(json.dumps({"voice": "guess", "guess": True, "words": words}))
    remark(ep)


def main(ep):
    E = spec(ep)
    body = {"text": E["text"], "model_id": NARRATOR["model_id"], "voice_settings": NARRATOR["voice_settings"]}
    req = urllib.request.Request(
        f"https://api.elevenlabs.io/v1/text-to-speech/{NARRATOR['voice_id']}/with-timestamps?output_format=mp3_44100_128",
        data=json.dumps(body).encode(), headers={"Content-Type": "application/json", "xi-api-key": "proxy-injected"})
    r = json.loads(urllib.request.urlopen(req, timeout=180).read())
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / f"{ep}_vo.mp3").write_bytes(base64.b64decode(r["audio_base64"]))
    al = r["alignment"]
    chars, st, en = al["characters"], al["character_start_times_seconds"], al["character_end_times_seconds"]
    text = "".join(chars)

    def at(s, start=0):
        k = text.index(s, start)
        return k, st[k]
    beats, pos = [], 0
    for b in E["beats"]:
        pos, tb = at(b, pos)
        beats.append(round(tb, 3))
    beats[0] = 0.0
    marks, pos = {}, 0
    for k, s in E["marks"].items():
        pos, tm = at(s, pos)
        marks[k] = round(tm, 3)
    # words, for the captions
    words, cur, s0 = [], "", None
    for ch, a, b in zip(chars, st, en):
        if ch.isspace():
            if cur:
                words.append({"w": cur, "s": round(s0, 3), "e": round(prev, 3)})
            cur, s0 = "", None
            continue
        if s0 is None:
            s0 = a
        cur, prev = cur + ch, b
    if cur:
        words.append({"w": cur, "s": round(s0, 3), "e": round(prev, 3)})
    end = round(words[-1]["e"] + E.get("hold", 3.6), 2)
    (OUT / f"{ep}_vo.json").write_text(json.dumps({"voice": NARRATOR["name"], "beats": beats, "marks": marks,
                                                   "end": end, "words": words}, indent=1))
    print(ep, "end", end, "beats", beats)


if __name__ == "__main__":
    (guess if "--guess" in sys.argv else remark if "--marks" in sys.argv else main)(sys.argv[1])
