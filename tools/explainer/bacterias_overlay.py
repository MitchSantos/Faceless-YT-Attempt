"""Captions, counters and sound for bacterias.py.   python tools/explainer/bacterias_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Source for every number: Sender, Fuchs & Milo (2016), an estimate for a typical adult: about 38 trillion bacteria and
about 30 trillion human cells (about 1.3 bacteria per human cell; the old "10 to 1" is wrong); most of them live in
the large intestine; all together about 0.2 kg (about 200 g); they help digest food.
The race counter is the same pace for both (labels.json "race", in trillions): the cells stop at 30, the bacteria go
on to 38. The ratio counter ("per_cell") runs from 10 down to 1.3; the scale counter ("grams") from 0 to 200.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with bacterias.py
END = 45.0
T_Q, T_Q1, T_R0, T_R1 = 2.2, 4.2, 3.0, 12.0
T_PAN1, T_PAN1B, T_STACK0, T_STACK1, T_FALSE, T_MELT1 = 15.0, 16.8, 16.4, 18.4, 20.0, 21.2
T_PAN2, T_PAN2B, T_SPECK0, T_SPECK1 = 25.0, 26.8, 26.2, 28.4
T_PAN3, T_PAN3B, T_PILE0, T_PILE1 = 31.5, 33.2, 32.6, 35.4
T_BACK, T_BITE, T_CARD = 37.6, (38.6, 39.6), 40.0
B_TRI, C_TRI = 38.0, 30.0
T_CELLS = T_R0 + (T_R1 - T_R0) * (1 - (1 - C_TRI / B_TRI) ** 0.5)      # 7.87 s: the cells stop at 30
T_PASS = T_CELLS + 1.3
NEXT = "PRÓXIMO: OLHAR O CELULAR A 100 KM/H?"

CAPS = [
    (-1.0, "VOCÊ NUNCA ESTÁ SOZINHO", TEAL, CREAM),
    (T_Q, "SUAS CÉLULAS × SUAS BACTÉRIAS", CREAM, INK),
    (T_R0 + 1.0, "QUEM TEM MAIS?", GOLD, INK),
    (T_CELLS, "SUAS CÉLULAS: CERCA DE 30 TRILHÕES", CREAM, INK),
    (T_PASS, "E AS BACTÉRIAS CONTINUAM…", GOLD, INK),
    (T_R1, "CERCA DE 38 TRILHÕES DE BACTÉRIAS!", TEAL, CREAM),
    (T_R1 + 1.4, "MAIS BACTÉRIAS DO QUE CÉLULAS SUAS", CREAM, INK),
    (T_PAN1, "MAS DIZIAM QUE ERAM 10 PRA 1…", CREAM, INK),
    (T_STACK1 + 0.1, "10 BACTÉRIAS PARA CADA CÉLULA?", CREAM, INK),
    (T_FALSE, "FALSO!", RED, CREAM),
    (T_MELT1 + 0.2, "CERCA DE 1,3 PRA 1", TEAL, CREAM),
    (T_MELT1 + 1.7, "10 CÉLULAS PRA 13 BACTÉRIAS", CREAM, INK),
    (T_PAN2, "E ONDE MORA A MAIORIA?", CREAM, INK),
    (T_SPECK1 + 0.1, "A MAIORIA VIVE NO INTESTINO GROSSO", TEAL, CREAM),
    (T_PAN3, "E QUANTO PESAM TODAS JUNTAS?", CREAM, INK),
    (T_PILE1, "TODAS JUNTAS: CERCA DE 200 G", TEAL, CREAM),
    (T_BACK + 0.1, "E ELAS AJUDAM A DIGERIR A COMIDA", TEAL, CREAM),
]
CUES = [(0.05, "sparkle.wav", 0.45), (0.4, "squeak.wav", 0.35), (T_Q, "zip-up.wav", 0.45),
        (T_R0, "power-up.wav", 0.45), (T_CELLS, "ding.wav", 0.5), (T_PASS, "squeak.wav", 0.35),
        (T_R1, "ding.wav", 0.7), (T_R1 + 0.05, "sparkle.wav", 0.5), (T_R1 + 1.4, "boing.wav", 0.4),
        (T_PAN1, "zip-up.wav", 0.45), (T_STACK0, "power-up.wav", 0.4), (T_FALSE, "slide-down.wav", 0.55),
        (T_MELT1 + 0.2, "ding.wav", 0.65), (T_MELT1 + 1.7, "boing.wav", 0.35),
        (T_PAN2, "zip-up.wav", 0.45), (T_SPECK0, "sparkle.wav", 0.45), (T_SPECK1 + 0.1, "ding.wav", 0.6),
        (T_PAN3, "zip-up.wav", 0.45), (T_PILE0, "power-up.wav", 0.4), (T_PILE1, "ding.wav", 0.65),
        (T_BACK, "slide-down.wav", 0.4), (T_BITE[0], "squeak.wav", 0.35), (T_BITE[1], "squeak.wav", 0.35),
        (T_BITE[1] + 0.3, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]
CUES += [(T_FALSE + 0.1 + 0.13 * k, "puff.wav", 0.28) for k in range(8)]
CUES = sorted(CUES)


def tri(v):
    return hud.num(v, 1) if v < 29.95 else hud.num(round(v))


def box_panel(d, y0=1500, h=300):
    d.rounded_rectangle((70 + 5, y0 + 7, W - 70 + 5, y0 + h + 7), 30, fill=(20, 10, 4, 90))
    d.rounded_rectangle((70, y0, W - 70, y0 + h), 30, fill=CREAM + (246,))


def fit(d, s, fs, maxw):
    while d.textlength(s, font=hud.F(fs)) > maxw and fs > 26:
        fs -= 2
    return fs


def panel(d, label, value, sub=None, sub_fill=TEAL, sub_ink=CREAM, ink=INK, pop=1.0, y0=1500, h=300):
    """The bottom counter panel: a label, a number, an optional chip under it."""
    box_panel(d, y0, h)
    d.text((W // 2, y0 + 48), label, font=hud.F(34), fill=DIM + (255,), anchor="mm")
    fs = int(fit(d, value, 92, W - 200) * pop)
    d.text((W // 2, y0 + 128), value, font=hud.F(fs), fill=ink + (255,), anchor="mm")
    if sub:
        hud.chip(d, W // 2, y0 + 228, sub, 40, sub_fill, sub_ink, pad=(24, 12))


def race_panel(d, t, v, y0=1500, h=300):
    """Two counters side by side: your cells against your bacteria (trillions)."""
    box_panel(d, y0, h)
    cells, bac = min(v, C_TRI), v
    done_c, done_b = t >= T_CELLS, t >= T_R1
    for cx, label, val, done, col, t_done in ((290, "CÉLULAS SUAS", cells, done_c, INK, T_CELLS),
                                              (W - 290, "BACTÉRIAS", bac, done_b, TEAL, T_R1)):
        d.text((cx, y0 + 46), label, font=hud.F(34), fill=DIM + (255,), anchor="mm")
        s = "?" if t < T_R0 else tri(val)
        pop = 1 + 0.12 * max(0.0, 1 - (t - t_done) / 0.25) if done else 1.0
        d.text((cx, y0 + 132), s, font=hud.F(int(96 * pop)), fill=(TEAL if (done and col == TEAL) else INK) + (255,),
               anchor="mm")
        d.text((cx, y0 + 214), "TRILHÕES", font=hud.F(32), fill=DIM + (255,), anchor="mm")
    d.line((W // 2, y0 + 40, W // 2, y0 + h - 40), fill=DIM + (120,), width=4)
    hud.chip(d, W // 2, y0 + 132, "×", 44, GOLD, INK, pad=(16, 6))
    if t >= T_R1 + 0.5:
        k = int(255 * hud.ease((t - T_R1 - 0.5) / 0.25))
        hud.chip(d, W - 290, y0 + h - 8, "VENCERAM!", 34, TEAL, CREAM, k, pad=(20, 8))


def tag_fade(d, pt, text, t, t0, t1, size=34, fill=TEAL, ink=CREAM, dy=-34):
    if t0 <= t < t1:
        a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
        hud.tag(d, pt, text, size, fill, ink, dy=dy, a=a)


def flash(d, t):
    a = 235 * max(0.0, 1 - abs(t - T_BACK + 0.02) / 0.14)
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (int(a),))


def draw(d, t, row, L):
    flash(d, t)
    for y in range(0, 300):                              # a soft dark band keeps the title calm
        a = int(110 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(30, 18, 10, a))
    hud.title(d, ("QUANTAS BACTÉRIAS", "VIVEM EM VOCÊ?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if T_PILE1 + 0.4 <= t < T_BACK:
        a = int(255 * hud.ease((t - T_PILE1 - 0.4) / 0.3))
        hud.outlined(d, W // 2, 425, "ESTIMATIVA DE CIENTISTAS (2016)", 34, (255, 240, 220), a=a)
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 38 TRILHÕES", "de bactérias, contra cerca de 30 trilhões de células suas"),
                                (RED, "10 PRA 1? FALSO", "são cerca de 1,3 bactéria por célula sua"),
                                (GOLD, "CERCA DE 200 G", "a maioria vive no intestino grosso e ajuda a digerir")],
                 NEXT, y0=1270)
        return

    # ---- labels in the scene ----
    tag_fade(d, p["you"], "VOCÊ", t, T_Q1 - 0.6, T_PAN1 + 0.2, 36)
    tag_fade(d, p["tubeC"], "CÉLULAS SUAS", t, T_Q1 - 0.6, T_PAN1 + 0.2, 32, CREAM, INK)
    tag_fade(d, p["tubeB"], "BACTÉRIAS", t, T_Q1 - 0.6, T_PAN1 + 0.2, 32, TEAL, CREAM)
    tag_fade(d, p["cells"], "10 CÉLULAS", t, T_PAN1B - 0.3, T_PAN2 + 0.2, 32, CREAM, INK, dy=40)
    tag_fade(d, p["bacs"], "100 BACTÉRIAS", t, T_STACK1 - 0.2, T_FALSE, 32, RED, CREAM)
    tag_fade(d, p["bacs"], "13 BACTÉRIAS", t, T_MELT1 + 0.1, T_PAN2 + 0.2, 32, TEAL, CREAM)
    tag_fade(d, p["colon"], "INTESTINO GROSSO", t, T_SPECK1 + 0.1, T_PAN3 + 0.2, 32, TEAL, CREAM, dy=0)
    tag_fade(d, p["belly"], "VOCÊ POR DENTRO", t, T_PAN2B - 0.4, T_SPECK1, 32, CREAM, INK, dy=30)

    # ---- the number at the bottom ----
    if t < T_PAN1 + 0.6:
        race_panel(d, t, row["race"])
    elif t < T_PAN2 + 0.6:
        v = row["per_cell"]
        done = t >= T_MELT1
        s = "10" if t < T_FALSE else hud.num(v, 1)
        if t < T_STACK1:
            sub, sf, si = "O QUE DIZIAM", CREAM, INK
        elif not done:
            sub, sf, si = ("10 PRA 1?" if t < T_FALSE else "FALSO!"), RED, CREAM
        else:
            sub, sf, si = "CERCA DE 1,3 PRA 1", TEAL, CREAM
        panel(d, "BACTÉRIAS POR CÉLULA SUA", s, sub, sf, si, TEAL if done else INK,
              pop=1 + 0.10 * max(0.0, 1 - (t - T_MELT1) / 0.25) if done else 1.0)
    elif t < T_PAN3 + 0.6:
        done = t >= T_SPECK1 + 0.1
        panel(d, "BACTÉRIAS EM VOCÊ", "38 TRILHÕES", "A MAIORIA NO INTESTINO GROSSO" if done else "ONDE ELAS VIVEM?",
              TEAL if done else CREAM, CREAM if done else INK, INK)
    elif t < T_BACK:
        g = row["grams"]
        done = t >= T_PILE1
        panel(d, "PESO DE TODAS AS SUAS BACTÉRIAS", hud.num(round(g)) + " G", "CERCA DE 200 G" if done else "PESANDO…",
              TEAL if done else CREAM, CREAM if done else INK, TEAL if done else INK,
              pop=1 + 0.10 * max(0.0, 1 - (t - T_PILE1) / 0.25) if done else 1.0)
    else:
        panel(d, "BACTÉRIAS EM VOCÊ", "38 TRILHÕES", "1,3 POR CÉLULA SUA", TEAL, CREAM, TEAL)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
