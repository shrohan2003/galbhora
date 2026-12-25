"""Hides and nests, bedding, sand and tunnels."""
import numpy as np
from scipy import ndimage as nd

from engine import capsule, ellipse, mix, move, rect, rgb, ribbon, spline, sstep
from goods import board, floor_shadow, five_rooms, seed_mark, thing
from materials import PAPER, PLUM, clay, cork, flakes, hollow, line, plain, sand, shine, straws, sunflower, wood, words

HEMP = ('#d9c48a', '#c7ad6c', '#e8d7a2', '#b99a58', '#efe3b8')
ASPEN = ('#f6dfae', '#ecc98c', '#fbeac4', '#e2b878', '#fff2d2')
HAY = ('#b9b25a', '#d6c873', '#9aa04a', '#e6d98c', '#c3a84e')
MIXED = ('#fff8ea', '#fbecd2', '#d9c48a', '#fffdf6', '#c9bb62', '#f3dcba')


# ================================================================ packs

def sack(cv, x, y, w, h, colour, name, amount, fill, seed=0, ink='#3a1a2a', sub='', band='#2b1d20', name_size=None):
    """A paper sack with a pinked top, a window in the shape of a sunflower seed, and the seed stripe as its band."""
    L, R = x - w / 2, x + w / 2
    floor_shadow(cv, x, w, y)
    shape = spline([(L + 0.03 * w, y + 0.02 * h), (x, y), (R - 0.03 * w, y + 0.02 * h), (R + 0.01 * w, y + 0.12 * h), (R + 0.015 * w, y + 0.5 * h), (R - 0.012 * w, y + 0.80 * h), (R - 0.03 * w, y + 0.90 * h), (R - 0.02 * w, y + h, 1),
                    (L + 0.02 * w, y + h, 1), (L + 0.03 * w, y + 0.90 * h), (L + 0.012 * w, y + 0.80 * h), (L - 0.015 * w, y + 0.5 * h), (L - 0.01 * w, y + 0.12 * h)])
    base = rgb(colour)
    win, m = plain(cv, shape, [mix(base, '#4a1f33', 0.52), mix(base, '#4a1f33', 0.20), base, mix(base, '#fff2d8', 0.40)], 0.24 * w, grain=0.05, soft=0.08, at=(0.36, 0.52, 0.72), drop=(0.02 * w, -0.03 * w, 0.03 * w))
    # pinked top edge
    n = 17
    for i in range(n):
        a = L + 0.02 * w + (w * 0.96) * i / n
        d = w * 0.96 / n
        tri = np.array([[a, y + h + 0.01 * h], [a + d, y + h + 0.01 * h], [a + d / 2, y + h - 0.018 * h]])
        c = cv.window(tri, margin=0.2)
        c.erase(c.mask(tri))
    # the fold under the top and a few soft creases
    r = np.random.default_rng(seed)
    fold = ribbon(np.array([[L + 0.03 * w, y + 0.90 * h], [x, y + 0.893 * h], [R - 0.03 * w, y + 0.90 * h]]), 0.014 * h, (1, 1))
    win.multiply(win.soft(win.mask(fold), 0.006 * h) * m, '#8a5560', 0.65)
    win.glow(win.soft(win.mask(move(fold, 0, -0.012 * h)), 0.006 * h) * m, '#ffffff', 0.25)
    for i in range(7):
        s = -1 if i % 2 else 1
        a = (x + s * w * r.uniform(0.30, 0.46), y + h * r.uniform(0.2, 0.84))
        b = (a[0] - s * w * r.uniform(0.05, 0.16), a[1] + h * r.uniform(-0.12, 0.12))
        c = ribbon(np.array([a, b]), 0.012 * w, (0.1, 0.1))
        win.multiply(win.soft(win.mask(c), 0.008 * w) * m, '#94606a', 0.45)
        win.glow(win.soft(win.mask(move(c, 0.006 * w, 0.012 * w)), 0.006 * w) * m, '#ffffff', 0.28)
    # the stripe band
    b0, b1 = y + 0.045 * h, y + 0.165 * h
    strip = win.mask(rect(L - 1, b0, R + 1, b1)) * m
    gx, gy = win.grid()
    k = np.abs(np.mod((gx - x) / w * 13 + 0.5 + 0.04 * np.sin(gy / h * 60), 1) - 0.5)
    lit = win.dome(m, 0.24 * w)
    dark = win.tones(lit, [mix(band, '#000000', 0.3), band, mix(band, '#c79a90', 0.25)], at=(0.42, 0.72))
    pale = win.tones(lit, ['#b48f86', '#f3e4cb', '#fff8e6'], at=(0.42, 0.72))
    s = sstep(0.17, 0.21, k)[..., None]
    win.over(strip, pale * (1 - s) + dark * s)
    # the window
    wx, wy, ws = x, y + 0.375 * h, 0.165 * h if h < w * 1.75 else 0.27 * w
    pane = move(spline([(0, 1.0, 1), (0.52, 0.42), (0.72, -0.22), (0.46, -0.80), (0, -0.98), (-0.46, -0.80), (-0.72, -0.22), (-0.52, 0.42)]), wx, wy, 0, ws)
    keep = win.col.copy()
    fill(cv, move(pane, 0, 0, 0, 1.02, about=(wx, wy)))
    pm = win.mask(pane)
    win.col[...] = win.col * pm[..., None] + keep * (1 - pm[..., None])
    inner = win.soft(nd.shift(pm, (0.035 * w * win.s, 0.02 * w * win.s), order=1), 0.012 * w)
    win.multiply(pm * (1 - inner), '#7c4a55', 0.7)
    shine(cv, [(wx - 0.50 * ws, wy + 0.05 * ws), (wx - 0.42 * ws, wy + 0.42 * ws), (wx - 0.18 * ws, wy + 0.72 * ws)], 0.07 * ws, 0.75, clip=pane)
    edge = win.mask(ribbon(np.vstack([pane, pane[:1]]), 0.014 * w))
    win.over(edge * m, mix(base, '#fff2d8', 0.55), 0.8)
    # words
    ns = name_size or min(0.105 * h, 1.45 * w / max(len(name), 4))
    words(win, name, x, y + 0.735 * h, ns, ink, 'gummy-800-110')
    if sub:
        words(win, sub, x, y + 0.735 * h - ns * 0.92, ns * 0.40, ink, 'text-600', alpha=0.9)
    words(win, amount, x, y + 0.835 * h, ns * 0.55, ink, 'gummy-700')


