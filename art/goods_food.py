"""Food and bowls, things to chew, and care."""
import numpy as np
from scipy import ndimage as nd

from engine import capsule, ellipse, mix, move, rect, rgb, ribbon, spline, sstep
from goods import board, floor_shadow, seed_mark, thing
from goods_rest import sack
from materials import PLUM, WOODS, clay, cork, glass, grain_of, line, mix_of_seeds, plain, sand, shine, straws, sunflower, wire, wood, words


# ================================================================ food

def spill(cv, x, y, w, count, size, kinds, sunflowers, seed):
    """A handful of the mix in front of the pack."""
    r = np.random.default_rng(seed)
    for i in range(count):
        px = x + r.normal(0, w / 3.2)
        py = y + abs(r.normal(0, 0.45)) * max(0.2, 1 - abs(px - x) / w) + 0.35
        if r.random() < sunflowers:
            sunflower(cv, px, py, size * 2.0, r.uniform(50, 130) * (1 if r.random() < 0.5 else -1), 0.4)
        else:
            grain_of(cv, px, py, kinds[r.integers(len(kinds))], size * r.uniform(0.8, 1.1), r.uniform(0, 360), r)


@thing('boro-bhoj', -13, -1.4, 13, 26.5)
def mix_syrian(cv, x=0, y=0):
    kinds = ('oat', 'corn', 'pea', 'wheat', 'pumpkin', 'oat')
    sack(cv, x - 0.6, y, 17, 25, '#f7c23c', 'Boro Bhoj', '1 kg', lambda c, p: mix_of_seeds(c, p, 0.62, 330, kinds, 0.26, 3), 13, sub='seed mix for Syrians')
    spill(cv, x + 3.6, y - 0.2, 6.5, 30, 0.62, kinds, 0.4, 5)


@thing('chhoto-bhoj', -13, -1.4, 13, 26.5)
def mix_dwarf(cv, x=0, y=0):
    kinds = ('oat', 'wheat', 'flax', 'flax', 'wheat', 'pea')
    sack(cv, x - 0.6, y, 17, 25, '#9cc56a', 'Chhoto Bhoj', '1 kg', lambda c, p: mix_of_seeds(c, p, 0.42, 620, kinds, 0.04, 4), 14, sub='seed mix for dwarfs')
    spill(cv, x + 3.6, y - 0.2, 6.5, 44, 0.42, kinds, 0.06, 6)


def jar(cv, x, y, w, h, fill, lid='#e57b8d', label=None, sub=None):
    """A glass jar with a screw lid."""
    floor_shadow(cv, x, w, y)
    L, R = x - w / 2, x + w / 2
    body = spline([(L + 0.6, y + 0.1), (x, y), (R - 0.6, y + 0.1), (R, y + 1.0), (R, y + h * 0.70), (R - 0.7, y + h * 0.80), (L + 0.7, y + h * 0.80), (L, y + h * 0.70), (L, y + 1.0)], tension=0.7)
    b = cv.window(body, margin=0.8)
    m = b.mask(body)
    b.lay(m, '#e9ddd0', 0.45)
    fill(cv, move(body, 0, -0.02 * h, 0, (0.93, 0.86), about=(x, y + 0.3 * h)))
    glass(cv, body, '#eaf4f0', 0.10, 0.75)
    b.multiply(m * sstep(0.30 * w, 0.52 * w, np.abs(b.grid()[0] - x)), '#9a7a86', 0.45)
    shine(cv, [(L + 0.10 * w, y + 0.14 * h), (L + 0.085 * w, y + 0.4 * h), (L + 0.12 * w, y + 0.70 * h)], 0.06 * w, 0.75, clip=body)
    shine(cv, [(R - 0.10 * w, y + 0.3 * h), (R - 0.09 * w, y + 0.6 * h)], 0.025 * w, 0.55, clip=body)
    neck = rect(L + 0.9, y + h * 0.78, R - 0.9, y + h * 0.86)
    plain(cv, neck, ['#9f8f98', '#cfc4c6', '#f3ece8'], 0.4, shadow=0)
    top = spline([(L + 0.5, y + h * 0.81), (R - 0.5, y + h * 0.81), (R - 0.3, y + h * 0.84), (R - 0.4, y + h * 0.965), (R - 1.0, y + h), (L + 1.0, y + h), (L + 0.4, y + h * 0.965), (L + 0.3, y + h * 0.84)], tension=0.6)
    base = rgb(lid)
    t, tm = plain(cv, top, [mix(base, '#4a1f33', 0.5), mix(base, '#4a1f33', 0.15), base, mix(base, '#ffffff', 0.45)], 0.8, drop=(0.1, -0.25, 0.25), at=(0.36, 0.52, 0.76))
    gx = t.grid()[0]
    t.multiply(tm * (np.mod(gx - x, 0.62) < 0.2) * sstep(y + h * 0.955, y + h * 0.94, t.grid()[1]), '#a86a7a', 0.6)
    if label:
        tag = spline([(x - 0.36 * w, y + 0.20 * h), (x + 0.36 * w, y + 0.20 * h), (x + 0.37 * w, y + 0.36 * h), (x + 0.36 * w, y + 0.53 * h), (x - 0.36 * w, y + 0.53 * h), (x - 0.37 * w, y + 0.36 * h)], tension=0.55)
        g, gm = plain(cv, tag, ['#c7a698', '#f3dcc4', '#fff4e0'], 0.5, shadow=0.3, at=(0.36, 0.52))
        words(g, label, x, y + 0.40 * h, 0.105 * h, '#4a1f2e', 'gummy-800-105')
        if sub:
            words(g, sub, x, y + 0.27 * h, 0.052 * h, '#4a1f2e', 'text-650')


