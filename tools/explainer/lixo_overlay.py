"""Captions, counters and sound for lixo.py.   python tools/explainer/lixo_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

END, T_CUT, T_CARD = 45.5, 2.4, 40.5                                          # keep in step with lixo.py
DROPS, DAY1 = (3.6, 4.85, 6.1, 7.35), 8.4
A_WEEK, A_MONTH, A_YEAR, A_LIFE = 9.4, 14.6, 19.4, 26.6                       # when each time-lapse starts
T_WEEK, T_MONTH, T_YEAR, T_LIFE = 12.4, 17.2, 22.6, 32.6                      # when each one lands
T_PIANO, T_PIANO_OFF = 23.0, 25.0
T_ELE = (33.8, 34.2, 34.6, 35.0, 35.4)
T_PULL = 36.8
LIFE = 80 * 365.25
BAG_DAYS = 7
CAPS = [
    (-1.0, "ISSO TUDO É SEU.", TEAL, CREAM),
    (T_CUT + 0.05, "UM DIA NA SUA VIDA…", CREAM, INK),
    (DAY1, "CERCA DE 1 KG POR DIA", TEAL, CREAM),
    (A_WEEK - 0.1, "ACELERANDO O TEMPO…", GOLD, INK),
    (T_WEEK, "1 SEMANA: CERCA DE 7 KG", TEAL, CREAM),
    (13.4, "UM SACO DE LIXO CHEIO", CREAM, INK),
    (A_MONTH - 0.2, "E EM 1 MÊS?", GOLD, INK),
    (T_MONTH, "1 MÊS: CERCA DE 30 KG", TEAL, CREAM),
    (18.2, "MAIS DE 4 SACOS CHEIOS", CREAM, INK),
    (A_YEAR - 0.2, "E EM 1 ANO?", GOLD, INK),
    (T_YEAR, "1 ANO: CERCA DE 365 KG", TEAL, CREAM),
    (T_PIANO + 0.45, "O PESO DE UM PIANO", CREAM, INK),
    (25.4, "E NUMA VIDA DE 80 ANOS?", GOLD, INK),
    (T_LIFE, "80 ANOS: CERCA DE 29 TONELADAS", TEAL, CREAM),
    (T_ELE[0] + 0.2, "O PESO DE CERCA DE 5 ELEFANTES", RED, CREAM),
    (36.2, "E ISSO É SÓ VOCÊ.", CREAM, INK),
    (37.5, "MULTIPLIQUE PELA SUA CIDADE…", GOLD, INK),
]
ITEMS = ("CASCA DE BANANA", "GARRAFA", "CAIXINHA", "SACOLA")
CUES = [(0.1, "power-up.wav", 0.45), (1.7, "ding.wav", 0.55), (T_CUT, "slide-down.wav", 0.5),
        *[(td + 0.4, "puff.wav", 0.45) for td in DROPS], *[(td - 0.6, "squeak.wav", 0.25) for td in DROPS],
        (DAY1, "ding.wav", 0.6),
        (A_WEEK, "zip-up.wav", 0.5), (T_WEEK, "ding.wav", 0.6), (T_WEEK + 0.6, "boing.wav", 0.35),
        (A_MONTH - 0.2, "squeak.wav", 0.4), (A_MONTH, "zip-up.wav", 0.5), (T_MONTH, "ding.wav", 0.6),
        (A_YEAR - 0.2, "squeak.wav", 0.4), (A_YEAR, "zip-up.wav", 0.5), (T_YEAR, "ding.wav", 0.65),
        (T_PIANO + 0.38, "boing.wav", 0.6), (T_PIANO + 0.45, "ding.wav", 0.4), (T_PIANO_OFF, "slide-down.wav", 0.4),
        (25.4, "squeak.wav", 0.4), (A_LIFE, "zip-up.wav", 0.55), (A_LIFE + 1.5, "zip-up.wav", 0.4),
        (T_LIFE, "power-up.wav", 0.6), (T_LIFE + 0.1, "sparkle.wav", 0.5),
        *[(te, "boing.wav", 0.45) for te in T_ELE], (T_ELE[-1] + 0.1, "ding.wav", 0.6),
        (36.2, "puff.wav", 0.4), (T_PULL + 0.4, "sparkle.wav", 0.45), (T_PULL + 1.0, "zip-up.wav", 0.35),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink)
TAGS = [(-1.0, T_CUT - 0.15, "you", "VOCÊ", TEAL, CREAM),
        (T_CUT + 0.25, DROPS[0] - 0.7, "you", "VOCÊ", TEAL, CREAM),
        (T_WEEK + 0.6, 14.4, "pile", "1 SACO ≈ 7 KG", CREAM, INK),
        (T_YEAR + 0.2, T_PIANO_OFF, "pile", "1 ANO DE LIXO", CREAM, INK),
        (T_PIANO + 0.45, T_PIANO_OFF, "piano", "PIANO", CREAM, INK),
        (T_LIFE + 0.1, 33.2, "pile", "80 ANOS DE LIXO", TEAL, CREAM)]


def cues(L):
    """The fixed cues, plus a soft thump for each of the first bags landing on the pile."""
    out, rows = list(CUES), L["rows"]
    for a, b in zip(rows, rows[1:]):
        if not b["hook"] and int(b["days"] / BAG_DAYS + 1e-6) > int(a["days"] / BAG_DAYS + 1e-6) and b["t"] < A_YEAR + 0.6:
            out.append((b["t"] + 0.55, "puff.wav", 0.3))
    return sorted(out)


def clock_text(d, t):
    """The time gone by, from the day count."""
    near = lambda x: abs(d - x) < 1e-3   # noqa: E731
    if t < A_WEEK:
        return "1 DIA"
    if near(7):
        return "1 SEMANA"
    if near(30):
        return "1 MÊS"
    if near(365):
        return "1 ANO"
    if d < 31:
        return f"{int(d)} DIAS"
    if d < 365:
        m = int(d / 30.44)
        return "1 MÊS" if m <= 1 else f"{m} MESES"
    y = int(d / 365.25 + 1e-6)
    return "1 ANO" if y == 1 else f"{y} ANOS"


def clock_chip(d, cx, cy, t, text, speed, a=255):
    """The clock chip: a face whose hand races during the time-lapses, and the time gone by."""
    fill, ink = (GOLD, INK) if speed > 0.5 else (CREAM, INK)
    f = hud.F(44)
    tw = max(d.textlength(text, font=f), d.textlength("TEMPO", font=hud.F(28)))
    w, h = max(tw + 50, 220), 250
    b = (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)
    d.rounded_rectangle((b[0] + 5, b[1] + 7, b[2] + 5, b[3] + 7), 24, fill=(20, 10, 4, int(a * 0.35)))
    d.rounded_rectangle(b, 24, fill=fill + (a,))
    ox, oy, r = cx, cy - 46, 54
    d.ellipse((ox - r, oy - r, ox + r, oy + r), fill=(255, 250, 240, a), outline=INK + (a,), width=7)
    for k in range(12):
        an = k * math.pi / 6
        r0 = r - (17 if k % 3 == 0 else 12)
        d.line((ox + r0 * math.sin(an), oy - r0 * math.cos(an), ox + (r - 8) * math.sin(an), oy - (r - 8) * math.cos(an)),
               fill=INK + (a,), width=5 if k % 3 == 0 else 3)
    if speed > 0.5:                                        # a fan of hands: too fast to see just one
        for k in range(5):
            an = t * 7.0 - k * 0.42
            d.line((ox, oy, ox + (r - 16) * math.sin(an), oy - (r - 16) * math.cos(an)), fill=RED + (max(0, a - k * 48),),
                   width=8)
    else:
        an = t * 2 * math.pi / 60.0 * 8
        d.line((ox, oy, ox + (r - 16) * math.sin(an), oy - (r - 16) * math.cos(an)), fill=RED + (a,), width=8)
    d.ellipse((ox - 8, oy - 8, ox + 8, oy + 8), fill=INK + (a,))
    d.text((cx, cy + 40), "TEMPO" if speed <= 0.5 else "TEMPO  »»", font=hud.F(28), fill=hud.DIM + (a,), anchor="mm")
    d.text((cx, cy + 84), text, font=f, fill=ink + (a,), anchor="mm")


def smooth(x):
    x = min(max(x, 0.0), 1.0)
    return x * x * (3 - 2 * x)


def kg_text(d):
    if d <= 0:
        return "0"
    return hud.num(d, 1) if d < 10 else hud.num(d)


def draw(d, t, row, L):
    a = int(235 * max(0.0, 1 - abs(t - T_CUT + 0.02) / 0.14))          # a soft flash on the cut
    if a > 0:
        d.rectangle((0, 0, W, hud.H), fill=CREAM + (a,))
    hud.title(d, ("QUANTO LIXO VOCÊ", "PRODUZ NA VIDA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    days = row["days"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 1 KG POR DIA", "cerca de 7 kg por semana: um saco cheio"),
                                (GOLD, "365 KG POR ANO", "mais ou menos o peso de um piano"),
                                (RED, "29 TONELADAS NA VIDA (≈5 ELEFANTES)", "em 80 anos: cerca de 29.220 kg")],
                 "PRÓXIMO: E SE A LUA SUMISSE?", y0=1300)
        return
    for (t0, t1, key, label, fill, ink) in TAGS:
        if t0 <= t < t1 and -0.2 < p[key][0] < 1.2:
            al = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.2))
            hud.tag(d, p[key], label, 34, fill, ink, dy=-36, a=al)
    for n, td in enumerate(DROPS):                               # what is being thrown away
        t0, t1 = td - 0.6, td + 0.15
        if t0 <= t < t1:
            al = int(255 * hud.ease((t - t0) / 0.2) * hud.ease((t1 - t) / 0.15))
            hud.tag(d, p["item"], ITEMS[n], 32, CREAM, INK, dy=-70, a=al)
    if T_ELE[0] <= t < T_PULL:
        n = row["ele"]
        al = int(255 * hud.ease((t - T_ELE[0]) / 0.2) * hud.ease((T_PULL - t) / 0.25))
        hud.tag(d, p["eles"], f"ELEFANTES: {n}", 36, RED if n == 5 else CREAM, CREAM if n == 5 else INK, dy=-30, a=al)
    if not row["hook"]:
        ca = int(255 * hud.ease((t - T_CUT - 0.3) / 0.3) * (1 - hud.ease((t - T_PULL) / 0.4)))
        if ca > 0:
            clock_chip(d, 175 + (W - 350) * smooth((t - 17.9) / 1.7), 640, t, clock_text(days, t), row["fast"], ca)
    landed = any(t0 <= t < t0 + 1.6 for t0 in (DAY1, T_WEEK, T_MONTH, T_YEAR, T_LIFE)) or (1.7 <= t < T_CUT)
    hud.counter(d, f"LIXO: {kg_text(days)} KG", fill=TEAL if landed else CREAM, ink=CREAM if landed else INK)
    if days >= 1000:
        sub = f"{hud.num(days / 1000, 1)} TONELADAS"
    else:
        bags = int(days / BAG_DAYS + 1e-6)
        sub = f"SACOS CHEIOS: {bags}"
    hud.outlined(d, W // 2, 1736, sub, 44, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, cues, END)
