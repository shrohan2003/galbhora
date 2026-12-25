"""The things in the shop, drawn from their real measurements in centimetres.

Each drawing stands on y = 0 with its middle at x = 0. A thing can be put into another
picture with x and y, so a furnished cage simply calls the wheel and the house.
"""
import numpy as np
from scipy import ndimage as nd

from engine import Canvas, capsule, ellipse, mix, move, rect, rgb, ribbon, spline, sstep
from materials import (PAPER, PLUM, WOODS, clay, cork, flakes, glass, hollow, knot, line, mix_of_seeds, plain, sand, shine,
                       straws, sunflower, wire, wood, words)

GOODS = {}


def thing(name, *box, px=None):
    """Registers a drawing with the space it needs: left, bottom, right, top."""
    def keep(draw):
        GOODS[name] = (draw, box, px)
        return draw
    return keep


def board(x0, y0, x1, y1, r=0.0, wob=0.12, seed=0):
    """A sawn board: nearly straight, corners a little soft."""
    g = np.random.default_rng(seed * 7 + 3)
    j = lambda: g.normal(0, wob * 0.5)
    pts = []
    for (ax, ay), (bx, by) in zip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], [(x1, y0), (x1, y1), (x0, y1), (x0, y0)]):
        L = np.hypot(bx - ax, by - ay)
        n = np.array([-(by - ay), bx - ax]) / (L + 1e-9)
        pad = min(0.25, L * 0.12)
        d = np.array([bx - ax, by - ay]) / (L + 1e-9)
        a, b = np.array([ax, ay]) + d * pad, np.array([bx, by]) - d * pad
        bow = j()
        pts += [tuple(a), tuple((a + b) / 2 + n * bow), tuple(b)]
    return spline(pts, tension=0.75, step=8)


def floor_shadow(cv, x, width, y=0.0, depth=None, alpha=0.42):
    d = depth or max(0.25, width * 0.028)
    p = ellipse(x + width * 0.02, y + d * 0.1, width * 0.54, d)
    w = cv.window(p, margin=d * 3)
    w.lay(w.soft(w.mask(p), d * 0.55), PLUM, alpha)


# ================================================================ homes

def bedding(cv, x0, x1, top, bottom, seed=0, size=2.0, colours=PAPER, mound=1.0, dug=None, slope=0.0):
    """Deep bedding behind glass, with a wavy surface. dug is a list of paths she has cleared."""
    r = np.random.default_rng(seed)
    n = max(4, int((x1 - x0) / 11))
    xs = np.linspace(x0, x1, n)
    ys = top + r.normal(0, 0.8 * mound, n) + slope * np.linspace(-0.5, 0.5, n)
    crest = spline([tuple(p) for p in np.stack([xs, ys], 1)[::-1]], closed=False)
    shape = np.vstack([[[x0, bottom], [x1, bottom]], crest])
    flakes(cv, shape, size, 1.0, seed, colours)
    w = cv.window(shape, margin=1)
    gy = w.grid()[1]
    w.multiply(w.mask(shape) * sstep(top + 1, bottom - 4, gy), '#c79c92', 0.75)
    for k, path in enumerate(dug or []):
        dig(cv, path, seed + k, size, colours, shape, top)
    # the loose flakes on top stick out
    flakes(cv, ribbon(crest, size * 0.7), size, 0.9, seed + 1, colours, loose=True, flat=False)


def dig(cv, path, seed, size, colours, within, top):
    """A tunnel or a chamber in the bedding, with loose flakes along its edge."""
    hollow(cv, path, seed, within=within)
    rim = np.array([q for q in np.vstack([path, path[:1]]) if q[1] < top - 0.6])
    flakes(cv, ribbon(rim, size * 0.55), size * 0.85, 0.75, seed + 20, colours, loose=True, flat=False)


def cage(cv, W, H, x=0, y=0, frame='pine', doors=2, inside=None, seed=0, base=4.0, post=3.6, layer='all', shadow=True):
    """A wooden home with a glass front, open to look in. The home builder uses its two halves:
    layer 'back' is the box, 'front' the glass, the frame and the lid."""
    L, R = x - W / 2, x + W / 2
    if layer != 'front':
        cage_back(cv, L, R, x, y, W, H, frame, seed, base, post, shadow)
    if inside:
        inside(cv, L + post, R - post, y + 1.8 + base)
    if layer != 'back':
        cage_front(cv, L, R, y, W, H, frame, seed, base, post, doors)


