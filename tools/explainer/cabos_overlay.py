"""Captions, tags, the cable counter and sound for cabos.py.

  python tools/explainer/cabos_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

The counter adds up the sea cables: km = laps x 40.075 km (one lap of the Earth), from 0 to 35 laps, which is
more than 1,4 milhão de km. The rings on the globe are the same laps.
"""
from __future__ import annotations

import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with cabos.py ----
END = 46.0
T_Q, T_SAT, T_X, T_IN = 3.3, 5.6, 7.6, 9.9
T_DV0, T_DV1, T_GLOW = 10.0, 12.4, 11.6
T_SL0, T_SL1, T_FIB = 14.4, 19.0, 17.8
T_OC0, T_OC1, T_P0, T_P1 = 19.0, 20.6, 20.0, 24.4
T_FR0, T_FR1, T_ARR = 24.0, 25.8, 24.9
T_WD0, T_WD1, T_GL, T_R0, T_R1 = 27.0, 29.2, 28.6, 29.6, 36.0
T_CARD = 41.0
LAP_KM, LAPS = 40075.0, 35
NAVY = (22, 38, 84)
NEXT = "PRÓXIMO: QUANTOS OSSOS UM BEBÊ TEM?"

CAPS = [
    (-1.0, "VOCÊ MANDA UMA MENSAGEM…"),
    (1.6, "PRO OUTRO LADO DO OCEANO"),
    (T_Q, "COMO A MENSAGEM CHEGA LÁ?", GOLD, INK),
    (T_SAT, "POR SATÉLITE?"),
    (T_X, "QUASE NUNCA!", RED, CREAM),
    (8.9, "ENTRE CONTINENTES, CERCA DE 99%…"),
    (10.6, "…VAI POR BAIXO DO MAR"),
    (T_DV1, "POR CABOS NO FUNDO DO MAR!", TEAL, CREAM),
    (T_SL0, "NO MAR FUNDO, O CABO É FINO…"),
    (15.9, "GROSSO COMO UMA MANGUEIRA!", GOLD, INK),
    (T_FIB, "DENTRO: FIOS DE VIDRO", TEAL, CREAM),
    (T_OC0 + 0.4, "A MENSAGEM VAI COMO LUZ", GOLD, INK),
    (22.0, "ATRAVESSANDO O OCEANO…"),
    (T_ARR - 0.1, "E CHEGA DO OUTRO LADO!", TEAL, CREAM),
    (T_WD0, "E NÃO É SÓ ESSE CABO…"),
    (T_GL + 0.6, "SOMANDO TODOS OS CABOS SUBMARINOS…"),
    (32.4, "1 ANEL = 1 VOLTA NA TERRA (40 MIL KM)"),
    (T_R1, "MAIS DE 1,4 MILHÃO DE KM!", TEAL, CREAM),
    (38.2, "RESPOSTA: POR BAIXO DO MAR, COMO LUZ", GOLD, INK),
]
CUES = [(0.0, "zip-up.wav", 0.5), (1.6, "puff.wav", 0.3), (T_Q - 0.3, "squeak.wav", 0.4), (T_Q, "ding.wav", 0.4),
        (T_SAT, "power-up.wav", 0.5), (T_X, "boing.wav", 0.55), (T_X + 0.6, "puff.wav", 0.45),
        (T_IN - 0.3, "zip-up.wav", 0.45), (T_DV0 + 0.1, "slide-down.wav", 0.6), (T_GLOW, "power-up.wav", 0.45),
        (T_DV1, "ding.wav", 0.55), (T_SL0, "boing.wav", 0.4), (T_SL0 + 0.25, "boing.wav", 0.35),
        (15.9, "ding.wav", 0.5), (T_FIB, "sparkle.wav", 0.55), (T_SL1 - 0.3, "puff.wav", 0.35),
        (T_P0, "zip-up.wav", 0.55), (22.0, "sparkle.wav", 0.35), (T_ARR, "ding.wav", 0.7), (T_ARR + 0.1, "sparkle.wav", 0.5),
        (T_ARR + 0.4, "boing.wav", 0.35), (T_WD0, "slide-down.wav", 0.4), (T_GL, "power-up.wav", 0.5),
        (T_GL + 0.4, "zip-up.wav", 0.4), (32.4, "squeak.wav", 0.3), (T_R1, "ding.wav", 0.75),
        (T_R1 + 0.1, "sparkle.wav", 0.55), (38.2, "power-up.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, T_DV0 - 0.2, "you", "VOCÊ", TEAL, CREAM, 30, 40),
        (0.6, T_DV0 - 0.2, "friend", "SEU AMIGO", CREAM, INK, 30, 32),
        (T_SAT + 0.3, T_X + 0.6, "satTop", "SATÉLITE", CREAM, INK, -14, 32),
        (T_DV1 + 0.1, T_SL0, "cable", "CABO", TEAL, CREAM, -30, 38),
        (T_SL0 + 0.3, T_FIB, "sliceC", "CABO (AMPLIADO)", TEAL, CREAM, -28, 32),
        (T_FIB, T_SL1 - 0.3, "sliceC", "FIOS DE VIDRO", TEAL, CREAM, -28, 32),
        (T_SL0 + 0.5, T_SL1 - 0.3, "sliceH", "MANGUEIRA (AMPLIADA)", CREAM, INK, -28, 32),
        (T_P0 + 0.2, T_P1, "lead", "MENSAGEM", GOLD, INK, -30, 32),
        (T_ARR - 0.1, T_WD0 + 0.6, "friend", "SEU AMIGO", CREAM, INK, 30, 34),
        (T_WD1, T_CARD, "you", "VOCÊ", TEAL, CREAM, 30, 32),
        (T_GL + 0.6, 32.3, "globe", "TERRA", CREAM, INK, -24, 32)]


def fade(t, t0, t1, d=0.2):
    return hud.ease((t - t0) / d) * hud.ease((t1 - t) / d)


def cross(d, pt, r, a):
    """A red X over a projected point."""
    if a <= 0:
        return
    x, y = pt[0] * W, pt[1] * hud.H
    for w, col in ((30, (38, 22, 12, a)), (18, RED + (a,))):
        for sx in (-1, 1):
            d.line((x - r, y - sx * r * 0.8, x + r, y + sx * r * 0.8), fill=col, width=w)


def km_text(laps):
    if laps >= LAPS - 1e-3:
        return "CABOS: MAIS DE 1,4 MILHÃO DE KM"
    km = int(round(laps * LAP_KM / 1000.0)) * 1000
    return f"CABOS: {hud.num(km)} KM"


def draw(d, t, row, L):
    hud.title(d, ("COMO A INTERNET", "ATRAVESSA O OCEANO?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 99% VAI POR CABOS", "a internet entre continentes passa pelo fundo do mar"),
                                (GOLD, "LUZ EM FIOS DE VIDRO", "no mar fundo, o cabo é fino como uma mangueira"),
                                (NAVY, "MAIS DE 1,4 MILHÃO DE KM", "de cabos submarinos: cerca de 35 voltas na Terra")],
                 NEXT, y0=1290)
        return
    for t0, t1, key, label, fill, ink, dy, size in TAGS:
        if t0 <= t < t1 and 0.24 < p[key][1] < 0.80:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=int(255 * fade(t, t0, t1)))
    if T_Q - 0.1 <= t < T_SAT + 0.2 and p["bubble"][1] > 0.24:          # the question mark over the bubble
        k = hud.ease((t - T_Q + 0.1) / 0.25)
        hud.outlined(d, p["bubble"][0] * W + 70, p["bubble"][1] * hud.H - 40, "?", 84, (255, 214, 90),
                     a=int(255 * k * hud.ease((T_SAT + 0.2 - t) / 0.2)))
    if T_X <= t < T_X + 1.3:
        cross(d, p["sat"], 120 * hud.ease((t - T_X) / 0.18), int(255 * hud.ease((T_X + 1.3 - t) / 0.3)))
    laps = row["laps"]
    done = laps >= LAPS - 1e-3
    hud.counter(d, km_text(laps), fill=TEAL if done else CREAM, ink=CREAM if done else INK)
    n = int(math.floor(laps + 1e-6))
    sub = "CERCA DE 35 VOLTAS NA TERRA" if done else f"= {n} {'VOLTA' if n == 1 else 'VOLTAS'} NA TERRA"
    hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    hud.outlined(d, W // 2, 1812, "TAMANHOS FORA DE ESCALA", 28, (255, 240, 220), a=210)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
