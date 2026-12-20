"""Captions, tags, the step / km / lap counters and sound for passos.py.

  python tools/explainer/passos_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

The counters come from labels.json: days = years x 365 (whole days), passos = days x 7.500, km = days x 5,25,
voltas = km / 40.075. They end at 219.000.000 passos ("cerca de 220 milhões"), 153.300 km ("cerca de 153 mil
km") and 3,83 voltas ("cerca de 3,8": quase 4). The assumption line (7.500 passos por dia, cerca de 70 cm cada)
stays on screen under the counter the whole time.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with passos.py ----
END = 45.5
T_STOP = 33.6
T_OUT0, T_OUT1 = 3.4, 6.2
T_IN0, T_IN1 = 22.0, 24.6
T_BK0, T_BK1 = 28.6, 31.4
T_YAY = 37.6
T_CARD = 40.4
T_DONE = T_STOP + 0.55          # the counters have settled on their final values
T_L1, T_L2, T_L3 = 307 / 24, 484 / 24, 661 / 24    # laps 1, 2, 3 (frames from passos.py's LAP_I)
NAVY = (22, 38, 84)
NEXT = "PRÓXIMO: POR QUE O ARCO-ÍRIS É CURVO?"

CAPS = [
    (-1.0, "SE VOCÊ DER 7.500 PASSOS POR DIA…", GOLD, INK),
    (2.3, "…TODO DIA, DURANTE 80 ANOS"),
    (T_OUT0 + 1.0, "QUANTAS VOLTAS NA TERRA?", GOLD, INK),
    (6.9, "1 PASSO: CERCA DE 70 CM"),
    (8.8, "7.500 PASSOS: CERCA DE 5,25 KM"),
    (10.6, "1 VOLTA NA TERRA: CERCA DE 40.075 KM"),
    (T_L1, "1 VOLTA!", TEAL, CREAM),
    (14.8, "E VOCÊ CONTINUA ANDANDO…"),
    (17.4, "UM DIA DE CADA VEZ…"),
    (T_L2, "2 VOLTAS!", TEAL, CREAM),
    (22.6, "O CABELO JÁ ESTÁ FICANDO BRANCO…"),
    (T_L3, "3 VOLTAS!", TEAL, CREAM),
    (29.8, "VAI DAR 4 VOLTAS?", GOLD, INK),
    (T_DONE, "80 ANOS DEPOIS…"),
    (35.8, "SÃO CERCA DE 153 MIL KM…"),
    (T_YAY, "QUASE 4 VOLTAS NA TERRA!", TEAL, CREAM),
]
CUES = [(0.0, "zip-up.wav", 0.45), (0.25, "sparkle.wav", 0.35), (2.3, "puff.wav", 0.3), (T_OUT0, "slide-down.wav", 0.35),
        (T_OUT0 + 1.0, "ding.wav", 0.45), (6.9, "squeak.wav", 0.3), (8.8, "puff.wav", 0.35), (10.6, "boing.wav", 0.35),
        (T_L1, "ding.wav", 0.7), (T_L1 + 0.1, "sparkle.wav", 0.5), (14.8, "squeak.wav", 0.3), (17.4, "puff.wav", 0.3),
        (T_L2, "ding.wav", 0.7), (T_L2 + 0.1, "sparkle.wav", 0.5), (T_IN0, "zip-up.wav", 0.35), (22.6, "boing.wav", 0.4),
        (T_L3, "ding.wav", 0.7), (T_L3 + 0.1, "sparkle.wav", 0.5), (T_BK0, "slide-down.wav", 0.3),
        (29.8, "squeak.wav", 0.4), (T_STOP, "puff.wav", 0.45), (T_DONE, "ding.wav", 0.5), (35.8, "puff.wav", 0.35),
        (T_YAY, "power-up.wav", 0.6), (T_YAY + 0.1, "sparkle.wav", 0.55), (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, T_OUT0, "you", "VOCÊ", TEAL, CREAM, -24, 40),
        (T_OUT1 - 0.6, 10.4, "globeL", "TERRA", CREAM, INK, 0, 34),
        (10.6, T_L1 - 0.1, "trail", "SEU CAMINHO", TEAL, CREAM, -26, 32)]


def fade(t, t0, t1, d=0.2):
    return hud.ease((t - t0) / d) * hud.ease((t1 - t) / d)


def lap_rings(d, laps, a):
    """Four lap icons down the left edge: each fills as an arc while that lap is walked, solid when done."""
    if a <= 0:
        return
    x, r = 96, 50
    for k in range(4):
        y = 770 + k * 132
        f = min(max(laps - k, 0.0), 1.0)
        box = (x - r, y - r, x + r, y + r)
        d.ellipse((box[0] + 4, box[1] + 6, box[2] + 4, box[3] + 6), fill=(20, 10, 4, int(a * 0.3)))
        d.ellipse(box, fill=CREAM + (int(a * 0.9),), outline=(38, 22, 12, a), width=4)
        if f >= 1.0:
            d.ellipse((box[0] + 4, box[1] + 4, box[2] - 4, box[3] - 4), fill=TEAL + (a,))
        elif f > 0.005:
            d.arc((box[0] + 6, box[1] + 6, box[2] - 6, box[3] - 6), -90, -90 + 360 * f, fill=TEAL + (a,), width=14)
        d.text((x, y), str(k + 1), font=hud.F(34), fill=(CREAM if f >= 1.0 else INK) + (a,), anchor="mm")
    hud.outlined(d, x, 770 - r - 32, "VOLTAS", 30, (255, 240, 220), a=a)


def draw(d, t, row, L):
    hud.title(d, ("QUANTOS PASSOS VOCÊ", "DÁ NA VIDA?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 220 MILHÕES DE PASSOS", "7.500 por dia, todo dia, durante 80 anos"),
                                (GOLD, "CERCA DE 153 MIL KM", "com passos de cerca de 70 cm (5,25 km por dia)"),
                                (NAVY, "QUASE 4 VOLTAS NA TERRA", "cerca de 3,8 voltas de 40.075 km")],
                 NEXT, y0=1290)
        return
    for t0, t1, key, label, fill, ink, dy, size in TAGS:
        if t0 <= t < t1 and 0.24 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=int(255 * fade(t, t0, t1)))
    lap_rings(d, row["laps"], int(255 * hud.ease((t - 10.6) / 0.3)))
    if t >= 2.3:                                    # the year, beside VOCÊ's head
        yr = min(80, max(1, math.ceil(row["years"] - 1e-6)))
        hx, hy = p["head"]
        pt = [hx + (500 / row["hf"] + 150) / W, hy]
        hud.tag(d, pt, f"ANO {yr} DE 80", 32, CREAM, INK, dy=0, a=int(255 * hud.ease((t - 2.3) / 0.25)))
    done = t >= T_DONE
    if done:
        hud.counter(d, "CERCA DE 220 MILHÕES DE PASSOS", fill=TEAL, ink=CREAM, size=56)
        sub = "CERCA DE 153 MIL KM = 3,8 VOLTAS NA TERRA"
    else:
        hud.counter(d, f"PASSOS: {hud.num(row['steps'])}")
        laps = math.floor(row["laps"] * 10 + 1e-6) / 10
        sub = f"{hud.num(round(row['km']))} KM = {hud.num(laps, 1)} {'VOLTA' if laps < 2 else 'VOLTAS'} NA TERRA"
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    hud.outlined(d, W // 2, 1806, "SUPONDO 7.500 PASSOS POR DIA, DE CERCA DE 70 CM", 30, (255, 240, 220), a=230)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