def cage_back(cv, L, R, x, y, W, H, frame, seed, base, post, shadow=True):
    if shadow:
        floor_shadow(cv, x, W, y)
    for q in (L + 6, R - 6):
        wood(cv, board(q - 3, y - 0.2, q + 3, y + 2.2, wob=0.15, seed=seed + 40), 'dark', 0, seed + 3, 0.4)
    B, T = y + 1.8, y + H
    # the back wall and the two side walls, seen through the glass
    wood(cv, rect(L + 1, B + 1, R - 1, T - 1), frame, 0, seed + 1, 0.2, shadow=0, light=-0.05, rings=0.35)
    dark = cv.window(rect(L, B, R, T), margin=0.5)
    m = dark.mask(rect(L + 1, B + 1, R - 1, T - 1))
    gx, gy = dark.grid()
    fall = sstep(0.20 * W, 0.62 * W, np.abs(gx - x)) * 0.5 + sstep(T - 0.25 * H, T, gy) * 0.55
    dark.multiply(m * np.clip(0.42 + fall * 0.6, 0, 1), '#9a6a62')
    for s, px in ((1, L + post), (-1, R - post)):
        side = np.array([[px, B + base], [px + s * W * 0.055, B + base + 3], [px + s * W * 0.055, T - 3.5], [px, T - 2]])
        wood(cv, side, frame, 90, seed + 5 + s, 0.2, shadow=0, light=-0.10, rings=0.4)
        dark.multiply(dark.mask(side), '#a8756c', 0.55)


def cage_front(cv, L, R, y, W, H, frame, seed, base, post, doors):
    B, T = y + 1.8, y + H
    g = rect(L + post - 0.5, B + base - 1, R - post + 0.5, T - 2)
    for k, a in ((0.16, 0.13), (0.20, 0.08), (0.62, 0.11)):
        d = np.array([[L + W * k, B + base], [L + W * (k + 0.10), T - 2], [L + W * (k + 0.10) + (3.2 if a > 0.1 else 1.2), T - 2], [L + W * k + (3.2 if a > 0.1 else 1.2), B + base]])
        w = cv.window(d, margin=1)
        w.lay(w.soft(w.mask(d), 0.15) * w.mask(g), '#ffffff', a)
    # the frame in front
    wood(cv, board(L, B, R, B + base, seed=seed + 1), frame, 0, seed + 11, 0.5, drop=(0.2, -0.4, 0.5))
    wood(cv, board(L, B + base - 0.4, L + post, T, seed=seed + 2), frame, 90, seed + 12, 0.5, drop=(0.5, -0.2, 0.5))
    wood(cv, board(R - post, B + base - 0.4, R, T, seed=seed + 3), frame, 90, seed + 13, 0.5, drop=(-0.4, -0.2, 0.5))
    wood(cv, board(L - 0.8, T - 2.6, R + 0.8, T, seed=seed + 4), frame, 0, seed + 14, 0.5, drop=(0.2, -0.7, 0.7), light=0.05)
    for k in range(1, doors):
        cx = L + W * k / doors
        wood(cv, board(cx - 1.1, B + base - 0.3, cx + 1.1, T - 2.4, seed=seed + 6 + k), frame, 90, seed + 15 + k, 0.4, drop=(0.4, -0.2, 0.4))
        plain(cv, ellipse(cx + 0.05, (B + T) / 2 + 3, 0.62), ['#8a5a28', '#d79a3e', '#ffe08a'], 0.6, shadow=0.4)
    # mesh lid: a low frame with fine wire
    lid = rect(L + 2, T, R - 2, T + 1.3)
    plain(cv, lid, ['#55404a', '#8a727a', '#b9a3a3'], 0.4, shadow=0.2)
    w = cv.window(lid, margin=0.3)
    gx, gy = w.grid()
    w.over(w.mask(rect(L + 2.6, T + 0.25, R - 2.6, T + 1.05)) * (np.mod(gx, 0.9) < 0.45), '#33222e', 0.55)


