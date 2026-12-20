"""CuboLab: "Onde cabem todos os humanos?" (a packed clay crowd on teal tiles, then a clay globe on the desk).

Facts shown: about 8 bilhões de pessoas. Standing close, about 4 people per m² (like a packed concert), all of them fit
in about 2.000 km²: a square about 45 km on each side (sqrt(2000) = 44,7). Earth's land area is about 149 milhões de km²,
so the square is about 0,0013% of it.
Act 1 (crowd): one tile = 1 m² holds 4 clay figures (in the model 1 m = 1.2 units, the figures are chunky toys).
The crowd fills a 10 m x 10 m square: 400 figures. Act 2 (globe, R = 3 units = 6.371 km): the square is drawn in the
globe's shader, to scale, on a 10 km grid; it grows from 10 m to 44,7 km (people = 4 per m² x side²), then the camera
pulls out to the whole planet, where the square is drawn no smaller than a dot of a few pixels.
    python tools/explainer/humanos.py OUT_DIR [--frames a-b] [--res 720x1280] [--samples 16] [--still N,N] [--labels-only]
"""
from __future__ import annotations

import math
import random
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, str(Path(__file__).resolve().parent))
import kit  # noqa: E402
from mathutils import Matrix, Quaternion  # noqa: E402
from kit import FPS, box, mat  # noqa: E402

bpy = kit.bpy
V = kit.Vector
END = 46.0
N = int(END * FPS)

# ---- timing (keep in step with humanos_overlay.py) ----
T_TILE, T_TILE1 = 2.6, 6.0              # VOCÊ's 1 m² tile lights up
T_GROW = (6.6, 8.8)                     # the two outer rings of tiles start filling (1.8 s each)
T_PULL0, T_PULL1 = 6.2, 11.6            # the camera pulls out over the crowd
T_FULL = 10.75                          # the 10 m x 10 m square is full: its edge lights up
T_CUT = 13.6                            # cut to the globe
T_SQ0, T_SQ1 = 15.4, 25.0               # the square grows from 10 m to 44,7 km
T_Z0, T_Z1 = 29.4, 34.6                 # the camera pulls out to the whole planet
T_CARD = 41.0

# ---- act 1: the crowd ----
X0 = 90.0                               # the crowd model stands far to the right of the globe
U = 1.2                                 # one metre in model units
NT = 10                                 # 10 x 10 tiles
PITCH = U / 2
YOU_TILE, YOU_SUB = (4, 2), (1, 0)      # VOCÊ: tile (i, j) and spot in it (front row of the starting 6 x 6 tiles)

# ---- act 2: the globe ----
R, RKM = 3.0, 6371.0
GZ = R + 0.42
LAT, LON = math.radians(-12.0), math.radians(-50.0)    # where the square is drawn (inland South America)
EL_END = 14.0
LENS = 50.0
SIDE0, SIDE1 = 0.01, math.sqrt(2000.0)  # km


def tile_xy(i, j):
    return X0 + (i - (NT - 1) / 2) * U, (j - (NT - 1) / 2) * U


def _ring(i, j):
    return int(max(abs(i - 4.5), abs(j - 4.5)) - 0.5)    # 0 = the centre 4x4 (first two rings), then 1, 2, 3


def _crowd():
    rng = random.Random(43)
    out = []
    for i in range(NT):
        for j in range(NT):
            r = max(0, _ring(i, j) - 2)
            tx, ty = tile_xy(i, j)
            for a in range(2):
                for b in range(2):
                    x = tx + (a - 0.5) * PITCH + rng.uniform(-0.035, 0.035)
                    y = ty + (b - 0.5) * PITCH + rng.uniform(-0.035, 0.035)
                    you = (i, j) == YOU_TILE and (a, b) == YOU_SUB
                    ang = math.atan2(y, x - X0)
                    out.append(dict(x=x, y=y, ring=r, ang=ang, you=you, face=rng.uniform(-0.16, 0.16),
                                    ph=rng.uniform(0, 6.28), var=rng.randrange(16), size=rng.uniform(0.93, 1.04),
                                    jump=rng.random() < 0.22, jp=rng.uniform(0, 1), tile=(i, j)))
    # pop-in times: the centre 6 x 6 tiles are there from the start; each later ring sweeps round in 1.8 s
    for p in out:
        if p["ring"] == 0:
            p["t"] = -1.0
        else:
            u = ((p["ang"] + math.pi / 2) % (2 * math.pi)) / (2 * math.pi)
            p["t"] = T_GROW[p["ring"] - 1] + 1.8 * u
    return out


CROWD = _crowd()


def crowd_count(t):
    """People standing (VOCÊ included): a figure counts once it has popped in."""
    return sum(1 for p in CROWD if t >= p["t"] + 0.15)


def tile_time(i, j):
    """A tile appears just before the first figure on it."""
    return min(p["t"] for p in CROWD if p["tile"] == (i, j)) - 0.12


# ---- act 2: the side of the square (km) ----
def _side_raw(t):
    x = min(max((t - T_SQ0) / (T_SQ1 - T_SQ0), 0.0), 1.0)
    u = math.sin(x * math.pi / 2)                       # eases into the final size
    return SIDE0 + (SIDE1 - SIDE0) * u ** 3


def _sides():
    raw = [_side_raw(i / FPS) for i in range(N)]
    out = []
    for i in range(N):
        w = [math.log(raw[min(max(j, 0), N - 1)]) for j in range(i - 4, i + 5)]
        out.append(math.exp(sum(w) / len(w)))
    return out


SIDE = _sides()


def people(i):
    t = i / FPS
    if t < T_CUT:
        return crowd_count(t)
    return int(round(4e6 * SIDE[i] ** 2))


