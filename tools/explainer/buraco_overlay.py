"""Captions, counters and sound for buraco.py.   python tools/explainer/buraco_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

END, T_JUMP, T_CARD = 45.5, 3.2, 40.5      # keep in step with buraco.py
CAPS = [
    (0.3, "UM TÚNEL ATÉ O OUTRO LADO DO MUNDO", CREAM, INK),
    (3.3, "LÁ VAI.", TEAL, CREAM),
    (5.0, "O BURACO MAIS FUNDO DO MUNDO TEM 12 KM", CREAM, INK),
    (7.2, "VOCÊ JÁ PASSOU DELE FAZ TEMPO", CREAM, INK),
    (8.7, "MANTO: ROCHA A MAIS DE 1.000 °C", RED, CREAM),
    (10.7, "NÚCLEO EXTERNO: FERRO DERRETIDO", GOLD, INK),
    (13.4, "CENTRO DA TERRA: 28.000 KM/H", TEAL, CREAM),
    (15.3, "E 5.400 °C: COMO A SUPERFÍCIE DO SOL", RED, CREAM),
    (17.5, "AGORA A GRAVIDADE PUXA PRA TRÁS", CREAM, INK),
    (20.3, "VOCÊ VAI FREANDO…", CREAM, INK),
    (24.0, "42 MINUTOS: O OUTRO LADO DO MUNDO!", TEAL, CREAM),
    (25.4, "SE NINGUÉM TE SEGURAR…", CREAM, INK),
    (26.8, "…VOCÊ CAI DE VOLTA.", RED, CREAM),
    (33.4, "E DE NOVO. E DE NOVO.", CREAM, INK),
    (36.6, "UM IOIÔ HUMANO: 84 MIN IDA E VOLTA", TEAL, CREAM),
]
CUES = [(0.25, "sparkle.wav", 0.5), (2.35, "boing.wav", 0.5), (3.2, "slide-down.wav", 0.6), (5.0, "squeak.wav", 0.35),
        (8.7, "puff.wav", 0.45), (10.7, "puff.wav", 0.45), (13.4, "power-up.wav", 0.6), (15.3, "ding.wav", 0.5),
        (17.5, "squeak.wav", 0.4), (24.0, "ding.wav", 0.7), (24.1, "sparkle.wav", 0.5), (26.8, "slide-down.wav", 0.55),
        (33.4, "boing.wav", 0.45), (35.3, "boing.wav", 0.4), (37.2, "boing.wav", 0.4), (38.3, "boing.wav", 0.35),
        (39.4, "boing.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)]


def draw(d, t, row, L):
    hud.title(d, ("E SE VOCÊ PULASSE NUM BURACO", "QUE ATRAVESSA A TERRA?"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if (t < 2.2 or 21.6 < t < 23.0 or 28.6 < t < T_CARD) and p["you"][1] > 0.26:
        hud.tag(d, p["you"], "VOCÊ", 34 if t > 3 else 40)
    if t < T_CARD:
        speed = int(round(row["speed"] / 100.0)) * 100
        hot = speed >= 20000
        hud.counter(d, f"{hud.num(speed)} KM/H", fill=RED if hot else CREAM, ink=CREAM if hot else INK)
        mins = int(row["minutes"])
        sub = f"{hud.num(row['depth'])} KM  ·  {mins} MIN" if t >= T_JUMP else "TÚNEL SEM AR, SÓ PRA TESTAR"
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))
    else:
        hud.card(d, t, T_CARD, [(TEAL, "42 MINUTOS", "pra atravessar a Terra (sem ar e sem derreter)"),
                                (RED, "28.000 KM/H", "a velocidade ao passar pelo centro"),
                                (GOLD, "SAINDO DO BRASIL?", "você chega no mar, perto do Japão")],
                 "PRÓXIMO: QUANTO É 1 BILHÃO?", y0=1240)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
