"""Captions, counters and sound for espaco.py.   python tools/explainer/espaco_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_TOP, T_PULL, T_MORPH, T_CATCH, T_FALL, T_CARD = 46.0, 27.6, 31.2, 33.1, 36.4, 38.6, 41.0   # as in espaco.py
T_TRUE = T_MORPH + 1.6                 # the true scale is in place
NAVY = (22, 38, 84)
CAPS = [
    (0.2, "DE CARRO, RETO PRA CIMA, A 100 KM/H", CREAM, INK),
    (2.6, "828 M: O PRÉDIO MAIS ALTO DO MUNDO", GOLD, INK),
    (4.6, "E VOCÊ CONTINUA SUBINDO…", CREAM, INK),
    (6.6, "8.849 M: O TOPO DO MONTE EVEREST", TEAL, CREAM),
    (8.4, "SÓ 5 MINUTOS DE VIAGEM ATÉ AQUI", CREAM, INK),
    (9.6, "11 KM: AQUI VOAM OS AVIÕES", GOLD, INK),
    (11.6, "O CÉU COMEÇA A ESCURECER…", CREAM, INK),
    (14.2, "35 KM: BALÃO METEOROLÓGICO", GOLD, INK),
    (16.2, "O AZUL FICOU LÁ EMBAIXO…", NAVY, CREAM),
    (18.2, "QUASE LÁ…", NAVY, CREAM),
    (19.6, "100 KM: AQUI COMEÇA O ESPAÇO", TEAL, CREAM),
    (21.4, "LINHA DE KÁRMÁN: 1 HORA DE VIAGEM", TEAL, CREAM),
    (23.4, "E A ESTAÇÃO ESPACIAL?", CREAM, INK),
    (T_TOP, "400 KM: A ESTAÇÃO ESPACIAL", GOLD, INK),
    (T_TOP + 1.9, "4 HORAS: COMO IR DE SÃO PAULO AO RIO", CREAM, INK),
    (T_MORPH - 0.2, "AGORA NA ESCALA DE VERDADE", CREAM, INK),
    (T_TRUE, "CLIMA E AVIÕES: SÓ NESSA FAIXA FINA", CREAM, INK),
    (T_CATCH, "SUBIR É A PARTE FÁCIL.", TEAL, CREAM),
    (T_CATCH + 1.3, "DIFÍCIL É FICAR LÁ EM CIMA.", TEAL, CREAM),
    (T_FALL + 0.5, "PRA NÃO CAIR: 28.000 KM/H DE LADO", RED, CREAM),
]
CUES = [(0.1, "zip-up.wav", 0.5), (2.6, "ding.wav", 0.5), (6.6, "ding.wav", 0.5), (9.6, "squeak.wav", 0.4),
        (11.6, "puff.wav", 0.35), (14.2, "ding.wav", 0.5), (16.2, "puff.wav", 0.4), (19.6, "power-up.wav", 0.6),
        (19.7, "ding.wav", 0.6), (22.6, "zip-up.wav", 0.5), (T_TOP, "ding.wav", 0.65), (T_TOP + 0.1, "sparkle.wav", 0.5),
        (T_TOP + 1.9, "squeak.wav", 0.35), (T_MORPH, "zip-up.wav", 0.5), (T_TRUE, "ding.wav", 0.5),
        (T_CATCH, "puff.wav", 0.4), (T_CATCH + 1.3, "squeak.wav", 0.45), (T_FALL, "slide-down.wav", 0.65),
        (T_FALL + 0.5, "boing.wav", 0.45), (T_CARD, "sparkle.wav", 0.5)]
# landmark tags: (point, text, height in stretched units, fill, ink)
TAGS = [("bld", "PRÉDIO: 828 M", 3.0, GOLD, INK), ("ev", "EVEREST", 5.6, CREAM, INK),
        ("plane", "AVIÃO", 6.8, CREAM, INK), ("bal", "BALÃO", 9.4, CREAM, INK),
        ("kar", "LINHA DE KÁRMÁN", 12.2, TEAL, CREAM)]


def alt_text(a):
    return f"{hud.num(a, 1)} KM" if a < 9.95 else f"{hud.num(round(a))} KM"


def trip_text(a):
    mins = int(a * 0.6 + 1e-6)          # minutes at 100 km/h
    if mins < 1:
        return f"{int(a * 36)} S"
    return f"{mins} MIN" if mins < 60 else f"{mins // 60} H {mins % 60:02d} MIN"


def pointer(d, pt, text, fill, ink, alpha, size=38):
    """A chip to the right of the column with a short line to a projected point on its edge."""
    x, y = pt[0] * hud.W, pt[1] * hud.H
    for w, col in ((12, (38, 22, 12, alpha)), (5, (255, 250, 240, alpha))):
        d.line((x - 40, y, x + 44, y), fill=col, width=w)
    tw = d.textlength(text, font=hud.F(size))
    hud.chip(d, x + 60 + tw / 2 + 18, y, text, size, fill, ink, alpha, pad=(18, 10), maxw=300)


def draw(d, t, row, L):
    hud.title(d, ("QUÃO LONGE", "FICA O ESPAÇO?"), size=76, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t < T_PULL:
        for name, text, s, fill, ink in TAGS:
            near = 1 - abs(row["s"] - s) / 1.25
            if near > 0 and 0.27 < p[name][1] < 0.76:
                hud.tag(d, p[name], text, 34, fill, ink, a=int(255 * hud.ease(near * 4)))
    if t < 2.4:
        hud.tag(d, p["you"], "VOCÊ · 100 KM/H", 40, a=int(255 * hud.ease((2.4 - t) / 0.25)))
    elif T_PULL + 1.6 < t < T_CARD and p["you"][1] > 0.26:
        hud.tag(d, p["you"], "VOCÊ", 32, a=int(255 * hud.ease((t - T_PULL - 1.6) / 0.25)))
    if T_TOP - 1.2 < t < T_PULL + 0.4 and 0.25 < p["st"][1] < 0.8:
        a = int(255 * row["front"] * hud.ease((t - T_TOP + 1.2) / 0.3) * hud.ease((T_PULL + 0.4 - t) / 0.3))
        if a > 0:
            hud.tag(d, p["st"], "ESTAÇÃO ESPACIAL", 34, GOLD, INK, dy=-30, a=a)
    if T_TRUE - 0.3 <= t < T_CARD:
        a = int(255 * hud.ease((t - T_TRUE + 0.3) / 0.3))
        pointer(d, p["r100"], "ESPAÇO: 100 KM", TEAL, CREAM, a, 34)
        if t >= T_FALL + 0.5:
            pointer(d, p["r400"], "28.000 KM/H", RED, CREAM, a, 38)
        else:
            pointer(d, p["r400"], "ESTAÇÃO: 400 KM", GOLD, INK, a, 34)
        a = int(255 * hud.ease((t - T_TRUE) / 0.3))
        if a > 0:
            pointer(d, p["r11"], "11 KM", CREAM, INK, a, 38)
    if t < T_CARD:
        alt = row["alt"]
        space = alt >= 100
        hud.counter(d, f"ALTITUDE: {alt_text(alt)}", fill=NAVY if space else CREAM, ink=CREAM if space else INK)
        if t < T_CATCH + 1.3:
            sub = f"VIAGEM: {trip_text(alt)}  ·  100 KM/H"
        else:
            sub = "VOCÊ: 0 KM/H DE LADO"
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))
    else:
        hud.card(d, t, T_CARD, [(TEAL, "100 KM", "onde começa o espaço: 1 hora de carro"),
                                (GOLD, "400 KM", "a estação espacial: como de São Paulo ao Rio"),
                                (RED, "28.000 KM/H", "a velocidade de lado pra ficar em órbita")],
                 "PRÓXIMO: QUÃO RÁPIDA É A LUZ?", y0=1240)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