@thing('poka', -6.6, -0.6, 6.6, 12.6)
def worms(cv, x=0, y=0):
    def fill(c, p):
        r = np.random.default_rng(3)
        w = c.window(p, margin=1)
        m = w.mask(p)
        w.lay(m, '#8a5632')
        q0, q1 = p.min(0), p.max(0)
        items = []
        for i in range(260):
            px, py = r.uniform(q0[0], q1[0]), r.uniform(q0[1], q1[1] - 0.6)
            a = r.uniform(0, 360)
            L = r.uniform(0.8, 1.25)
            body = move(spline([(-L, 0), (-L * 0.3, 0.32 * r.choice([-1, 1])), (L * 0.4, 0.1), (L, 0.0)], closed=False), px, py, a)
            col = mix('#d99a4a', '#8a4f28', r.uniform(0, 0.65))
            items += [(ribbon(body + [0.03, -0.08], 0.34, (0.6, 0.6)), PLUM, 0.45), (ribbon(body, 0.32, (0.7, 0.6)), col, 1.0), (ribbon(body + [0, 0.05], 0.10, (0.3, 0.3)), mix(col, '#ffe6ac', 0.65), 0.85)]
            for t in np.linspace(0.15, 0.85, 6):
                i0 = int(t * (len(body) - 2))
                d = body[i0 + 1] - body[i0]
                n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
                items.append((ribbon(np.array([body[i0] - n * 0.14, body[i0] + n * 0.14]), 0.05, (1, 1)), '#6b3a22', 0.6))
        col, a = w.strokes(items)
        w.lay(a * m, col)
    jar(cv, x, y, 10, 12, fill, '#e8a02c', 'Poka', 'dried mealworms')


@thing('kaun', -15.5, -1, 15.5, 13)
def millet(cv, x=0, y=0):
    """Five sprays of foxtail millet, tied with string."""
    r = np.random.default_rng(8)
    items = []
    floor_shadow(cv, x - 1, 24, y)
    for k, (tip, lean) in enumerate([((-12.2, 2.2), 1.6), ((-10.6, 8.8), 3.4), ((-12.8, 5.6), 2.2), ((-9.2, 1.6), 0.4), ((-7.6, 5.4), 2.0)]):
        root, knotp = np.array([x + 13.2, y + 4.6 + (k - 2) * 0.75]), np.array([x + 6.5, y + 3.6 + (k - 2) * 0.10])
        end = np.array([x + tip[0], y + tip[1]])
        mid = (knotp + end) / 2 + [1.0, lean]
        stem = spline([tuple(root), tuple(knotp), tuple(mid), tuple(end)], closed=False, step=30)
        items += [(ribbon(stem + [0.05, -0.12], 0.36, (1, 0.6)), PLUM, 0.35), (ribbon(stem, 0.30, (1, 0.6)), '#b9983f', 1.0), (ribbon(stem + [0, 0.05], 0.09, (1, 0.5)), '#f0dc92', 0.9)]
        head = stem[int(len(stem) * 0.47):]
        for i in range(330):
            t = r.beta(1.15, 1.0)
            j = min(int(t * (len(head) - 1)), len(head) - 2)
            d = head[j + 1] - head[j]
            d /= np.linalg.norm(d) + 1e-9
            n = np.array([-d[1], d[0]])
            wide = 1.18 * np.sin(np.pi * (0.12 + 0.84 * t)) ** 0.55
            u = r.uniform(-1, 1)
            p = head[j] + n * u * wide + d * r.normal(0, 0.1)
            lit = np.clip(0.62 + (n[1] * u) * 0.5, 0, 1)
            c = mix(mix('#a9752f', '#e2b24a', lit), '#fff0b8', max(0, lit - 0.72) * 1.5)
            s = r.uniform(0.21, 0.30)
            items += [(move(ellipse(0, 0, s, s * 0.82, 0, n=12), p[0] + 0.03, p[1] - 0.09), '#5a3626', 0.5), (move(ellipse(0, 0, s, s * 0.82, 0, n=12), p[0], p[1]), c, 1.0), (move(ellipse(0, 0, s * 0.36, s * 0.26, 0, n=8), p[0] - 0.05, p[1] + 0.07), '#fff6d0', 0.85)]
            if r.random() < 0.16:
                e = p + (n * np.sign(u) * 0.8 + d * 0.5) * r.uniform(0.6, 1.1)
                items.append((ribbon(np.array([p, e]), 0.045, (1, 0.2)), '#d9b75c', 0.8))
    col, a = cv.strokes(items)
    cv.lay(a, col)
    for off in (-0.32, 0.0, 0.32):
        line(cv, [(x + 6.5 + off, y + 2.4), (x + 6.35 + off, y + 3.6), (x + 6.5 + off, y + 4.9)], 0.32, '#a14a58', taper=(1, 1))
        line(cv, [(x + 6.5 + off - 0.05, y + 2.5), (x + 6.3 + off, y + 3.6), (x + 6.45 + off, y + 4.8)], 0.09, '#f0a3a8', 0.9, taper=(1, 1))


def bowl(cv, x, y, w, h, colour, fill=None, stripes=True, inside='#fff2dc', gloss=0.4, seed=0):
    """A heavy round bowl, seen a little from above."""
    r = w / 2
    ry = r * 0.17
    floor_shadow(cv, x, w * 0.92, y)
    clay(cv, ellipse(x, y + h, r, ry), mix(colour, '#fff2dc', 0.35), 2, 0.25, speckle=0.1, shadow=0)
    inner = ellipse(x, y + h - 0.02 * h, r * 0.90, ry * 0.80)
    c = cv.window(inner, margin=0.5)
    m = c.mask(inner)
    c.over(m, mix(inside, '#7c4a55', 0.45))
    c.over(m * sstep(y + h + ry * 0.6, y + h - ry, c.grid()[1]), inside)
    if fill:
        fill(cv, x, y + h, r * 0.86, ry)
    body = spline([(x - r * 0.62, y + 0.04 * h), (x, y), (x + r * 0.62, y + 0.04 * h), (x + r * 0.88, y + h * 0.36), (x + r, y + h * 0.98), (x + r * 0.55, y + h - ry * 0.86), (x, y + h - ry * 1.02), (x - r * 0.55, y + h - ry * 0.86), (x - r, y + h * 0.98), (x - r * 0.88, y + h * 0.36)])
    b, bm = clay(cv, body, colour, seed, h * 0.75, speckle=0.35, shadow=0.3, gloss=gloss)
    if stripes:
        gx, gy = b.grid()
        u = np.arcsin(np.clip((gx - x) / (r * (0.70 + 0.30 * np.clip((gy - y) / h, 0, 1))), -1, 1)) / np.pi
        k = np.abs(np.mod(u * 13 + 0.5, 1) - 0.5)
        band = sstep(y + 0.12 * h, y + 0.20 * h, gy) * sstep(y + 0.74 * h, y + 0.66 * h, gy - ry * 0.0)
        b.over(bm * band * sstep(0.16, 0.12, k), '#2b1d20', 0.82)
    lip = ribbon(ellipse(x, y + h, r * 0.955, ry * 0.90, 0, 180, 360, 50), 0.09 * r)
    clay(cv, lip, mix(colour, '#fff2dc', 0.45), 3, 0.12, speckle=0, shadow=0.25, gloss=gloss)