# ================================================================ wheels

def wheel(cv, R, x=0, y=0, kind='cork', layer='all', body='birch', lift=2.6):
    """Seen from the front and a little from above. The back is closed, the running surface is solid.
    Layers: 'back' (stand, disc, track), 'marks' (what turns), 'front' (the rim before her feet)."""
    cx, cy = x, y + R + lift
    rim = 0.055 * R + 0.12
    k, up = 0.905, 0.062 * R
    disc = ellipse(cx, cy + up, R * k, R * k, n=160)
    if layer in ('all', 'back'):
        floor_shadow(cv, x, R * 1.5, y)
        w2 = R * 0.72
        foot = spline([(x - w2, y + 0.05), (x + w2, y + 0.05), (x + w2 - 0.2, y + 1.1), (x + w2 * 0.45, y + 1.7), (x + R * 0.16, y + lift + R * 0.32), (x - R * 0.16, y + lift + R * 0.32), (x - w2 * 0.45, y + 1.7), (x - w2 + 0.2, y + 1.1)], tension=0.7)
        if kind == 'plastic':
            plain(cv, foot, ['#77506a', '#b98aa0', '#e2bfc6'], 0.8)
        else:
            wood(cv, foot, body, 0, 3, 0.5)
        ring = ellipse(cx, cy, R - 0.15, R - 0.15, n=160)
        if kind == 'plastic':
            plain(cv, ring, ['#b98a9c', '#e9c6cb', '#fae6e0'], R * 0.5, shadow=0.4, light=-0.05)
        else:
            cork(cv, ring, 21, 0.6, size=0.18, light=-0.02) if kind == 'cork' else wood(cv, ring, body, 0, 21, 0.5, light=-0.05)
        w = cv.window(ring, margin=0.5)
        gx, gy = w.grid()
        mr = w.mask(ring)
        # the track curves up on both sides and gets darker there
        w.multiply(mr * sstep(-0.55, 0.35, (gy - cy) / R) * 0.65, '#8a5a5c')
        tracks = np.abs(np.sin(np.arctan2(gy - cy, gx - cx) * R * 1.15)) < 0.10
        w.multiply(mr * tracks, '#a8706a', 0.4 if kind != 'plastic' else 0.25)
        if kind == 'plastic':
            plain(cv, disc, ['#b78a9a', '#efd0d0', '#fdeee4'], 1.0, shadow=0, light=0.0)
        else:
            wood(cv, disc, body, 18, 22, 0.3, shadow=0, rings=0.55)
        md = w.mask(disc)
        # the rim throws a round shadow on the back wall
        inner = w.mask(ellipse(cx + 0.10 * R, cy + up - 0.16 * R, R * 0.90, R * 0.90, n=160))
        w.multiply(md * (1 - w.soft(inner, 0.05 * R)), '#8f5d62', 0.62)
        w.multiply(md * w.soft(1 - w.mask(ellipse(cx, cy + up, R * k * 0.96, R * k * 0.96, n=160)), 0.02 * R), '#8f5d62', 0.45)
        bolt = plain(cv, ellipse(cx, cy + up, 0.105 * R), ['#7b4a22', '#d6963a', '#ffdf8f'], 0.07 * R, shadow=0.5)
        shine(cv, [(cx - 0.05 * R, cy + up + 0.03 * R), (cx - 0.015 * R, cy + up + 0.06 * R)], 0.022 * R, 0.8)
    if layer in ('all', 'marks'):
        # seeds burnt into the wood, so you see it turn
        for i in range(12):
            a = np.radians(i * 30)
            px, py = cx + np.cos(a) * R * 0.66, cy + up + np.sin(a) * R * 0.66
            s = 0.082 * R
            put = lambda p: move(p, px, py, i * 30 - 90, s)
            shape = put(spline([(0, 1.0, 1), (0.40, 0.35), (0.52, -0.25), (0.30, -0.86), (0, -1.0), (-0.30, -0.86), (-0.52, -0.25), (-0.40, 0.35)]))
            w = cv.window(shape, margin=0.3)
            m = w.mask(shape)
            tone = '#c0798c' if kind == 'plastic' else '#e0ae78' if body == 'walnut' else '#8b4f2c'
            (w.lay if layer == 'marks' else w.over)(m, tone, 0.85)
            for q in (-0.28, 0.02, 0.30):
                s2 = put(ribbon(np.array([[q * 0.6, 0.55], [q, -0.2], [q * 0.8, -0.72]]), 0.11, (0.2, 0.3)))
                w.over(w.mask(s2) * m, '#fbe6e2' if kind == 'plastic' else '#6b3f2b' if body == 'walnut' else '#f6d9a4', 0.75)
    if layer in ('all', 'front'):
        ring = [ellipse(cx, cy, R, R, n=180), ellipse(cx, cy, R - rim, R - rim, n=180)]
        if kind == 'plastic':
            plain(cv, ring, ['#a04a68', '#e8809a', '#ffc2c4'], rim * 0.55, even=True, shadow=0.35, drop=(0.1, -0.3, 0.3))
        else:
            wood(cv, ring, body, 30, 24, rim * 0.5, even=True, drop=(0.12, -0.35, 0.3), rings=0.8)
        shine(cv, [tuple(p) for p in ellipse(cx, cy, R - rim * 0.45, R - rim * 0.45, 0, 108, 158, 9)], rim * 0.22, 0.55)