# --------------------------------------------------------------------------------------------- the land map
# rough coastlines (lon, lat in degrees); good enough for a clay globe seen whole
LAND = {
    "na": [(-168, 66), (-164, 70), (-156, 71.3), (-141, 69.6), (-130, 70), (-120, 69), (-110, 68), (-100, 68), (-94, 70),
           (-88, 68), (-82, 69), (-80, 63), (-87, 64), (-92, 62), (-94, 59), (-92, 57), (-86, 55.5), (-82, 53),
           (-79, 52), (-78, 56), (-77, 60), (-78, 62.5), (-73, 62), (-70, 60), (-65, 60), (-62, 57), (-58, 54),
           (-56, 52), (-60, 48), (-65, 48.5), (-64, 46), (-61, 45.5), (-66, 44.5), (-70, 43), (-70, 41.6), (-74, 40.5),
           (-76, 38), (-76, 35), (-78, 34), (-81, 31.5), (-80.5, 28), (-80, 25.3), (-81.5, 25.5), (-82.8, 28),
           (-84, 30), (-88, 30.3), (-90, 29.2), (-94, 29.6), (-97, 27.8), (-97.5, 25), (-97.8, 22), (-96.5, 19.5),
           (-94.5, 18.2), (-91, 18.8), (-90.5, 21), (-87, 21.5), (-88, 18), (-88.5, 16), (-86, 15.8), (-83.3, 15),
           (-83.5, 11), (-81.5, 9), (-79.5, 9.5), (-77.5, 8.5), (-78, 7.5), (-80, 7.3), (-82, 8.2), (-85.7, 10),
           (-87.5, 13), (-91.5, 14), (-94.5, 16), (-97, 15.8), (-100, 17), (-105.5, 19.5), (-105.7, 22.5),
           (-109, 25.5), (-112.5, 29.5), (-114.7, 31.6), (-113, 29), (-112, 26.7), (-109.9, 23), (-111, 24.4),
           (-114.2, 28), (-115.5, 30), (-117, 32.5), (-118.5, 34), (-120.6, 34.6), (-122.4, 37.5), (-124, 40.5),
           (-124.5, 43), (-124, 46.3), (-124.7, 48.4), (-123, 49), (-127, 50.5), (-130.5, 54), (-133, 57),
           (-137, 58.5), (-140, 59.8), (-145, 60.3), (-148, 60.6), (-151.5, 59.2), (-154, 57.5), (-158, 56.5),
           (-162, 55), (-163, 55.3), (-158.5, 57.5), (-157, 58.8), (-162, 58.7), (-164.8, 60.5), (-165, 62.5),
           (-164.5, 63.5), (-161, 64.5), (-166, 64.6)],
    "baffin": [(-80, 63.5), (-74, 63), (-65, 62), (-64, 66.5), (-68, 70), (-75, 72.5), (-85, 73), (-90, 71.5),
               (-85, 69.5), (-81, 67)],
    "arctic": [(-95, 74), (-80, 74), (-75, 77), (-78, 80), (-70, 82.5), (-90, 82), (-100, 79), (-110, 77), (-118, 76),
               (-122, 73), (-115, 71), (-105, 72.5)],
    "cuba": [(-85, 21.8), (-81, 23.2), (-77, 22), (-74.2, 20.1), (-77.5, 19.8), (-80, 21.7)],
    "hisp": [(-74.4, 18.5), (-72.7, 19.9), (-69.5, 19.6), (-68.4, 18.5), (-71.5, 17.6)],
    "sa": [(-77.5, 8.5), (-75.5, 10.8), (-72, 12), (-71.5, 10.5), (-68, 10.6), (-64, 10.6), (-61.5, 10.5), (-60, 8.5),
           (-57, 6), (-53, 5.5), (-51, 4), (-50, 1.8), (-48.5, -1), (-44.5, -2.5), (-40, -2.8), (-37, -4.8),
           (-35.2, -5.5), (-35, -9), (-37.2, -11.5), (-39, -13.5), (-39.2, -17.7), (-40.8, -21.8), (-42, -23),
           (-44.5, -23.3), (-47, -24.5), (-48.6, -26.5), (-48.6, -28.5), (-50.5, -31), (-52.5, -33.5), (-54, -34.8),
           (-56.5, -34.8), (-58.4, -34.4), (-57, -36.5), (-57.7, -38.2), (-62, -39), (-62.3, -40.8), (-65, -41),
           (-63.8, -42.5), (-65.3, -44.8), (-67.5, -46.3), (-65.8, -47.8), (-68.3, -50.2), (-69, -52), (-68.5, -54.8),
           (-71.5, -54), (-74.5, -52.5), (-75.5, -48), (-74, -43.5), (-73.6, -40), (-73.3, -37), (-71.6, -32.5),
           (-71.4, -28), (-70.5, -23.5), (-70.3, -18.5), (-72, -17), (-76.2, -14), (-78.5, -10), (-81.2, -6),
           (-80.3, -3.5), (-80.9, -1), (-80, 1), (-78.8, 1.7), (-77.6, 4), (-77.4, 6.6)],
    "greenland": [(-73, 78), (-67, 80.5), (-60, 82), (-40, 83.5), (-25, 83), (-18, 81.5), (-20, 77), (-19, 74),
                  (-22, 70.5), (-26, 68.5), (-33, 68), (-40, 65), (-43, 60), (-48, 61), (-51, 64), (-53, 67), (-54, 70),
                  (-56, 73), (-61, 76), (-68, 76.5)],
    "iceland": [(-24, 65.5), (-22, 66.4), (-16, 66.5), (-13.5, 65.2), (-15, 64.3), (-18.7, 63.4), (-22.5, 63.8)],
    "gb": [(-5.7, 50), (-3, 50.6), (1.4, 51.2), (1.7, 52.7), (0.3, 53.4), (-0.3, 54.5), (-1.6, 55.6), (-2, 57),
           (-1.8, 57.6), (-4, 57.7), (-3, 58.6), (-5, 58.6), (-6.2, 57.4), (-5.6, 56), (-4.8, 54.8), (-3.2, 54.7),
           (-3, 53.4), (-4.7, 52.8), (-5.2, 51.7), (-3.2, 51.4)],
    "ireland": [(-6, 52.2), (-6.2, 53.8), (-5.5, 54.6), (-7.3, 55.3), (-8.5, 54.6), (-10, 53.5), (-9.5, 52),
                (-10.3, 51.6), (-8, 51.6)],
    "eurasia": [(-9, 43), (-9.5, 39), (-8.8, 37), (-6, 36.2), (-5.6, 36), (-2, 36.7), (0, 38.7), (0.3, 40.5), (3.2, 42),
                (3, 43.3), (5, 43.3), (7.5, 43.8), (9, 44.4), (10.5, 43.5), (12.5, 41.5), (15.5, 40), (15.6, 38),
                (16.5, 39), (17.2, 40.4), (18.5, 40.2), (16, 41.4), (14, 42.6), (12.5, 44.6), (12.3, 45.5),
                (13.7, 45.6), (15, 44.5), (18.5, 42.5), (19.4, 41), (20, 39.5), (21.1, 38.3), (22.5, 36.5),
                (23.2, 37.9), (24, 40), (26, 40.9), (26.2, 39.4), (27.3, 37), (29, 36.6), (32, 36.2), (35.8, 36.3),
                (35.6, 34), (34.9, 32), (34.2, 31.3), (34.9, 29.5), (35, 28), (36.6, 25.8), (39, 21.5), (41, 17.5),
                (43, 13.5), (45, 12.8), (48.5, 14), (52, 15.8), (55.5, 17.5), (57.8, 19.5), (59.8, 22.5),
                (58.5, 23.6), (56.4, 24.9), (56, 26.2), (54, 24.2), (51.5, 24.3), (51, 26), (50, 26.5), (48.5, 28.5),
                (48, 30), (50, 30.2), (51.5, 27.9), (54, 26.8), (56.8, 27.1), (58, 25.6), (61.5, 25.2), (66.5, 25.4),
                (67.5, 23.8), (70, 22), (72.6, 21.5), (72.9, 19), (73.5, 16), (74.7, 13), (76.3, 9.5), (77.5, 8),
                (78.2, 8.9), (79.3, 10.3), (80, 13.5), (80.2, 15.8), (82.3, 17), (85, 19.5), (87, 21.5), (89, 21.8),
                (91, 22.6), (92.3, 21), (94.3, 18.5), (94.5, 16), (97.5, 16.6), (98.5, 13), (98.6, 10), (98.3, 8),
                (100.3, 6.4), (101.3, 2.9), (103.4, 1.3), (104.2, 1.5), (103.3, 4.5), (103, 5.8), (101.6, 7),
                (100.3, 8.5), (99.3, 10.5), (100.1, 13.4), (100.9, 12.7), (102.5, 12), (104.2, 10.5), (105, 8.7),
                (106.8, 10.4), (109.1, 11.6), (109.2, 13.5), (108.3, 16), (106.6, 17.8), (106, 20), (108, 21.5),
                (110.3, 21), (110.5, 20.3), (111.5, 21.5), (114, 22.3), (116.5, 23), (118.7, 24.6), (120, 26.6),
                (121.8, 29.7), (121.9, 31.2), (120.8, 32.5), (119.3, 34.5), (120.3, 36.1), (122.5, 37.1), (121, 37.7),
                (118.9, 37.5), (117.8, 38.7), (118.5, 39.2), (121, 40.8), (121.8, 39), (124.2, 39.9), (125.3, 37.8),
                (126.6, 34.5), (129.3, 35.2), (129.5, 37), (128.3, 38.8), (129.8, 40.8), (130.7, 42.3), (133, 42.8),
                (135.5, 43.9), (138.5, 47), (140.4, 50), (141, 52.5), (137.5, 54), (135.3, 54.7), (138, 56.5),
                (142, 59), (146, 59.4), (150.7, 59.6), (155, 59.3), (156.7, 61.5), (160, 61.8), (163, 62),
                (160.5, 59.2), (156, 57.5), (155.8, 54), (156.7, 51), (160, 53), (162.3, 55.5), (163.5, 58), (165, 60),
                (170, 60), (174, 61.8), (179.9, 62.5), (179.9, 69), (170, 70), (161, 69.6), (153, 71), (146, 72.3),
                (140, 72.6), (129, 71.5), (126, 73), (113, 73.6), (109, 76.5), (104, 77.7), (100, 76), (88, 75.5),
                (80, 73.5), (80.5, 72), (78, 72.3), (75, 68.6), (72, 69), (69, 73), (66, 70), (60, 69), (55, 68),
                (48, 67.8), (44, 68.5), (41, 67.2), (40.5, 64.5), (37, 63.8), (34.8, 65.9), (37.5, 66.4), (41, 66.8),
                (40, 68.6), (33, 69.3), (28.5, 70.9), (23, 70.6), (18, 69.6), (14.5, 68), (12, 65.5), (9, 63.5),
                (5, 62), (5.2, 59), (7.3, 58), (9.6, 59), (11, 59), (12, 56.5), (13, 55.4), (14.4, 55.6), (16, 56.5),
                (16.6, 57.8), (18.8, 59.6), (17.2, 61.3), (17.5, 62.5), (21, 64.7), (22.3, 65.8), (25.3, 65), (25, 64),
                (21.5, 62.8), (21.4, 60.7), (23, 60), (26, 60.4), (29, 60.2), (28, 59.5), (23.4, 59.2), (24.3, 57.3),
                (21.3, 57.2), (21, 56), (20, 54.9), (18.5, 54.5), (14, 53.9), (11, 54), (10.8, 53.9), (9.9, 55),
                (10.5, 57.5), (8.6, 57.1), (8.1, 55.5), (8.6, 54), (7, 53.6), (5, 53.2), (4, 51.6), (2.5, 51.1),
                (1.6, 50.2), (0, 49.6), (-1.5, 49.7), (-4.7, 48.5), (-2.4, 47.2), (-1.2, 46), (-1.4, 44.5),
                (-1.8, 43.4)],
    "chukotka": [(-180, 65), (-172, 64.3), (-169.5, 66), (-175, 67.5), (-180, 69)],
    "africa": [(-17, 21), (-16, 24), (-14.5, 26), (-13, 27.7), (-9.8, 29.7), (-9.6, 32.5), (-6.8, 34), (-5.9, 35.8),
               (-2, 35.1), (1, 36.5), (5, 36.8), (9.8, 37.3), (11, 36.9), (10.2, 34.3), (11.2, 33.2), (15.3, 32.3),
               (19, 30.3), (20.1, 31.7), (23, 32.6), (25, 31.6), (29, 30.9), (32.3, 31.3), (34.2, 31.3), (32.6, 29.9),
               (33.6, 27.8), (35.5, 24), (37.3, 21), (38.5, 18), (39.7, 15.4), (43, 12.6), (44, 10.5), (47, 11.2),
               (51.2, 11.8), (51, 10), (49.5, 7), (48, 4.8), (46, 2), (43.6, -0.8), (41.6, -1.8), (40, -3.6),
               (39.2, -6.5), (39.5, -9.5), (40.5, -11), (40.5, -15), (37.5, -17.8), (35.3, -22), (35.5, -24),
               (32.8, -26), (32.5, -28.5), (30.8, -30.8), (28, -33), (25.7, -34), (22.5, -34), (20, -34.8),
               (18.4, -34), (18.2, -32), (17, -29.5), (15.3, -27), (14.5, -22.9), (13.2, -20.5), (11.8, -17),
               (12.2, -14), (13.6, -12), (13.2, -9), (12, -6), (12.2, -5), (9.5, -2.5), (9.3, 0), (9.8, 2.5),
               (9.4, 3.9), (8.7, 4.6), (6, 4.3), (4.5, 6.3), (2, 6.3), (-1, 5.1), (-3, 5), (-4.6, 5.2), (-7.5, 4.4),
               (-9.5, 5.2), (-11.5, 6.9), (-13.2, 8.5), (-15, 11), (-16.8, 12.4), (-17.4, 14.7), (-16.5, 16),
               (-16.2, 19.5)],
    "madagascar": [(49.3, -12), (50.4, -15.5), (49.8, -17.5), (48.8, -20.5), (47.2, -24.8), (45.2, -25.5),
                   (43.6, -23.5), (43.3, -21.8), (44.4, -19.5), (44, -17), (46.3, -15.7), (48, -13.5)],
    "australia": [(113.5, -22), (114, -26.5), (115, -30), (115.4, -33.5), (117.8, -35), (121, -33.8), (124, -33),
                  (126, -32.2), (129, -31.6), (131.5, -31.5), (134, -32.8), (135.7, -34.8), (137.8, -33),
                  (138.1, -34.7), (139.6, -35.8), (141, -38), (144, -38.3), (146.4, -39.1), (148, -37.8),
                  (150, -37.4), (150.8, -34.5), (152.5, -32), (153.6, -28.5), (153, -25.5), (150.8, -22.6),
                  (149, -20.5), (146.3, -18.8), (145.4, -15), (143.6, -14), (142.5, -10.7), (141.6, -12.8),
                  (141.5, -15.4), (140.5, -17.6), (139, -17), (136.5, -15.8), (135.8, -14.5), (136.8, -12.2),
                  (133, -11.2), (131, -12.2), (129.5, -14.9), (127.5, -14), (126, -14.3), (124, -16.3),
                  (122.3, -17.8), (121, -19.6), (117, -20.6)],
    "tasmania": [(144.6, -40.7), (148.3, -40.9), (148, -43.2), (146, -43.6)],
    "nzn": [(172.7, -34.4), (175, -36.8), (178.5, -37.7), (177, -39.6), (175, -41.4), (174.6, -39.8), (173.8, -39.2),
            (174.6, -37)],
    "nzs": [(172.7, -40.5), (174.3, -41.7), (173, -43.8), (171, -44.6), (169, -46.6), (166.5, -46), (168, -44.2),
            (171.4, -41.8)],
    "japan": [(130, 31.5), (131.5, 31.3), (132, 33.8), (134.5, 33.8), (135.7, 33.5), (136.8, 34.5), (139, 34.9),
              (140.7, 35.7), (141, 38.2), (142, 39.5), (141.4, 41.4), (140, 40.5), (139.8, 38.5), (138.5, 37.5),
              (136.8, 37.2), (135.7, 35.5), (133, 35.5), (131, 34.4), (130, 33.8)],
    "hokkaido": [(140, 41.5), (141.7, 42.6), (143.5, 42), (145.5, 43.3), (144.5, 44), (142, 45.4), (141.5, 43.5),
                 (140, 42.5)],
    "sakhalin": [(142, 46), (143.3, 49), (143.2, 51.8), (142.7, 54.3), (141.8, 53), (142, 49)],
    "taiwan": [(120.1, 23), (121, 25.2), (122, 25), (120.9, 22)],
    "srilanka": [(79.8, 9.8), (81.9, 7.6), (81.4, 6.2), (80, 6)],
    "sumatra": [(95.3, 5.6), (97.5, 5.2), (100.4, 2), (104, -1), (106, -3), (105.8, -5.8), (104.5, -5.9), (102.3, -4),
                (100.3, -0.8), (98.7, 1.7)],
    "java": [(105.2, -6.8), (106.5, -6), (108.3, -6.3), (110.5, -6.9), (112.6, -6.9), (114.5, -7.8), (114.4, -8.7),
             (111, -8.2), (108.5, -7.8), (106.4, -7.4)],
    "borneo": [(109, 1.5), (109.6, -1), (110.2, -3), (114.5, -4), (116.5, -3.8), (116.6, -1.5), (117.9, 1), (119, 5),
               (117.3, 6.9), (116, 6.1), (115.4, 4.9), (113, 3.2), (111.5, 2.4), (109.6, 2)],
    "sulawesi": [(119.5, -5.5), (120.5, -5.6), (121, -2.8), (122.8, -4.6), (123.3, -1), (121, -1.2), (120.6, 0.6),
                 (124.8, 1.5), (120, 0.8), (119.3, -0.8)],
    "newguinea": [(131, -1), (134, -0.8), (135, -3.4), (138, -1.6), (141, -2.6), (145.8, -4.9), (147.5, -6.2),
                  (147.2, -7.5), (150.5, -10.5), (147, -10), (144, -7.8), (142.5, -9.3), (141, -9.1), (139, -8.1),
                  (138, -5.3), (135.2, -4.5), (133, -4), (132, -2.8)],
    "luzon": [(120, 18.5), (122.3, 18.5), (122, 16.5), (121.5, 15), (124, 13), (121.8, 13.8), (120.6, 14.2),
              (119.8, 16)],
    "mindanao": [(122, 7), (123.5, 8), (125.4, 9.6), (126.6, 7.3), (125.4, 5.6), (124, 6.3)],
    "svalbard": [(11, 78.5), (17, 80.3), (27, 80), (21, 78), (16, 76.6)],
    "nzemlya": [(52, 71), (56, 74.5), (62, 76.5), (68, 76.8), (60, 74.5), (55, 71.5)],
}
WATER = {
    "black": [(28, 41.5), (29, 41.2), (31.5, 41.2), (35, 42), (38, 40.9), (41.5, 41.5), (41.7, 42.5), (39.5, 44.2),
              (38, 44.6), (37, 45.3), (35, 45), (33.5, 44.5), (32.5, 45.5), (30.8, 46.5), (29.6, 45.3), (28.6, 43.5)],
    "caspian": [(47, 44.5), (49.2, 46.5), (51.3, 47), (53, 45.8), (51, 44.5), (52.7, 42.5), (53, 39.5), (54, 37.3),
                (50.5, 37), (49, 38.5), (49.5, 40.3), (47.5, 42.3)],
}
DRY = [[(-16, 27), (-15, 18), (0, 15.5), (15, 14.5), (30, 16), (37, 19), (33, 28), (30, 30.5), (10, 31.5), (-6, 29)],
       [(36, 28), (39, 21), (45, 16.5), (52, 17), (56, 21), (52, 24), (48, 29), (40, 31)],
       [(117, -21.5), (119, -30), (134, -30.5), (141, -27), (139, -20), (127, -18.5)],
       [(52, 41), (60, 37), (75, 38.5), (95, 40), (110, 42), (106, 45.5), (86, 46.5), (60, 46)],
       [(-117, 35), (-112, 31), (-105, 30), (-103, 35), (-111, 40)], [(15, -20), (13, -26), (20, -28), (24, -22)]]