@thing('bati', -5.2, -0.5, 5.2, 5.6)
def food_bowl(cv, x=0, y=0, colour='#f7c23c'):
    def fill(c, cx, cy, r, ry):
        heap = spline([(cx - r, cy - 0.1), (cx - r * 0.5, cy + 0.55), (cx, cy + 0.95), (cx + r * 0.5, cy + 0.6), (cx + r, cy - 0.1), (cx + r * 0.5, cy - ry), (cx, cy - ry * 1.1), (cx - r * 0.5, cy - ry)])
        plain(c, heap, ['#6d4030', '#a9773f', '#d9a95c'], 0.8, shadow=0)
        mix_of_seeds(c, heap, 0.40, 210, ('oat', 'corn', 'pea', 'wheat', 'pumpkin'), 0.28, 6)
    bowl(cv, x, y, 8.6, 3.9, colour, fill)


@thing('bati-pink', -5.2, -0.5, 5.2, 5.6)
def food_bowl_pink(cv, x=0, y=0):
    food_bowl(cv, x, y, '#ef8f9d')


@thing('bati-leaf', -5.2, -0.5, 5.2, 5.6)
def food_bowl_leaf(cv, x=0, y=0):
    food_bowl(cv, x, y, '#8fb05c')


@thing('pukur', -5.0, -0.5, 5.0, 3.9)
def water_dish(cv, x=0, y=0):
    def fill(c, cx, cy, r, ry):
        p = ellipse(cx, cy - 0.12, r * 1.0, ry * 0.86)
        w = c.window(p, margin=0.4)
        m = w.mask(p)
        w.over(m, '#8fc6d4', 0.92)
        g = w.grid()
        w.over(m * sstep(cy + ry, cy - ry * 0.4, g[1]), '#d8f0f0', 0.55)
        shine(c, [(cx - r * 0.6, cy + 0.05), (cx - r * 0.2, cy + 0.20), (cx + r * 0.25, cy + 0.20)], 0.14, 0.9)
        shine(c, [(cx + r * 0.2, cy - 0.32), (cx + r * 0.55, cy - 0.22)], 0.08, 0.8)
    bowl(cv, x, y, 8.0, 2.6, '#4f93a8', fill, stripes=False, inside='#cfeaea')
    front = [(-2.6, 0), (-1.3, -0.1), (0, -0.14), (1.3, -0.1), (2.6, 0)]
    for px, dy in front:
        drop = move(spline([(0, 0.55, 1), (0.30, -0.05), (0.20, -0.38), (0, -0.45), (-0.20, -0.38), (-0.30, -0.05)]), x + px, y + 1.05 + dy)
        w = cv.window(drop, margin=0.2)
        w.over(w.mask(drop), '#f6ead2', 0.9)


@thing('fota', -7.5, -0.7, 7.5, 25)
def bottle(cv, x=0, y=0):
    """A glass bottle on its own wooden stand, the spout low enough for a dwarf."""
    floor_shadow(cv, x, 12, y)
    wood(cv, board(x - 6, y, x + 6, y + 1.5, r=0.3, seed=4), 'birch', 0, 3, 0.4)
    wood(cv, board(x - 5.2, y + 1.2, x - 3.4, y + 22.5, seed=5), 'birch', 90, 4, 0.4)
    body = spline([(x - 2.0, y + 9.2), (x + 0.4, y + 8.4), (x + 2.8, y + 9.2), (x + 3.7, y + 11.0), (x + 3.7, y + 20.8), (x + 2.6, y + 22.9), (x - 1.8, y + 22.9), (x - 2.9, y + 20.8), (x - 2.9, y + 11.0)], tension=0.7)
    b = cv.window(body, margin=1)
    m = b.mask(body)
    b.shadow(m, 0.2, -0.3, 0.3, 0.35)
    b.lay(m, '#d8ecec', 0.42)
    water = np.vstack([[[x - 4, y + 7], [x + 5, y + 7], [x + 5, y + 18.6]], spline([(x + 5, y + 18.6), (x + 0.4, y + 18.4), (x - 4, y + 18.6)], closed=False)])
    b.lay(b.mask(water) * m, '#8fc9d8', 0.72)
    b.over(b.mask(ribbon(np.array([[x - 3, y + 18.5], [x + 3.7, y + 18.5]]), 0.22)) * m, '#e8fafa', 0.9)
    glass(cv, body, '#f2fbfa', 0.05, 0.8)
    b.multiply(m * sstep(2.2, 3.5, np.abs(b.grid()[0] - x - 0.4)), '#6f8a9a', 0.4)
    for k in range(5):
        line(cv, [(x + 1.7, y + 11.4 + k * 1.5), (x + (2.9 if k % 2 == 0 else 2.5), y + 11.4 + k * 1.5)], 0.13, '#3a5a68', 0.8, taper=(1, 1))
    shine(cv, [(x - 2.0, y + 11.0), (x - 2.15, y + 15), (x - 1.8, y + 21.2)], 0.55, 0.8, clip=body)
    cap = spline([(x - 2.2, y + 9.9), (x + 3.0, y + 9.9), (x + 2.7, y + 7.6), (x + 1.4, y + 6.9), (x - 0.6, y + 6.9), (x - 1.9, y + 7.6)], tension=0.65)
    plain(cv, cap, ['#8f3f56', '#d5647a', '#ef8b99', '#ffc2bf'], 0.8, at=(0.36, 0.52, 0.76))
    wire(cv, [(x + 0.4, y + 7.1), (x + 0.5, y + 5.4), (x + 1.5, y + 3.9), (x + 2.9, y + 3.3)], 0.72, smooth=True, taper=(1, 0.8))
    plain(cv, ellipse(x + 3.05, y + 3.25, 0.30), ['#6a6270', '#c9c0c6', '#ffffff'], 0.25, shadow=0.2)
    for h in (12.4, 20.2):
        line(cv, [(x - 4.4, y + h), (x - 0.5, y + h - 0.35), (x + 3.75, y + h)], 0.62, '#7a4a34', taper=(1, 1), lay=True)
        line(cv, [(x - 4.4, y + h + 0.15), (x - 0.5, y + h - 0.2), (x + 3.75, y + h + 0.15)], 0.14, '#c08a62', 0.9, taper=(1, 1))


