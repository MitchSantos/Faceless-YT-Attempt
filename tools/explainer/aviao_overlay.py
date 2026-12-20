"""HUD for aviao.py: title, captions, labels, the counters (weight, race clock, lift, glide distance), sound, card.

  python tools/explainer/aviao_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav] [--only j,j]
"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL, W  # noqa: E402

# ---- keep in step with aviao.py ----
END = 46.0
T_CUT1, T_RACE0 = 3.4, 5.4
T_TILT0, T_TILT1 = 13.6, 15.4
T_DOWN, T_UP, T_PRESS = 17.2, 19.0, 22.4
T_CUT2, T_SLOW0, T_SLOW1, T_SINK0, T_FLAP0, T_FLAP1 = 26.4, 28.0, 29.0, 28.6, 30.4, 31.4
T_OFF, T_GLIDE0, T_ANS, T_CARD = 34.2, 34.6, 39.6, 41.0
T_TOP, T_BOT = 8.33, 10.66                    # the race beads reach the back edge (printed by aviao.py)
WEIGHT = 70
AIR = (120, 150, 176)
LOWP, HIGHP = (52, 104, 200), (214, 80, 50)

CAPS = [
    (-1.0, "70 TONELADAS NO AR. QUEM SEGURA?", GOLD, INK),
    (T_CUT1 + 0.1, "O MITO: O AR DE CIMA “TEM QUE”…"),
    (T_RACE0, "…CHEGAR JUNTO COM O AR DE BAIXO"),
    (T_TOP, "O DE CIMA CHEGOU. E O DE BAIXO?", CREAM, INK),
    (T_BOT, "FALSO: O DE CIMA CHEGA BEM ANTES", RED, CREAM),
    (T_TILT0, "A ASA VAI INCLINADA: ÂNGULO DE ATAQUE"),
    (15.6, "E É CURVA. AS DUAS COISAS JUNTAS…"),
    (T_DOWN, "…JOGAM MUITO AR PRA BAIXO", AIR, CREAM),
    (T_UP, "E O AR EMPURRA A ASA PRA CIMA", TEAL, CREAM),
    (20.8, "AÇÃO E REAÇÃO"),
    (T_PRESS, "EM CIMA DA ASA: MENOS PRESSÃO", LOWP, CREAM),
    (23.4, "EMBAIXO: MAIS PRESSÃO", HIGHP, CREAM),
    (24.6, "MESMA FORÇA, 2 JEITOS DE EXPLICAR"),
    (T_CUT2 + 0.1, "MAIS RÁPIDO = MAIS AR PRA BAIXO"),
    (T_SLOW0, "DEVAGAR DEMAIS? A ASA NÃO DÁ CONTA", RED, CREAM),
    (29.5, "E O AVIÃO COMEÇA A DESCER", RED, CREAM),
    (T_FLAP0, "NO POUSO, ELE ABRE OS FLAPS", TEAL, CREAM),
    (31.8, "MAIS CURVA: EMPURRA AR MESMO DEVAGAR"),
    (T_OFF, "E SE TODOS OS MOTORES PARAREM?", RED, CREAM),
    (35.8, "A 10 KM DE ALTURA, ELE PLANA"),
    (37.6, "UNS 15 M PRA FRENTE A CADA 1 M"),
    (T_ANS, "O MOTOR EMPURRA. QUEM SEGURA É A ASA", TEAL, CREAM),
]
CUES = [(0.1, "sparkle.wav", 0.5), (1.4, "slide-down.wav", 0.4), (T_CUT1, "zip-up.wav", 0.5),
        (T_RACE0, "boing.wav", 0.45), (T_TOP, "ding.wav", 0.55), (T_BOT, "puff.wav", 0.5), (T_BOT + 0.1, "squeak.wav", 0.4),
        (T_TILT0, "slide-down.wav", 0.4), (15.6, "squeak.wav", 0.3), (T_DOWN, "zip-up.wav", 0.5),
        (T_UP, "power-up.wav", 0.55), (20.8, "boing.wav", 0.4), (T_PRESS, "puff.wav", 0.4), (23.2, "puff.wav", 0.4),
        (24.6, "ding.wav", 0.5), (T_CUT2, "zip-up.wav", 0.5), (T_SLOW0, "slide-down.wav", 0.5),
        (29.5, "squeak.wav", 0.4), (T_FLAP0, "zip-up.wav", 0.5), (T_FLAP1, "ding.wav", 0.55),
        (T_OFF, "puff.wav", 0.6), (T_OFF + 0.2, "slide-down.wav", 0.4), (35.8, "boing.wav", 0.35), (37.6, "ding.wav", 0.5),
        (T_ANS - 0.2, "power-up.wav", 0.6), (T_ANS, "sparkle.wav", 0.5), (T_CARD, "sparkle.wav", 0.5)]
# (from, to, point, label, fill, ink, dy, size)
TAGS = [(-1.0, T_CUT1, "you", "VOCÊ", TEAL, CREAM, -20, 36),
        (1.8, T_CUT1, "pweight", "70 T", (110, 66, 44), CREAM, 0, 36),
        (T_RACE0 - 1.0, 12.8, "start", "LARGADA", CREAM, INK, -10, 30),
        (T_RACE0 - 1.0, 12.8, "te", "CHEGADA", CREAM, INK, -10, 30),
        (T_RACE0 - 0.3, 12.8, "raceTop", "CIMA", RED, CREAM, -40, 30),
        (T_RACE0 - 0.3, 12.8, "raceBot", "BAIXO", GOLD, INK, 44, 30),
        (T_DOWN + 0.3, T_CUT2, "downTip", "AR PRA BAIXO", AIR, CREAM, 40, 32),
        (T_UP + 0.3, T_CUT2, "upTip", "ASA PRA CIMA", TEAL, CREAM, -24, 32),
        (T_PRESS + 0.3, T_CUT2, "minus", "MENOS PRESSÃO", LOWP, CREAM, -10, 30),
        (T_PRESS + 1.1, T_CUT2, "plus", "MAIS PRESSÃO", HIGHP, CREAM, 10, 30),
        (T_CUT2 + 0.8, T_FLAP1 + 0.4, "pweight", "PESO 70 T", (110, 66, 44), CREAM, 0, 30),
        (T_FLAP0 + 0.4, T_OFF - 0.6, "flap", "FLAPS", TEAL, CREAM, 30, 32),
        (T_OFF + 0.3, T_ANS - 0.3, "engine", "MOTORES DESLIGADOS", RED, CREAM, 40, 28)]


def fade(t, t0, t1, d=0.2):
    return int(255 * max(0.0, min(1.0, hud.ease((t - t0) / d) * hud.ease((t1 - t) / d))))


def glide_diagram(d, t):
    """15 forward : 1 down, drawn to scale."""
    a = fade(t, 37.6, T_CARD - 0.1, 0.3)
    if a <= 0:
        return
    k = hud.ease((t - 37.7) / 1.2)
    x0, y0, L = 150, 470, 780
    d.rounded_rectangle((x0 - 40, y0 - 52, x0 + L + 40, y0 + 112), 26, fill=CREAM + (int(a * 0.92),))
    x1 = x0 + L * k
    y1 = y0 + (L / 15.0) * k
    d.line((x0, y0, x0 + L, y0), fill=(190, 172, 146, a), width=4)
    d.line((x0, y0, x1, y1), fill=TEAL + (a,), width=10)
    d.ellipse((x1 - 12, y1 - 12, x1 + 12, y1 + 12), fill=TEAL + (a,))
    if k > 0.98:
        d.line((x0 + L, y0, x0 + L, y0 + L / 15.0), fill=RED + (a,), width=6)
        d.text((x0 + L - 14, y0 + L / 30.0), "1", font=hud.F(30), fill=RED + (a,), anchor="rm")
    d.text((x0 + L / 2, y0 + 72), "15 PRA FRENTE : 1 PRA BAIXO", font=hud.F(32), fill=INK + (a,), anchor="mm")


def draw(d, t, row, L):
    hud.title(d, ("POR QUE O AVIÃO", "NÃO CAI?"), size=80, y=120)
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]
    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "A ASA EMPURRA AR PRA BAIXO", "inclinada e curva, ela joga muito ar pra baixo"),
                                (GOLD, "O AR EMPURRA A ASA PRA CIMA", "ação e reação: menos pressão em cima, mais embaixo"),
                                (RED, "SEM MOTOR: PLANA +100 KM", "de 10 km de altura: uns 15 m pra frente a cada 1 m")],
                 "PRÓXIMO: QUANTO LIXO VOCÊ PRODUZ NA VIDA?", y0=1240)
        return
    for (t0, t1, key, label, fill, ink, dy, size) in TAGS:
        if t0 <= t < t1:
            hud.tag(d, p[key], label, size, fill, ink, dy=dy, a=fade(t, t0, t1))
    glide_diagram(d, t)
    sub = None
    if t < T_CUT1:
        hud.counter(d, f"PESO: {WEIGHT} TONELADAS", fill=GOLD)
        sub = "E NADA SEGURANDO POR BAIXO"
    elif t < T_RACE0 - 0.3:
        hud.counter(d, "QUEM CHEGA PRIMEIRO?")
        sub = "O AR DE CIMA OU O DE BAIXO?"
    elif t < T_TILT0:
        ct, cb = row["clock_top"], row["clock_bot"]
        hud.counter(d, f"CIMA: {hud.num(ct, 1)} s  ·  BAIXO: {hud.num(cb, 1)} s", size=54,
                    fill=RED if t >= T_BOT else CREAM, ink=CREAM if t >= T_BOT else INK)
        sub = "TEMPO ATÉ O FIM DA ASA (NA MAQUETE)"
    elif t < T_DOWN:
        hud.counter(d, f"INCLINAÇÃO DA ASA: {hud.num(row['aoa'], 1)}°")
        sub = "ÂNGULO DE ATAQUE (NA MAQUETE)"
    elif t < T_CUT2:
        n = round(WEIGHT * hud.ease((t - T_DOWN) / (T_UP + 0.6 - T_DOWN)))
        hud.counter(d, f"A ASA SEGURA: {n} T", fill=TEAL if n == WEIGHT else CREAM, ink=CREAM if n == WEIGHT else INK)
        sub = f"PESO DO AVIÃO: {WEIGHT} T"
    elif t < T_OFF:
        lf = row["lift"]
        n = round(WEIGHT * lf)
        ok = n >= WEIGHT
        sp = round(100 - 20 * hud.ease(max(0.0, min(1.0, (t - T_SLOW0) / (T_SLOW1 - T_SLOW0)))))
        hud.counter(d, f"A ASA SEGURA: {n} DE {WEIGHT} T", fill=TEAL if ok else RED, ink=CREAM, size=58)
        sub = f"VELOCIDADE: {sp}%" + ("  ·  FLAPS ABERTOS" if t >= T_FLAP1 else "")
    else:
        km = row["km"]
        hud.counter(d, "PLANANDO: +100 KM" if km >= 99.9 else f"PLANANDO: {int(km)} KM",
                    fill=TEAL if km >= 99.9 else CREAM, ink=CREAM if km >= 99.9 else INK)
        sub = "SEM NENHUM MOTOR, A PARTIR DE 10 KM"
    if sub:
        hud.outlined(d, W // 2, 1736, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