@thing('uthan', -54, -1.2, 54, 57.5)
def uthan(cv, x=0, y=0):
    def inside(cv, L, R, floor):
        wheel(cv, 15, L + 24, floor + 7.5, 'cork')
        bedding(cv, L, L + 48.4, floor + 8.5, floor - 1, 3)
        # deeper on the right: her digging side, with a tunnel down to the bed
        tunnel = spline([(L + 53, floor + 28), (L + 54, floor + 17), (L + 58, floor + 8), (L + 68, floor + 3.5), (L + 79, floor + 3.2), (L + 86, floor + 6.5), (L + 85, floor + 12), (L + 77, floor + 13), (L + 68, floor + 10.5), (L + 62, floor + 16), (L + 63, floor + 28)])
        bedding(cv, L + 48.4, R, floor + 24, floor - 1, 7, dug=[tunnel])
        flakes(cv, ellipse(L + 78, floor + 4.6, 6.6, 1.9), 1.8, 1.2, 9, loose=True)
        five_rooms(cv, L + 77, floor + 23.0, w=26, h=10)
    cage(cv, 103, 54, x, y, 'pine', inside=inside)


def five_rooms(cv, x=0, y=0, w=30, h=12, door=7.0, body='birch'):
    """A flat house with several rooms and two round doors."""
    L, R = x - w / 2, x + w / 2
    floor_shadow(cv, x, w, y)
    wood(cv, board(L + 0.4, y, R - 0.4, y + h - 1.0, seed=3), body, 0, 31, 0.35)
    for k, dx in enumerate((-0.25, 0.25)):
        cx, cy = x + dx * w, y + door / 2 + 0.7
        hole = ellipse(cx, cy, door / 2, door / 2)
        win = cv.window(hole, margin=0.8)
        m = win.mask(hole)
        win.over(m, '#3a1f26')
        gx, gy = win.grid()
        win.over(m * sstep(cy + 1.0, cy - door / 2, gy + 0.35 * (gx - cx)), '#8a5638', 0.75)
        edge = [ellipse(cx, cy, door / 2, door / 2), ellipse(cx + 0.28, cy - 0.30, door / 2 - 0.12, door / 2 - 0.12)]
        cut = win.mask(edge[0]) * (1 - win.mask(edge[1]))
        win.over(cut, WOODS[body][3], 0.95)
    wood(cv, board(L - 0.5, y + h - 1.3, R + 0.5, y + h + 0.05, seed=4), body, 0, 33, 0.4, drop=(0.1, -0.5, 0.4), light=0.06)
    top = np.array([[L - 0.4, y + h], [R + 0.4, y + h], [R - 1.2, y + h + 1.5], [L + 1.2, y + h + 1.5]])
    wood(cv, top, body, 0, 34, 0.2, shadow=0, light=0.18)
    seed_mark(cv, x, y + h * 0.52, 0.16 * h)