@thing('kagoj-30', -17.5, -1, 17.5, 41.5)
def paper30(cv, x=0, y=0):
    sack(cv, x, y, 32, 40, '#ef8f9d', 'Kagoj', '30 litres', lambda c, p: flakes(c, p, 2.3, 1.1, 3), 3, sub='soft paper bedding')


@thing('kagoj-60', -23.5, -1.2, 23.5, 57)
def paper60(cv, x=0, y=0):
    sack(cv, x, y, 43, 55, '#e57b8d', 'Kagoj', '60 litres', lambda c, p: flakes(c, p, 2.5, 1.1, 4), 4, sub='soft paper bedding')


@thing('shon', -17, -1, 17, 41)
def hemp(cv, x=0, y=0):
    sack(cv, x, y, 31, 39, '#8fb05c', 'Shon', '30 litres', lambda c, p: straws(c, p, 3.2, 0.42, 420, 10, 70, 5, HEMP, loose=False), 5, sub='hemp bedding')


@thing('kuchi', -16, -1, 16, 38)
def aspen(cv, x=0, y=0):
    sack(cv, x, y, 29, 36, '#f3b53a', 'Kuchi', '25 litres', lambda c, p: flakes(c, p, 2.1, 1.2, 6, ASPEN, shade='#a86f3c'), 6, sub='aspen flakes')


@thing('mishal', -21, -1.2, 21, 51)
def mixed(cv, x=0, y=0):
    def fill(c, p):
        flakes(c, p, 2.2, 0.9, 7, MIXED)
        straws(c, p, 4.5, 0.22, 90, 20, 60, 8, HAY, loose=False)
    sack(cv, x, y, 38, 49, '#5f9fb0', 'Mishal', '50 litres', fill, 7, sub='paper, hemp and hay')


