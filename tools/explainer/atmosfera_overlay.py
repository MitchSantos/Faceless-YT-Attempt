"""Captions, counters and sound for atmosfera.py.   python tools/explainer/atmosfera_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: the Earth is about 12.742 km across; space is usually said to begin at 100 km; about 3/4 of all the air is
in the first ~11 km; if the Earth were an apple 8 cm wide, those 11 km would be 11 / 12.742 x 80 mm = 0,07 mm, less
than a tenth of a millimetre: thinner than the apple's peel. The "AR ABAIXO DE VOCÊ" share follows the model's air
(an exponential that puts 3/4 of it under 11 km; at 8.849 m it gives 67%, as the real air pressure does).
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# ---- keep in step with atmosfera.py ----
END = 46.0
T_PUSH0, T_PUSH1, T_CUT1, T_LAUNCH = 3.6, 5.5, 5.6, 6.2
T_TOP, T_PULL0, T_PULL1, T_CUT2 = 23.6, 24.4, 26.6, 28.0
T_RIM0, T_RIM1, T_SH0, T_SH1 = 28.5, 30.0, 31.4, 34.4
T_CARD = 41.0
D_EARTH, TROPO = 12742.0, 11.0
NEXT = "PRÓXIMO: QUANTAS CÉLULAS VOCÊ FAZ POR SEGUNDO?"
NAVY, SKY = (22, 38, 84), (70, 140, 220)
T_COUNT0, T_COUNT1 = -0.25, 2.8

CAPS = [
    (-1.0, "QUÃO GROSSA É A CAMADA DE AR?", GOLD, INK),
    (3.3, "VOCÊ VAI SUBIR ATÉ O ESPAÇO", TEAL, CREAM),
    (T_CUT1, "AS BOLINHAS SÃO O AR", CREAM, INK),
    (7.8, "PASSANDO PELAS NUVENS…", CREAM, INK),
    (11.2, "8.849 M: O TOPO DO EVEREST", CREAM, INK),
    (13.9, "11 KM: AQUI VOAM OS AVIÕES", GOLD, INK),
    (15.8, "CERCA DE 3/4 DO AR: ABAIXO DE 11 KM", TEAL, CREAM),
    (18.4, "DAQUI PRA CIMA, O AR VAI SUMINDO…", NAVY, CREAM),
    (21.2, "QUASE LÁ…", NAVY, CREAM),
    (T_TOP, "100 KM: AQUI COMEÇA O ESPAÇO", TEAL, CREAM),
    (25.8, "MAS ESSA ALTURA ESTÁ ESTICADA…", CREAM, INK),
    (T_CUT2, "NA ESCALA DE VERDADE, FICA ASSIM:", CREAM, INK),
    (T_RIM1, "UMA LINHA FININHA EM VOLTA", SKY, CREAM),
    (T_SH0 - 0.2, "SE A TERRA FOSSE UMA MAÇÃ DE 8 CM…", GOLD, INK),
    (T_SH1 + 0.2, "…OS 11 KM VIRARIAM MENOS DE 0,1 MM", TEAL, CREAM),
    (37.0, "MAIS FINA QUE A CASCA DA MAÇÃ", RED, CREAM),
    (39.0, "É SÓ ISSO QUE NOS PROTEGE", TEAL, CREAM),
]
CUES = [(0.05, "zip-up.wav", 0.45), (0.3, "sparkle.wav", 0.45), (T_COUNT1, "ding.wav", 0.5),
        (3.3, "squeak.wav", 0.35), (T_PUSH0 + 0.2, "zip-up.wav", 0.35), (T_CUT1, "puff.wav", 0.45),
        (T_LAUNCH, "power-up.wav", 0.6), (T_LAUNCH + 0.1, "zip-up.wav", 0.5), (7.8, "puff.wav", 0.35),
        (11.2, "ding.wav", 0.5), (13.9, "ding.wav", 0.5), (15.8, "sparkle.wav", 0.45), (18.4, "squeak.wav", 0.35),
        (21.2, "squeak.wav", 0.3), (T_TOP, "ding.wav", 0.7), (T_TOP + 0.1, "sparkle.wav", 0.55),
        (T_PULL0, "zip-up.wav", 0.4), (25.8, "boing.wav", 0.4), (T_CUT2, "puff.wav", 0.45),
        (T_RIM0, "slide-down.wav", 0.55), (T_RIM1, "ding.wav", 0.5), (T_SH0, "slide-down.wav", 0.5),
        (T_SH1 + 0.2, "ding.wav", 0.6), (37.0, "boing.wav", 0.45), (39.0, "power-up.wav", 0.55),
        (T_CARD, "sparkle.wav", 0.5)]


def fade(t, t0, t1, d=0.25):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def size_txt(m):
    if m >= 9950:
        return f"{hud.num(round(m / 1000))} KM"
    if m >= 1000:
        return f"{hud.num(m / 1000, 1)} KM"
    if m >= 1:
        return f"{hud.num(round(m))} M"
    if m >= 0.01:
        return f"{hud.num(round(m * 100))} CM"
    return f"{hud.num(m * 1000, 2)} MM"


def alt_txt(a):
    return f"{hud.num(a, 1)} KM" if a < 9.95 else f"{hud.num(round(a))} KM"


def side_chip(d, pt, text, fill, ink, a, size=34):
    """A chip on the right edge of the frame at the height of a projected line, with a short stub."""
    if a <= 0 or not pt or not (0.26 < pt[1] < 0.78):
        return
    y = pt[1] * H
    tw = d.textlength(text, font=hud.F(size))
    x1 = W - 40
    cx = x1 - tw / 2 - 18
    for w, col in ((12, (38, 22, 12, a)), (5, (255, 250, 240, a))):
        d.line((cx - tw / 2 - 90, y, cx - tw / 2 - 18, y), fill=col, width=w)
    hud.chip(d, cx, y, text, size, fill, ink, a, pad=(18, 10), maxw=W - 200)


def ruler(d, pl, pr, k, a):
    """The gold measuring line across the Earth in the hook."""
    if a <= 0 or k <= 0:
        return
    x0, y0 = pl[0] * W, pl[1] * H
    x1, y1 = pr[0] * W, pr[1] * H
    xe, ye = x0 + (x1 - x0) * k, y0 + (y1 - y0) * k
    for w, col in ((16, (38, 22, 12, a)), (8, GOLD + (a,))):
        d.line((x0, y0, xe, ye), fill=col, width=w)
        d.line((x0, y0 - 26, x0, y0 + 26), fill=col, width=w)
        if k > 0.98:
            d.line((x1, y1 - 26, x1, y1 + 26), fill=col, width=w)


def draw(d, t, row, L):
    hud.title(d, ("QUÃO FINO É O AR", "QUE COBRE A TERRA?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "12.742 KM", "a largura da Terra, de um lado ao outro"),
                                (GOLD, "CERCA DE 3/4 DO AR", "fica nos primeiros 11 km de altura"),
                                (RED, "MENOS DE 0,1 MM", "os 11 km, se a Terra fosse uma maçã de 8 cm")],
                 NEXT, y0=1240)
        return
    kc = hud.ease((t - T_COUNT0) / (T_COUNT1 - T_COUNT0)) if t < T_CUT1 else 1.0
    # ---- tags ----
    if t < T_CUT1:
        ruler(d, p["eL"], p["eR"], kc, fade(t, -1.0, T_PUSH0 + 0.3))
        if t < 3.3 and p["you"][1] > 0.25:
            hud.tag(d, p["you"], "VOCÊ", 40, dy=0, a=fade(t, -1.0, 3.3))
        if 0.6 < t < T_PUSH0 + 0.4:
            hud.tag(d, p["rimtag"], "O AR?", 36, (110, 170, 235), CREAM, dy=-10, a=fade(t, 0.6, T_PUSH0 + 0.4))
    elif t < T_CUT2:
        s_alt = row["alt"]
        for key, text, at, fill, ink in (("cloud", "NUVENS", 1.4, CREAM, INK), ("everest", "EVEREST", 8.849, CREAM, INK),
                                         ("plane", "AVIÃO", TROPO, GOLD, INK)):
            near = 1 - abs(math.log((s_alt + 0.3) / (at + 0.3))) / 0.55
            if near > 0 and t < T_PULL0 and 0.27 < p[key][1] < 0.77:
                hud.tag(d, p[key], text, 34, fill, ink, dy=-24, a=int(255 * hud.ease(near * 3)))
        if t < T_LAUNCH + 0.6 and p["you"][1] > 0.25:
            hud.tag(d, p["you"], "VOCÊ", 38, a=fade(t, T_CUT1, T_LAUNCH + 0.6))
        if t >= T_PULL1 - 0.4 and p["you"][1] > 0.25:
            hud.tag(d, p["you"], "VOCÊ", 32, dy=-14, a=fade(t, T_PULL1 - 0.4, T_CUT2 + 1))
        side_chip(d, p["r11"], "11 KM", GOLD, INK, fade(t, 13.6, T_CUT2 + 1))
        side_chip(d, p["r100"], "100 KM: ESPAÇO", TEAL, CREAM, fade(t, T_TOP - 0.2, T_CUT2 + 1))
    else:
        if t < T_RIM0 + 0.3 and p["you"][1] > 0.25:
            hud.tag(d, p["you"], "VOCÊ", 38, a=fade(t, T_CUT2, T_RIM0 + 0.3))
        if t < T_RIM0 + 0.5:
            hud.tag(d, p["rimtag"] if "rimtag" in p else p["rim"], "AR (BEM MAIS GROSSO QUE O REAL)", 30,
                    (110, 170, 235), CREAM, dy=-10, a=fade(t, T_CUT2, T_RIM0 + 0.5))
        if T_RIM1 - 0.1 < t:
            label = "AR" if t < T_SH1 + 0.2 else "AR: 0,07 MM"
            hud.tag(d, p["earthtop"], label, 34, (70, 140, 220), CREAM, dy=-30, a=fade(t, T_RIM1 - 0.1, T_CARD + 1))
        if t >= T_SH1 - 0.6:
            hud.tag(d, p["apple"], "MAÇÃ DE 8 CM", 32, RED, CREAM, dy=-36, a=fade(t, T_SH1 - 0.6, 36.9))
        if t >= 37.0:
            hud.tag(d, p["peel"], "CASCA", 34, RED, CREAM, dy=-30, a=fade(t, 37.0, T_CARD + 1))
    # ---- counter ----
    if t < T_CUT1:
        hud.counter(d, f"LARGURA DA TERRA: {hud.num(round(D_EARTH * kc))} KM")
    elif t < T_CUT2:
        alt = row["alt"]
        space = alt >= 99.5
        hud.counter(d, f"ALTITUDE: {alt_txt(100.0 if space else alt)}", fill=TEAL if space else CREAM,
                    ink=CREAM if space else INK)
        b = row["below"] * 100
        sub = "AR ABAIXO DE VOCÊ: QUASE 100%" if b >= 99.5 else f"AR ABAIXO DE VOCÊ: {int(b)}%"
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    else:
        k = row["shrink"]
        dm = math.exp((1 - k) * math.log(D_EARTH * 1000) + k * math.log(0.08))
        air = dm * TROPO / D_EARTH
        done = k >= 0.999
        hud.counter(d, f"TERRA: {'8 CM' if done else size_txt(dm)}", fill=GOLD if done else CREAM, ink=INK)
        if k <= 0.0:
            sub = "3/4 DO AR: NOS PRIMEIROS 11 KM"
        else:
            sub = f"OS 11 KM DE AR: {'0,07 MM' if done else size_txt(air)}"
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
