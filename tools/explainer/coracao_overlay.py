"""Captions, counters and sound for coracao.py.   python tools/explainer/coracao_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

END, T_CUT, T_CARD = 45.5, 2.4, 40.6                                         # keep in step with coracao.py
T_MIN, T_HOUR, T_DAY, T_LIFE = 11.9, 21.0, 28.7, 36.9                        # when each time-lapse lands
A_MIN, A_HOUR, A_DAY, A_LIFE = 8.5, 18.0, 25.5, 33.4                         # when each one starts
ML = 0.07
YEAR = 365.25 * 86400
CAPS = [
    (-1.0, "ISSO É 1 DIA DO SEU CORAÇÃO", TEAL, CREAM),
    (T_CUT + 0.05, "VAMOS VER DO COMEÇO", CREAM, INK),
    (3.15, "1 BATIDA: CERCA DE 70 ML DE SANGUE", RED, CREAM),
    (5.7, "UMA XÍCARA DE CAFEZINHO POR BATIDA", CREAM, INK),
    (8.3, "ACELERANDO O RELÓGIO…", GOLD, INK),
    (T_MIN, "1 MINUTO: CERCA DE 70 BATIDAS", TEAL, CREAM),
    (13.5, "CERCA DE 5 LITROS: TODO O SEU SANGUE", RED, CREAM),
    (15.1, "ELE DÁ A VOLTA COMPLETA EM 1 MINUTO", CREAM, INK),
    (16.8, "E EM 1 HORA?", GOLD, INK),
    (T_HOUR, "1 HORA: CERCA DE 300 LITROS", TEAL, CREAM),
    (22.6, "DÁ PRA ENCHER UMA BANHEIRA GRANDE", CREAM, INK),
    (24.1, "E EM 1 DIA INTEIRO?", GOLD, INK),
    (T_DAY, "1 DIA: CERCA DE 7.000 LITROS", TEAL, CREAM),
    (30.3, "E CERCA DE 100.000 BATIDAS", CREAM, INK),
    (31.8, "E NUMA VIDA DE 80 ANOS?", GOLD, INK),
    (34.6, "CADA UMA É UMA PISCINA OLÍMPICA", CREAM, INK),
    (T_LIFE, "CERCA DE 80 PISCINAS OLÍMPICAS!", TEAL, CREAM),
    (38.5, "CERCA DE 3 BILHÕES DE BATIDAS…", RED, CREAM),
    (39.6, "…SEM TIRAR NEM UM DIA DE FOLGA", CREAM, INK),
]
BASE_CUES = [(0.1, "sparkle.wav", 0.5), (0.3, "zip-up.wav", 0.4), (2.0, "ding.wav", 0.55), (T_CUT, "slide-down.wav", 0.5),
             (A_MIN, "zip-up.wav", 0.5), (T_MIN, "ding.wav", 0.6), (13.5, "sparkle.wav", 0.4), (16.75, "squeak.wav", 0.4),
             (A_HOUR, "zip-up.wav", 0.5), (T_HOUR, "ding.wav", 0.6), (24.1, "squeak.wav", 0.4), (A_DAY, "zip-up.wav", 0.5),
             (T_DAY, "ding.wav", 0.65), (30.3, "sparkle.wav", 0.4), (31.8, "squeak.wav", 0.4), (A_LIFE, "zip-up.wav", 0.55),
             (T_LIFE, "power-up.wav", 0.6), (T_LIFE + 0.1, "sparkle.wav", 0.5), (T_LIFE + 0.55, "boing.wav", 0.35),
             (38.5, "ding.wav", 0.6), (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink)
TAGS = [(-1.0, T_CUT - 0.15, "you", "VOCÊ", TEAL, CREAM), (-1.0, T_CUT - 0.15, "truck", "CAMINHÃO-PIPA", CREAM, INK),
        (T_CUT + 0.25, 5.5, "you", "VOCÊ", TEAL, CREAM), (T_CUT + 0.25, 5.5, "heart", "SEU CORAÇÃO", RED, CREAM),
        (3.4, 7.7, "cup", "XÍCARA: 70 ML", CREAM, INK), (T_MIN, 16.6, "bucket", "BALDE: 5 LITROS", CREAM, INK),
        (T_HOUR, 24.0, "tub", "BANHEIRA: 300 LITROS", CREAM, INK),
        (T_DAY, 31.7, "truck", "CAMINHÃO-PIPA: 7.000 LITROS", CREAM, INK), (T_LIFE + 0.3, T_CARD, "you", "VOCÊ", TEAL, CREAM)]


def cues(L):
    """The fixed cues, plus a soft thump on every single beat (read from the scene's own beat counter)."""
    out, rows = list(BASE_CUES), L["rows"]
    for a, b in zip(rows, rows[1:]):
        if not b["hook"] and b["fast"] < 0.3 and b["beats"] == a["beats"] + 1 and b["t"] < T_CARD + 3.5:
            out.append((b["t"], "puff.wav", 0.22 if b["t"] < T_CARD else 0.12))
    return sorted(out)


def clock_text(beats):
    """Time since the first beat, at 70 beats a minute."""
    s = beats * 60.0 / 70.0
    if s < 3600:
        return f"{int(s) // 60}:{int(s) % 60:02d}"
    if s < 86400:
        return f"{int(s) // 3600} H {int(s) % 3600 // 60:02d} MIN"
    if s < YEAR:
        d = int(s // 86400)
        return "1 DIA" if d == 1 else f"{hud.num(d)} DIAS"
    y = int(s / YEAR + 1e-6)
    return "1 ANO" if y == 1 else f"{y} ANOS"


def clock_chip(d, cx, cy, t, text, speed):
    """The clock / calendar chip: a face whose hand races during the time-lapses, and the time gone by."""
    fill, ink = (GOLD, INK) if speed > 0.5 else (CREAM, INK)
    f = hud.F(50)
    tw = max(d.textlength(text, font=f), d.textlength("TEMPO", font=hud.F(30)))
    w, h = max(tw + 60, 250), 286
    cx = min(cx, W - w / 2 - 26)
    b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.rounded_rectangle((b[0] + 5, b[1] + 7, b[2] + 5, b[3] + 7), 26, fill=(20, 10, 4, 90))
    d.rounded_rectangle(b, 26, fill=fill + (255,))
    ox, oy, r = cx, cy - 52, 62
    d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(255, 250, 240, 255), outline=INK + (255,), width=8)
    for k in range(12):
        a = k * math.pi / 6
        r0 = r - (19 if k % 3 == 0 else 14)
        d.line((ox + r0 * math.sin(a), oy - r0 * math.cos(a), ox + (r - 9) * math.sin(a), oy - (r - 9) * math.cos(a)),
               fill=INK + (255,), width=5 if k % 3 == 0 else 3)
    if speed > 0.5:                                        # a fan of hands: too fast to see just one
        for k in range(5):
            a = t * 7.0 - k * 0.42
            d.line((ox, oy, ox + (r - 18) * math.sin(a), oy - (r - 18) * math.cos(a)), fill=RED + (255 - k * 48,), width=9)
    else:
        a = t * 2 * math.pi / 60.0 * 8                     # still moving, calmly
        d.line((ox, oy, ox + (r - 18) * math.sin(a), oy - (r - 18) * math.cos(a)), fill=RED + (255,), width=9)
    d.ellipse((ox - 9, oy - 9, ox + 9, oy + 9), fill=INK + (255,))
    d.text((cx, cy + 46), "TEMPO" if speed <= 0.5 else "TEMPO  »»", font=hud.F(30), fill=hud.DIM + (255,), anchor="mm")
    d.text((cx, cy + 96), text, font=f, fill=ink + (255,), anchor="mm")


def litres(beats):
    v = beats * ML
    return hud.num(v, 2) if v < 100 else hud.num(v)


def draw(d, t, row, L):
    a = int(235 * max(0.0, 1 - abs(t - T_CUT + 0.02) / 0.14))          # a soft flash on the cut
    if a > 0:
        d.rectangle((0, 0, W, H), fill=CREAM + (a,))
    hud.title(d, ("QUANTO SANGUE", "SEU CORAÇÃO BOMBEIA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "7.000 LITROS POR DIA", "cerca de 100.000 batidas a cada 24 horas"),
                                (RED, "3 BILHÕES DE BATIDAS", "em 80 anos: uns 200 milhões de litros, 80 piscinas"),
                                (GOLD, "SEM NENHUMA FOLGA", "cerca de 70 batidas por minuto, dia e noite")],
                 "PRÓXIMO: QUANTO DA VIDA VOCÊ PASSA DORMINDO?", y0=1300)
        return
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and -0.2 < p[key][0] < 1.2:
            a = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            below = key not in ("you", "heart")
            hud.tag(d, p[key], label, 34, fill, ink, dy=0 if below else -36, a=a)
    if A_LIFE + 0.5 <= t and -0.2 < p["pool"][0] < 1.2:
        n = min(int(row["pools"] + 1e-6), 80)
        full = t >= T_LIFE
        hud.tag(d, p["pool"], f"PISCINAS OLÍMPICAS: {n}", 36, TEAL if full else CREAM, CREAM if full else INK, dy=0)
    b = row["beats"]
    clock_chip(d, p["side"][0] * W, p["side"][1] * H, t, clock_text(b), row["fast"])
    landed = any(t0 <= t < t0 + 1.6 for t0 in (T_MIN, T_HOUR, T_DAY, T_LIFE)) or (2.0 <= t < T_CUT)
    hud.counter(d, f"LITROS: {litres(b)}", fill=TEAL if landed else CREAM, ink=CREAM if landed else INK)
    hud.outlined(d, W // 2, 1736, f"BATIDAS: {hud.num(b)}", 44, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