def seed_mark(cv, x, y, s, turn=0, colour='#8b4f2c', alpha=0.85, stripes='#f6d9a4'):
    """The burnt sign of the shop: one sunflower seed."""
    put = lambda p: move(p, x, y, turn, s)
    shape = put(spline([(0, 1.0, 1), (0.40, 0.35), (0.52, -0.25), (0.30, -0.86), (0, -1.0), (-0.30, -0.86), (-0.52, -0.25), (-0.40, 0.35)]))
    w = cv.window(shape, margin=0.3)
    m = w.mask(shape)
    w.over(m, colour, alpha)
    for q in (-0.28, 0.02, 0.30):
        w.over(w.mask(put(ribbon(np.array([[q * 0.6, 0.55], [q, -0.2], [q * 0.8, -0.72]]), 0.12, (0.2, 0.3)))) * m, stripes, 0.8)


@thing('dalan', -64, -1.4, 64, 68)
def dalan(cv, x=0, y=0):
    def inside(cv, L, R, floor):
        wheel(cv, 15, L + 27, floor + 12.5, 'cork')
        bedding(cv, L, L + 58.4, floor + 12.6, floor - 1, 4, mound=0.5)
        tunnel = spline([(L + 66, floor + 34), (L + 67, floor + 22), (L + 72, floor + 10), (L + 84, floor + 4), (L + 98, floor + 3.4), (L + 105, floor + 8), (L + 103, floor + 14.5), (L + 93, floor + 16), (L + 83, floor + 13), (L + 76, floor + 20), (L + 76, floor + 34)])
        up = spline([(L + 58, floor + 13), (L + 66, floor + 11.5), (L + 74, floor + 9), (L + 77, floor + 15.5), (L + 68, floor + 18), (L + 58, floor + 19.5)])
        bedding(cv, L + 58.4, R, floor + 30, floor - 1, 8, dug=[tunnel, up])
        flakes(cv, ellipse(L + 95, floor + 5.0, 7.6, 2.1), 1.8, 1.2, 9, loose=True)
        five_rooms(cv, L + 95, floor + 29, w=28, h=11)
    cage(cv, 123, 64, x, y, 'walnut', inside=inside, seed=9)


@thing('kutir', -42.5, -1.0, 42.5, 43)
def kutir(cv, x=0, y=0):
    """A small glass tank with little inside: the sick bay."""
    W = 80
    L, R = x - W / 2, x + W / 2
    tank_back(cv, x, y)
    bedding(cv, L + 1.2, R - 1.2, y + 8.5, y + 1.6, 12, mound=0.7)
    five_rooms(cv, x + 21, y + 7.6, w=22, h=9)
    from goods_food import water_dish
    water_dish(cv, x - 6, y + 8.0)
    plush = spline([(x - 31, y + 8.0), (x - 27, y + 12.5), (x - 21, y + 14.0), (x - 15, y + 12.0), (x - 12.5, y + 8.0)])
    straws(cv, plush, 5.0, 0.34, 210, 0, 60, 4, ('#ffffff', '#f6e6e0', '#ecd4ca', '#fff8f2'), bend=60)
    tank_front(cv, x, y)


def tank_back(cv, x=0, y=0, W=80, H=38, shadow=True):
    L, R = x - W / 2, x + W / 2
    if shadow:
        floor_shadow(cv, x, W, y)
    back = rect(L + 0.6, y + 1, R - 0.6, y + H)
    w = cv.window(back, margin=1)
    w.lay(w.mask(back), w.tones(w.grid()[1] / H * 0.5 + 0.35, ['#bcd9da', '#d3e8e4', '#e6f3ec'], at=(0.45, 0.7), grain=0.05), 0.62)


