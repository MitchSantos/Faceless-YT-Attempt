"""Captions, counters and sound for bilhao.py.   python tools/explainer/bilhao_overlay.py FRAMES_DIR OUT.mp4 [MUSIC.wav]"""
from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hud  # noqa: E402
from hud import CREAM, GOLD, INK, RED, TEAL  # noqa: E402

# keep in step with bilhao.py
END, T_GROW0, T_GROW1, T_MAQ, T_PILE0, T_PILE1 = 45.5, 4.4, 11.2, 12.6, 14.8, 18.6
T_WALK0, T_SEC0, T_SEC1, T_SEC2, T_SEC3, T_LINE = 20.3, 22.0, 24.0, 25.2, 29.2, 30.3
T_M0, T_M1, T_BACK0, T_BACK1, T_CARD = 31.4, 32.6, 33.4, 38.2, 40.4
T_PASS = 17.6        # the pile passes 828 m
T_PYR = 34.9        # the subject passes the pyramids
YEAR = 31557600.0    # seconds in a year (365.25 days)
CAPS = [
    (0.3, "R$ 1 MILHÃO: UMA PILHA ATÉ A CINTURA", CREAM, INK),
    (2.3, "E 1 BILHÃO? PARECE VIZINHO. NÃO É.", RED, CREAM),
    (4.5, "1 BILHÃO = MIL PILHAS DESSAS", CREAM, INK),
    (8.2, "CONTINUA SUBINDO…", CREAM, INK),
    (11.2, "ISSO É 1 BILHÃO. EM NOTAS DE R$ 100.", TEAL, CREAM),
    (12.9, "O PRÉDIO MAIS ALTO DO MUNDO: 828 M", CREAM, INK),
    (14.8, "E 1 BILHÃO NUMA PILHA SÓ?", CREAM, INK),
    (T_PASS, "PASSOU DO PRÉDIO…", RED, CREAM),
    (T_PILE1, "1 KM DE NOTAS DE R$ 100!", TEAL, CREAM),
    (20.6, "AGORA EM TEMPO:", CREAM, INK),
    (T_SEC0, "1 MILHÃO DE SEGUNDOS…", CREAM, INK),
    (T_SEC1, "1 MILHÃO DE SEGUNDOS = 11,6 DIAS", CREAM, INK),
    (T_SEC2, "1 BILHÃO DE SEGUNDOS…", CREAM, INK),
    (T_SEC3, "1 BILHÃO DE SEGUNDOS = 31,7 ANOS!", RED, CREAM),
    (T_LINE + 0.3, "GUARDANDO R$ 5.000 POR MÊS:", CREAM, INK),
    (T_M1, "1 MILHÃO LEVA UNS 17 ANOS", CREAM, INK),
    (T_BACK0, "1 BILHÃO? VOLTE NO TEMPO…", CREAM, INK),
    (T_PYR, "TERIA QUE COMEÇAR ANTES DAS PIRÂMIDES", RED, CREAM),
    (T_BACK1, "16.667 ANOS GUARDANDO. SEM GASTAR.", TEAL, CREAM),
]
CUES = [(0.25, "sparkle.wav", 0.5), (2.25, "boing.wav", 0.5), (T_GROW0, "zip-up.wav", 0.5), (4.7, "puff.wav", 0.35),
        (5.3, "puff.wav", 0.35), (6.8, "puff.wav", 0.4), (8.2, "zip-up.wav", 0.5), (T_GROW1, "power-up.wav", 0.6),
        (11.3, "boing.wav", 0.4), (T_MAQ, "puff.wav", 0.45), (T_PILE0, "zip-up.wav", 0.55), (T_PASS, "ding.wav", 0.6),
        (T_PILE1, "sparkle.wav", 0.55), (17.7, "boing.wav", 0.4), (T_WALK0 + 0.5, "puff.wav", 0.4),
        (T_SEC0, "squeak.wav", 0.35), (T_SEC1, "ding.wav", 0.55), (T_SEC2, "zip-up.wav", 0.5),
        (T_SEC3, "power-up.wav", 0.6), (T_LINE + 0.2, "slide-down.wav", 0.45), (T_LINE + 0.6, "puff.wav", 0.35),
        (T_M1, "ding.wav", 0.5), (T_BACK0, "squeak.wav", 0.35), (T_PYR, "ding.wav", 0.6), (T_BACK1, "power-up.wav", 0.6),
        (T_BACK1 + 0.25, "boing.wav", 0.4), (T_CARD, "sparkle.wav", 0.5)]


def reais(v):
    return f"R$ {hud.num(v)}"


