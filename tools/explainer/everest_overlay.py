"""HUD for everest.py: title, captions, tags, the altitude counter and the "air per breath" gauge, sound, card.

  python tools/explainer/everest_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with everest.py ----
END = 46.0
T_TOP = 26.0
T_UP0, T_UP1 = 29.6, 31.4
T_PL0, T_PL1 = 30.6, 36.0
T_DN0, T_DN1 = 35.6, 37.4
T_BOT = 38.6
T_CARD = 41.0
T_ZONE = 21.2                       # VOCÊ passes 8.000 m

CAPS = [
    (-1.0, "VOCÊ VAI SUBIR ATÉ 8.849 M", GOLD, INK),
    (2.3, "AS BOLINHAS SÃO O AR"),
    (4.4, "AS VERMELHAS: OXIGÊNIO (21%)", RED, CREAM),
    (7.2, "QUANTO MAIS ALTO…"),
    (9.0, "…MAIS ESPAÇO ENTRE AS BOLINHAS"),
    (12.6, "CADA RESPIRAÇÃO PUXA MENOS AR", TEAL, CREAM),
    (16.4, "MESMO PULMÃO, MENOS BOLINHAS"),
    (T_ZONE - 0.4, "ACIMA DE 8.000 M: ZONA DA MORTE", RED, CREAM),
    (23.4, "QUASE LÁ…"),
    (T_TOP, "8.849 M: O TOPO DO EVEREST!", TEAL, CREAM),
    (27.8, "CADA RESPIRAÇÃO: CERCA DE 1/3 DO AR", TEAL, CREAM),
    (T_PL0 + 0.6, "AVIÕES VOAM A CERCA DE 10–12 KM"),
    (T_PL0 + 2.7, "CABINE: COMO A CERCA DE 2.400 M", GOLD, INK),
    (T_DN0 + 0.2, "E O OXIGÊNIO? AINDA É 21% DO AR"),
    (37.2, "O QUE FALTA É AR: SÓ CERCA DE 1/3", RED, CREAM),
    (T_BOT + 0.3, "POR ISSO A MAIORIA LEVA OXIGÊNIO", TEAL, CREAM),
]
CUES = [(0.05, "zip-up.wav", 0.45), (0.3, "sparkle.wav", 0.45), (2.3, "puff.wav", 0.4), (4.4, "ding.wav", 0.5),
        (7.2, "squeak.wav", 0.3), (9.0, "puff.wav", 0.35), (12.6, "ding.wav", 0.5), (16.4, "puff.wav", 0.35),
        (T_ZONE - 0.4, "slide-down.wav", 0.55), (23.4, "squeak.wav", 0.3), (T_TOP, "ding.wav", 0.7),
        (T_TOP + 0.1, "sparkle.wav", 0.55), (27.8, "puff.wav", 0.4), (T_UP0, "zip-up.wav", 0.4),
        (T_PL0 + 0.5, "zip-up.wav", 0.5), (T_PL0 + 2.7, "ding.wav", 0.5), (T_DN0 + 0.2, "squeak.wav", 0.4),
        (37.2, "boing.wav", 0.45), (T_BOT, "power-up.wav", 0.6), (T_BOT + 0.3, "sparkle.wav", 0.45),
        (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, 2.2, "you", "VOCÊ · NÍVEL DO MAR", TEAL, CREAM, -20, 38),
        (2.3, 7.0, "air", "AR", CREAM, INK, -26, 34),
        (4.4, 7.0, "o2", "OXIGÊNIO", RED, CREAM, -26, 34),
        (T_ZONE - 1.6, T_TOP - 0.8, "zone", "8.000 M", RED, CREAM, -30, 32),
        (T_TOP + 0.3, T_UP0, "you", "VOCÊ", TEAL, CREAM, -20, 36),
        (T_PL0 + 0.6, T_PL0 + 2.6, "plane", "AVIÃO: 10–12 KM", CREAM, INK, -26, 32),
        (T_PL0 + 2.7, T_PL1, "plane", "CABINE PRESSURIZADA", GOLD, INK, -26, 32),
        (T_BOT + 0.3, T_CARD, "bottle", "OXIGÊNIO", GOLD, INK, 0, 32)]


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def gauge(d, y, share):
    """'AR POR RESPIRAÇÃO' bar: a tank that empties from 100% towards 33%."""
    pct = round(share * 100)
    low = pct <= 40
    hud.outlined(d, W // 2, y, f"AR POR RESPIRAÇÃO: {pct}%", 40, (255, 240, 220))
    x0, x1, yb = 240, W - 240, y + 52
    d.rounded_rectangle((x0 + 4, yb - 18 + 6, x1 + 4, yb + 18 + 6), 18, fill=(20, 10, 4, 90))
    d.rounded_rectangle((x0, yb - 18, x1, yb + 18), 18, fill=CREAM + (235,), outline=(38, 22, 12, 255), width=4)
    xf = x0 + 6 + (x1 - x0 - 12) * share
    if xf > x0 + 30:
        d.rounded_rectangle((x0 + 6, yb - 12, xf, yb + 12), 12, fill=(RED if low else TEAL) + (255,))


def draw(d, t, row, L):
    hud.title(d, ("POR QUE FALTA AR", "NO TOPO DO EVEREST?"), size=74, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 1/3 DO AR", "é o que cada respiração traz no topo (8.849 m)"),
                                (RED, "AINDA 21% DE OXIGÊNIO", "o ar é o mesmo: só tem bem menos dele"),
                                (GOLD, "AVIÃO: 10 A 12 KM DE ALTURA", "mas a cabine fica como se fosse a cerca de 2.400 m")],
                 "PRÓXIMO: POR QUE O POLVO TEM 3 CORAÇÕES?", y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        if t0 <= t < t1 and p[key] and 0.25 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=fade(t, t0, t1))
    alt = row["alt"]
    top = alt >= 8848.5
    a = 8849 if top else min(8840, int(round(alt / 10.0)) * 10)
    hud.counter(d, f"ALTITUDE: {hud.num(a)} M", fill=TEAL if top else (RED if alt >= 8000 else CREAM),
                ink=CREAM if (top or alt >= 8000) else INK)
    gauge(d, 1736, row["air"])


if __name__ == "__main__":
    hud.run(draw, CUES, END)