@thing('khor', -22, -1.2, 22, 22)
def hay(cv, x=0, y=0):
    floor_shadow(cv, x, 31, y)
    body = spline([(x - 14, y + 0.6), (x, y + 0.2), (x + 14, y + 0.6), (x + 15, y + 7), (x + 12, y + 14.5), (x, y + 17.5), (x - 12, y + 14.5), (x - 15, y + 7)])
    w = cv.window(body, margin=3)
    w.lay(w.mask(body, rough=0.3), '#7f6f34')
    straws(cv, move(body, 0, 0.3, 0, (0.80, 0.90), about=(x, y + 8)), 13, 0.30, 720, 2, 10, 11, HAY, bend=14)
    straws(cv, move(body, 0, 0.5, 0, (0.66, 0.78), about=(x, y + 8)), 12, 0.30, 260, 0, 16, 12, ('#e6d98c', '#d6c873', '#f3e8a8', '#b9b25a'), bend=20)
    for q in (-6.2, 6.0):
        for off in (0, 0.55):
            line(cv, [(x + q + off, y + 0.5), (x + q - 0.5 + off, y + 6), (x + q - 0.2 + off, y + 12), (x + q + 0.4 + off, y + 16.4)], 0.42, '#8a4a38', taper=(1, 1))
            line(cv, [(x + q + off - 0.05, y + 0.7), (x + q - 0.55 + off, y + 6), (x + q - 0.25 + off, y + 12), (x + q + 0.35 + off, y + 16.2)], 0.12, '#e0a07c', 0.8, taper=(1, 1))


@thing('bali', -10.5, -0.8, 10.5, 25)
def sand_bag(cv, x=0, y=0):
    sack(cv, x, y, 18, 23.5, '#b7d3d6', 'Bali', '3 kg', lambda c, p: sand(c, p, 9, bevel=3), 9, sub='sand, not dust')


# ================================================================ hides

@thing('matir-ghor', -9.5, -0.7, 9.5, 11.6)
def clay_cave(cv, x=0, y=0):
    """A small clay house, cool in summer, with a pattern like the white rice paint on village walls."""
    floor_shadow(cv, x, 16, y)
    shape = spline([(x - 7.8, y + 0.1), (x, y), (x + 7.8, y + 0.1), (x + 8.1, y + 2.0), (x + 7.3, y + 6.0), (x + 4.4, y + 9.3), (x, y + 10.4), (x - 4.4, y + 9.3), (x - 7.3, y + 6.0), (x - 8.1, y + 2.0)])
    w, m = clay(cv, shape, '#cf7a52', 3, 5.0, speckle=0.6)
    # brushed bands
    n = w.streak(0, 2.5, 0.08, 5)
    w.multiply(m * sstep(0.7, 1.8, n), '#9a5a4a', 0.28)
    hx, hy, hr = x - 1.0, y + 3.95, 3.3
    door = np.vstack([ellipse(hx, hy, hr, hr, 0, 0, 180, 30), [[hx - hr, y + 0.55], [hx + hr, y + 0.55]]])
    lip = np.vstack([ellipse(hx, hy, hr + 0.75, hr + 0.75, 0, 0, 180, 30), [[hx - hr - 0.75, y + 0.2], [hx + hr + 0.75, y + 0.2]]])
    clay(cv, lip, '#e39a70', 4, 0.6, speckle=0.3, shadow=0.3)
    d = cv.window(door, margin=0.6)
    dm = d.mask(door)
    d.over(dm, '#2f1820')
    gx, gy = d.grid()
    d.over(dm * sstep(hy - 0.2, y + 0.3, gy + 0.25 * (gx - hx)), '#a4603f', 0.75)
    d.multiply(dm * (1 - d.soft(nd.shift(dm, (0.5 * d.s, 0.4 * d.s), order=1), 0.12)), '#4a2230', 0.8)
    white = '#fbeedd'
    for a in np.linspace(8, 172, 13):
        q = np.radians(a)
        px, py = hx + np.cos(q) * (hr + 1.55), hy + np.sin(q) * (hr + 1.55)
        w.over(w.mask(ellipse(px, py, 0.19 if int(a) % 2 else 0.15), rough=0.02) * m, white, 0.92)
    for a in np.linspace(24, 156, 7):
        q = np.radians(a)
        px, py = hx + np.cos(q) * (hr + 2.6), hy + np.sin(q) * (hr + 2.6)
        leaf = move(spline([(0, 0.62, 1), (0.24, 0.05), (0, -0.50, 1), (-0.24, 0.05)]), px, py, a - 90)
        w.over(w.mask(leaf, rough=0.02) * m, white, 0.9)
    shine(cv, [(x - 6.3, y + 5.2), (x - 4.9, y + 7.6), (x - 2.6, y + 9.2)], 0.5, 0.28, soft=0.2)