def draw(d, t, row, L):
    hud.title(d, ("QUANTO É 1 BILHÃO?", "(É MUITO MAIS DO QUE PARECE)"))
    hud.caption(d, t, CAPS, until=T_CARD)
    p = row["pts"]

    def fade(t0, t1, k=0.25):
        return int(255 * hud.ease((t - t0) / k) * hud.ease((t1 - t) / k)) if t0 < t < t1 else 0

    for name, text, t0, t1, fill, ink, size in (
            ("stack", "R$ 1 MILHÃO", 0.0, 4.9, GOLD, INK, 40),
            ("block", "R$ 1 BILHÃO", T_GROW1, 12.5, GOLD, INK, 40),
            ("tower", "828 M", 13.0, 20.4, CREAM, INK, 34),
            ("pile", "1 KM", T_PILE1, 20.4, GOLD, INK, 38),
            ("plinth", "MAQUETE EM ESCALA", 13.2, 20.4, INK, CREAM, 28),
            ("today", "HOJE", T_LINE + 0.5, T_CARD + 9, CREAM, INK, 32),
            ("peg", "1 MILHÃO: 17 ANOS", T_M1, T_BACK0 + 0.9, GOLD, INK, 32),
            ("pyr", "PIRÂMIDES: HÁ 4.500 ANOS", T_PYR - 0.9, T_CARD + 9, CREAM, INK, 30),
            ("flag", "HÁ 16.667 ANOS", T_BACK1 - 0.4, T_CARD + 9, GOLD, INK, 30)):
        a = fade(t0, t1)
        if name == "today":      # steps aside while the subject walks past the sign
            a = int(a * min(1.0, max(0.0, (abs(p["you"][0] - p["today"][0]) - 0.11) / 0.06)))
        if a and p[name][1] > 0.235:
            hud.tag(d, p[name], text, size, fill, ink, a=a)
    if (t < 4.6 or 11.3 < t < 12.2 or 19.0 < t < 20.3 or T_LINE + 1.5 < t < T_BACK0) and p["you"][1] > 0.26:
        hud.tag(d, p["you"], "VOCÊ", 36)

    if t >= T_CARD:
        hud.card(d, t, T_CARD, [(TEAL, "1 KM DE NOTAS DE R$ 100", "R$ 1 bilhão numa pilha só (1 milhão: 1 metro)"),
                                (RED, "31,7 ANOS", "é 1 bilhão de segundos (1 milhão: 11,6 dias)"),
                                (GOLD, "16.667 ANOS", "guardando R$ 5.000 por mês (1 milhão: uns 17 anos)")],
                 "PRÓXIMO: QUANTAS DOBRAS PRO PAPEL CHEGAR NA LUA?", y0=1240)
        return
    sub_y = 1736
    if t < T_GROW0:
        hud.counter(d, reais(1_000_000))
        sub = "10.000 NOTAS DE R$ 100  ·  1 METRO"
    elif t < T_MAQ + 0.3:
        n = row["n"]
        done = n >= 1000
        hud.counter(d, reais(n * 1_000_000), fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        sub = f"{hud.num(n)} PILHAS DE 1 MILHÃO" if n > 1 else "1 PILHA DE 1 MILHÃO"
    elif t < T_WALK0 + 0.3:
        m = row["pile_m"]
        done, over = m >= 999.95, m >= 828
        hud.counter(d, "PILHA: 1 KM" if done else f"PILHA: {hud.num(int(m))} M",
                    fill=TEAL if done else (RED if over else CREAM), ink=CREAM if over else INK)
        sub = "R$ 1 BILHÃO EM NOTAS DE R$ 100" if t >= T_PILE0 else "PRÉDIO MAIS ALTO DO MUNDO: 828 M"
    elif t < T_LINE:
        s = row["secs"]
        big = t >= T_SEC2
        done = s >= 1e9 - 0.5
        hud.counter(d, f"{hud.num(s)} SEGUNDOS", fill=RED if done else CREAM, ink=CREAM if done else INK)
        sub = f"= {hud.num(s / YEAR, 1)} ANOS" if big else f"= {hud.num(s / 86400.0, 1)} DIAS"
    else:
        months = row["months"]
        years = months / 12.0
        done = months >= 199999.5
        txt = f"{hud.num(years, 1)} ANOS" if months <= 200.5 else f"{hud.num(round(years))} ANOS"
        hud.counter(d, txt, fill=TEAL if done else CREAM, ink=CREAM if done else INK)
        sub = f"JUNTOU {reais(round(months * 5000, -3))}"
    hud.outlined(d, hud.W // 2, sub_y, sub, 40, (255, 240, 220))


if __name__ == "__main__":
    hud.run(draw, CUES, END)