def tank_front(cv, x=0, y=0, W=80, H=38):
    L, R = x - W / 2, x + W / 2
    back = rect(L + 0.6, y + 1, R - 0.6, y + H)
    w = cv.window(back, margin=1)
    m = w.mask(back)
    glass(cv, back, '#eaf6f4', 0.10, 0.7)
    for k, a in ((0.13, 0.24), (0.17, 0.14), (0.66, 0.20)):
        d = np.array([[L + W * k, y + 2], [L + W * (k + 0.11), y + H], [L + W * (k + 0.11) + 13 * a, y + H], [L + W * k + 13 * a, y + 2]])
        w.lay(w.soft(w.mask(d), 0.15) * m, '#ffffff', a)
    for px in (L + 0.6, R - 0.6):
        line(cv, [(px, y + 1), (px, y + H)], 0.55, '#f4fffd', 0.85, taper=(1, 1), lay=True)
        line(cv, [(px + 0.5, y + 1), (px + 0.5, y + H)], 0.22, '#7fa6ac', 0.8, taper=(1, 1))
    for y0, y1 in ((y - 0.1, y + 2.0), (y + H - 0.8, y + H + 1.4)):
        plain(cv, board(L - 0.5, y0, R + 0.5, y1, seed=int(y1)), ['#2f2230', '#54414f', '#7b6470', '#a58d96'], 0.6, shadow=0.4)
    lid = rect(L + 1, y + H + 1.2, R - 1, y + H + 2.4)
    v, lm = plain(cv, lid, ['#55404a', '#8a727a', '#b9a3a3'], 0.4, shadow=0.2)
    v.over(lm * (np.mod(v.grid()[0], 0.9) < 0.45), '#33222e', 0.5)


@thing('jali', -53.5, -1.0, 53.5, 54)
def jali(cv, x=0, y=0):
    """Wire top on a deep tray. Good air, but the bedding ends where the tray ends."""
    W, tray = 102, 17
    wire_back(cv, x, y)
    wheel(cv, 15, x - 22, y + tray - 5, 'cork')
    bedding(cv, x - W / 2 + 2, x + W / 2 - 2, y + tray - 1.0, y + tray - 5, 5, mound=0.5)
    five_rooms(cv, x + 21, y + tray - 1.6, w=29, h=11)
    wire_front(cv, x, y)


def wire_back(cv, x=0, y=0, W=102, H=52, tray=17, inner=False):
    L, R = x - W / 2, x + W / 2
    if not inner:
        floor_shadow(cv, x, W, y)
    if inner:  # cut open: the far side of the tray
        plain(cv, rect(L + 1, y + 0.6, R - 1, y + tray, (1.8, 1.8, 0, 0)), ['#24535e', '#3f7d8f', '#5a9fb0'], 3, at=(0.40, 0.66), shadow=0)
    # far side of the wire, faint
    for k in range(49):
        px = L + 2.5 + k * (W - 5) / 48
        line(cv, [(px, y + tray), (px, y + H - 3)], 0.20, '#9c8790', 0.55, taper=(1, 1), lay=True)
    for q in (0.33, 0.66):
        line(cv, [(L + 2.5, y + tray + (H - tray) * q), (R - 2.5, y + tray + (H - tray) * q)], 0.30, '#9c8790', 0.6, taper=(1, 1), lay=True)


