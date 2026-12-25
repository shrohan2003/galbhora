"""Paints every room of the burrow as laid down in src/data/burrow.json, each with a few things of its own."""
import json
from pathlib import Path

import numpy as np
from scipy import ndimage as nd

from engine import Canvas, capsule, ellipse, mix, move, rect, rgb, ribbon, spline, sstep
from materials import PAPER, PLUM, WOODS, flakes, line, plain, shine, straws, sunflower, wire, wood, words
from scene import (MODES, ammonite, button, cave, coin, lantern, marble, pebble, physalis, room, root, shard, tunnel, worm)

LAYOUT = json.loads((Path(__file__).resolve().parent.parent / 'src/data/burrow.json').read_text())
SIDE, UNDER, OVER = 1.5, 1.6, 1.6   # space round a room for its rim and its glow
HAY = ('#b9b25a', '#d6c873', '#9aa04a', '#e6d98c', '#c3a84e')


# the shelves in the room of the five hamsters: middle, upper edge, width
SHELVES = {'phone': [(0, 20.4, 31.6), (0, 6.7, 34.2)], 'wide': [(0, 6.7, 101)]}


def dim(m, colour, k=0.0):
    """Things far from the lamp are a little darker at night."""
    return mix(colour, m['wall'][1], k if m['glow'] else k * 0.25)


def marks(cv, x, y, m, count=12, s=1.0):
    """She counts her rounds: four strokes and one across."""
    items = []
    r = np.random.default_rng(count)
    for i in range(count):
        g, k = divmod(i, 5)
        px = x + (g * 2.55 + min(k, 3) * 0.42) * s
        q = np.array([[px, y + 0.75 * s], [px + r.normal(0, 0.06), y - 0.75 * s]]) if k < 4 else np.array([[px - 1.5 * s, y - 0.45 * s], [px + 0.25 * s, y + 0.5 * s]])
        items += [(ribbon(q + [0.05, -0.05], 0.20 * s, (0.4, 0.3)), m['wall'][-1], 0.35), (ribbon(q, 0.17 * s, (0.4, 0.3)), m['wall'][1], 0.72)]
    col, a = cv.strokes(items)
    cv.over(a, col)


def hoard(cv, x, y, w, h, m, seed=0, size=0.92):
    """A heap of sunflower seeds."""
    r = np.random.default_rng(seed)
    heap = spline([(x - w / 2, y), (x - w * 0.34, y + h * 0.45), (x - w * 0.08, y + h), (x + w * 0.20, y + h * 0.72), (x + w / 2, y), (x, y - 0.25)])
    k = cv.window(heap, margin=0.8)
    k.lay(k.mask(heap), dim(m, '#2b1d20', 0.1))
    spots = []
    for i in range(int(w * h * 7)):
        px, py = x + r.uniform(-w / 2, w / 2), y + r.uniform(-0.2, h)
        if py - y < h * (1 - (abs(px - x) / (w / 2)) ** 1.25) + 0.1:
            spots.append((py, px))
    for py, px in sorted(spots, reverse=True):
        sunflower(cv, px, py, size * r.uniform(0.85, 1.1), r.uniform(0, 360), 0.4)


def scatter(cv, spots, size=0.92, seed=1):
    r = np.random.default_rng(seed)
    for x, y in spots:
        sunflower(cv, x, y, size, r.uniform(60, 120) * (1 if r.random() < 0.5 else -1), 0.45)


def picture(cv, x, y, s, m):
    """A small painting of a sunflower, pinned to the wall."""
    turn = -4
    P = lambda p: move(p, x, y, turn, s)
    paper = P(rect(-1.5, -1.8, 1.5, 1.8))
    plain(cv, paper, [dim(m, c, 0.12) for c in ('#c9a98f', '#f3dcc0', '#fff3dd')], 0.2 * s, shadow=0.5, drop=(0.08 * s, -0.16 * s, 0.12 * s), at=(0.34, 0.5))
    line(cv, P([(0.05, -0.1), (0.0, -0.9), (0.1, -1.5)]), 0.16 * s, dim(m, '#5f8a4b', 0.1), taper=(1, 1))
    for q in (-1, 1):
        plain(cv, P(spline([(0.04, -0.95), (q * 0.5, -0.55), (q * 0.95, -0.72, 1), (q * 0.5, -1.05)])), [dim(m, c, 0.1) for c in ('#4c7a3c', '#7fae58')], 0.2 * s, shadow=0, at=(0.5,))
    for i in range(15):
        petal = move(spline([(0.30, 0.10), (0.62, 0.16), (0.98, 0, 1), (0.62, -0.16), (0.30, -0.10)]), 0, 0.42, i * 24)
        plain(cv, P(petal), [dim(m, c, 0.08) for c in ('#d98a1e', '#f7b92c', '#ffd95a')], 0.12 * s, shadow=0.15, at=(0.36, 0.60))
    plain(cv, P(ellipse(0, 0.42, 0.42)), [dim(m, c, 0.08) for c in ('#3a2020', '#5f3526', '#8a5232')], 0.3 * s, shadow=0.2)
    plain(cv, P(ellipse(0.02, 1.62, 0.13)), ['#8f3f56', '#e57b8d', '#ffc2bf'], 0.1 * s, shadow=0.5)


