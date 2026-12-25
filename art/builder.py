"""Layers for the home builder: empty homes in two halves, bedding that can be cut at any depth, wheels that turn."""
import numpy as np

from engine import ellipse, ribbon, spline, sstep
from goods import bedding, board, cage, dig, tank_back, tank_front, wheel, wire_back, wire_front
from goods_rest import ASPEN, HAY, HEMP, MIXED
from materials import PAPER, flakes, straws, sunflower, wood

# Outer width and height of each home and how high its floor lies, in cm.
HOMES = {'uthan': (103, 54), 'dalan': (123, 64), 'jali': (102, 52), 'kutir': (80, 40)}
WHEELS = {'chakka-30': (15, 'cork', 'birch'), 'chakka-28': (14, 'wood', 'walnut'), 'chakka-20': (10, 'cork', 'birch'), 'nirob-30': (15, 'plastic', 'birch'), 'nirob-21': (10.5, 'plastic', 'birch')}
BEDS = {'kagoj': PAPER, 'mishal': MIXED, 'shon': HEMP, 'kuchi': ASPEN}
BED = 40          # cm of bedding in the picture; the page shows as much of it as she gets
PLAIN, DUG = 62, 66


def home_box(name):
    w, h = HOMES[name]
    return (-w / 2 - 2, -1.6, w / 2 + 2, h + 3)


def home(cv, name, layer):
    """The page lays the shadow on the ground, so there is none in the layers."""
    w, h = HOMES[name]
    if name in ('uthan', 'dalan'):
        cage(cv, w, h, frame='pine' if name == 'uthan' else 'walnut', seed=0 if name == 'uthan' else 9, base=2.2, layer=layer, shadow=False)
    elif name == 'jali':
        (wire_back if layer == 'back' else wire_front)(cv, inner=True)
    else:
        tank_back(cv, shadow=False) if layer == 'back' else tank_front(cv)


def bed_box(dug):
    return (0, -BED, DUG if dug else PLAIN, 2.4)


def bed(cv, kind, dug):
    """y = 0 is the surface. In the dug one she has made a way down, a bedroom and a pantry."""
    colours, w = BEDS[kind], DUG if dug else PLAIN
    shade = '#a86f3c' if kind == 'kuchi' else '#94703f' if kind == 'shon' else '#b98f86'
    paths = []
    if dug:
        paths = [spline([(6.0, 3), (6.4, -5), (8.4, -11.5), (14.5, -15.6), (22, -16.8), (24.5, -20.6), (33, -22.2), (42.5, -21.2), (45.6, -16.6), (42.0, -11.2), (33.5, -9.4), (25.6, -10.6), (21.4, -11.4), (16.4, -9.6), (13.6, -5.6), (13.2, 3)]),
                 spline([(8.6, -13.2), (7.0, -18), (3.8, -21.6), (5.0, -27.4), (13.0, -28.8), (20.6, -26.6), (20.8, -22.2), (15.4, -19.6), (13.4, -15.4)])]
    bedding(cv, -2, w + 2, 0, -BED - 2, 11 if dug else 5, 2.0, colours, mound=0.7)
    area = np.array([[-1, -BED], [w + 1, -BED], [w + 1, 0.4], [-1, 0.4]])
    if kind == 'shon':
        straws(cv, area, 3.6, 0.36, 2300, 8, 75, 5, HEMP, shadow=0.3)
    if kind == 'mishal':
        straws(cv, area, 6.5, 0.26, 620, 5, 40, 5, HAY, shadow=0.3)
    for k, path in enumerate(paths):
        dig(cv, path, 11 + k, 2.0, colours, area + [[0, 0], [0, 0], [0, 3], [0, 3]], 0)
    if dug:
        for i in range(34):  # the pantry is full
            r = np.random.default_rng(40 + i)
            x = r.uniform(5.6, 18.6)
            sunflower(cv, x, -28.0 + r.uniform(0, 1) * (2.9 - abs(x - 12) * 0.26) + abs(x - 12) * 0.12, 1.4, r.uniform(0, 360), 0.4)
        flakes(cv, ellipse(34, -20.6, 9.4, 1.9), 1.7, 1.3, 9, colours, shade=shade, loose=True)


def divider(cv):
    """The board that keeps the deep side deep."""
    wood(cv, board(-1.0, -BED - 1, 1.0, 1.0, seed=3), 'pine', 90, 4, 0.4)


def wheel_box(name):
    r = WHEELS[name][0]
    return (-r * 1.1, -0.8, r * 1.1, 2 * r + 3.6)


def wheel_layer(cv, name, layer):
    r, kind, body = WHEELS[name]
    wheel(cv, r, 0, 0, kind, layer, body)