# ================================================================ chewing

@thing('apel-dal', -10, -0.6, 10, 9.8)
def apple_sticks(cv, x=0, y=0):
    """A bundle of apple twigs with the bark on."""
    floor_shadow(cv, x, 17, y)
    r = np.random.default_rng(3)
    for k, (h, a, rad) in enumerate([(1.0, 2, 0.95), (1.1, -4, 0.85), (2.7, 3, 0.9), (2.6, -3, 0.8), (4.3, 1, 0.95), (4.2, -6, 0.75), (5.7, 4, 0.8), (6.6, -2, 0.7)]):
        L = r.uniform(7.0, 8.3)
        dx = r.uniform(-0.9, 0.9) + (0.7 if k % 2 else -0.7)
        mid = spline([(-L, 0), (-L * 0.4, r.uniform(-0.3, 0.3)), (L * 0.3, r.uniform(-0.3, 0.3)), (L, 0)], closed=False)
        c = move(mid, x + dx, y + h, a)
        p = ribbon(c, np.array([rad * 1.7, rad * 1.95, rad * 1.7, rad * 1.8, rad * 1.5]))
        w = cv.window(p, margin=1)
        m = w.mask(p, rough=0.05, seed=k)
        w.shadow(m, 0.12, -0.3, 0.22, 0.5)
        n = w.streak(a, 1.6, 0.09, k)
        base = rgb(('#8a5140', '#9a5f48', '#7c4a3c')[k % 3])[None, None, :] * (1 + 0.09 * n[..., None])
        w.lay(m, np.clip(w.tones(w.dome(m, rad), [base * rgb('#6f4a5a'), base * rgb('#bb938c'), base, 1 - (1 - base) * (1 - rgb('#ffd0a0') * 0.34)], at=(0.38, 0.52, 0.74), grain=0.07, texture=n), 0, 1))
        for q in range(5):  # the small pores of apple bark
            t = c[r.integers(4, len(c) - 4)]
            w.over(w.mask(ellipse(t[0], t[1] + r.uniform(-0.4, 0.4), 0.20, 0.07, a + 90)) * m, '#e2b08c', 0.8)
        for e, s in ((c[0], -1), (c[-1], 1)):
            cut = ellipse(e[0] + s * 0.05, e[1], rad * 0.42, rad * (0.84 if s < 0 else 0.74), a)
            plain(cv, cut, ['#b9895a', '#eccb96', '#fbe8c2'], 0.3, shadow=0)
            line(cv, [tuple(q) for q in ellipse(e[0] + s * 0.05, e[1], rad * 0.24, rad * 0.46, a, 0, 330, 14)], 0.07, '#b9793f', 0.7)
    for off in (-0.55, 0.0, 0.55):
        line(cv, [(x + off - 0.2, y + 0.25), (x + off - 0.5, y + 3.8), (x + off - 0.1, y + 7.5)], 0.46, '#c99a5a', taper=(1, 1))
        line(cv, [(x + off - 0.3, y + 0.35), (x + off - 0.6, y + 3.8), (x + off - 0.2, y + 7.4)], 0.13, '#fbe0aa', 0.9, taper=(1, 1))
    for s in (-1, 1):
        line(cv, [(x - 0.3, y + 4.4), (x + s * 1.9, y + 6.0), (x + s * 2.6, y + 4.6), (x - 0.2, y + 4.2)], 0.38, '#c99a5a', taper=(1, 1))
        line(cv, [(x - 0.3, y + 4.2), (x + s * 1.2, y + 2.6), (x + s * 1.8, y + 1.5)], 0.36, '#c99a5a', taper=(1, 0.7))


@thing('dhundul', -8.5, -0.6, 8.5, 9.6)
def loofah(cv, x=0, y=0):
    """Three slices of loofah, with the holes where the seeds were."""
    floor_shadow(cv, x, 14, y)
    r = np.random.default_rng(5)
    for k, (cx, cy, R, t) in enumerate([(-3.9, 3.6, 3.55, 1.5), (3.9, 3.4, 3.35, 1.5), (0.1, 4.6, 3.75, 1.7)]):
        cx, cy = cx + x, cy + y
        side = np.vstack([ellipse(cx, cy, R, R, 0, 90, 270, 40), ellipse(cx + t * 0.0, cy, R, R, 0, 270, 450, 40)])
        back = ellipse(cx + 0.55, cy + 0.30, R, R)
        plain(cv, back, ['#8f6d34', '#bf9a50', '#dcbf78'], 1.0, shadow=0.45, drop=(0.2, -0.3, 0.3))
        w, m = plain(cv, side, ['#b3904c', '#e2c784', '#f6e6b4'], 0.6, shadow=0.0, at=(0.38, 0.56))
        items = []
        for i in range(420):
            a, d = r.uniform(0, 2 * np.pi), R * np.sqrt(r.uniform(0, 0.96))
            px, py = cx + np.cos(a) * d, cy + np.sin(a) * d
            g = a + np.pi / 2 + r.normal(0, 0.8)
            L = r.uniform(0.5, 1.3)
            q = spline([(px - np.cos(g) * L / 2, py - np.sin(g) * L / 2), (px + r.normal(0, 0.12), py + r.normal(0, 0.12)), (px + np.cos(g) * L / 2, py + np.sin(g) * L / 2)], closed=False)
            c = mix('#fff4cc', '#b08a44', r.uniform(0, 0.8))
            items += [(ribbon(q + [0.03, -0.07], 0.12, (0.6, 0.6)), '#6b4a2c', 0.4), (ribbon(q, 0.11, (0.6, 0.6)), c, 1.0)]
        col, al = w.strokes(items)
        w.over(al * m, col)
        for j in range(3):
            a = np.radians(90 + j * 120 + k * 25)
            hx, hy = cx + np.cos(a) * R * 0.46, cy + np.sin(a) * R * 0.46
            hole = move(spline([(0, 0.62), (0.42, 0.25), (0.34, -0.42), (0, -0.60), (-0.34, -0.42), (-0.42, 0.25)]), hx, hy, np.degrees(a) - 90, R * 0.42)
            h = w.mask(hole, rough=0.05, seed=j)
            w.over(h, '#5a3a2a', 0.95)
            w.over(h * (1 - w.soft(nd.shift(h, (-0.18 * w.s, 0.1 * w.s), order=1), 0.06)), '#c69f58', 0.9)
        rim = ribbon(np.vstack([side, side[:1]]), 0.26)
        w.over(w.mask(rim, rough=0.03) * m, '#f3dfa6', 0.75)