ICE = ["greenland", "arctic", "svalbard"]


def _map(w=2048, h=1024):
    """Equirectangular colour and height maps (rows top = north), as float arrays."""
    def xy(lon, lat):
        return ((lon + 180.0) / 360.0 * w, (90.0 - lat) / 180.0 * h)
    m = Image.new("L", (w, h), 0)
    dm = ImageDraw.Draw(m)
    for pts in LAND.values():
        dm.polygon([xy(*p) for p in pts], fill=255)
    for pts in WATER.values():
        dm.polygon([xy(*p) for p in pts], fill=0)
    ant = [xy(lon, -70.0 + 2.8 * math.sin(math.radians(lon) * 3 + 1) + 1.4 * math.sin(math.radians(lon) * 7))
           for lon in range(-180, 181, 3)]
    dm.polygon(ant + [xy(180, -90), xy(-180, -90)], fill=255)
    dm.polygon([xy(*p) for p in ((-68, -66), (-60, -63), (-56, -63.3), (-62, -67), (-66, -71), (-70, -71))], fill=255)
    ice = Image.new("L", (w, h), 0)
    di = ImageDraw.Draw(ice)
    for k in ICE:
        di.polygon([xy(*p) for p in LAND[k]], fill=255)
    di.polygon(ant + [xy(180, -90), xy(-180, -90)], fill=255)
    di.polygon([xy(*p) for p in ((-68, -66), (-60, -63), (-56, -63.3), (-62, -67), (-66, -71), (-70, -71))], fill=255)
    dry = Image.new("L", (w, h), 0)
    dd = ImageDraw.Draw(dry)
    for pts in DRY:
        dd.polygon([xy(*p) for p in pts], fill=255)
    land = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6)), np.float32) / 255.0
    land = np.clip((land - 0.5) * 2.2 + 0.5, 0, 1)
    dryf = np.asarray(dry.filter(ImageFilter.GaussianBlur(14)), np.float32) / 255.0
    icef = np.asarray(ice.filter(ImageFilter.GaussianBlur(2.0)), np.float32) / 255.0
    height = np.asarray(m.filter(ImageFilter.GaussianBlur(7)), np.float32) / 255.0
    sea, green, tan, white = (np.array(c, np.float32) for c in
                              ((0.16, 0.33, 0.42), (0.33, 0.47, 0.25), (0.70, 0.56, 0.33), (0.86, 0.85, 0.80)))
    g = green[None, None] * (1 - dryf[..., None]) + tan[None, None] * dryf[..., None]
    g = g * (1 - icef[..., None]) + white[None, None] * icef[..., None]
    col = sea[None, None] * (1 - land[..., None]) + g * land[..., None]
    return col, height


