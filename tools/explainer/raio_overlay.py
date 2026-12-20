"""Captions, counters and sound for raio.py.   python tools/explainer/raio_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, DIM, GOLD, INK, RED, TEAL, W, H  # noqa: E402

# keep in step with raio.py
END = 45.5
T_GLOBE, T_HEAT, T_ODDS, T_TOWER, T_HOME, T_CARD = 3.4, 9.4, 15.2, 27.6, 34.4, 40.5
T_SUN, T_POP, T_FILL0, T_FILL1, T_HIT = 10.6, 12.9, 19.3, 24.4, 25.4
T_WALK0, T_SHUT = 37.45, 39.3
TOWER_T = [28.25, 29.45, 30.35, 31.05, 31.65, 32.2, 32.7, 33.15, 33.6, 34.0]
FIELD_T = [-0.06, 1.75, T_HOME + 0.22, 36.75]
CUTS = [T_GLOBE, T_HEAT, T_ODDS, T_TOWER, T_HOME]
NEXT = "PRÓXIMO: A OUTRA FILA SEMPRE ANDA MAIS RÁPIDO?"

CAPS = [
    (-1.0, "UM RAIO. QUAL A CHANCE DE SER EM VOCÊ?", CREAM, INK),
    (T_GLOBE, "QUANTOS RAIOS CAEM NO MUNDO?", CREAM, INK),
    (4.8, "CERCA DE 44 RAIOS POR SEGUNDO NO MUNDO", TEAL, CREAM),
    (7.3, "SEM PARAR, DIA E NOITE", CREAM, INK),
    (T_HEAT, "E UM RAIO É QUENTE: QUANTO?", CREAM, INK),
    (T_SUN + 0.1, "PASSOU DA SUPERFÍCIE DO SOL…", GOLD, INK),
    (T_POP, "CERCA DE 30.000 °C!", RED, CREAM),
    (13.6, "5 VEZES MAIS QUENTE QUE A", RED, CREAM),
    (14.35, "SUPERFÍCIE DO SOL", RED, CREAM),
    (T_ODDS, "AGORA, A CHANCE DE SER EM VOCÊ:", CREAM, INK),
    (16.5, "EM 1 ANO: CERCA DE 1 EM 1,2 MILHÃO", TEAL, CREAM),
    (18.4, "E NUMA VIDA DE 80 ANOS?", CREAM, INK),
    (19.9, "JUNTE GENTE…", CREAM, INK),
    (21.6, "MUITA GENTE…", CREAM, INK),
    (T_FILL1, "NA VIDA: CERCA DE 1 EM 15.300", TEAL, CREAM),
    (T_HIT, "EM MÉDIA, SÓ 1 DESTES LEVA UM RAIO", GOLD, INK),
    (26.6, "SERÁ VOCÊ? DIFÍCIL.", TEAL, CREAM),
    (T_TOWER, "RAIO NÃO CAI 2 VEZES NO MESMO LUGAR?", CREAM, INK),
    (TOWER_T[1], "FALSO!", RED, CREAM),
    (30.5, "TORRES ALTAS LEVAM VÁRIOS POR ANO", CREAM, INK),
    (32.3, "O RAIO PREFERE O PONTO MAIS ALTO", CREAM, INK),
    (T_HOME, "E A BOA NOTÍCIA:", CREAM, INK),
    (35.2, "CERCA DE 9 EM CADA 10 SOBREVIVEM", TEAL, CREAM),
    (37.2, "OUVIU TROVÃO? VÁ PRA DENTRO.", GOLD, INK),
    (T_SHUT, "AQUI DENTRO É BEM MAIS SEGURO", TEAL, CREAM),
]
CUES = [(0.0, "puff.wav", 0.7), (0.03, "sparkle.wav", 0.45), (1.75, "puff.wav", 0.6), (1.8, "squeak.wav", 0.35),
        (T_GLOBE, "zip-up.wav", 0.45), (4.8, "ding.wav", 0.55), (T_HEAT + 0.12, "puff.wav", 0.6),
        (T_HEAT + 0.4, "power-up.wav", 0.5), (T_SUN + 0.1, "ding.wav", 0.45), (T_POP, "boing.wav", 0.6),
        (T_POP + 0.05, "puff.wav", 0.5), (13.6, "ding.wav", 0.55), (T_ODDS, "slide-down.wav", 0.4),
        (16.5, "ding.wav", 0.5), (18.4, "squeak.wav", 0.4), (T_FILL0 + 0.6, "zip-up.wav", 0.5), (21.6, "power-up.wav", 0.5),
        (T_FILL1, "ding.wav", 0.7), (T_HIT, "puff.wav", 0.65), (T_HIT + 0.05, "sparkle.wav", 0.5), (26.6, "squeak.wav", 0.35),
        (T_TOWER, "slide-down.wav", 0.4), (TOWER_T[1] + 0.1, "boing.wav", 0.45), (30.5, "ding.wav", 0.4),
        (T_HOME, "sparkle.wav", 0.4), (35.2, "ding.wav", 0.6), (37.2, "squeak.wav", 0.4), (T_WALK0, "zip-up.wav", 0.4),
        (T_SHUT, "slide-down.wav", 0.35), (T_SHUT + 0.4, "ding.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]
CUES += [(t0, "puff.wav", 0.45) for t0 in TOWER_T]
CUES += [(t0, "puff.wav", 0.55) for t0 in FIELD_T[2:]]
CUES += [(T_FILL0 + 0.1 + 0.25 * k, "puff.wav", 0.18) for k in range(5)]
CUES.sort()


def tag_at(d, p, text, size=36, fill=TEAL, ink=CREAM, dy=-30, a=255):
    if p and 0.1 < p[1] < 0.92:
        hud.tag(d, p, text, size, fill, ink, dy=dy, a=a)


def fade(t, t0, t1, d=0.2):
    return int(255 * hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))


def people_row(d, t, t0, y=1765):
    """Ten little people: nine survive (teal), one does not (grey)."""
    n, w, gap = 10, 58, 22
    x0 = W // 2 - (n * w + (n - 1) * gap) // 2
    for k in range(n):
        a = int(255 * hud.ease((t - t0 - 0.07 * k) / 0.2))
        if a <= 0:
            continue
        c = TEAL if k < 9 else DIM
        x = x0 + k * (w + gap)
        d.rounded_rectangle((x + 4, y - 38, x + w + 4, y + 46), 14, fill=(20, 10, 4, int(a * 0.3)))
        d.rounded_rectangle((x + 10, y - 40, x + w - 10, y - 2), 10, fill=c + (a,))       # head
        d.rounded_rectangle((x, y + 4, x + w, y + 42), 10, fill=c + (a,))                 # body
        d.rectangle((x + 16, y - 28, x + 22, y - 18), fill=INK + (a,))
        d.rectangle((x + w - 22, y - 28, x + w - 16, y - 18), fill=INK + (a,))


def draw(d, t, row, L):
    for y in range(0, 300):                              # a soft dark band keeps the title calm over the storm
        a = int(120 * min(1.0, (300 - y) / 150.0))
        d.line((0, y, W, y), fill=(14, 12, 18, a))
    for tc in CUTS:                                      # a short soft flash on each cut
        a = int(150 * max(0.0, 1 - abs(t - tc - 0.02) / 0.1))
        if a > 0:
            d.rectangle((0, 0, W, H), fill=(235, 240, 255, a))
    hud.title(d, ("QUAL A CHANCE DE", "UM RAIO TE ACERTAR?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    sc = row["scene"]
    world = hud.num(row["world"])

    if T_ODDS + 0.3 <= t < T_TOWER:
        hud.chip(d, W // 2, 432, "ESTIMATIVA DOS EUA", 30, (60, 44, 34), CREAM, fade(t, T_ODDS + 0.3, T_TOWER - 0.05),
                 pad=(18, 10))
    if T_TOWER + 0.8 <= t < T_HOME:
        hud.chip(d, W // 2, 432, "TEMPO ACELERADO", 30, (60, 44, 34), CREAM, fade(t, T_TOWER + 0.8, T_HOME - 0.05),
                 pad=(18, 10))

    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(GOLD, "44 RAIOS POR SEGUNDO", "cerca de, no mundo todo"),
                                (TEAL, "NA VIDA: CERCA DE 1 EM 15.300", "estimativa dos EUA, numa vida de 80 anos"),
                                (RED, "9 EM CADA 10 SOBREVIVEM", "e ouviu trovão? vá pra dentro")],
                 NEXT, y0=1240)
        return

    # labels in the scene
    if sc == "field" and t < 2.9:
        tag_at(d, p["you"], "VOCÊ", 38, a=fade(t, -1, 2.9))
    if sc == "thermo" and T_SUN - 0.1 <= t < T_ODDS:
        tag_at(d, p["sunmark"], "SUPERFÍCIE DO SOL: 6.000 °C", 32, GOLD, INK, dy=-10, a=fade(t, T_SUN - 0.1, T_ODDS))
    if sc == "crowd":
        if t < T_FILL0 + 0.3 or t >= T_FILL1 + 0.2:
            tag_at(d, p["cyou"], "VOCÊ?" if t >= T_FILL1 else "VOCÊ", 36, dy=-34,
                   a=fade(t, T_ODDS + 0.3 if t < T_FILL1 else T_FILL1 + 0.2, T_FILL0 + 0.3 if t < T_FILL1 else T_TOWER))
        if t >= T_HIT + 0.3:
            tag_at(d, p["hit"], "1 PESSOA", 32, GOLD, INK, dy=-34, a=fade(t, T_HIT + 0.3, T_TOWER))
    if sc == "home" and t < T_WALK0 + 0.6:
        tag_at(d, p["you"], "VOCÊ", 36, a=fade(t, T_HOME + 0.2, T_WALK0 + 0.6))

    # the counter
    if sc in ("field", "globe"):
        hud.counter(d, f"RAIOS NO MUNDO: {world}")
        sub = "DESDE O COMEÇO DO VÍDEO" if sc == "field" else "CERCA DE 44 A CADA SEGUNDO"
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    elif sc == "thermo":
        temp = row["temp"]
        hot = temp >= 6000
        hud.counter(d, f"TEMPERATURA: {hud.num(temp)} °C", fill=RED if hot else CREAM, ink=CREAM if hot else INK)
        hud.outlined(d, W // 2, 1736, f"RAIOS NO MUNDO: {world}", 40, (255, 240, 220))
    elif sc == "crowd":
        n = row["n"]
        full = n >= 15300
        hud.counter(d, f"PESSOAS: {hud.num(n)}", fill=TEAL if full else CREAM, ink=CREAM if full else INK)
        sub = "NA VIDA: CERCA DE 1 EM 15.300" if full else f"RAIOS NO MUNDO: {world}"
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    elif sc == "tower":
        hud.counter(d, f"RAIOS NA TORRE: {row['hits']}", fill=RED if row["hits"] >= 2 else CREAM,
                    ink=CREAM if row["hits"] >= 2 else INK)
        hud.outlined(d, W // 2, 1736, f"RAIOS NO MUNDO: {world}", 40, (255, 240, 220))
    else:
        if t < 37.2:
            k = hud.ease((t - 35.2) / 0.3)
            hud.counter(d, "SOBREVIVEM: 9 EM 10" if k > 0 else f"RAIOS NO MUNDO: {world}", y=1630,
                        fill=TEAL if k > 0 else CREAM, ink=CREAM if k > 0 else INK)
            people_row(d, t, 35.3)
        else:
            hud.counter(d, f"RAIOS NO MUNDO: {world}")
            hud.outlined(d, W // 2, 1736, "DESDE O COMEÇO DO VÍDEO", 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