@thing('gola', -4.6, -0.5, 4.6, 8.9)
def willow_ball(cv, x=0, y=0):
    """A ball woven from willow twigs: great circles round a sphere, you look right through it."""
    floor_shadow(cv, x, 6.0, y)
    R, cx, cy = 3.75, x, y + 3.9
    r = np.random.default_rng(11)
    twigs = []
    for k in range(9):
        axis = np.array([np.cos(k * 2.4) * np.sin(0.5 + k * 0.29), np.sin(k * 2.4) * np.sin(0.5 + k * 0.29), np.cos(0.5 + k * 0.29)])
        u = np.cross(axis, [0.3, 0.9, 0.2])
        u /= np.linalg.norm(u)
        v = np.cross(axis, u)
        t = np.linspace(0, 2 * np.pi, 121)
        for j, off in enumerate((-0.42, -0.14, 0.14, 0.42)):
            rad = np.sqrt(R ** 2 - off ** 2) * r.uniform(0.985, 1.01)
            p3 = np.outer(np.cos(t), u) * rad + np.outer(np.sin(t), v) * rad + axis * off
            twigs.append((p3, (k * 3 + j) % 4))
    tones = ('#b8743c', '#cf9150', '#a5602f', '#dba765')
    for front in (False, True):
        parts = []
        for p3, c in twigs:
            z = p3[:, 2]
            inside = z >= 0 if front else z < 0
            cuts = np.flatnonzero(np.diff(inside.astype(int))) + 1
            for seg in np.split(np.arange(len(z)), cuts):
                if len(seg) > 3 and inside[seg[0]]:
                    for piece in np.array_split(seg, max(1, len(seg) // 14)):
                        q = np.arange(piece[0], min(piece[-1] + 2, len(z)))
                        if len(q) > 1:
                            parts.append((z[q].mean() + r.normal(0, 0.35), p3[q, :2] + [cx, cy], c))
        parts.sort(key=lambda e: e[0])
        items = []
        for z, q, c in parts:
            mid = q[len(q) // 2]
            lit = np.clip(0.60 + ((cx - mid[0]) * 0.42 + (mid[1] - cy) * 0.66) / R * 0.52, 0, 1) - (0 if front else 0.42)
            col = mix(tones[c], '#33181f', np.clip(0.72 - lit, 0, 0.75))
            col = mix(col, '#ffe6b4', np.clip(lit - 0.72, 0, 0.4) * 1.2)
            items += [(ribbon(q + [0.05, -0.13], 0.36, (1, 1)), '#2f1820', 0.42 if front else 0.2),
                      (ribbon(q, 0.30, (1, 1)), col, 1.0),
                      (ribbon(q + [-0.02, 0.06], 0.07, (1, 1)), mix(col, '#fff0cc', 0.55), 0.75 if front else 0.2)]
        col, al = cv.strokes(items)
        cv.lay(al, col)
    for px, py, a in [(-2.9, 1.9, 150), (2.6, 2.4, 40), (3.3, -1.2, -25)]:  # ends that stick out
        e = np.array([[cx + px, cy + py], [cx + px + np.cos(np.radians(a)) * 0.8, cy + py + np.sin(np.radians(a)) * 0.8]])
        line(cv, [tuple(q) for q in e], 0.26, '#a5602f', taper=(1, 0.8), lay=True)


@thing('daantal', -8.2, -0.5, 8.2, 8.6)
def chews(cv, x=0, y=0):
    """Four hard chews made of vegetable starch, in the shape of a seed."""
    floor_shadow(cv, x, 13.4, y + 0.15)
    for k, (cx, cy, a, c) in enumerate([(0.5, 4.15, 80, '#d9b27a'), (-4.1, 2.35, 38, '#8fae4e'), (4.4, 2.2, -44, '#e08a3c'), (0.1, 1.55, 93, '#b5533c')]):
        s = 2.75
        put = lambda p: move(p, x + cx, y + cy, a, s)
        shape = put(spline([(0, 1.05), (0.34, 0.62), (0.56, -0.15), (0.40, -0.80), (0, -1.0), (-0.40, -0.80), (-0.56, -0.15), (-0.34, 0.62)]))
        w, m = plain(cv, shape, [mix(c, '#4a1f33', 0.55), mix(c, '#4a1f33', 0.18), rgb(c), mix(c, '#fff2d0', 0.42)], 1.15, at=(0.36, 0.52, 0.76), drop=(0.15, -0.35, 0.3), shadow=0.5, grain=0.07)
        for q in (-0.62, -0.22, 0.22, 0.62):
            rib = put(ribbon(spline([(q * 0.35, 0.74), (q * 0.78, 0.0), (q * 0.58, -0.76)], closed=False), 0.10, (0.1, 0.1)))
            w.multiply(w.soft(w.mask(rib), 0.05) * m, '#8a4a50', 0.6)
            w.glow(w.soft(w.mask(move(rib, -0.12, 0.10)), 0.05) * m, '#fff0c8', 0.35)
        dots = sstep(1.9, 2.4, w.slow(0.10, k))
        w.multiply(dots * m, '#8a5a50', 0.6)


@thing('bakol', -12.5, -0.7, 12.5, 11)
def cork_log(cv, x=0, y=0):
    """A half pipe of cork bark: a bridge to climb and a roof to hide under."""
    floor_shadow(cv, x, 21, y)
    r2 = np.random.default_rng(12)
    outer = [(x + 10.6 * np.cos(np.radians(a)) * (1 + r2.normal(0, 0.010)), y + 0.2 + 9.5 * np.sin(np.radians(a)) * (1 + r2.normal(0, 0.014))) for a in np.linspace(2, 178, 15)]
    inner = [(x - 0.5 + 7.5 * np.cos(np.radians(a)), y + 0.1 + 6.5 * np.sin(np.radians(a)) * (1 + r2.normal(0, 0.015))) for a in np.linspace(178, 2, 13)]
    back = spline([(x - 9.4, y + 0.25, 1)] + [(x - 0.4 + 8.6 * np.cos(np.radians(a)), y + 0.4 + 7.4 * np.sin(np.radians(a))) for a in np.linspace(172, 8, 9)] + [(x + 8.6, y + 0.25, 1)])
    w = cv.window(back, margin=1)
    b = w.mask(back)
    w.lay(b, '#33191f')
    w.over(b * sstep(y + 3.2, y + 0.2, w.grid()[1]), '#8a5038', 0.75)
    shape = spline([(p[0], p[1]) for p in outer + inner], tension=0.6)
    w = cv.window(shape, margin=1.5)
    m = w.mask(shape, rough=0.16)
    w.shadow(m, 0.2, -0.45, 0.4, 0.4)
    gx, gy = w.grid()
    ang = np.degrees(np.arctan2(gy - y, gx - x)) + 90
    n = w.streak(ang, 1.8, 0.20, 4)
    big = w.slow(0.8, 6)
    base = rgb('#a5744c')[None, None, :] * (1 + 0.08 * n[..., None] + 0.06 * big[..., None])
    w.lay(m, np.clip(w.tones(w.dome(m, 2.2), [base * rgb('#66434f'), base * rgb('#b68c86'), base, 1 - (1 - base) * (1 - rgb('#ffd9a0') * 0.34)], at=(0.38, 0.52, 0.74), grain=0.09, soft=0.06, texture=n), 0, 1))
    cracks = sstep(0.95, 1.3, w.streak(ang + 82, 1.5, 0.22, 8) - 0.3 * big)
    w.multiply(m * cracks, '#53303c', 0.8)
    w.glow(m * np.clip(nd.shift(cracks, (0.12 * w.s, 0)) - cracks, 0, 1), '#ffe2b4', 0.4)
    # a bit of moss on the left
    moss = spline([(x - 9.8, y + 4.2), (x - 8.2, y + 6.6), (x - 5.6, y + 8.6), (x - 6.4, y + 6.6), (x - 8.2, y + 4.2)])
    k = w.furry(w.mask(moss), w.slow(0.22, 9), 2.2, 0.3, 0.25) * m
    w.over(k, w.tones(w.dome(m, 2.2), ['#4c6a35', '#79a04c', '#b0cf78'], at=(0.46, 0.70), grain=0.12, texture=w.slow(0.16, 10)), 0.95)


# ================================================================ care

@thing('palki', -17, -0.8, 17, 24.5)
def carrier(cv, x=0, y=0):
    """A hard carrier for the way to the vet: solid tray, clear lid with slots, a handle."""
    floor_shadow(cv, x, 29, y)
    L, R = x - 14.5, x + 14.5
    lid = spline([(L + 0.6, y + 9.6), (R - 0.6, y + 9.6), (R - 1.2, y + 15.5), (R - 3.2, y + 18.6), (x, y + 19.2), (L + 3.2, y + 18.6), (L + 1.2, y + 15.5)], tension=0.65)
    w = cv.window(lid, margin=1)
    m = w.mask(lid)
    w.lay(m, '#e8d9d4', 0.55)
    # bedding and a little house can be seen through it
    straws(cv, rect(L + 2, y + 9.4, R - 2, y + 11.6), 4, 0.28, 160, 0, 30, 3, ('#fff4dc', '#f3dcba', '#fffdf6', '#e8d4a8'))
    clay(cv, spline([(x + 3, y + 10.4), (x + 10.4, y + 10.4), (x + 10.2, y + 13.2), (x + 6.7, y + 15.6), (x + 3.2, y + 13.2)]), '#cf7a52', 3, 2.2)
    d = cv.window(ellipse(x + 6.6, y + 12.0, 1.6), margin=0.4)
    d.over(d.mask(ellipse(x + 6.6, y + 12.0, 1.55, 1.5)), '#33191f')
    glass(cv, lid, '#f3f3ef', 0.20, 0.9)
    w.multiply(m * sstep(11.5, 14.2, np.abs(w.grid()[0] - x)), '#9a7a86', 0.35)
    for k in range(9):
        sx = x - 9.6 + k * 2.4
        slot = capsule((sx, y + 14.6), (sx + 0.05, y + 16.9), 0.36)
        w.over(w.mask(slot) * m, '#6a4552', 0.75)
        w.over(w.mask(move(slot, 0.16, -0.10)) * (1 - w.mask(slot)) * m, '#ffffff', 0.55)
    shine(cv, [(L + 2.0, y + 10.6), (L + 2.2, y + 14.5), (L + 4.4, y + 17.6)], 0.7, 0.75, clip=lid)
    handle = ribbon(spline([(x - 5.4, y + 18.8), (x - 4.8, y + 22.2), (x, y + 23.4), (x + 4.8, y + 22.2), (x + 5.4, y + 18.8)], closed=False), 1.5, (1, 1))
    plain(cv, handle, ['#8f3f56', '#d5647a', '#ef8b99', '#ffc2bf'], 0.75, at=(0.36, 0.52, 0.74))
    tray = spline([(L + 1.4, y + 0.1), (x, y), (R - 1.4, y + 0.1), (R - 0.5, y + 1.4), (R + 0.2, y + 9.3), (R + 0.5, y + 10.4), (L - 0.5, y + 10.4), (L - 0.2, y + 9.3), (L + 0.5, y + 1.4)], tension=0.65)
    t, tm = plain(cv, tray, ['#8f3f56', '#cf5c74', '#ea8292', '#ffb9b8'], 1.6, at=(0.34, 0.50, 0.78), drop=(0.15, -0.3, 0.4))
    line(cv, [(L - 0.3, y + 9.4), (x, y + 9.35), (R + 0.3, y + 9.4)], 0.30, '#8f3f56', 0.7, taper=(1, 1))
    for s in (-1, 1):
        clip_ = rect(x + s * 11.4 - 1.1, y + 8.2, x + s * 11.4 + 1.1, y + 11.6, 0.4)
        plain(cv, clip_, ['#a98a44', '#f0c64a', '#ffe79a'], 0.4, shadow=0.45, drop=(0.1, -0.25, 0.2))
    seed_mark(cv, x, y + 4.6, 2.2, 90, '#6d2a42', 0.55, '#f6b0b2')


@thing('nikti', -12.5, -0.7, 12.5, 11.5)
def scale(cv, x=0, y=0):
    """A small scale that shows tenths of a gram, with a bowl she cannot climb out of at once."""
    floor_shadow(cv, x, 20, y)
    base = spline([(x - 9.4, y + 0.1), (x, y), (x + 9.4, y + 0.1), (x + 10.2, y + 0.9), (x + 9.8, y + 3.2), (x + 8.4, y + 4.0), (x - 8.4, y + 4.0), (x - 9.8, y + 3.2), (x - 10.2, y + 0.9)], tension=0.7)
    w, m = plain(cv, base, ['#8a6a72', '#d6bfb8', '#f3e4d8', '#fff8ee'], 1.0, at=(0.36, 0.50, 0.78))
    screen = rect(x - 4.4, y + 0.85, x + 4.4, y + 3.0, 0.45)
    plain(cv, screen, ['#22331f', '#3b5636', '#54754a'], 0.35, shadow=0, light=-0.02)
    words(cv.window(screen, margin=0.3), '142.6 g', x, y + 1.94, 1.25, '#dcf2a8', 'text-700')
    plate = ellipse(x, y + 4.35, 6.4, 0.75)
    plain(cv, plate, ['#7d727a', '#b9aeb2', '#ece4e2'], 0.5, shadow=0.35)
    shell = spline([(x - 4.4, y + 4.5), (x, y + 4.25), (x + 4.4, y + 4.5), (x + 7.0, y + 7.0), (x + 8.0, y + 10.0), (x, y + 9.2), (x - 8.0, y + 10.0), (x - 7.0, y + 7.0)])
    rim = ellipse(x, y + 10.0, 8.05, 1.10)
    b = cv.window(rim, margin=6)
    b.lay(b.mask(rim), '#a8d0d4', 0.55)
    b.lay(b.mask(ribbon(np.vstack([rim, rim[:1]]), 0.26)), '#e6f6f4', 0.9)
    s = b.mask(shell)
    b.lay(s, b.tones(b.dome(s, 3.0), ['#5f97a4', '#8cc0c8', '#bfe2e2'], at=(0.42, 0.72)), 0.86)
    shine(cv, [(x - 6.2, y + 7.2), (x - 4.6, y + 5.7), (x - 3.0, y + 5.1)], 0.5, 0.7, clip=shell)
    lip = ribbon(ellipse(x, y + 10.0, 8.0, 1.05, 0, 180, 360, 50), 0.34)
    plain(cv, lip, ['#8cc0c8', '#c9e8e6', '#f6ffff'], 0.2, shadow=0.25)


@thing('bera', -58, -2.5, 58, 45)
def playpen(cv, x=0, y=0):
    """A folding cloth pen for free running, eight panels with mesh windows."""
    H, k = 38.0, 8.0
    ring = [(54, 4.6), (22, 9.2), (-22, 9.2), (-54, 4.6), (-54, 1.2), (-22, -1.6), (22, -1.6), (54, 1.2)]
    p = [np.array([x + a, y + b]) for a, b in ring]
    floor = spline([tuple(q) for q in p], tension=0.3)
    w = cv.window(floor, margin=4)
    w.lay(w.soft(w.mask(floor), 1.2), PLUM, 0.35)
    plain(cv, floor, ['#7f5a62', '#c79aa0', '#efc6be'], 2.0, shadow=0)

    def panel(a, b, back, seed):
        quad = np.array([a, b, b + [0, H], a + [0, H]])
        c, tones = '#e57b8d', (['#8f3f56', '#c85f76', '#e57b8d', '#f6a6ab'] if not back else ['#6d3148', '#96465c', '#b45d70', '#cf7f8c'])
        dx = abs(b[0] - a[0])
        v, m = plain(cv, quad, tones, 2.0, shadow=0.25 if not back else 0, at=(0.36, 0.50, 0.80), drop=(0.3, -0.5, 0.8))
        l, r_ = min(a[0], b[0]), max(a[0], b[0])
        f = lambda px: np.interp(px, [min(a[0], b[0]), max(a[0], b[0])], [a[1], b[1]] if a[0] < b[0] else [b[1], a[1]])
        i = dx * 0.13
        win = spline([(l + i, f(l + i) + 7), (r_ - i, f(r_ - i) + 7), (r_ - i, f(r_ - i) + H - 6), (l + i, f(l + i) + H - 6)], tension=0.35)
        wm = v.mask(win)
        gx, gy = v.grid()
        if back:
            v.over(wm, '#54283c', 0.9)
        else:
            hole = wm * 0.62
            v.a[...] = v.a * (1 - hole)
            net = np.minimum(np.abs(np.mod(gx, 1.5) - 0.75), np.abs(np.mod(gy, 1.5) - 0.75))
            v.lay(wm * sstep(0.26, 0.12, net), '#5a2b40', 0.55)
        hem = ribbon(np.vstack([win, win[:1]]), 1.1)
        plain(cv, hem, ['#7a4a22', '#d99a34', '#f7c958'], 0.5, shadow=0.2)
        for q in (a, b):
            seam = ribbon(np.array([q, q + [0, H]]), 1.0)
            plain(cv, seam, ['#6d2a42', '#a84660', '#d36c80'], 0.5, shadow=0.1)

    for i, (a, b) in enumerate([(0, 1), (1, 2), (2, 3)]):
        panel(p[a], p[b], True, i)
    for i, (a, b) in enumerate([(3, 4), (7, 0)]):
        panel(p[a] + [0, 0], p[b], False, i + 3)
    panel(p[4], p[5], False, 6)
    panel(p[6], p[7], False, 7)
    panel(p[5], p[6], False, 8)


@thing('jharu', -13.5, -0.8, 13.5, 22.5)
def cleaning(cv, x=0, y=0):
    """Hand brush, sand scoop with slots and an empty spray bottle."""
    floor_shadow(cv, x, 23, y)
    # spray bottle
    bx = x - 7.4
    body = spline([(bx - 3.4, y + 0.1), (bx, y), (bx + 3.4, y + 0.1), (bx + 3.9, y + 1.2), (bx + 3.7, y + 8.6), (bx + 1.7, y + 12.4), (bx + 1.3, y + 14.6), (bx - 1.3, y + 14.6), (bx - 1.7, y + 12.4), (bx - 3.7, y + 8.6), (bx - 3.9, y + 1.2)], tension=0.8)
    w = cv.window(body, margin=1)
    m = w.mask(body)
    w.shadow(m, 0.2, -0.3, 0.3, 0.35)
    w.lay(m, w.tones(w.dome(m, 3.2), ['#4b8794', '#82bcc4', '#b9dfe0', '#eefaf8'], at=(0.36, 0.52, 0.78)), 0.92)
    level = rect(bx - 5, y - 1, bx + 5, y + 8.2)
    w.over(w.mask(level) * m, '#6fb3c0', 0.45)
    shine(cv, [(bx - 2.5, y + 1.8), (bx - 2.6, y + 6), (bx - 1.6, y + 10.4)], 0.55, 0.75, clip=body)
    plain(cv, rect(bx - 1.7, y + 14.2, bx + 1.7, y + 16.0, 0.3), ['#8f3f56', '#d5647a', '#ffb0b2'], 0.5)
    head = spline([(bx - 2.0, y + 15.8), (bx + 1.8, y + 15.8), (bx + 2.2, y + 17.4), (bx + 5.6, y + 18.3), (bx + 5.7, y + 20.0), (bx + 2.4, y + 21.1), (bx - 1.8, y + 21.2), (bx - 3.4, y + 19.6), (bx - 3.0, y + 17.4)], tension=0.7)
    plain(cv, head, ['#8f3f56', '#d5647a', '#ef8b99', '#ffc2bf'], 1.2, at=(0.36, 0.52, 0.76))
    plain(cv, spline([(bx + 5.5, y + 18.5), (bx + 6.4, y + 18.6), (bx + 6.4, y + 19.7), (bx + 5.5, y + 19.8)]), ['#8a727a', '#cfc0c2', '#fbf2ee'], 0.4, shadow=0.2)
    plain(cv, ribbon(spline([(bx + 1.6, y + 17.6), (bx + 3.0, y + 15.6), (bx + 2.9, y + 13.2)], closed=False), 0.95, (1, 0.7)), ['#a98a44', '#f0c64a', '#ffe79a'], 0.45)
    # scoop, standing on its rim
    sx = x + 2.6
    pan = spline([(sx - 3.6, y + 0.3), (sx + 3.6, y + 0.3), (sx + 3.9, y + 5.4), (sx + 2.6, y + 8.3), (sx - 2.6, y + 8.3), (sx - 3.9, y + 5.4)], tension=0.65)
    v, vm = plain(cv, pan, ['#a5733a', '#e2a03c', '#f7c958', '#ffe9a8'], 1.1, at=(0.36, 0.52, 0.76))
    for k in range(5):
        slot = capsule((sx - 2.3 + k * 1.15, y + 1.7), (sx - 2.1 + k * 1.05, y + 5.6), 0.27)
        v.over(v.mask(slot) * vm, '#6b3a2c', 0.9)
        v.over(v.mask(move(slot, 0.12, -0.10)) * (1 - v.mask(slot)) * vm, '#fff3c0', 0.6)
    plain(cv, ribbon(spline([(sx, y + 8.0), (sx + 0.2, y + 11.5), (sx + 0.7, y + 16.4)], closed=False), 1.5, (1, 1)), ['#a5733a', '#e2a03c', '#f7c958', '#ffe9a8'], 0.75, at=(0.36, 0.52, 0.76))
    # brush
    hx = x + 9.6
    bristles = spline([(hx - 2.5, y + 5.6), (hx + 2.5, y + 5.6), (hx + 3.2, y + 0.3), (hx - 3.2, y + 0.3)], tension=0.5)
    straws(cv, move(bristles, 0, 0.2, 0, (0.92, 0.62), about=(hx, y + 3.2)), 4.6, 0.20, 520, 90, 7, 4, ('#c79a5a', '#e6c184', '#a87a42', '#f3dcae'), bend=6)
    wood(cv, spline([(hx - 2.9, y + 5.2), (hx + 2.9, y + 5.2), (hx + 2.9, y + 7.2), (hx + 1.3, y + 8.6), (hx + 1.0, y + 12.0), (hx + 1.25, y + 16.2), (hx, y + 17.4), (hx - 1.25, y + 16.2), (hx - 1.0, y + 12.0), (hx - 1.3, y + 8.6), (hx - 2.9, y + 7.2)], tension=0.8), 'walnut', 90, 3, 0.8)
    d = cv.window(ellipse(hx, y + 15.6, 0.5), margin=0.3)
    d.over(d.mask(ellipse(hx, y + 15.6, 0.42)), '#2f1820')


def spoon(cv, length, bowl, kinds, sunflowers, seed):
    """One day of food on a steel spoon, seen from above."""
    w, h = bowl
    L = -length / 2
    half = [(L, 0), (L + 0.10 * w, 0.32 * h), (L + 0.42 * w, 0.50 * h), (L + 0.78 * w, 0.36 * h), (L + 1.02 * w, 0.115 * h), (L + 1.25 * w, 0.085 * h),
            (L + 0.72 * length, 0.10 * h), (L + 0.92 * length, 0.175 * h), (L + 0.985 * length, 0.13 * h), (L + length, 0)]
    body = spline(half + [(x, -y) for x, y in half[-2:0:-1]])
    plain(cv, body, ['#6d6474', '#aea4ae', '#dcd3d4', '#fbf5ef'], 0.30, at=(0.34, 0.52, 0.76), shadow=0.55, drop=(0.22, -0.42, 0.42))
    line(cv, [(L + 1.25 * w, 0.02 * h), (L + 0.72 * length, 0.03 * h), (L + 0.94 * length, 0.06 * h)], 0.10, '#ffffff', 0.7)
    cup = ellipse(L + 0.47 * w, 0, 0.43 * w, 0.42 * h)
    plain(cv, cup, ['#5a4c5a', '#8b7f8c', '#b3a7b1'], 0.5, shadow=0)
    heap = ellipse(L + 0.47 * w, 0.02 * h, 0.395 * w, 0.385 * h)
    k = cv.window(heap, margin=0.6)
    k.shadow(k.mask(heap), 0.08, -0.16, 0.16, 0.6, ground=True)
    k.lay(k.mask(heap, rough=0.08), '#6a4526')
    mix_of_seeds(cv, heap, 0.52, int(48 * w * h * 0.8), kinds, sunflowers, seed)


@thing('spoon-table', -10.2, -3.2, 10.2, 3.2)
def tablespoon(cv, x=0, y=0):
    """About 10 g."""
    spoon(cv, 19, (6.6, 4.5), ('oat', 'corn', 'pea', 'wheat', 'pumpkin'), 0.12, 5)


@thing('spoon-tea', -10.2, -3.2, 10.2, 3.2)
def teaspoon(cv, x=0, y=0):
    """5 to 8 g, a heaped one. In the same picture size as the big spoon, so that both can be compared."""
    spoon(cv, 13.6, (4.5, 3.1), ('wheat', 'flax', 'oat', 'flax'), 0.03, 8)