@thing('narkel', -7.6, -0.6, 7.6, 12.2)
def coconut(cv, x=0, y=0):
    floor_shadow(cv, x, 11, y)
    shape = spline([(x - 3.4, y + 0.1), (x, y), (x + 3.4, y + 0.1), (x + 5.6, y + 2.6), (x + 6.0, y + 5.6), (x + 4.4, y + 9.0), (x + 1.0, y + 11.0), (x - 1.4, y + 10.9), (x - 4.6, y + 8.8), (x - 6.0, y + 5.4), (x - 5.6, y + 2.6)])
    w = cv.window(shape, margin=1.5)
    m = w.mask(shape, rough=0.05)
    w.shadow(m, 0.2, -0.3, 0.35, 0.4)
    flow = w.flow([(x, y + 10, 180), (x - 5, y + 6, 250), (x + 5, y + 6, 290), (x - 3, y + 1, 300), (x + 3, y + 1, 240), (x, y + 6, 270)], 3)
    f = w.streak(flow, 2.0, 0.07, 3)
    base = rgb('#8a5636')[None, None, :] * (1 + 0.10 * f[..., None])
    w.lay(m, np.clip(w.tones(w.dome(m, 5.2), [base * rgb('#6f4a56'), base * rgb('#b98f8a'), base, 1 - (1 - base) * (1 - rgb('#ffcf90') * 0.30)], at=(0.36, 0.52, 0.76), grain=0.07, soft=0.07, texture=f), 0, 1))
    w.hairs(m, flow, 520, 1.5, 0.07, 0.16, light=0.6, alpha=0.7, seed=4)
    w.hairs(m * (nd.gaussian_filter(m, 0.3 * w.s) < 0.7), flow + 25, 120, 1.0, 0.06, 0.12, light=0.55, alpha=0.9, seed=5, only=False, spread=35)
    cx, cy = x - 0.4, y + 4.1
    rim = ellipse(cx, cy, 3.35, 3.25)
    clay(cv, rim, '#f4e2c4', 7, 0.5, speckle=0.0, shadow=0.35)
    hole = ellipse(cx + 0.08, cy - 0.06, 2.78, 2.68)
    d = cv.window(hole, margin=0.5)
    dm = d.mask(hole)
    d.over(dm, '#2f1820')
    gx, gy = d.grid()
    d.over(dm * sstep(cy - 0.4, cy - 2.6, gy + 0.3 * (gx - cx)), '#f0dcba', 0.6)
    d.multiply(dm * (1 - d.soft(nd.shift(dm, (0.4 * d.s, 0.35 * d.s), order=1), 0.1)), '#4a2230', 0.8)


@thing('chhal', -15.5, -0.7, 15.5, 11.6)
def cork_tunnel(cv, x=0, y=0):
    """A tube of cork bark, lying down, open at both ends."""
    floor_shadow(cv, x, 27, y)
    L, R, r = x - 12.5, x + 11.0, 4.75
    r2 = np.random.default_rng(2)
    top = [(px, y + 2 * r + 0.3 * np.sin(px) + r2.normal(0, 0.18)) for px in np.linspace(R, L, 9)]
    bot = [(px, y + 0.15 + abs(r2.normal(0, 0.12))) for px in np.linspace(L, R, 9)]
    left = [tuple(p) for p in ellipse(L, y + r, 1.7, r, 0, 100, 260, 8)]
    shape = spline(top + left + bot, tension=0.6)
    w = cv.window(shape, margin=2.5)
    m = w.mask(shape, rough=0.10)
    w.shadow(m, 0.3, -0.5, 0.5, 0.4)
    n = w.streak(2, 3.0, 0.22, 4)
    big = w.slow(1.1, 6)
    base = rgb('#a0714c')[None, None, :] * (1 + 0.07 * n[..., None] + 0.05 * big[..., None])
    lit = w.dome(m, 4.6)
    w.lay(m, np.clip(w.tones(lit, [base * rgb('#6b4752'), base * rgb('#b88f88'), base, 1 - (1 - base) * (1 - rgb('#ffd9a0') * 0.32)], at=(0.38, 0.52, 0.76), grain=0.08, soft=0.06, texture=n), 0, 1))
    cracks = sstep(1.0, 1.35, w.streak(4, 4.5, 0.30, 8) - 0.25 * big)
    w.multiply(m * cracks, '#5a3440', 0.75)
    w.glow(m * np.clip(nd.shift(cracks, (0.14 * w.s, 0)) - cracks, 0, 1), '#ffe2b4', 0.35)
    for px, py, s in [(-7, 6.6, 0.5), (3.5, 7.4, 0.42), (-1.5, 3.2, 0.45)]:
        p = ellipse(x + px, y + py, s * 1.7, s, 5)
        w.multiply(w.soft(w.mask(p), 0.08) * m, '#7a4a4c', 0.7)
    end = ellipse(R, y + r, 1.9, r - 0.05)
    cork(cv, end, 9, 0.4, tone=('#7a4a2c', '#b8804e', '#dcab74', '#f3d29c'), size=0.16)
    hole = ellipse(R + 0.12, y + r - 0.02, 1.28, r - 1.0)
    d = cv.window(hole, margin=0.5)
    dm = d.mask(hole, rough=0.05)
    d.over(dm, '#2f1820')
    gx, gy = d.grid()
    d.over(dm * sstep(y + r - 0.5, y + 1.0, gy), '#8a5038', 0.8)