def nest(cv, x, y, w, h, m, seed=3):
    """A bed of paper flakes and hay."""
    heap = spline([(x - w / 2, y), (x - w * 0.46, y + h * 0.55), (x - w * 0.26, y + h * 0.95), (x + w * 0.05, y + h * 0.82), (x + w * 0.30, y + h), (x + w * 0.47, y + h * 0.5), (x + w / 2, y), (x, y - 0.3)])
    k = cv.window(heap, margin=2.5)
    k.shadow(k.mask(heap), 0.3, -0.3, 0.5, 0.45, ground=True)
    flakes(cv, heap, 1.5, 1.15, seed, [dim(m, c, 0.12) for c in PAPER], shade='#a87468', loose=True)
    straws(cv, move(heap, 0, 0.1, 0, (0.94, 0.8), about=(x, y + h / 2)), 3.4, 0.13, int(w * 4), 10, 55, seed, [dim(m, c, 0.1) for c in HAY])
    gy = k.grid()[1]
    k.multiply(k.mask(heap) * sstep(y + h * 0.7, y - 0.2, gy), '#b07a72', 0.45)


def shelf(cv, x0, x1, y, m, seed=0):
    """A root that grows along the wall. Things can lie on it."""
    root(cv, [(x0, y + 0.25), ((x0 * 2 + x1) / 3, y), ((x0 + 2 * x1) / 3, y + 0.15), (x1, y - 0.35)], 0.72, m, seed, 3, 1)


def hanging(cv, shelves, roof, m):
    """Boards on ropes. Hamsters stand on them, and their names on the front are real text on the page."""
    for i, (x, y, w) in enumerate(shelves):
        for q in (-1, 1):
            rx = x + q * (w / 2 - 1.1)
            up = roof if i == 0 else shelves[i - 1][1] - 2.4
            line(cv, [(rx, y - 0.4), (rx + 0.05 * q, (y + up) / 2), (rx, up)], 0.26, dim(m, '#8a6a4a', 0.1), taper=(1, 1), lay=True)
            line(cv, [(rx - 0.05, y - 0.4), (rx, (y + up) / 2), (rx - 0.05, up)], 0.08, dim(m, '#d9b98a', 0.1), 0.8, taper=(1, 1))
        n = int(w / 9)
        wave = lambda px, k: 0.06 * np.sin(px * 0.31 + k) + 0.04 * np.sin(px * 0.9 + 2 * k)
        across = np.linspace(-w / 2, w / 2, n + 2)
        board = spline([(x + px, y + wave(px, i)) for px in across] + [(x + w / 2 + 0.12, y - 1.3)] + [(x + px, y - 2.65 + wave(px, i + 2)) for px in across[::-1]] + [(x - w / 2 - 0.10, y - 1.2)], tension=0.35)
        wood(cv, board, 'walnut', 0, 11 + i, 0.32, shadow=0.55, drop=(0.2, -0.55, 0.6), rings=0.6, light=-0.16)
        for q in (-1, 1):
            knot = ellipse(x + q * (w / 2 - 1.1), y - 1.35, 0.42, 0.36)
            plain(cv, knot, [dim(m, c, 0.08) for c in ('#6a4a30', '#a5835c', '#d9b98a')], 0.2, shadow=0.5)


def spade(cv, x, y, s, m, turn=0):
    P = lambda p: move(p, x, y, turn, s)
    wood(cv, P(capsule((0, 1.6), (0, 6.4), 0.17, 0.15)), 'birch', 90 + turn, 3, 0.15 * s, shadow=0.45)
    grip = [spline([(-0.72, 7.25), (0.72, 7.25), (0.55, 6.7), (0.18, 6.2), (-0.18, 6.2), (-0.55, 6.7)]), spline([(-0.42, 7.0), (0.42, 7.0), (0.2, 6.62), (-0.2, 6.62)])]
    wood(cv, [P(g) for g in grip], 'birch', turn, 4, 0.12 * s, even=True, shadow=0.45)
    blade = P(spline([(-0.78, 2.1), (0.78, 2.1), (0.74, 0.7), (0.0, -0.45, 1), (-0.74, 0.7)], tension=0.6))
    plain(cv, blade, [dim(m, c, 0.1) for c in ('#4f5a68', '#7f929e', '#b4c4c8', '#e8f0ee')], 0.35 * s, at=(0.36, 0.52, 0.76), shadow=0.45)
    plain(cv, P(capsule((0, 1.2), (0, 2.5), 0.26, 0.20)), [dim(m, c, 0.1) for c in ('#4f5a68', '#7f929e', '#c9d6d8')], 0.2 * s, shadow=0.3)