def wire_front(cv, x=0, y=0, W=102, H=52, tray=17, inner=False):
    L, R = x - W / 2, x + W / 2
    front = spline([(L + 1.4, y + 0.1), (x, y), (R - 1.4, y + 0.1), (R - 0.4, y + 1.2), (R + 0.6, y + tray - 1.4), (R + 1.2, y + tray), (L - 1.2, y + tray), (L - 0.6, y + tray - 1.4), (L + 0.4, y + 1.2)], tension=0.65)
    if inner:  # only the cut edge of the tray, so the bedding can be seen
        cut = [rect(L + 0.4, y, R - 0.4, y + tray, (2.4, 2.4, 0, 0)), rect(L + 1.8, y + 1.4, R - 1.8, y + tray, (1.5, 1.5, 0, 0))]
        plain(cv, cut, ['#2f6b78', '#4f93a8', '#7fb9c4', '#c4e4e4'], 0.8, at=(0.34, 0.50, 0.80), even=True)
    else:
        plain(cv, front, ['#2f6b78', '#4f93a8', '#7fb9c4', '#c4e4e4'], 2.4, at=(0.34, 0.50, 0.80), drop=(0.2, -0.5, 0.6))
    edges = [(L - 1.6, L + 1.6), (R - 1.6, R + 1.6)] if inner else [(L - 1.6, R + 1.6)]
    for a, b in edges:
        plain(cv, spline([(a, y + tray - 1.6), (b, y + tray - 1.6), (b, y + tray + 0.5), (a, y + tray + 0.5)], tension=0.4), ['#2f6b78', '#5a9fb0', '#9ccfd4', '#d6eeea'], 0.7, drop=(0.1, -0.5, 0.5), shadow=0.4)
    if not inner:
        seed_mark(cv, x, y + 7.6, 3.4, 90, '#2f6b78', 0.45, '#a8d4d8')
    bar = '#d8cdd2'
    n = 103  # 9.5 mm from bar to bar
    for k in range(n):
        px = L + 0.6 + k * (W - 1.2) / (n - 1)
        line(cv, [(px, y + tray), (px, y + H - 2.0)], 0.26, '#6c5a66', 1, taper=(1, 1), lay=True)
        line(cv, [(px - 0.05, y + tray), (px - 0.05, y + H - 2.0)], 0.11, bar, 1, taper=(1, 1))
    for q in (0.02, 0.35, 0.68):
        h = y + tray + (H - tray - 2) * q + 0.6
        line(cv, [(L + 0.4, h), (R - 0.4, h)], 0.50, '#6c5a66', 1, taper=(1, 1), lay=True)
        line(cv, [(L + 0.4, h + 0.08), (R - 0.4, h + 0.08)], 0.18, '#f3ecee', 1, taper=(1, 1))
    top = spline([(L - 0.2, y + H - 2.6), (R + 0.2, y + H - 2.6), (R + 0.1, y + H - 0.6), (R - 1.2, y + H), (L + 1.2, y + H), (L - 0.1, y + H - 0.6)], tension=0.5)
    plain(cv, top, ['#2f6b78', '#4f93a8', '#7fb9c4', '#c4e4e4'], 0.7, at=(0.34, 0.50, 0.78))
    door = [(x + 4, y + tray + 5), (x + 4, y + H - 9), (x + 32, y + H - 9), (x + 32, y + tray + 5), (x + 4, y + tray + 5)]
    for a, b in zip(door[:-1], door[1:]):
        line(cv, [a, b], 0.75, '#5a4a56', 1, taper=(1, 1), lay=True)
        line(cv, [(a[0] - 0.06, a[1] + 0.10), (b[0] - 0.06, b[1] + 0.10)], 0.26, '#f3ecee', 1, taper=(1, 1))
    plain(cv, rect(x + 30.6, y + tray + 12, x + 33.4, y + tray + 16, 0.5), ['#8f3f56', '#d5647a', '#ffb0b2'], 0.6)


@thing('chakka-30', -16.5, -0.8, 16.5, 33.6)
def chakka30(cv, x=0, y=0, layer='all'):
    wheel(cv, 15, x, y, 'cork', layer)


@thing('chakka-28', -15.5, -0.8, 15.5, 31.6)
def chakka28(cv, x=0, y=0, layer='all'):
    wheel(cv, 14, x, y, 'wood', layer, 'walnut')


@thing('chakka-20', -11, -0.7, 11, 23.4)
def chakka20(cv, x=0, y=0, layer='all'):
    wheel(cv, 10, x, y, 'cork', layer)


@thing('nirob-30', -16.5, -0.8, 16.5, 33.6)
def nirob30(cv, x=0, y=0, layer='all'):
    wheel(cv, 15, x, y, 'plastic', layer)


@thing('nirob-21', -11.6, -0.7, 11.6, 24.6)
def nirob21(cv, x=0, y=0, layer='all'):
    wheel(cv, 10.5, x, y, 'plastic', layer)


@thing('panch-kamra', -16.5, -0.8, 16.5, 14.5)
def panch(cv, x=0, y=0):
    five_rooms(cv, x, y)


def render(name, width, ss=2):
    draw, box, _ = GOODS[name]
    cv = Canvas(box, width / (box[2] - box[0]), ss=ss)
    draw(cv)
    return cv


if __name__ == '__main__':
    import sys
    from engine import on
    for n in sys.argv[2].split(','):
        on(render(n, int(sys.argv[3])).picture(), sys.argv[4] if len(sys.argv) > 4 else '#f4d58a').save(f'{sys.argv[1]}/g-{n}.png')