@thing('ghasher-basa', -8.6, -0.7, 8.6, 15.2)
def grass_nest(cv, x=0, y=0):
    """A ball of plaited grass with a round door."""
    floor_shadow(cv, x, 13, y)
    cx, cy, R = x, y + 6.9, 6.9
    ball = ellipse(cx, cy, R, R * 0.985)
    w = cv.window(ball, margin=2)
    m = w.mask(ball, rough=0.12)
    w.shadow(m, 0.2, -0.35, 0.4, 0.4)
    w.lay(m, w.tones(w.dome(m, 6.5), ['#6d5426', '#a3843c', '#d3b45c', '#f0db94'], at=(0.38, 0.54, 0.80)))
    r = np.random.default_rng(6)
    hx, hy, hr = x - 0.5, y + 6.4, 2.75
    items = []
    cols = ('#e8d084', '#cdb058', '#f6e6ac', '#b3963f', '#ddc473', '#c6bd62')
    for ring in np.arange(hr + 0.3, 11.5, 0.42):
        n = int(ring * 3.4)
        for k in range(n):
            a0 = 360 * k / n + r.uniform(-4, 4) + ring * 31
            span = r.uniform(13, 22) * 6 / ring + 6
            wob = 0.24 * (1 if k % 2 else -1)
            t = np.radians(np.linspace(a0, a0 + span, 7))
            rr = ring + wob * np.sin(np.linspace(0, np.pi, 7))
            pts = np.stack([hx + np.cos(t) * rr, hy + np.sin(t) * rr], 1)
            mid = pts[3]
            if (mid[0] - cx) ** 2 + (mid[1] - cy) ** 2 > (R * 0.985) ** 2:
                continue
            lit = np.clip(0.55 + ((cx - mid[0]) * 0.42 + (mid[1] - cy) * 0.72) / R * 0.62, 0, 1)
            c = mix(cols[r.integers(len(cols))], '#5d3f2c', np.clip(0.62 - lit, 0, 0.6))
            c = mix(c, '#fff3c4', np.clip(lit - 0.75, 0, 0.35))
            items.append((ribbon(pts + [0.03, -0.09], 0.40, (0.5, 0.4)), '#4a2f22', 0.45))
            items.append((ribbon(pts, 0.36, (0.5, 0.4)), c, 1.0))
            items.append((ribbon(pts + [-0.02, 0.06], 0.08, (0.2, 0.2)), mix(c, '#fffbe0', 0.6), 0.8))
    col, a = w.strokes(items)
    w.lay(a, col)
    hole = ellipse(hx, hy, hr, hr)
    d = cv.window(hole, margin=0.8)
    dm = d.mask(hole, rough=0.10)
    d.over(dm, '#2f1820')
    gx, gy = d.grid()
    d.over(dm * sstep(hy - 0.6, hy - hr, gy + 0.3 * (gx - hx)), '#c39a4c', 0.75)
    d.multiply(dm * (1 - d.soft(nd.shift(dm, (0.5 * d.s, 0.4 * d.s), order=1), 0.12)), '#4a2230', 0.8)
    edge = np.vstack([hole, hole[:1]])
    straws(cv, ribbon(edge, 0.7), 2.6, 0.30, 10, 0, 90, 7, cols, shadow=0.3)
    straws(cv, ribbon(ellipse(cx, cy, R, R * 0.985, 0, 40, 140, 30), 0.6), 3.2, 0.16, 26, 60, 50, 8, cols)