def _image(name, arr):
    h, w = arr.shape[:2]
    img = bpy.data.images.new(name, w, h, alpha=False, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    if arr.ndim == 2:
        arr = np.repeat(arr[..., None], 3, axis=2)
    rgba = np.ones((h, w, 4), np.float32)
    rgba[..., :3] = arr[::-1]                      # Blender rows start at the bottom
    img.pixels.foreach_set(rgba.ravel())
    img.pack()
    return img


def _frame():
    """The square's place on the globe (object space): up L, east E, north Nn."""
    L = V((math.cos(LAT) * math.cos(LON), math.cos(LAT) * math.sin(LON), math.sin(LAT)))
    E = V((-math.sin(LON), math.cos(LON), 0))
    Nn = V((-math.sin(LAT) * math.cos(LON), -math.sin(LAT) * math.sin(LON), math.cos(LAT)))
    return L, E, Nn


LO, EO, NO = _frame()
DCAM = V((0, -math.cos(math.radians(EL_END)), math.sin(math.radians(EL_END))))   # globe centre -> final camera
UPW = V((0, math.sin(math.radians(EL_END)), math.cos(math.radians(EL_END))))       # "north" on screen at the end
EW = UPW.cross(DCAM)
ROT = Matrix((EW, UPW, DCAM)).transposed() @ Matrix((EO, NO, LO))     # object frame -> world frame
GC = V((0, 0, GZ))


def on_globe(du_km, dv_km, r=R):
    """World position of a point du km east and dv km north of the square's centre."""
    p = (LO + EO * (du_km / RKM) + NO * (dv_km / RKM)).normalized() * r
    return GC + ROT @ p


class _NT:
    """A tiny helper to wire shader math."""
    def __init__(self, nt):
        self.nt, self.y = nt, 0

    def _node(self, kind, **kw):
        n = self.nt.nodes.new(kind)
        n.location = (-200, self.y)
        self.y -= 40
        for k, v in kw.items():
            setattr(n, k, v)
        return n

    def _in(self, sock, v):
        if isinstance(v, (int, float)):
            sock.default_value = v
        elif isinstance(v, (tuple, list, V)):
            sock.default_value = tuple(v)
        else:
            self.nt.links.new(v, sock)

    def m(self, op, a, b=0.0, c=None, clamp=False):
        n = self._node("ShaderNodeMath", operation=op, use_clamp=clamp)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        if c is not None:
            self._in(n.inputs[2], c)
        return n.outputs[0]

    def vm(self, op, a, b=(0, 0, 0)):
        n = self._node("ShaderNodeVectorMath", operation=op)
        self._in(n.inputs[0], a)
        self._in(n.inputs[1], b)
        return n.outputs["Value"] if op in ("DOT_PRODUCT", "LENGTH") else n.outputs["Vector"]

    def value(self, name, v):
        n = self._node("ShaderNodeValue")
        n.name = name
        n.outputs[0].default_value = v
        return n.outputs[0]

    def mix(self, fac, a, b):
        n = self._node("ShaderNodeMix", data_type="RGBA")
        self._in(n.inputs["Factor"], fac)
        self._in(n.inputs["A"], a)
        self._in(n.inputs["B"], b)
        return n.outputs["Result"]


def globe_mat(M):
    col, height = _map()
    cimg, himg = _image("landColour", col), _image("landHeight", height)
    m = bpy.data.materials.new("globe")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.82
    h = _NT(nt)
    tc = h._node("ShaderNodeTexCoord")
    n = h.vm("NORMALIZE", tc.outputs["Object"])
    sep = h._node("ShaderNodeSeparateXYZ")
    nt.links.new(n, sep.inputs[0])
    lon = h.m("ARCTAN2", sep.outputs[1], sep.outputs[0])
    lat = h.m("ARCSINE", sep.outputs[2])
    uu = h.m("MULTIPLY_ADD", lon, 1 / (2 * math.pi), 0.5)
    vv = h.m("MULTIPLY_ADD", lat, 1 / math.pi, 0.5)
    cmb = h._node("ShaderNodeCombineXYZ")
    nt.links.new(uu, cmb.inputs[0])
    nt.links.new(vv, cmb.inputs[1])
    texs = []
    for img in (cimg, himg):
        tx = h._node("ShaderNodeTexImage")
        tx.image, tx.interpolation, tx.extension = img, "Linear", "REPEAT"
        nt.links.new(cmb.outputs[0], tx.inputs["Vector"])
        texs.append(tx)
    # clay: soft bumps at two sizes and a little colour variation
    nz = h._node("ShaderNodeTexNoise")
    nz.inputs["Scale"].default_value = 9
    nz.inputs["Detail"].default_value = 4
    nt.links.new(tc.outputs["Object"], nz.inputs["Vector"])
    nf = h._node("ShaderNodeTexNoise")
    nf.inputs["Scale"].default_value = 520
    nf.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nf.inputs["Vector"])
    ramp = h._node("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.84, 0.84, 0.84, 1)
    ramp.color_ramp.elements[1].color = (1.08, 1.08, 1.08, 1)
    nt.links.new(nz.outputs["Fac"], ramp.inputs["Fac"])
    base = h._node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    base.inputs["Factor"].default_value = 1.0
    nt.links.new(texs[0].outputs["Color"], base.inputs["A"])
    nt.links.new(ramp.outputs["Color"], base.inputs["B"])
    hh = h.m("ADD", h.m("MULTIPLY", texs[1].outputs["Color"], 1.0), h.m("MULTIPLY", nz.outputs["Fac"], 0.35))
    hh = h.m("ADD", hh, h.m("MULTIPLY", nf.outputs["Fac"], h.value("fine", 0.0)))
    bump = h._node("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.5
    bump.inputs["Distance"].default_value = 0.02
    nt.links.new(hh, bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    # the square and its 10 km grid, in km around the square's centre
    u = h.m("MULTIPLY", h.vm("DOT_PRODUCT", n, EO), RKM)
    v = h.m("MULTIPLY", h.vm("DOT_PRODUCT", n, NO), RKM)
    front = h.m("GREATER_THAN", h.vm("DOT_PRODUCT", n, LO), 0.9)
    a = h.m("MAXIMUM", h.m("ABSOLUTE", u), h.m("ABSOLUTE", v))
    half, aa = h.value("half", 0.005), h.value("aa", 0.2)
    sq = h.m("MULTIPLY", h.m("MULTIPLY_ADD", h.m("DIVIDE", h.m("SUBTRACT", half, a), aa), 1.0, 0.5, clamp=True), front)
    rim = h.m("MULTIPLY_ADD", h.m("DIVIDE", h.m("SUBTRACT", a, h.m("SUBTRACT", half, h.m("MULTIPLY", aa, 1.6))), aa),
              1.0, 0.0, clamp=True)
    rim = h.m("MULTIPLY", rim, sq)

    def line(x):
        d = h.m("MULTIPLY", h.m("ABSOLUTE", h.m("SUBTRACT", h.m("FRACT", h.m("MULTIPLY_ADD", x, 0.1, 0.5)), 0.5)), 10.0)
        return h.m("MULTIPLY_ADD", h.m("DIVIDE", h.m("SUBTRACT", h.m("MULTIPLY", aa, 0.75), d), aa), 1.0, 0.5, clamp=True)
    rr = h.m("SQRT", h.m("ADD", h.m("MULTIPLY", u, u), h.m("MULTIPLY", v, v)))
    fade = h.m("MULTIPLY_ADD", rr, -1 / 30.0, 95 / 30.0, clamp=True)
    grid = h.m("MULTIPLY", h.m("MULTIPLY", h.m("MAXIMUM", line(u), line(v)), fade),
               h.m("MULTIPLY", front, h.value("grid", 0.0)))
    nc = h._node("ShaderNodeTexNoise")
    nc.inputs["Scale"].default_value = 140
    nc.inputs["Detail"].default_value = 3
    nt.links.new(tc.outputs["Object"], nc.inputs["Vector"])
    r2 = h._node("ShaderNodeValToRGB")
    r2.color_ramp.elements[0].color = (0.90, 0.90, 0.86, 1)
    r2.color_ramp.elements[1].color = (1.06, 1.05, 1.0, 1)
    nt.links.new(nc.outputs["Fac"], r2.inputs["Fac"])
    b2 = h._node("ShaderNodeMix", data_type="RGBA", blend_type="MULTIPLY")
    b2.inputs["Factor"].default_value = 1.0
    nt.links.new(base.outputs["Result"], b2.inputs["A"])
    nt.links.new(r2.outputs["Color"], b2.inputs["B"])
    land = h.mix(h.m("MULTIPLY", grid, 0.45), b2.outputs["Result"], (0.93, 0.88, 0.76, 1))
    teal = h.mix(rim, (*kit.sf.S["accent"], 1), (0.02, 0.36, 0.34, 1))
    out = h.mix(sq, land, teal)
    nt.links.new(out, b.inputs["Base Color"])
    nt.links.new(teal, b.inputs["Emission Color"])
    nt.links.new(h.m("MULTIPLY", sq, h.value("glow", 0.6)), b.inputs["Emission Strength"])
    return m


# --------------------------------------------------------------------------------------------- building
def _bake(a):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(a.evaluated_get(dg))
    a.modifiers.clear()
    old, a.data = a.data, me
    bpy.data.meshes.remove(old)
    a.hide_render = True
    a.hide_viewport = True
    a.location = (0, 0, -30)
    return me


def _join(parts, bevel=0.03):
    a = parts[0]
    with bpy.context.temp_override(active_object=a, selected_editable_objects=parts, selected_objects=parts):
        bpy.ops.object.join()
    a.data.transform(Matrix.Translation(a.location))
    a.location = (0, 0, 0)
    for poly in a.data.polygons:
        poly.use_smooth = True
    m = a.modifiers.new("bevel", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = bevel, 2, "ANGLE", math.radians(50)
    a.modifiers.new("wn", "WEIGHTED_NORMAL").keep_sharp = True
    return _bake(a)


def figure(body, skin, hair, pants, eye, up=False):
    ax, az, ah = (0.27, 0.80, 0.36) if up else (0.235, 0.47, 0.34)
    parts = [
        box("legL", (-0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("legR", (0.085, 0, 0.15), (0.14, 0.17, 0.30), pants, 0),
        box("torso", (0, 0, 0.48), (0.36, 0.22, 0.38), body, 0),
        box("head", (0, 0, 0.86), (0.44, 0.40, 0.38), skin, 0),
        box("hair", (0, 0.02, 1.06), (0.46, 0.43, 0.11), hair, 0),
        box("eyeL", (-0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("eyeR", (0.10, -0.202, 0.87), (0.075, 0.03, 0.12), eye, 0),
        box("armL", (-ax, 0, az), (0.10, 0.14, ah), body, 0),
        box("armR", (ax, 0, az), (0.10, 0.14, ah), body, 0),
    ]
    return _join(parts)


def inst(name, me, loc=(0, 0, 0)):
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    return o


def _light(name, energy, size, col):
    d = bpy.data.lights.new(name, "AREA")
    d.energy, d.size, d.color = energy, size, col
    o = bpy.data.objects.new(name, d)
    bpy.context.scene.collection.objects.link(o)
    return o


def build():
    rng = random.Random(43)
    sc, M = kit.start("B")
    box("backwall", (40, 11.0, 12), (220, 0.4, 44), mat("backwall", (0.27, 0.35, 0.36)), 0.0)
    # ---- act 1: the crowd model on its own base
    side = NT * U
    box("cBase", (X0, 0, -0.36), (side + 1.5, side + 1.5, 0.5), M["baseA"], 0.08)
    box("cRim", (X0, 0, -0.07), (side + 1.3, side + 1.3, 0.12), M["baseB"], 0.04)
    box("cTop", (X0, 0, 0.0), (side + 1.18, side + 1.18, 0.06), M["floor"][0], 0.02)
    tA = mat("tileA", (0.10, 0.52, 0.50))
    tB = mat("tileB", (0.07, 0.44, 0.43))
    tmesh = [_bake(box("tile", (0, 0, 0), (U - 0.05, U - 0.05, 0.07), m, 0.025)) for m in (tA, tB)]
    tiles = {}
    for i in range(NT):
        for j in range(NT):
            tiles[(i, j)] = inst("tile", tmesh[(i + j) % 2], (*tile_xy(i, j), 0.035))
    # VOCÊ's tile: four glowing edges (1 m x 1 m)
    tx, ty = tile_xy(*YOU_TILE)
    edges = [box("edge", (dx, dy, 0.085), (sx, sy, 0.035), M["accent_glow"], 0.012)
             for dx, dy, sx, sy in ((0, -U / 2, U + 0.04, 0.045), (0, U / 2, U + 0.04, 0.045),
                                    (-U / 2, 0, 0.045, U + 0.04), (U / 2, 0, 0.045, U + 0.04))]
    edge_g = kit.group("edges", edges, (tx, ty, 0))
    S2 = side + 0.16
    frame = [box("frame", (dx, dy, 0.09), (sx, sy, 0.05), M["accent_glow"], 0.02)
             for dx, dy, sx, sy in ((0, -S2 / 2, S2 + 0.08, 0.08), (0, S2 / 2, S2 + 0.08, 0.08),
                                    (-S2 / 2, 0, 0.08, S2 + 0.08), (S2 / 2, 0, 0.08, S2 + 0.08))]
    frame_g = kit.group("frame", frame, (X0, 0, 0))
    # the crowd: 16 clay variants (arms down / arms up), instanced
    eye = mat("eyeI", (0.02, 0.02, 0.025), 0.3, clay=0)
    shirts = [M["shirt"][k] for k in range(7)] + [mat("shirtX", (0.62, 0.52, 0.36)), mat("shirtY", (0.30, 0.36, 0.30))]
    var = []
    for k in range(16):
        body, skin = shirts[(k * 5) % len(shirts)], M["skin"][(k * 3) % 5]
        hair, pants = M["hair"][(k * 7) % 4], M["pants"][k % 3]
        var.append((figure(body, skin, hair, pants, eye), figure(body, skin, hair, pants, eye, up=True)))
    crowd = []
    for p in CROWD:
        crowd.append(None if p["you"] else inst("fig", var[p["var"]][0]))
    you = kit.person(M, rng, you=True)
    # ---- act 2: the globe on its stand
    kit.cyl("gFoot", (0, 0, 0.1), 1.9, 0.2, M["baseA"], 64)
    kit.cyl("gCup", (0, 0, 0.38), 1.1, 0.4, M["baseB"], 64)
    gm = globe_mat(M)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=192, ring_count=96, radius=R, location=GC)
    globe = bpy.context.object
    globe.name = "globe"
    for poly in globe.data.polygons:
        poly.use_smooth = True
    globe.data.materials.append(gm)
    globe.rotation_euler = ROT.to_euler()
    M["_cam"].data.clip_start, M["_cam"].data.clip_end = 0.002, 400.0
    # lights: one set per act
    key = M["_key"]
    fill = _light("fill", 400, 8.0, (1.0, 0.9, 0.8))
    return sc, dict(M=M, tiles=tiles, edges=edge_g, frame=frame_g, crowd=crowd, var=var, you=you, globe=globe, gmat=gm,
                    key=key, fill=fill)


# ---------------------------------------------------------------------------------------------- posing
def _aim_light(o, loc, tgt):
    o.location = loc
    o.rotation_euler = (V(tgt) - V(loc)).to_track_quat("-Z", "Y").to_euler()


def _cam1(t):
    """Act 1: close on VOCÊ, then up and out over the whole crowd. Returns (target, frame width, elevation)."""
    yx, yy = CROWD_YOU
    tgt, wd, el = V((yx + 0.1, yy + 1.3, 1.3)), 4.6, 24.0
    for k, (g, w, e) in ((kit.ramp(t, 0.0, T_PULL0), (V((yx + 0.05, yy + 1.2, 1.2)), 4.2, 25.0)),
                         (kit.ramp(t, T_PULL0, T_PULL1), (V((X0, -0.2, 0.5)), 17.5, 47.0)),
                         (kit.ramp(t, T_PULL1, T_CUT + 0.6), (V((X0, -0.1, 0.5)), 16.8, 49.0))):
        tgt, wd, el = tgt.lerp(g, k), wd * (w / wd) ** k, kit.lerp(el, e, k)
    return tgt, wd, el


CROWD_YOU = next((p["x"], p["y"]) for p in CROWD if p["you"])


def _dist2(t):
    """Act 2: camera distance (log-eased), from a ~130 km wide view to the whole globe."""
    d_close = 0.062 * LENS / 20.25            # frame width 0.062 units = about 130 km
    d_close *= 1 + 0.25 * kit.ramp(t, T_CUT, T_SQ1 + 1.0)
    d_far = 8.6 * LENS / 20.25 + R            # the whole globe, with room around it
    k = kit.ramp(t, T_Z0, T_Z1)
    k = k * k * (3 - 2 * k) * 0.5 + k * 0.5
    return math.exp(kit.lerp(math.log(d_close), math.log(d_far), k)), d_close, d_far, k


def pose(sc, O, i):
    t = i / FPS
    M, cam = O["M"], O["M"]["_cam"]
    act1 = t < T_CUT
    # ---- act 1: crowd
    for (ij, o) in O["tiles"].items():
        tt = tile_time(*ij)
        s = 1.0 if tt < 0 else kit.pop(t, tt, 0.3)
        o.scale = (s, s, 1.0 if s > 0 else 0.0)
    ek = kit.pop(t, T_TILE, 0.35) * (1 - kit.ramp(t, T_TILE1, T_TILE1 + 0.4))
    O["edges"].scale = (ek, ek, 1.0 if ek > 0 else 0.0)
    fk = kit.pop(t, T_FULL, 0.4) if act1 else 0.0
    O["frame"].scale = (fk, fk, 1.0 if fk > 0 else 0.0)
    for p, o in zip(CROWD, O["crowd"]):
        if o is None:
            continue
        s = 1.0 if p["t"] < 0 else kit.pop(t, p["t"], 0.32)
        if s <= 0 or not act1:
            o.scale = (0, 0, 0)
            continue
        hop, up = 0.0, False
        if p["jump"]:                                        # concert: some jump with their arms up now and then
            c = (t * 0.55 + p["jp"]) % 1.0
            if c < 0.28:
                up = True
                hop = 0.13 * math.sin(math.pi * c / 0.28)
        o.data = O["var"][p["var"]][1 if up else 0]
        o.location = (p["x"], p["y"], 0.07 + hop + 0.008 * math.sin(t * 2.2 + p["ph"]))
        o.rotation_euler = (0, 0, p["face"] + 0.07 * math.sin(t * 0.9 + p["ph"]))
        k = s * p["size"]
        o.scale = (k, k, k)
    you = O["you"]
    yx, yy = CROWD_YOU
    if act1:
        yaw = 0.5 * math.sin(kit.ramp(t, 0.3, 2.2) * math.pi * 2) * (1 - kit.ramp(t, 2.0, 2.4))
        hopy = 0.10 * abs(math.sin((t - T_TILE) * 7.0)) * (kit.ramp(t, T_TILE, T_TILE + 0.1) *
                                                           (1 - kit.ramp(t, T_TILE + 0.85, T_TILE + 0.95)))
        kit.pose_person(you, (yx, yy, 0.07 + hopy), (math.sin(yaw), -math.cos(yaw)), False, t, 1.0,
                        arms_up=T_TILE + 0.05 < t < T_TILE + 0.95)
    else:
        kit.pose_person(you, (yx, yy, 0.07), (0, -1), False, t, 0.0)
    # ---- act 2: the globe's square
    side = SIDE[i]
    dist, d_close, d_far, kz = _dist2(t)
    px_km = dist * 20.25 / LENS / 720.0 * RKM / R            # one pixel (at 720 wide) in km on the globe
    nodes = O["gmat"].node_tree.nodes
    nodes["half"].outputs[0].default_value = max(side / 2, 3.2 * px_km * kit.ramp(kz, 0.5, 1.0))
    nodes["aa"].outputs[0].default_value = max(px_km * 1.2, 0.002)
    nodes["grid"].outputs[0].default_value = 0.0 if act1 else 1.0 - kit.ramp(t, T_Z0 + 0.3, T_Z0 + 2.0)
    nodes["fine"].outputs[0].default_value = 0.05 * (1 - kz)
    nodes["glow"].outputs[0].default_value = 0.3 + 1.9 * kit.ramp(kz, 0.4, 1.0)
    # ---- camera and lights
    key, fill = O["key"], O["fill"]
    if act1:
        tgt, wd, el = _cam1(t)
        dcam = 16.0
        kit.aim(M, tgt, az=-90, el=el, dist=dcam, lens=20.25 * dcam / wd, focus=tuple(V((yx, yy, 0.6)).lerp(tgt, kit.ramp(t, T_PULL0, T_PULL1))))
        cam.data.dof.aperture_fstop = kit.lerp(0.9, 2.2, kit.ramp(t, T_PULL0, T_PULL1))
        _aim_light(key, (X0 - 8, -12, 15), (X0, -1.0, 0.3))
        key.data.energy, key.data.size = 1900, 8.0
        _aim_light(fill, (X0 + 9, -11, 7), (X0 + 1, -2, 0.3))
    else:
        L = on_globe(0, 0)
        # direction: from a tilted view of the ground (camera to the south, 38 degrees off the vertical) to the front
        nw, upw = (ROT @ LO).normalized(), (ROT @ NO).normalized()
        d0 = (nw * math.cos(math.radians(38)) - upw * math.sin(math.radians(38))).normalized()
        q = d0.rotation_difference(DCAM)
        dirc = V(d0)
        dirc.rotate(Quaternion().slerp(q, kz))
        f = (dist - d_close) / (d_far - d_close)
        tgt = L.lerp(GC, max(0.0, min(1.0, f)))
        cam.location = tgt + dirc * dist
        cam.rotation_euler = (tgt - cam.location).to_track_quat("-Z", "Y").to_euler()
        cam.data.lens = LENS
        cam.data.dof.focus_distance = (L - cam.location).length if kz < 0.5 else (GC + DCAM * R * 0.6 - cam.location).length
        cam.data.dof.aperture_fstop = 2.2 * 16.0 / dist
        _aim_light(key, (-9, -12, 15), (0, 0, GZ))
        key.data.energy, key.data.size = 2300, 8.0
        _aim_light(fill, (9, -11, 6), (0, 0, GZ))
    # ---- for the overlay
    hs = side / 2
    tx, ty = tile_xy(*YOU_TILE)
    pts = {"you": (yx, yy, 1.9), "tl": (tx - U / 2, ty - U / 2, 0.08), "tr": (tx + U / 2, ty - U / 2, 0.08),
           "tbr": (tx + U / 2, ty + U / 2, 0.08),
           "cfl": (X0 - NT * U / 2, -NT * U / 2, 0.08), "cfr": (X0 + NT * U / 2, -NT * U / 2, 0.08),
           "cbr": (X0 + NT * U / 2, NT * U / 2, 0.08), "ctop": (X0, NT * U / 2, 1.2)}
    if not act1:
        pts.update({"c": on_globe(0, 0), "sfl": on_globe(-hs, -hs), "sfr": on_globe(hs, -hs), "sbr": on_globe(hs, hs),
                    "sbl": on_globe(-hs, hs), "g10a": on_globe(-40, -55), "g10b": on_globe(-30, -55),
                    "gtop": GC + V((0, 0, R))})
    return {"pts": pts, "people": people(i), "side": round(side, 5), "kz": round(kz, 4)}


if __name__ == "__main__":
    kit.run(build, pose, N)