def washing(cv, x0, x1, y, m):
    """A line with three cloths, held by tiny pegs."""
    xs = np.linspace(x0, x1, 24)
    sag = lambda px: y - 1.1 * (1 - ((px - (x0 + x1) / 2) / ((x1 - x0) / 2)) ** 2)
    line(cv, [(px, sag(px)) for px in xs], 0.10, dim(m, '#6a4030', 0), taper=(1, 1))
    for i, (c, w, h) in enumerate([('#e57b8d', 2.5, 2.7), ('#f7c23c', 2.0, 2.2), ('#7fb9c4', 2.6, 2.8)]):
        cx = x0 + (x1 - x0) * (0.20 + 0.30 * i)
        a, b = sag(cx - w / 2), sag(cx + w / 2)
        cloth = spline([(cx - w / 2, a, 1), (cx, sag(cx) - 0.12), (cx + w / 2, b, 1), (cx + w * 0.52, b - h * 0.5), (cx + w * 0.44, b - h, 1), (cx + w * 0.15, b - h - 0.12), (cx - w * 0.12, a - h + 0.10), (cx - w * 0.47, a - h - 0.05, 1), (cx - w * 0.49, a - h * 0.5)])
        k, cm = plain(cv, cloth, [dim(m, mix(c, '#4a1f33', t), 0.08) for t in (0.5, 0.18, 0.0)] + [dim(m, mix(c, '#fff2d8', 0.45), 0.05)], 0.5, at=(0.34, 0.50, 0.80), shadow=0.45, drop=(0.15, -0.25, 0.2))
        for f in (-0.22, 0.12, 0.34):
            fold = ribbon(np.array([[cx + f * w, sag(cx) - 0.35], [cx + f * w * 1.05, sag(cx) - h * 0.9]]), 0.20, (0.2, 1))
            k.multiply(k.soft(k.mask(fold), 0.10) * cm, '#a85a68', 0.4)
        for q in (-0.36, 0.36):
            wood(cv, rect(cx + q * w - 0.12, sag(cx + q * w) - 0.42, cx + q * w + 0.12, sag(cx + q * w) + 0.22, 0.05), 'birch', 90, i, 0.08, shadow=0.4)


def hammer(cv, x, y, s, m):
    """A claw hammer that somebody has put down on a board: the head stands on its face, the end of the handle touches the wood. (x, y) is the foot of the head."""
    P = lambda *pts: [(x + q[0] * s, y + q[1] * s, *q[2:]) for q in pts]
    end, middle, neck = P((-5.3, 0.27), (-3.2, 0.60), (0.1, 1.12))
    steel = [dim(m, c, 0.05) for c in ('#4c5767', '#8b9dab', '#cbd8de', '#f7fbf8')]
    wood(cv, capsule(end, neck, 0.25 * s, 0.17 * s), 'birch', 9, 2, 0.16 * s, shadow=0.55, drop=(0.05 * s, -0.22 * s, 0.22 * s))
    plain(cv, capsule(end, middle, 0.29 * s, 0.25 * s), [dim(m, c, 0.04) for c in ('#8f3f56', '#e57b8d', '#ffc2bf')], 0.22 * s, shadow=0.3)
    # the claw goes up and away from the handle, the face stands on the board
    head = spline(P((-0.36, 0.52, 1), (-0.34, 1.30), (-0.30, 1.62), (-0.02, 2.02), (0.52, 2.32), (1.18, 2.42, 1), (0.86, 2.02), (0.50, 1.62), (0.42, 1.25), (0.38, 0.52, 1)), tension=0.6)
    plain(cv, head, steel, 0.30 * s, at=(0.34, 0.50, 0.76), shadow=0.45)
    line(cv, P((0.10, 1.72), (0.52, 2.06), (1.02, 2.33)), 0.07 * s, steel[0], 0.75, taper=(0.2, 1))
    plain(cv, spline(P((-0.46, 0.0, 1), (0.48, 0.0, 1), (0.48, 0.40), (0.34, 0.60, 1), (-0.32, 0.60, 1), (-0.46, 0.40)), tension=0.6), steel, 0.24 * s, at=(0.34, 0.50, 0.76), shadow=0.35)
    shine(cv, P((-0.20, 0.72), (-0.18, 1.30), (0.02, 1.72)), 0.10 * s, 0.75, clip=head)