@thing('tula-na', -9.5, -0.7, 9.5, 17.5)
def nest_paper(cv, x=0, y=0):
    """Soft white tissue strips in a tied paper bag."""
    floor_shadow(cv, x, 13, y)
    puff = spline([(x - 5.6, y + 9), (x - 7.2, y + 12), (x - 5.0, y + 15.0), (x - 1.8, y + 15.9), (x + 1.4, y + 16.3), (x + 4.8, y + 15.2), (x + 7.0, y + 12.2), (x + 5.6, y + 9)])
    w = cv.window(puff, margin=1.5)
    w.lay(w.mask(move(puff, 0, -0.6, 0, (0.84, 0.82), about=(x, y + 12)), rough=0.2), '#d9bcb4')
    r = np.random.default_rng(4)
    items = []
    for i in range(190):
        px, py = x + r.normal(0, 3.2), y + 11.6 + r.normal(0, 2.1)
        if ((px - x) / 7) ** 2 + ((py - y - 12) / 4.4) ** 2 > 1:
            continue
        a = r.uniform(0, 360)
        k = r.uniform(-1.4, 1.4)
        q = move(spline([(-2.2, -0.3 * k), (-0.8, 0.55 * k), (0.8, -0.5 * k), (2.2, 0.35 * k)], closed=False), px, py, a, r.uniform(0.7, 1.2))
        items += [(ribbon(q + [0.06, -0.16], 0.85, (0.7, 0.7)), '#a87a7c', 0.5), (ribbon(q, 0.8, (0.8, 0.8)), mix('#ffffff', '#ecd4ca', r.uniform(0, 0.7)), 1.0), (ribbon(q + [0, 0.18], 0.12, (0.2, 0.2)), '#ffffff', 0.8)]
    col, a = w.strokes(items)
    w.lay(a, col)
    bag = spline([(x - 5.4, y + 0.1), (x, y), (x + 5.4, y + 0.1), (x + 6.1, y + 2.4), (x + 5.9, y + 7.0), (x + 4.9, y + 9.8), (x, y + 10.3), (x - 4.9, y + 9.8), (x - 5.9, y + 7.0), (x - 6.1, y + 2.4)])
    b, m = plain(cv, bag, ['#a56a72', '#e7a9a6', '#f9d3c6', '#fff0e2'], 3.2, shadow=0.45, drop=(0.1, -0.2, 0.3), at=(0.36, 0.52, 0.76))
    for i in range(8):
        px = x - 4.2 + i * 1.2
        line(cv, [(px, y + 9.7), (px * 0.985 + 0.015 * x, y + 8.2), (px + r.normal(0, 0.2), y + 6.9 + r.uniform(0, 1))], 0.22, '#b87a80', 0.6, (1, 0.05), clip=bag)
    for off in (0, 0.42):
        line(cv, [(x - 5.4, y + 8.9 + off), (x, y + 8.5 + off), (x + 5.4, y + 8.9 + off)], 0.36, '#8a4a38', taper=(1, 1))
        line(cv, [(x - 5.4, y + 9.0 + off), (x, y + 8.6 + off), (x + 5.4, y + 9.0 + off)], 0.10, '#e6a884', 0.8, taper=(1, 1))
    for s in (-1, 1):
        line(cv, [(x + 0.3, y + 8.7), (x + s * 1.7, y + 9.9), (x + s * 2.3, y + 8.8), (x + 0.3, y + 8.6)], 0.32, '#8a4a38', taper=(1, 1))
        line(cv, [(x + 0.3, y + 8.6), (x + s * 1.0, y + 7.2), (x + s * 1.3, y + 6.3)], 0.30, '#8a4a38', taper=(1, 0.6))
    words(b, 'Tula Na', x, y + 4.7, 2.0, '#6b2238', 'gummy-800-110')
    words(b, 'not cotton: tissue', x, y + 2.9, 0.82, '#6b2238', 'text-650')


# ================================================================ sand, digging, tunnels

