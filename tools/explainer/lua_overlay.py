"""Captions, counters and sound for lua.py.   python tools/explainer/lua_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with lua.py
END, T_GONE, T_DARK1, T_TORCH, T_BUMP = 45.5, 1.15, 3.6, 4.7, 6.5
T_REW, T_BIG, T_OFF, T_SMALL0, T_SMALL1 = 9.6, 10.4, 15.4, 15.6, 17.2
T_AX, T_MOFF, T_BACK, T_MOON, T_CHEER0, T_CARD = 23.6, 29.6, 36.6, 37.9, 38.6, 40.5
T_FAR = 38.2                               # "it only drifts away about 4 cm a year"
NIGHT = (30, 36, 72)
CAPS = [
    (-0.4, "A LUA SUMIU. E AGORA?", RED, CREAM),
    (3.1, "1: NOITES MUITO MAIS ESCURAS", NIGHT, CREAM),
    (6.3, "SÓ ESTRELAS, POSTES E LANTERNAS", CREAM, INK),
    (T_REW - 0.1, "VOLTA A FITA: COM A LUA…", TEAL, CREAM),
    (11.9, "O MAR SOBE E DESCE: SÃO AS MARÉS", CREAM, INK),
    (T_OFF, "2: MARÉS CERCA DE 3 VEZES MENORES", NIGHT, CREAM),
    (18.6, "SÓ SOBRA O PUXÃO DO SOL", CREAM, INK),
    (20.9, "QUE É POUCO MENOS DA METADE DO DA LUA", GOLD, INK),
    (T_AX, "3: A TERRA BALANÇARIA MAIS", NIGHT, CREAM),
    (26.2, "A LUA É A MÃO QUE FIRMA O PIÃO", CREAM, INK),
    (T_MOFF, "SEM ELA, O EIXO BALANÇA BEM MAIS…", RED, CREAM),
    (31.9, "…MAS SÓ EM MILHÕES DE ANOS", CREAM, INK),
    (34.0, "ESTAÇÕES E CLIMAS MAIS EXTREMOS", GOLD, INK),
    (T_BACK, "A BOA NOTÍCIA…", TEAL, CREAM),
    (T_FAR, "ELA SE AFASTA SÓ CERCA DE 4 CM POR ANO", TEAL, CREAM),
]
CUES = [(0.05, "squeak.wav", 0.6), (0.9, "slide-down.wav", 0.4), (T_GONE - 0.08, "puff.wav", 0.8),
        (1.4, "boing.wav", 0.35), (3.1, "slide-down.wav", 0.5), (T_TORCH, "ding.wav", 0.35),
        (5.3, "ding.wav", 0.3), (T_BUMP, "boing.wav", 0.7), (6.6, "squeak.wav", 0.45), (T_REW - 0.1, "zip-up.wav", 0.6),
        (T_REW + 0.1, "sparkle.wav", 0.4), (11.9, "ding.wav", 0.4), (T_OFF, "puff.wav", 0.7),
        (T_SMALL0 + 0.1, "slide-down.wav", 0.5), (18.6, "ding.wav", 0.35), (20.9, "ding.wav", 0.4),
        (T_AX, "zip-up.wav", 0.45), (26.2, "ding.wav", 0.35), (T_MOFF, "puff.wav", 0.7), (30.1, "boing.wav", 0.4),
        (31.9, "slide-down.wav", 0.35), (34.0, "ding.wav", 0.4), (T_BACK, "power-up.wav", 0.5),
        (T_MOON, "sparkle.wav", 0.6), (T_MOON + 0.05, "boing.wav", 0.4), (T_FAR, "ding.wav", 0.55),
        (T_CHEER0, "boing.wav", 0.35), (T_CARD, "sparkle.wav", 0.5)]


def draw(d, t, row, L):
    hud.title(d, ("E SE A LUA", "SUMISSE?"), size=72)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(NIGHT, "NOITES ESCURAS", "sem o luar: só estrelas, postes e lanternas"),
                                (GOLD, "MARÉS ~3X MENORES", "só sobra o puxão do Sol"),
                                (RED, "EIXO MENOS ESTÁVEL", "a Terra balançaria mais, em milhões de anos")],
                 "PRÓXIMO: TELETRANSPORTE: BOA IDEIA?", y0=1240)
        return
    sub = None
    if t < 0.9:
        hud.tag(d, p["moon"], "LUA", 38, CREAM, INK, dy=0, a=int(255 * min(1.0, row["moon_s"] / 0.5)))
    if t < 2.4 or T_MOON + 0.6 < t < T_CHEER0:
        hud.tag(d, p["you"], "VOCÊ", 38)
    if t < T_REW - 0.3:                                            # beat 1: the light
        pct = int(round(100 * row["ml"]))
        dim = pct < 50
        hud.counter(d, f"LUAR: {pct}%", fill=NIGHT if dim else CREAM, ink=CREAM if dim else INK)
        sub = "A LUA SUMIU" if t < 3.1 else "SÓ ESTRELAS E LANTERNAS"
        if T_BUMP + 0.1 < t < T_BUMP + 1.8:
            hud.tag(d, p["walker"], "AI!", 40, RED, CREAM)
    elif t < T_AX:                                                 # beat 2: the tides
        amp = row["amp"]
        big = t < T_SMALL0
        if T_BIG + 0.6 < t < T_SMALL0:
            lv = row["level"]
            if lv > 0.78:
                hud.tag(d, p["gaugeTop"], "MARÉ ALTA", 34, CREAM, INK, dy=-10)
            elif lv < 0.32:
                hud.tag(d, p["gaugeTop"], "MARÉ BAIXA", 34, CREAM, INK, dy=-10)
        if t >= T_SMALL1:
            text = "VAIVÉM DA MARÉ: ~1/3"
        else:
            text = f"VAIVÉM DA MARÉ: {int(round(100 * amp))}%"
        hud.counter(d, text, fill=GOLD if t >= T_SMALL1 else CREAM)
        sub = "COM A LUA E O SOL" if big and t >= T_REW else ("SÓ COM O SOL" if t >= T_SMALL0 else "SEM A LUA")
    elif t < T_BACK:                                               # beat 3: the axis
        ph, my = row["phase"], row["my"]
        if ph == "A" and t > T_AX + 1.6:
            hud.tag(d, p["gmoon"], "LUA", 32, CREAM, INK, dy=-10)
        if t > T_AX + 1.6:
            hud.tag(d, p["tip"], "EIXO", 32, TEAL, CREAM, dy=-30)
        n = int(my + 1e-6)
        label = "MILHÃO" if n == 1 else "MILHÕES"
        hud.counter(d, f"+{n} {label} DE ANOS", fill=CREAM if ph == "A" else RED, ink=INK if ph == "A" else CREAM)
        sub = "COM A LUA: QUASE FIRME" if ph == "A" else "SEM A LUA: BALANÇA MUITO"
    else:                                                          # the good news
        cm = 4.0 * min(1.0, max(0.0, (t - T_FAR) / 1.8))
        hud.counter(d, f"A LUA SE AFASTA: +{int(cm + 1e-6)} CM", fill=TEAL, ink=CREAM)
        sub = "POR ANO (CERCA DE)"
    if sub:
        hud.outlined(d, hud.W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