def workshop(cv, w, floor, m, plan=True):
    """The room that is not ready yet: boards, a frame without glass, a hammer and the plan on the wall."""
    y = floor * 0.55
    L = w / 2
    # the frame she is building: two posts, a base, one board still leaning
    fx, fw, fh = -0.06 * w, w * 0.50, w * 0.215
    for px in (fx - fw / 2 + 0.45, fx + fw / 2 - 0.45):
        wood(cv, rect(px - 0.45, y + 0.6, px + 0.45, y + fh), 'pine', 90, int(abs(px) * 3), 0.2, shadow=0.4)
    wood(cv, rect(fx - fw / 2, y, fx + fw / 2, y + 1.05), 'pine', 0, 5, 0.22, shadow=0.45, drop=(0.1, -0.2, 0.3))
    wood(cv, move(rect(-fw * 0.36, -0.36, fw * 0.36, 0.36), fx - fw * 0.10, y + fh * 0.98, 3.5), 'pine', 3.5, 8, 0.2, shadow=0.45)
    for px in (fx - fw / 2 + 0.3, fx - fw / 2 + 0.62):
        plain(cv, ellipse(px, y + 0.52, 0.10), ['#4a3a44', '#8d7f88', '#e8e0e0'], 0.08, shadow=0.3)
    # boards against the wall
    for k, (dx, a, h) in enumerate([(0.6, 9, 0.225), (1.5, 6, 0.25), (2.5, 11, 0.20)]):
        wood(cv, move(rect(-0.42, 0, 0.42, w * h), fx + fw / 2 + 2.6 + dx, y + 0.1, -a), ('birch', 'pine', 'walnut')[k], 90 - a, k + 2, 0.18, shadow=0.45, drop=(0.2, -0.2, 0.3))
    hammer(cv, fx + 0.02 * w, y + 1.02, w / 37, m)
    if plan:
        px, py, s = fx + 0.055 * w, y + fh + 0.098 * w, w / 40
        sheet = move(rect(-4.1, -2.3, 4.1, 2.3), px, py, -2.5, s)
        k, pm = plain(cv, sheet, [dim(m, c, 0.06) for c in ('#2f6278', '#3f7d95', '#4f93a8')], 0.3, shadow=0.5, at=(0.3, 0.44), drop=(0.1, -0.2, 0.2))
        ink = '#dff2f0'
        Q = lambda p: move(np.array(p, float), px, py, -2.5, s)
        for a, b in [((-3.2, -1.2), (3.2, -1.2)), ((-3.2, 1.35), (3.2, 1.35)), ((-3.2, -1.2), (-3.2, 1.35)), ((3.2, -1.2), (3.2, 1.35)), ((-3.2, -0.55), (0.3, -0.40)), ((0.3, -0.40), (0.3, 0.15)), ((0.3, 0.15), (3.2, 0.2)), ((-3.2, -1.72), (3.2, -1.72)), ((-3.2, -1.9), (-3.2, -1.55)), ((3.2, -1.9), (3.2, -1.55))]:
            k.over(k.mask(ribbon(Q([a, b]), 0.09 * s, (1, 1))), ink, 0.9)
        ring = Q(ellipse(-1.75, 0.38, 0.86))
        k.over(k.mask(ribbon(np.vstack([ring, ring[:1]]), 0.09 * s)), ink, 0.9)
        for q in (-3.8, 3.8):
            plain(cv, Q(ellipse(q, 2.02, 0.17)), ['#8f3f56', '#e57b8d', '#ffc2bf'], 0.1, shadow=0.5)


def chips(cv, x0, x1, y0, y1, m, n=26, seed=0):
    r = np.random.default_rng(seed)
    items = []
    for i in range(n):
        x, y, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(0.18, 0.42)
        p = move(np.array([[-1, -0.2], [0.8, -0.35], [1, 0.1], [-0.7, 0.3]]), x, y, r.uniform(0, 180), s)
        items += [(p + [0.05, -0.08], PLUM, 0.4), (p, dim(m, ('#f1c88f', '#fee4b4', '#dba066')[i % 3], 0.06), 1.0)]
    col, a = cv.strokes(items)
    cv.over(a, col)


def furnish(cv, name, r, m, inside):
    """What stands and hangs in a room besides the products."""
    w, h, fl = r['w'], r['h'], r['floor']
    L = w / 2
    before, solid = cv.col.copy(), cv.a.copy()
    if name == 'front':
        k = w / 36.4
        picture(cv, 0.352 * w, 0.575 * h, 1.12 * k, m)
        nest(cv, -0.5, fl * 0.52, w * 0.80, h * 0.155, m)
        scatter(cv, [(-14.0 * k, 1.5), (-12.6 * k, 2.4), (-15 * k, 2.7), (12.8 * k, 1.4), (14.4 * k, 2.3), (11.3 * k, 2.2)], 1.05 * k)
    elif name == 'run':
        marks(cv, -0.40 * w, h * 0.625, m, 13, 0.85 if w > 35.8 else 0.72)
    elif name == 'sleep':
        nest(cv, 0.02 * w, fl * 0.42, w * 0.86, h * 0.07, m, 6)
    elif name == 'dig':
        spade(cv, 0.175 * w if w > 30 else 0.16 * w, fl * 0.5, 1.12 if w > 30 else 0.92, m, -7)
        r_ = np.random.default_rng(4)
        for i in range(9):
            pebble(cv, r_.uniform(-L * 0.85, L * 0.85), r_.uniform(0.3, fl * 0.6), r_.uniform(0.12, 0.28), m, r_)
    elif name == 'eat':
        hoard(cv, L * 0.70, fl * 0.50, w * 0.26, h * 0.125, m, 3, 0.78 if w > 30 else 0.62)
        scatter(cv, [(-L * 0.55, 0.9), (L * 0.36, 0.8), (L * 0.05, 0.6)], 0.78 if w > 30 else 0.62)
    elif name == 'chew':
        chips(cv, -L * 0.85, L * 0.85, 0.35, fl * 0.85, m, 40, 3)
        gnawed(cv, L * 0.52, h * 0.60, w * 0.30, m)
    elif name == 'care':
        washing(cv, *((0.09 * w, 0.43 * w) if r['title'] == 'left' else (-0.44 * w, -0.10 * w)), h * 0.85, m)
    elif name == 'build':
        workshop(cv, w, fl, m)
        chips(cv, -L * 0.85, L * 0.75, 0.35, fl * 0.7, m, 34, 5)
    elif name == 'nowhere':
        rubble(cv, w, h, fl, m)
    elif name == 'row':
        layout = 'phone' if w < 60 else 'wide'
        hanging(cv, SHELVES[layout], h, m)
        spread = [-0.93, -0.88, 0.90, 0.95] if layout == 'phone' else [-0.95, -0.92, -0.62, 0.70, 0.93]
        scatter(cv, [(L * q, fl * (0.30 + 0.18 * (i % 2))) for i, q in enumerate(spread)], 1.05, 7)
    elif name == 'stage':
        scatter(cv, [(-L * 0.90, fl * 0.30), (-L * 0.84, fl * 0.52), (L * 0.88, fl * 0.34)], 1.05, 2)
    # nothing reaches through the wall
    cv.col[...] = cv.col * inside[..., None] + before * (1 - inside[..., None])
    cv.a[...] = cv.a * inside + solid * (1 - inside)