@thing('bali-snan', -13, -0.7, 13, 9.4)
def sand_bath(cv, x=0, y=0):
    """A heavy glazed oven dish with sand in it."""
    floor_shadow(cv, x, 22, y)
    body = spline([(x - 8.6, y + 0.25), (x, y + 0.0), (x + 8.6, y + 0.25), (x + 10.4, y + 2.6), (x + 11.2, y + 5.7), (x, y + 4.6), (x - 11.2, y + 5.7), (x - 10.4, y + 2.6)])
    rim = ellipse(x, y + 6.0, 11.3, 1.95)
    clay(cv, rim, '#7fb0b4', 3, 0.5, speckle=0.3, shadow=0.0)
    inner = ellipse(x, y + 5.95, 10.4, 1.6)
    w = cv.window(inner, margin=0.6)
    w.over(w.mask(inner), '#4e7f88')
    heap = spline([(x - 10.2, y + 5.7), (x - 6, y + 6.9), (x - 1, y + 7.9), (x + 4, y + 7.5), (x + 8.2, y + 6.5), (x + 10.2, y + 5.7), (x + 6, y + 4.7), (x, y + 4.4), (x - 6, y + 4.7)])
    sand(cv, heap, 5, bevel=1.6, light=0.06)
    front, m = clay(cv, body, '#8fc0c2', 4, 3.0, speckle=0.45, gloss=0.35, shadow=0.35)
    lip = ribbon(ellipse(x, y + 6.0, 11.0, 1.72, 0, 180, 360, 60), 0.62)
    clay(cv, lip, '#b4d8d6', 6, 0.3, speckle=0.2, shadow=0.35, gloss=0.4)
    gx, gy = front.grid()
    for q in np.linspace(-0.82, 0.82, 11):
        px = x + 10.6 * np.sin(q * 1.25)
        leaf = move(spline([(0, 1.0, 1), (0.42, 0.1), (0, -1.0, 1), (-0.42, 0.1)]), px * 0.985 + x * 0.015, y + 2.9 - 0.75 * np.cos(q * 1.4) + 0.4, 0, (0.95 * np.cos(q * 1.1) + 0.1, 1.15))
        front.over(front.mask(leaf) * m, '#f6ead2', 0.88)
    # her footprints
    for px, py in [(-3.2, 6.75), (-1.6, 7.15), (0.4, 7.0), (2.1, 7.05)]:
        front.multiply(front.mask(ellipse(x + px, y + py, 0.30, 0.14)), '#a87a50', 0.6)


@thing('khoni', -17.5, -0.8, 17.5, 21)
def dig_box(cv, x=0, y=0):
    """A box of coco soil to dig in."""
    floor_shadow(cv, x, 31, y)
    wood(cv, board(x - 14.6, y + 6, x + 14.6, y + 15.6, seed=2), 'pine', 0, 3, 0.4, light=-0.12)
    soil = spline([(x - 14.2, y + 11), (x - 12.5, y + 13.8), (x - 7, y + 15.8), (x - 1, y + 17.6), (x + 5, y + 16.2), (x + 10, y + 14.4), (x + 14.2, y + 13.2), (x + 14.2, y + 8), (x - 14.2, y + 8)])
    w = cv.window(soil, margin=1.5)
    m = w.mask(soil, rough=0.18)
    n = w.slow(0.28, 5)
    w.lay(m, w.tones(w.dome(m, 4), ['#33191c', '#573026', '#7c4a34', '#a56a48'], at=(0.40, 0.56, 0.80), grain=0.11, texture=n))
    straws(cv, move(soil, 0, 0, 0, (0.94, 0.8), about=(x, y + 12)), 1.7, 0.13, 260, 0, 80, 6, ('#a56a48', '#8a5238', '#c08a62', '#5f3426'), bend=30, shadow=0.25)
    hollow(cv, spline([(x + 2.2, y + 13.0), (x + 5.0, y + 12.4), (x + 7.6, y + 13.2), (x + 6.6, y + 15.4), (x + 4.4, y + 15.8), (x + 2.6, y + 14.8)]), 3, '#7a4030')
    for k, (px, h) in enumerate([(-9.0, 4.6), (-7.6, 3.2)]):  # a sprout
        line(cv, [(x + px, y + 14.6), (x + px + 0.2, y + 14.6 + h * 0.6), (x + px + 0.5 - k, y + 14.6 + h)], 0.26, '#5f8a4b', taper=(1, 0.5), lay=True)
        for s in (-1, 1):
            leaf = move(spline([(0, 0, 1), (0.75, 0.55), (2.0, 0.35, 1), (0.8, -0.35)]), x + px + 0.5 - k, y + 14.5 + h, 28 if s > 0 else 152, 0.9)
            plain(cv, leaf, ['#4c7a3c', '#7fae58', '#b6d98a'], 0.5, shadow=0.2)
    wood(cv, board(x - 15.4, y, x + 15.4, y + 11.6, seed=5), 'pine', 0, 7, 0.45, drop=(0.1, -0.3, 0.4))
    wood(cv, board(x - 15.9, y - 0.1, x - 13.7, y + 12.4, seed=6), 'pine', 90, 8, 0.4, drop=(0.4, -0.2, 0.4))
    wood(cv, board(x + 13.7, y - 0.1, x + 15.9, y + 12.4, seed=7), 'pine', 90, 9, 0.4, drop=(-0.3, -0.2, 0.4))
    words(cv.window(rect(x - 12, y + 2, x + 12, y + 10)), 'Khoni', x, y + 6.6, 3.6, '#8b4f2c', 'gummy-800-115', alpha=0.88)
    seed_mark(cv, x, y + 2.9, 0.95, 90)


