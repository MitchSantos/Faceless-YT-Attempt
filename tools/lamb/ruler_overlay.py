"""Little Lamb EP01 overlay: word-timed captions, commandment tags, verse end card, narration + music + bells.

    python tools/lamb/ruler_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PIL import ImageFont

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "explainer"))
import hud  # noqa: E402

ROOT = HERE.parents[1]
VO = json.loads((ROOT / "assets/lamb/ruler_vo.json").read_text())
END = VO["end"]
BEATS, MARKS = VO["beats"], VO["marks"]
W, H = hud.W, hud.H
CREAM, INK = (250, 242, 226), (58, 36, 24)
GOLD, WINE = (226, 164, 58), (150, 40, 34)
_f: dict = {}


def F(name, n):
    k = (name, n)
    if k not in _f:
        _f[k] = ImageFont.truetype(str(ROOT / "assets/fonts" / name), n)
    return _f[k]


def chunks(words, maxw=4):
    """Caption groups: up to 4 words, broken at punctuation and at pauses."""
    out, cur = [], []
    for i, w in enumerate(words):
        cur.append(w)
        nxt = words[i + 1] if i + 1 < len(words) else None
        brk = len(cur) >= maxw or w["w"][-1] in ".,?!\u2026\"" or (nxt and nxt["s"] - w["e"] > 0.35)
        if brk or nxt is None:
            out.append({"text": " ".join(x["w"] for x in cur).replace('"', "").replace("...", "\u2026"),
                        "s": cur[0]["s"], "e": cur[-1]["e"], "words": list(cur)})
            cur = []
    for a, b in zip(out, out[1:]):
        a["e"] = min(max(a["e"] + 0.25, a["e"]), b["s"])
    return out


CAPS = chunks(VO["words"])
TAGS = [("tab0", "steal", "DO NOT STEAL"), ("tab1", "lie", "DO NOT LIE"), ("tab2", "honor", "HONOR YOUR PARENTS")]
VERSE = ["\u201cThen Jesus beholding him", "loved him, and said unto him,", "One thing thou lackest\u2026\u201d"]


def caption(d, t):
    for c in CAPS:
        if c["s"] - 0.05 <= t < c["e"]:
            k = hud.ease((t - c["s"] + 0.05) / 0.12)
            size = 66
            while d.textlength(c["text"].upper(), font=F("Nunito-Black.ttf", size)) > W - 140:
                size -= 2
            txt = c["text"].upper()
            x0 = W / 2 - d.textlength(txt, font=F("Nunito-Black.ttf", size)) / 2
            y = 1405 + 18 * (1 - k)
            # word-by-word highlight: spoken words cream, the current one gold
            x = x0
            for w in c["words"]:
                s = w["w"].replace('"', "").replace("...", "\u2026").upper()
                col = GOLD if w["s"] <= t < w["e"] + 0.05 else CREAM
                d.text((x, y), s, font=F("Nunito-Black.ttf", size), fill=col + (int(255 * k),), anchor="lm",
                       stroke_width=7, stroke_fill=INK + (int(230 * k),))
                x += d.textlength(s + " ", font=F("Nunito-Black.ttf", size))
            return


def tag(d, t, row):
    for key, mk, label in TAGS:
        t0, t1 = MARKS[mk] + 0.15, BEATS[3] - 0.3
        if t0 <= t < t1 and key in row["pts"]:
            x, y = row["pts"][key]
            a = int(255 * hud.ease((t - t0) / 0.2) * (1 - hud.ease((t - t1 + 0.3) / 0.3)))
            hud.chip(d, x * W, y * H - 26, label, 26, fill=CREAM, ink=WINE, a=a, pad=(18, 12))


def title(d, t):
    if t < BEATS[1]:
        a = int(255 * (1 - hud.ease((t - BEATS[1] + 0.6) / 0.6)))
        d.text((W / 2, 170), "THE RICH YOUNG RULER", font=F("Lora-Bold.ttf", 60), fill=CREAM + (a,), anchor="mm",
               stroke_width=6, stroke_fill=INK + (int(a * 0.85),))
        d.text((W / 2, 238), "Mark 10:17\u201322", font=F("Lora-MediumItalic.ttf", 40), fill=CREAM + (a,),
               anchor="mm", stroke_width=4, stroke_fill=INK + (int(a * 0.8),))


def endcard(d, t):
    t0 = BEATS[8] - 0.2
    if t < t0:
        return
    k = hud.ease((t - t0) / 0.5)
    a = int(255 * k)
    x0, y0, x1, y1 = 90, 250 + int(30 * (1 - k)), W - 90, 700 + int(30 * (1 - k))
    d.rounded_rectangle((x0, y0, x1, y1), 34, fill=(250, 240, 220, int(235 * k)), outline=GOLD + (a,), width=5)
    for i, line in enumerate(VERSE):
        d.text((W / 2, y0 + 100 + i * 78), line, font=F("Lora-MediumItalic.ttf", 50), fill=INK + (a,), anchor="mm")
    d.text((W / 2, y0 + 370), "MARK 10:21 (KJV)", font=F("Nunito-Black.ttf", 36), fill=WINE + (a,), anchor="mm")


def draw(d, t, row, L):
    title(d, t)
    tag(d, t, row)
    endcard(d, t)
    caption(d, t)


CUES = [(0.0, str(ROOT / "assets/lamb/ruler_vo.mp3"), 1.0),
        (0.05, "ding.wav", 0.16),
        (MARKS["steal"] + 0.1, "puff.wav", 0.12), (MARKS["lie"] + 0.1, "puff.wav", 0.12),
        (MARKS["honor"] + 0.1, "puff.wav", 0.12),
        (BEATS[8] - 0.2, "ding.wav", 0.16), (BEATS[8] + 0.4, "sparkle.wav", 0.10)]

if __name__ == "__main__":
    hud.run(draw, CUES, END)