def rubble(cv, w, h, fl, m):
    """The roof came down here: no way through."""
    r = np.random.default_rng(9)
    L = w / 2
    heap = spline([(L * 0.02, fl * 0.35), (L * 0.20, h * 0.20), (L * 0.42, h * 0.46), (L * 0.66, h * 0.74), (L * 1.05, h * 0.95), (L * 1.05, 0.1), (L * 0.5, fl * 0.15)])
    k = cv.window(heap, margin=1.5)
    q = k.mask(heap, rough=0.16, seed=4)
    k.shadow(q, -0.5, -0.1, 0.7, 0.5)
    e = m['earth']
    k.lay(q, k.tones(k.dome(q, 4.5) * 0.9 + 0.03 * k.slow(0.5, 3), [mix(e[0], PLUM, 0.2), e[1], mix(e[2], e[3], 0.5), mix(e[3], m['rim_light'], 0.45)], at=(0.36, 0.50, 0.70), grain=0.10))
    spots = []
    for i in range(90):
        x, y = r.uniform(0.02, 1.0) * L, r.uniform(0.02, 0.92) * h
        if y < h * (0.05 + 0.95 * (x / L) ** 1.15) - 0.3:
            spots.append((y, x, r.uniform(0.35, 1.0) if i % 6 else r.uniform(1.1, 1.8)))
    for y, x, s in sorted(spots, reverse=True):
        pebble(cv, x, y, s, m, r)
    for x, y, s in [(-1.5, 1.6, 0.5), (0.6, 0.9, 0.8), (-3.4, 0.8, 0.35), (2.6, 1.9, 0.6)]:
        pebble(cv, x, y, s, m, r)
    spade(cv, -0.10 * w, fl * 0.42, 1.25, m, 14)


def gnawed(cv, x, y, w, m):
    """A root across the wall that somebody has worked on."""
    root(cv, [(x - w / 2, y + 0.8), (x - w * 0.15, y + 0.2), (x + w * 0.18, y + 0.35), (x + w * 0.62, y - 0.6)], 1.15, m, 5, 2, 1)
    for i, (dx, dy) in enumerate([(-0.10, 0.52), (-0.02, 0.50), (0.06, 0.56)]):
        bite = ellipse(x + dx * w, y + dy + 0.38, 0.62, 0.52)
        k = cv.window(bite, margin=0.3)
        k.over(k.mask(bite), m['wall'][3] if m['glow'] else m['wall'][3], 0.0)
        rim = ribbon(ellipse(x + dx * w, y + dy + 0.40, 0.62, 0.52, 0, 200, 340, 20), 0.30, (0.3, 0.3))
        k.over(k.mask(rim), dim(m, '#ffe2b0', 0.05), 0.95)


def box_of(layout, name):
    """The space of a room with its rim. On a phone every picture is as wide as the screen."""
    r = LAYOUT[layout][name]
    half = 19.5 if layout == 'phone' else r['w'] / 2 + SIDE
    return (-half, -UNDER, half, r['h'] + OVER)


def paint_room(layout, name, mode, px=20, ss=1.0):
    m, r = MODES[mode], LAYOUT[layout][name]
    w, h = r['w'], r['h']
    box = box_of(layout, name)
    cv = Canvas(box, px, ss=ss)
    path = cave(w, h, r['seed'])
    # keep the walls inside the picture
    path[:, 0] = np.clip(path[:, 0], -w / 2 - 0.1, w / 2 + 0.1)
    path[:, 1] *= min(1, (h + OVER - 0.9) / path[:, 1].max())
    inside = room(cv, path, r['lamp'], m, reach=r['reach'], floor=r['floor'], seed=r['seed'], kind=r['kind'], lamp_size=r['lampSize'], scratches=int(w * h / 42))
    furnish(cv, name, r, m, inside)
    return cv, box


# ================================================================ small pieces