def tube(cv, x, y):
    """One thick card tube, lying down. Its middle is x, it touches the floor at y."""
    L, R, r = x - 14.6, x + 13.4, 4.15
    cy = y + r
    shape = np.vstack([ellipse(L, cy, 1.5, r, 0, 90, 270, 30), [[R, cy - r], [R, cy + r]]])
    win, m = plain(cv, shape, ['#6f4634', '#a97751', '#cf9f70', '#ecc898'], 4.0, at=(0.38, 0.54, 0.78), drop=(0.2, -0.45, 0.45), shadow=0.45)
    gx, gy = win.grid()
    q = (gx - x) + 0.62 * np.sqrt(np.clip(r ** 2 - (gy - cy) ** 2, 0, None)) + (gy - cy) * 0.75
    seam = np.abs(np.mod(q, 7.5) - 3.75)
    win.multiply(m * sstep(0.16, 0.05, seam), '#8a5a4a', 0.7)
    win.glow(m * sstep(0.22, 0.10, np.abs(seam - 0.22)), '#ffe8c4', 0.25)
    plain(cv, ellipse(R, cy, 1.62, r), ['#a97751', '#dcb283', '#f6d9ac'], 0.4, shadow=0)
    hole = ellipse(R + 0.06, cy, 1.18, r - 0.62)
    d = cv.window(hole, margin=0.4)
    dm = d.mask(hole)
    d.over(dm, '#33191f')
    d.over(dm * sstep(cy, cy - r + 0.8, d.grid()[1]), '#9a6244', 0.85)


@thing('nol', -17.5, -0.7, 17.5, 16.4)
def tubes(cv, x=0, y=0):
    """Three thick card tubes."""
    floor_shadow(cv, x, 31, y)
    tube(cv, x - 0.6, y + 7.0)
    tube(cv, x + 0.8, y)


@thing('nol-one', -16.5, -0.7, 16.5, 9)
def one_tube(cv, x=0, y=0):
    """For the home builder: a passage from the wheel to her burrow."""
    tube(cv, x, y)


@thing('piri', -17.5, -0.8, 17.5, 17)
def platform(cv, x=0, y=0, h=15, w=32):
    """A low stool that carries the wheel, so the bedding round it can be deep."""
    floor_shadow(cv, x, w, y)
    L, R = x - w / 2, x + w / 2
    for q in (L + 5.2, R - 5.2):
        wood(cv, board(q - 1.0, y + 0.1, q + 1.0, y + h - 1.6, seed=abs(int(q))), 'walnut', 90, 5, 0.4, light=-0.10, shadow=0)
    for q in (L + 2.4, R - 2.4):
        wood(cv, board(q - 1.3, y - 0.05, q + 1.3, y + h - 1.6, seed=3 + abs(int(q))), 'birch', 90, 6, 0.4)
    brace = spline([(L + 3.4, y + h - 5.0), (x, y + h - 3.4), (R - 3.4, y + h - 5.0), (R - 3.4, y + h - 1.4), (L + 3.4, y + h - 1.4)], tension=0.7)
    wood(cv, brace, 'birch', 0, 9, 0.3, light=-0.04)
    wood(cv, board(L, y + h - 2.1, R, y + h, r=0.4, seed=5), 'birch', 0, 7, 0.45, drop=(0.1, -0.7, 0.6))
    top = np.array([[L + 0.2, y + h - 0.05], [R - 0.2, y + h - 0.05], [R - 1.8, y + h + 1.5], [L + 1.8, y + h + 1.5]])
    wood(cv, top, 'birch', 0, 8, 0.2, shadow=0, light=0.16)
