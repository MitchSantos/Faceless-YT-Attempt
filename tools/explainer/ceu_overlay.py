"""Captions, counters and sound for ceu.py.   python tools/explainer/ceu_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with ceu.py
END, T_CLEAR, T_NOON, T_BEAM, T_AIR, T_SCAT = 45.0, 3.0, 4.2, 4.4, 8.2, 9.0
T_PUSH0, T_PUSH1, T_OUT0, T_OUT1 = 15.8, 17.0, 19.6, 20.8
T_SW0, T_SW1, T_SUNSET, T_SUNSET_END = 23.2, 25.4, 25.6, 32.6
T_MOON0, T_MOON1, T_MB0, T_MB1, T_BACK0, T_BACK1 = 33.2, 34.3, 34.4, 36.4, 36.2, 37.1
T_CHEER, T_CARD = 38.4, 40.0
SKY = (40, 104, 200)
DUSK = (236, 120, 40)
NIGHT = (24, 24, 30)
CAPS = [
    (-1.0, "AZUL DE DIA, LARANJA NO FIM DA TARDE", CREAM, INK),
    (T_CLEAR, "PRIMEIRO, A LUZ DO SOL", CREAM, INK),
    (T_BEAM + 0.4, "ELA PARECE BRANCA…", CREAM, INK),
    (6.4, "…MAS É UMA MISTURA DE TODAS AS CORES", GOLD, INK),
    (T_AIR + 0.2, "AGORA O AR: MOLÉCULAS MINÚSCULAS", CREAM, INK),
    (10.4, "QUASE TUDO NITROGÊNIO E OXIGÊNIO", CREAM, INK),
    (12.4, "O AZUL BATE NELAS E ESPALHA", SKY, CREAM),
    (14.3, "O AZUL ESPALHA CERCA DE 5 VEZES MAIS", SKY, CREAM),
    (T_PUSH0 + 0.4, "O AZUL VEM DE TODO LADO PRO SEU OLHO", CREAM, INK),
    (18.4, "O VERMELHO QUASE SEMPRE PASSA RETO", CREAM, INK),
    (T_OUT0 + 0.5, "POR ISSO O CÉU INTEIRO FICA AZUL", SKY, CREAM),
    (21.6, "VIOLETA? TEM MENOS E O OLHO VÊ MENOS", CREAM, INK),
    (T_SW0 + 0.1, "E NO FIM DA TARDE?", DUSK, CREAM),
    (T_SUNSET, "A LUZ ATRAVESSA MUITO MAIS AR", CREAM, INK),
    (27.6, "O AZUL SE ESPALHA PELO CAMINHO", CREAM, INK),
    (29.6, "SÓ O LARANJA E O VERMELHO CHEGAM", DUSK, CREAM),
    (31.6, "E O CÉU FICA LARANJA", DUSK, CREAM),
    (T_MOON0 + 0.3, "E NA LUA? LÁ NÃO TEM AR", CREAM, INK),
    (35.0, "O CÉU É PRETO ATÉ DE DIA", NIGHT, CREAM),
    (T_BACK0 + 0.6, "O AR ESPALHA O AZUL PRO CÉU TODO", SKY, CREAM),
    (38.5, "NO PÔR DO SOL, O AZUL FICA NO CAMINHO", DUSK, CREAM),
]
CUES = [(0.1, "sparkle.wav", 0.5), (0.5, "squeak.wav", 0.3), (1.6, "squeak.wav", 0.3), (T_CLEAR, "slide-down.wav", 0.45),
        (T_BEAM, "zip-up.wav", 0.5), (6.4, "sparkle.wav", 0.45), (T_AIR, "puff.wav", 0.5), (T_AIR + 0.5, "puff.wav", 0.35),
        (12.4, "boing.wav", 0.4), (14.3, "ding.wav", 0.55), (T_PUSH0, "slide-down.wav", 0.35), (17.4, "boing.wav", 0.3),
        (18.4, "squeak.wav", 0.3), (T_OUT0 + 0.5, "ding.wav", 0.6), (T_OUT0 + 0.6, "sparkle.wav", 0.45),
        (21.6, "squeak.wav", 0.3), (T_SW0, "slide-down.wav", 0.55), (T_SUNSET, "zip-up.wav", 0.45),
        (27.6, "puff.wav", 0.35), (29.6, "ding.wav", 0.5), (31.6, "sparkle.wav", 0.5), (T_MOON0, "slide-down.wav", 0.4),
        (35.0, "boing.wav", 0.4), (T_BACK0, "zip-up.wav", 0.45), (T_BACK0 + 0.6, "power-up.wav", 0.55),
        (38.5, "ding.wav", 0.6), (T_CHEER + 0.1, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, colour, ink, dy)
TAGS = [(-1, 2.6, "skyL", "MEIO-DIA", SKY, CREAM, 0), (-1, 2.6, "skyR", "FIM DA TARDE", DUSK, CREAM, 0),
        (-1, 2.6, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_CLEAR + 0.3, T_AIR, "sun", "SOL", GOLD, INK, -20),
        (T_AIR + 0.5, 12.2, "speck", "MOLÉCULA DE AR", CREAM, INK, -40),
        (T_PUSH1 - 0.2, T_OUT0, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_SW1, 28.0, "sun", "SOL NO HORIZONTE", GOLD, INK, -20),
        (T_MOON1, T_BACK0 - 0.1, "msun", "SOL", GOLD, INK, -20),
        (T_MOON1 + 0.2, T_BACK0 - 0.1, "moon", "LUA", CREAM, INK, 0),
        (T_BACK1, T_CARD, "skyL", "MEIO-DIA", SKY, CREAM, 0), (T_BACK1, T_CARD, "skyR", "FIM DA TARDE", DUSK, CREAM, 0)]


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def draw(d, t, row, L):
    hud.title(d, ("POR QUE", "O CÉU É AZUL?"), size=80, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(SKY, "O AR ESPALHA O AZUL", "cerca de 5 vezes mais que o vermelho"),
                                (DUSK, "PÔR DO SOL: MUITO MAIS AR", "o azul fica no caminho; sobra o laranja"),
                                (NIGHT, "SEM AR, CÉU PRETO", "como na Lua, até de dia")],
                 "PRÓXIMO: POR QUE O AVIÃO NÃO CAI?", y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        if t0 <= t < t1 and p[key][1] > 0.235:
            hud.tag(d, p[key], label, 34, fill, ink, dy=dy, a=fade(t, t0, t1))
    if T_AIR < t < T_OUT1 or T_SW1 < t < T_SUNSET_END:
        hud.outlined(d, hud.W // 2, 1812, "TAMANHOS FORA DE ESCALA", 28, (255, 240, 220), a=210)
    sub = None
    if t < T_BEAM + 0.2:
        hud.counter(d, "MESMO SOL, MESMO AR")
        sub = "POR QUE CORES DIFERENTES?"
    elif t < T_AIR:
        n = row["ncol"]
        hud.counter(d, f"LUZ DO SOL: {n} {'COR' if n == 1 else 'CORES'}", fill=GOLD if n == 6 else CREAM)
        sub = "TODAS JUNTAS PARECEM BRANCAS"
    elif t < T_SW0:
        hud.counter(d, f"AZUL ESPALHADO: {row['blue']}", fill=SKY, ink=CREAM)
        sub = f"VERMELHO ESPALHADO: {row['red']}"
    elif t < T_MOON0 + 0.6:
        am = row["am"]
        txt = hud.num(am, 1) if am < 10 else hud.num(round(am))
        hud.counter(d, f"AR NO CAMINHO: {txt}×", fill=DUSK if row["sw"] > 0.99 else CREAM,
                    ink=CREAM if row["sw"] > 0.99 else INK)
        sub = "DO QUE COM O SOL BEM EM CIMA"
    elif t < T_BACK0 + 0.3:
        hud.counter(d, "AZUL ESPALHADO: 0", fill=NIGHT, ink=CREAM)
        sub = "SEM AR, NADA ESPALHA A LUZ"
    else:
        hud.counter(d, "AZUL: CERCA DE 5× MAIS ESPALHADO", fill=SKY, ink=CREAM)
        sub = "PÔR DO SOL: ATÉ 38× MAIS AR"
    if sub:
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