def hole(cv, m, lit=False, seed=1):
    """A round window in the earth. Its sill is y = 0. About 11 wide and 8 high."""
    path = spline([(-4.9, 0.55), (-5.35, 2.6), (-4.75, 5.2), (-2.6, 7.15), (0.1, 7.7), (2.8, 7.05), (4.85, 5.0), (5.3, 2.5), (4.85, 0.5), (2.6, 0.02), (0, -0.05), (-2.7, 0.05)])
    k = cv.mask(path, rough=0.08, seed=seed)
    edge = sstep(0.12, 0.55, cv.soft(cv.mask(ribbon(np.vstack([path, path[:1]]), 1.15), rough=0.12, seed=seed + 1), 0.10))
    gx, gy = cv.grid()
    if lit and m['glow']:
        cv.lay(np.clip(cv.soft(k, 1.0) * (1 - k) * 1.6, 0, 1), m['spill'], 0.42)
    e = 0.50 - 0.045 * (gy - 3.5) + 0.05 * cv.slow(0.5, seed)
    cv.lay(edge, cv.tones(e, [mix(m['rim'], PLUM, 0.45), m['rim'], mix(m['rim'], m['rim_light'], 0.45 if lit else 0.25), m['rim_light'] if lit else mix(m['rim'], m['rim_light'], 0.5)], at=(0.30, 0.48, 0.66), grain=0.10))
    d = np.sqrt((gx / 5.6) ** 2 + ((gy - 3.4) / 4.4) ** 2)
    if lit:
        v = 1.05 - 0.62 * d
    elif m['glow']:
        v = 0.36 - 0.24 * d
    else:
        v = 0.50 - 0.34 * d
    cv.lay(k, cv.tones(v + 0.02 * cv.slow(0.5, seed + 3), m['wall'], at=m['steps'], grain=0.035, soft=0.05))
    depth = nd.distance_transform_edt(k > 0.5) / cv.s
    cv.multiply((1 - sstep(0, 1.0, depth)) * k * sstep(-0.5, 3.0, gy), m['wall'][0], 0.6)
    cv.multiply((1 - sstep(0, 0.25, depth)) * k, m['wall'][0], 0.5)


def empty_nest(cv, m):
    """Nobody yet: a made bed, and one seed laid ready."""
    heap = spline([(-4.4, -0.35), (-4.2, 1.2), (-2.9, 2.3), (-1.2, 1.75), (0, 1.55), (1.2, 1.75), (2.9, 2.35), (4.2, 1.2), (4.4, -0.35), (0, -0.7)])
    k = cv.window(heap, margin=1.5)
    k.lay(k.mask(heap, rough=0.1), dim(m, '#7f6f34', 0.2))
    straws(cv, heap, 3.4, 0.15, 260, 6, 26, 4, [dim(m, c, 0.05) for c in HAY], bend=30)
    flakes(cv, spline([(-2.7, 1.5), (0, 0.9), (2.7, 1.5), (1.6, 2.15), (0, 1.75), (-1.6, 2.15)]), 0.95, 1.1, 3, [dim(m, c, 0.08) for c in PAPER], shade='#a87468', loose=True)
    sunflower(cv, 0.15, 2.35, 1.5, 78, 0.5)


def signboard(cv, w, h, kind='walnut', ropes=True, seed=3):
    """A board on two strings. The words on it are real text on the page."""
    b = spline([(-w / 2 + 0.1, 0.06), (-w * 0.2, -0.04), (w * 0.25, 0.05), (w / 2 - 0.06, -0.02), (w / 2 + 0.02, h * 0.5), (w / 2 - 0.10, h - 0.04), (w * 0.2, h + 0.05), (-w * 0.25, h - 0.05), (-w / 2 + 0.05, h + 0.02), (-w / 2 - 0.02, h * 0.45)], tension=0.35)
    if ropes:
        for q in (-1, 1):
            line(cv, [(q * w * 0.36, h - 0.30), (q * w * 0.35, h + 3.2)], 0.13, '#8a6a4a', taper=(1, 1), lay=True)
            line(cv, [(q * w * 0.36 - 0.03, h - 0.30), (q * w * 0.35 - 0.03, h + 3.2)], 0.04, '#d9b98a', 0.8, taper=(1, 1))
    wood(cv, b, kind, 0, seed, 0.30, shadow=0.0, rings=0.55, light=-0.16)
    k = cv.window(b, margin=0.6)
    k.shadow(k.mask(b), 0.12, -0.25, 0.22, 0.5, ground=True)
    wood(cv, b, kind, 0, seed, 0.30, shadow=0.0, rings=0.55, light=-0.16)
    for q in (-1, 1):
        plain(cv, ellipse(q * w * 0.36, h - 0.34, 0.13), ['#4a3a44', '#8d7f88', '#e8e0e0'], 0.1, shadow=0.4)


def plank(cv):
    """The shelf along the bottom of a phone. Her paws rest on it."""
    edge = [(x, 1.42 + 0.07 * np.sin(x * 0.61) + 0.05 * np.sin(x * 1.7 + 1)) for x in np.linspace(46, -46, 70)]
    wood(cv, np.vstack([[[-46, -1], [46, -1]], edge]), 'walnut', 0, 7, 0.35, shadow=0, rings=0.8, light=0.03)


