"""Captions, counters and sound for lado.py.   python tools/explainer/lado_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]

Facts: the Moon spins once each time it goes around Earth (about 27 days), so it always shows us the same face
(rotação sincronizada); the "dark side" gets sunlight like the rest, we just never see it from Earth; over time we
see about 59% of the surface because of a small wobble.
Counters come from labels.json: "days" is 27 x (orbit angle turned since frame 1) / 360; "lit" is how much of the
far half faces the Sun (100% when the Moon is between Earth and the Sun); "orb" and "spin" are how far the Moon
has gone around Earth and how far it has turned on itself since the "what if it did not spin" beat.
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# keep in step with lado.py
END = 45.5
T_WIDE1, T_ORB1, T_EV0, T_EV1, T_LIB0, T_LIB1 = 4.4, 13.0, 13.2, 14.8, 15.0, 20.2
T_W2_0, T_NEW, T_DK0, T_DK1, T_TOP0, T_TOP1 = 20.4, 24.2, 23.6, 25.4, 28.6, 30.2
T_F0, T_F1, T_C0, T_C1, T_SYNC, T_CARD = 30.6, 33.8, 35.0, 36.0, 39.4, 40.5
GREY = (96, 100, 112)
NEXT = "PRÓXIMO: AMANHÃ TEM MAIS"

CAPS = [
    (-1.0, "POR QUE NÃO VEMOS AS COSTAS?", CREAM, INK),
    (3.0, "ELA DÁ UMA VOLTA NA TERRA…", CREAM, INK),
    (6.4, "…EM CERCA DE 27 DIAS", GOLD, INK),
    (9.2, "E A CARINHA? SEMPRE PRA TERRA", TEAL, CREAM),
    (11.4, "DAQUI, NUNCA VEMOS AS COSTAS", CREAM, INK),
    (T_EV0 + 0.4, "ENTÃO VEMOS SÓ METADE DELA?", CREAM, INK),
    (T_LIB0 + 0.6, "QUASE: ELA BALANÇA UM POUQUINHO", GOLD, INK),
    (17.4, "E MOSTRA UM POUCO DAS BEIRADAS", CREAM, INK),
    (19.0, "COM O TEMPO, VEMOS CERCA DE 59%", TEAL, CREAM),
    (T_W2_0 + 0.3, "E AS COSTAS? O TAL LADO ESCURO…", GREY, CREAM),
    (22.6, "COM A LUA ENTRE A TERRA E O SOL…", CREAM, INK),
    (T_DK1, "…AS COSTAS FICAM NO SOL!", GOLD, INK),
    (27.0, "O LADO ESCURO NÃO É ESCURO", GOLD, INK),
    (T_TOP0 + 0.4, "ENTÃO A LUA NÃO GIRA?", CREAM, INK),
    (T_F0, "SE ELA NÃO GIRASSE…", RED, CREAM),
    (T_F1, "…VOCÊ VERIA AS COSTAS!", RED, CREAM),
    (T_C0 + 0.2, "MAS ELA GIRA 1 VEZ A CADA VOLTA", TEAL, CREAM),
    (38.2, "ISSO É ROTAÇÃO SINCRONIZADA", TEAL, CREAM),
]
CUES = [(0.05, "sparkle.wav", 0.5), (0.5, "boing.wav", 0.35), (2.7, "slide-down.wav", 0.35), (3.0, "zip-up.wav", 0.4),
        (6.4, "ding.wav", 0.45), (9.2, "squeak.wav", 0.35), (11.4, "ding.wav", 0.35), (T_ORB1 + 0.2, "sparkle.wav", 0.55),
        (T_EV0, "slide-down.wav", 0.35), (T_EV0 + 0.4, "squeak.wav", 0.3), (T_LIB0 + 0.6, "boing.wav", 0.45),
        (16.3, "boing.wav", 0.3), (17.4, "squeak.wav", 0.3), (19.0, "ding.wav", 0.55),
        (T_W2_0, "slide-down.wav", 0.35), (T_W2_0 + 0.3, "puff.wav", 0.4), (22.6, "zip-up.wav", 0.4),
        (T_DK1, "power-up.wav", 0.5), (T_DK1 + 0.1, "sparkle.wav", 0.5), (27.0, "ding.wav", 0.55),
        (T_TOP0, "slide-down.wav", 0.35), (T_TOP0 + 0.4, "squeak.wav", 0.35), (T_F0, "zip-up.wav", 0.4),
        (T_F1, "boing.wav", 0.6), (T_F1 + 0.05, "puff.wav", 0.45), (T_C0, "zip-up.wav", 0.5), (T_C1, "ding.wav", 0.5),
        (38.2, "sparkle.wav", 0.5), (T_SYNC, "power-up.wav", 0.5), (T_SYNC + 0.1, "boing.wav", 0.4),
        (T_CARD, "sparkle.wav", 0.5)]
CUES.sort()
# (from, to, point, label, fill, ink, dy)
TAGS = [(-1.0, 2.6, "you", "VOCÊ", TEAL, CREAM, -30),
        (-1.0, 2.6, "moon", "LUA", CREAM, INK, -20),
        (5.0, 12.6, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_EV1, T_W2_0, "you", "VOCÊ", TEAL, CREAM, -30),
        (T_DK1 + 0.2, T_TOP0, "sun", "SOL", GOLD, INK, -20),
        (T_DK1 + 0.2, T_TOP0, "far", "COSTAS", GOLD, INK, 0),
        (T_TOP1, T_CARD, "you", "VOCÊ", TEAL, CREAM, -30)]


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def draw(d, t, row, L):
    hud.title(d, ("POR QUE A LUA MOSTRA", "SEMPRE O MESMO LADO?"), size=70, y=125)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "1 GIRO A CADA VOLTA", "cerca de 27 dias: é a rotação sincronizada"),
                                (GOLD, "O LADO ESCURO PEGA SOL", "só não dá pra ver as costas daqui da Terra"),
                                (GREY, "VEMOS CERCA DE 59%", "com o tempo, graças a um pequeno balanço")],
                 NEXT, y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy) in TAGS:
        q = p.get(key)
        if key == "you":                               # beside VOCÊ's head, clear of the arrow and the title
            q = p["head"]
            q = [q[0] + (0.15 if q[0] < 0.7 else -0.15), q[1]]
            dy = 0
        if q and t0 <= t < t1 and 0.24 < q[1] < 0.8:
            hud.tag(d, q, label, 34, fill, ink, dy=dy, a=fade(t, t0, t1))
    sub = None
    if t < T_EV0 + 0.4:
        days = row["days"]
        done = days >= 26.95
        hud.counter(d, "CERCA DE 27 DIAS" if done else f"DIAS: {int(days + 1e-6)}", fill=GOLD if done else CREAM)
        sub = "1 VOLTA = 1 GIRO DA LUA" if done else "UMA VOLTA EM TORNO DA TERRA"
    elif t < T_W2_0 + 0.3:
        k = hud.ease((t - T_LIB0 - 0.4) / 3.6)
        pct = 50 + 9 * k
        done = pct >= 58.95
        hud.counter(d, f"JÁ VISTO DA TERRA: {'CERCA DE ' if done else ''}{int(pct + 1e-6)}%",
                    fill=TEAL if done else CREAM, ink=CREAM if done else INK, size=56)
        sub = "DA SUPERFÍCIE DA LUA, COM O TEMPO"
    elif t < T_TOP0 + 0.4:
        lit = row["lit"]
        done = lit >= 99.5
        hud.counter(d, f"COSTAS NO SOL: {int(round(lit))}%", fill=GOLD if done else CREAM)
        sub = "A LUA ENTRE A TERRA E O SOL" if done else "O LADO QUE NUNCA VEMOS"
    else:
        o, s = max(0.0, row["orb"]), max(0.0, row["spin"])
        ok = t >= T_C1 - 0.1
        hud.counter(d, f"VOLTA: {int(round(o))}°  ·  GIRO: {int(round(s))}°", fill=TEAL if ok else (RED if t > T_F0 + 0.4 else CREAM),
                    ink=INK if not ok and t <= T_F0 + 0.4 else CREAM, size=56)
        sub = "1 GIRO A CADA VOLTA" if ok else "SE ELA NÃO GIRASSE"
    if sub:
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))
    if t < T_CARD:
        hud.outlined(d, W // 2, 1532, "TAMANHOS E DISTÂNCIAS FORA DE ESCALA", 26, (255, 240, 220), a=190)


if __name__ == "__main__":
    hud.run(draw, CUES, END)
