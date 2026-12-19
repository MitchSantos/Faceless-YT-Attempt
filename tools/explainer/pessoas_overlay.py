"""Captions, counters and sound for pessoas.py.   python tools/explainer/pessoas_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with pessoas.py
END, T_REW, T_START, T_Y1, T_GO, T_1804, T_GO2 = 45.5, 2.6, 4.4, 11.0, 12.6, 18.5, 21.2
T_1927, T_1974, T_2022, T_LINE, T_WIDE, T_CARD = 23.0, 26.0, 30.7, 33.2, 35.8, 40.5
T_ANS = 34.4
CAPS = [
    (0.2, "CADA BONECO = 1 BILHÃO DE PESSOAS", CREAM, INK),
    (T_REW, "VOLTANDO PRO COMEÇO…", TEAL, CREAM),
    (T_START + 0.2, "NO COMEÇO, POUQUÍSSIMA GENTE VIVA", CREAM, INK),
    (6.6, "OS CLARINHOS: QUEM JÁ VIVEU E SE FOI", CREAM, INK),
    (8.9, "GERAÇÃO APÓS GERAÇÃO, POR MILÊNIOS", CREAM, INK),
    (T_Y1, "ANO 1: SÓ 300 MILHÕES DE VIVOS", GOLD, INK),
    (T_GO + 0.2, "MAS UNS 55 BILHÕES JÁ TINHAM NASCIDO", CREAM, INK),
    (15.3, "SÉCULOS PASSAM. OS VIVOS MAL AUMENTAM.", CREAM, INK),
    (T_1804, "1804: O PRIMEIRO BILHÃO DE VIVOS", GOLD, INK),
    (20.0, "LEVOU A HISTÓRIA INTEIRA ATÉ AQUI", CREAM, INK),
    (T_1927, "1927: 2 BILHÕES", GOLD, INK),
    (24.3, "AGORA VAI RÁPIDO…", CREAM, INK),
    (T_1974, "1974: 4 BILHÕES. DOBROU EM 47 ANOS.", RED, CREAM),
    (27.9, "5… 6… 7…", CREAM, INK),
    (T_2022, "2022: 8 BILHÕES. VOCÊ ESTÁ AQUI.", TEAL, CREAM),
    (32.5, "DE 1 A 8 BILHÕES: SÓ UNS 220 ANOS", RED, CREAM),
    (T_ANS, "JÁ NASCERAM CERCA DE 117 BILHÕES", TEAL, CREAM),
    (36.6, "VOCÊ É 1 DOS 7% QUE ESTÃO VIVOS AGORA", TEAL, CREAM),
    (38.6, "PRA CADA VIVO, UNS 14 VIERAM ANTES", CREAM, INK),
]
CUES = [(0.2, "sparkle.wav", 0.5), (T_REW, "slide-down.wav", 0.55), (T_START + 0.2, "squeak.wav", 0.4),
        (5.6, "puff.wav", 0.3), (6.6, "puff.wav", 0.3), (7.8, "puff.wav", 0.3), (8.9, "puff.wav", 0.35),
        (10.0, "puff.wav", 0.35), (T_Y1, "ding.wav", 0.55), (T_GO + 0.2, "zip-up.wav", 0.4), (14.0, "puff.wav", 0.3),
        (15.3, "puff.wav", 0.3), (16.8, "puff.wav", 0.3), (T_1804, "ding.wav", 0.6), (T_1804 + 0.1, "boing.wav", 0.4),
        (T_1927 - 0.1, "boing.wav", 0.45), (24.75, "boing.wav", 0.45), (T_1974 - 0.1, "boing.wav", 0.5),
        (T_1974, "ding.wav", 0.5), (27.8, "boing.wav", 0.5), (28.7, "boing.wav", 0.5), (29.6, "boing.wav", 0.55),
        (T_2022 - 0.1, "power-up.wav", 0.6), (T_2022 + 0.2, "sparkle.wav", 0.5), (32.5, "squeak.wav", 0.4),
        (T_LINE, "zip-up.wav", 0.45), (T_ANS, "ding.wav", 0.7), (36.6, "ding.wav", 0.55), (36.7, "boing.wav", 0.4),
        (38.6, "puff.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]


def bi(v, dec=0):
    """A count in bilhões: singular below 2."""
    return f"{hud.num(v, dec)} {'BILHÃO' if v < 2 else 'BILHÕES'}"


def vivos(a):
    if a >= 0.9995:
        return bi(round(a, 1), 0 if abs(a - round(a)) < 0.005 else 1)
    m = a * 1000.0
    if m < 10:
        return "MENOS DE 10 MILHÕES"
    return f"{hud.num(int(m / 10 + 0.5001) * 10)} MILHÕES"


def draw(d, t, row, L):
    hud.title(d, ("QUANTAS PESSOAS", "JÁ VIVERAM?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]

    def fade(t0, t1, k=0.25):
        return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0

    # signposts (under the road) and the year on the travelling marker (above it)
    am = fade(T_START + 0.1, T_LINE + 0.2)
    for name, text, t0 in (("s1", "ANO 1", T_Y1), ("s1804", "1804", T_1804), ("s2022", "HOJE", T_2022)):
        a = fade(t0, T_LINE + 0.2)
        if am:                           # steps aside while the marker's own label is near
            a = int(a * min(1.0, max(0.0, (abs(p[name][0] - p["mk"][0]) * hud.W - 170) / 50.0)))
        if a:
            hud.tag(d, p[name], text, 30, CREAM, INK, dy=36, a=a)
    if am:
        y = row["year"]
        txt = "ANTES DO ANO 1" if y < 0.999 else f"ANO {1 if y < 10 else int(round(y / 10.0) * 10) if y < 1795 else int(round(y))}"
        hud.tag(d, p["mk"], txt, 34, GOLD, INK, dy=36, a=am)
    # who is who
    for name, text, t0, t1, fill, ink in (("field", "QUEM VEIO ANTES: ?", 0.5, T_REW + 0.1, INK, CREAM),
                                          ("walker", "VIVOS", T_START + 0.6, 8.6, INK, CREAM),
                                          ("field2", "JÁ VIVERAM", 6.8, 10.6, INK, CREAM),
                                          ("field", "VIERAM ANTES: 109 BILHÕES", T_WIDE, T_CARD, INK, CREAM),
                                          ("road", "VIVOS: 8 BILHÕES", T_WIDE + 0.4, T_CARD, INK, CREAM)):
        a = fade(t0, t1)
        if a:
            hud.tag(d, p[name], text, 36 if t > T_LINE else 32, fill, ink, dy=0, a=a)
    if t < T_REW + 0.15 or T_2022 + 0.35 < t < T_CARD:
        hud.tag(d, p["you"], "VOCÊ", 38, dy=-30)

    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "CERCA DE 117 BILHÕES", "de pessoas já nasceram (estimativa)"),
                                (GOLD, "8 BILHÕES VIVOS HOJE", "uns 7% de todo mundo que já viveu"),
                                (RED, "DE 1 A 8 BILHÕES: UNS 220 ANOS", "o 1º bilhão levou a história toda, até 1804")],
                 "PRÓXIMO: QUANTAS TERRAS CABEM NO SOL?", y0=1300)
        return
    alive, born = row["alive"], row["born"]
    done = t >= T_2022 + 0.2 or t < T_REW
    hud.chip(d, hud.W // 2, 1590, f"VIVOS AGORA: {vivos(alive)}", 44, TEAL if done else INK, CREAM, pad=(26, 14))
    if t < T_START:
        hud.chip(d, hud.W // 2, 1700, "JÁ NASCERAM: ? BILHÕES", 58, GOLD, INK, pad=(34, 22))
    else:
        fin = t >= T_ANS
        txt = f"JÁ NASCERAM: {bi(int(born + 0.5))}" if born >= 0.5 else "JÁ NASCERAM: 0"
        hud.chip(d, hud.W // 2, 1700, txt, 58, TEAL if fin else CREAM, CREAM if fin else INK, pad=(34, 22))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