def wide_layer(cv, m):
    """Everything between the rooms on a laptop: corridors, roots, stones and what people lost."""
    size = LAYOUT['wide']['size']
    Y = lambda y: size[1] - y  # the page counts from the top
    P = lambda pts: [(x, Y(y)) for x, y in pts]
    r = np.random.default_rng(12)
    root(cv, P([(3, -1), (4.4, 6), (2.2, 13), (4.2, 20), (2.6, 25)]), 1.25, m, 3)
    root(cv, P([(100.8, -1), (100.2, 4), (101.6, 9), (100.7, 13)]), 0.8, m, 5, 4)
    root(cv, P([(142.6, -1), (141.6, 5), (143, 12), (141.4, 19), (142.4, 24)]), 0.9, m, 8, 4)
    root(cv, P([(52, -1), (52.8, 5), (51.6, 10), (52.4, 14)]), 0.55, m, 15, 3)
    for pts, wd, s in [
        ([(44.6, -2), (45.8, 4), (44.4, 11), (45.6, 18), (42.6, 26)], 4.4, 1),      # from the grass to her room
        ([(47.6, 47), (52, 44), (52.4, 34), (54.5, 25), (58, 21.4)], 4.2, 2),       # her room to the homes
        ([(97.4, 18), (101.4, 19.4), (106, 18)], 4.2, 3),                            # homes to wheels
        ([(48.0, 53), (51.5, 53.6), (56, 47)], 3.8, 4),                              # her room to the nests
        ([(82.6, 44.4), (86.4, 46.4), (90, 44.4)], 3.8, 5),                          # nests to digging
        ([(114.2, 45), (117.2, 46.2), (120.4, 44.4)], 3.8, 6),                       # digging to food
        ([(136.6, 22), (140.6, 28), (138.0, 35)], 3.8, 7),                           # wheels to food
        ([(56.6, 48), (53.4, 54.5), (56.6, 63)], 3.6, 8),                            # nests to chewing
        ([(80, 66.6), (83.0, 67.8), (86.4, 66.4)], 3.4, 9),                          # chewing to care
        ([(111, 66.6), (114, 67.8), (117.4, 66.4)], 3.4, 10),                        # care to the workshop
    ]:
        tunnel(cv, P(pts), wd, m, s, ends=(2.0, 2.0))
    # Nothing lies under the question, which is written over the first 42 units.
    for x, y, s in [(49.6, 5.4, 0.7), (50.4, 7.6, 0.45), (14, 75.4, 0.8), (50.8, 15.6, 1.1), (57.6, 29.4, 0.8), (99.6, 29.2, 1.0), (102, 28.2, 0.5), (115.8, 34.4, 0.8), (142, 40, 0.9), (86.0, 36.0, 0.8), (84.2, 60, 0.7), (113.8, 58.2, 0.9), (140.6, 57, 0.7), (2.4, 62, 0.8), (1.8, 74, 1.1), (50.8, 73, 0.9), (142.4, 74, 0.8)]:
        pebble(cv, x, Y(y), s, m, r)
    marble(cv, 30.5, Y(75.2), 0.62, m)
    button(cv, 101.0, Y(26.6), 0.60, m, 0.5)
    worm(cv, 49.6, Y(19.6), 0.78, m)
    coin(cv, 87.2, Y(33.4), 0.95, m, 12)
    shard(cv, 141.4, Y(53.6), 1.0, m, 20)
    ammonite(cv, 83.0, Y(56.8), 1.35, m, 40)


def niche(cv, m, w, h, seed):
    """A small lit hollow for one thing in the shop. The lamp hangs in front, outside the picture."""
    path = cave(w, h, seed, 0.8, 0.70)
    path[:, 0] *= min(1, w / 2 / np.abs(path[:, 0]).max())
    room(cv, path, (0, h * 0.86), m, reach=h * 0.80, floor=h * 0.17, seed=seed, kind=None, lamp_size=2.0, scratches=5)


def frame(cv, m):
    """The rim of a dug panel, for border-image: four corners of 4.7 units and four sides that can be repeated.
    Where two pieces meet the edge is calm and the light is even, so every piece fits every other. The middle stays empty."""
    half, corner = 10.6, 3.3
    joint = half - corner
    gx, gy = cv.grid()
    calm = sstep(0, 1.5, np.abs(np.abs(gx) - joint)) * sstep(0, 1.5, np.abs(np.abs(gy) - joint))
    along = np.linspace(-joint, joint, 60)
    still = sstep(0, 2.4, joint - np.abs(along))
    wave = lambda k: 0.11 * np.sin((along / joint + 1) * np.pi * k) * still
    arc = lambda a, x, y: [(x + corner * np.cos(t), y + corner * np.sin(t)) for t in np.radians(np.linspace(a, a + 90, 16)[1:-1])]
    # once around: the bottom, the right side, the top, the left side, each with the corner that follows
    path = np.array([*zip(along, -half + wave(2)), *arc(-90, joint, -joint), *zip(half + wave(1), along), *arc(0, joint, joint),
                     *zip(along[::-1], half + wave(3)), *arc(90, -joint, joint), *zip(-half + wave(1), along[::-1]), *arc(180, -joint, -joint)])
    # the rim is strong at the top and thin at the bottom, and changes only in the corners
    thick = np.concatenate([part for a, b, k in ((0.62, 0.86, 3), (0.86, 1.12, 2), (1.12, 0.86, 4), (0.86, 0.62, 2))
                            for part in (a + 0.10 * np.sin((along / joint + 1) * np.pi * k + 1) * still, np.linspace(a, b, 14))])
    way = np.roll(path, -1, 0) - np.roll(path, 1, 0)
    out = np.stack([way[:, 1], -way[:, 0]], 1) / np.linalg.norm(way, axis=1)[:, None] * (thick / 2)[:, None]
    inside = cv.mask(path, rough=0.09 * calm, seed=4)
    if m['glow']:
        cv.lay(np.clip(cv.soft(inside, 0.7) * (1 - inside) * 1.7, 0, 1), m['spill'], 0.30)
    edge = sstep(0.25, 0.75, cv.soft(cv.mask(path + out, rough=0.11 * calm, seed=16) * (1 - cv.mask(path - out, rough=0.11 * calm, seed=8)), 0.06))
    light = 0.47 + 0.06 * cv.slow(0.5, 7) * calm - 0.10 * sstep(joint + 0.4, 10.2, gy) + 0.16 * sstep(joint + 0.4, 10.2, -gy)
    cv.lay(edge, cv.tones(light, [mix(m['rim'], PLUM, 0.45), m['rim'], mix(m['rim'], m['rim_light'], 0.45), m['rim_light']], at=(0.28, 0.50, 0.74), grain=0.10))
    depth = nd.distance_transform_edt(inside > 0.5) / cv.s
    shade = (1 - sstep(0.1, 1.7, depth)) * inside * (0.62 if m['glow'] else 0.34) * (0.6 + 0.4 * sstep(joint + 0.4, 10.2, gy))
    cv.lay(shade * (1 - edge), m['wall'][0], 1.0)


def edge_way(cv, m):
    """A corridor along the edge of a phone: out of one room (y = 22.2), into the next (y = 0). x = 7 is the edge of the screen.
    The box is a sixth longer at both ends, so that the mouths fade out before the picture ends."""
    tunnel(cv, [(1.5, 21.6), (3.9, 19.2), (6.0, 14.1), (6.1, 8.1), (4.0, 3.0), (1.6, 0.6)], 3.9, m, 21, ends=(2.8, 2.8), door=1.0)


def way_in(cv, m):
    """From the grass (y = 19) down to her room. x = 13 is the edge of the screen."""
    tunnel(cv, [(7.4, 18.6), (8.9, 14.6), (10.2, 10.2), (9.1, 5.8), (6.4, 2.0), (4.3, 0.2)], 4.6, m, 5, ends=(1.0, 2.8), warm=(0.15, 1.0), door=1.0)


def cloud(cv, seed=0):
    r = np.random.default_rng(seed)
    puffs = [(-3.4, 0.9, 1.5), (-1.9, 1.9, 1.75), (0.2, 2.5, 2.1), (2.2, 1.7, 1.65), (3.7, 0.95, 1.3)]
    k = np.zeros((cv.h, cv.w), np.float32)
    for x, y, s in puffs:
        k = np.maximum(k, cv.mask(ellipse(x + r.normal(0, 0.2), y + r.normal(0, 0.15), s * 1.15, s)))
    k = np.maximum(k, cv.mask(capsule((-3.9, 0.55), (4.1, 0.55), 0.95)))
    k = k * sstep(-0.42, -0.20, cv.grid()[1] - 0.05 * np.sin(cv.grid()[0] * 2))
    cv.lay(k, cv.tones(cv.dome(k, 1.9) + 0.04, ['#b9dcea', '#e2f2f4', '#ffffff', '#fffdf4'], at=(0.36, 0.50, 0.72), grain=0.06))


FINDS = {'marble': lambda cv, m: marble(cv, 0, 0, 1.4, m), 'coin': lambda cv, m: coin(cv, 0, 0, 1.5, m, 10), 'ammonite': lambda cv, m: ammonite(cv, 0, 0.1, 1.55, m, 40),
         'worm': lambda cv, m: worm(cv, 0, 0, 0.62, m), 'button': lambda cv, m: button(cv, 0, 0, 1.2, m, 0.5), 'shard': lambda cv, m: shard(cv, 0, 0, 1.3, m, 14)}


def compose(layout, name, mode, px, goods_px=420):
    """A room with its products, to look at it."""
    from PIL import Image
    import goods, goods_food, goods_rest  # noqa: F401
    from engine import on
    cv, box = paint_room(layout, name, mode, px, 1)
    pic = on(cv.picture(), MODES[mode]['earth'][1])
    r = LAYOUT[layout][name]
    art = Path(__file__).resolve().parent.parent / 'public/art/goods'
    for slug, x in r['items']:
        f = art / f'{slug}-{goods_px}.avif'
        if f.exists():
            b, k = goods.GOODS[slug][1], cv.s * r['scale']
            g = Image.open(f).convert('RGBA').resize((round((b[2] - b[0]) * k), round((b[3] - b[1]) * k)), Image.LANCZOS)
            pic.paste(g, (round((x - box[0]) * cv.s + b[0] * k), round((box[3] - r['floor'] * 0.5) * cv.s - b[3] * k)), g)
    return pic


if __name__ == '__main__':
    import sys
    from PIL import Image
    layout, mode, out = sys.argv[1:4]
    names = sys.argv[4].split(',') if len(sys.argv) > 4 else [n for n in LAYOUT[layout] if n != 'size']
    ims = [compose(layout, n, mode, 20 if layout == 'phone' else 15) for n in names]
    rows = [ims[i:i + 3] for i in range(0, len(ims), 3)]
    B = Image.new('RGB', (max(sum(i.width for i in r) for r in rows), sum(max(i.height for i in r) for r in rows)), tuple(int(v * 255) for v in rgb(MODES[mode]['earth'][1])))
    y = 0
    for r in rows:
        x = 0
        for i in r:
            B.paste(i, (x, y))
            x += i.width
        y += max(i.height for i in r)
    B.save(out)
    print(B.size)
