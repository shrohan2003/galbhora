"""The five hamsters. Sizes in centimetres, colours from life."""
import numpy as np
from scipy import ndimage as nd

from engine import ABOVE, FRONT, Canvas, capsule, ellipse, mix, move, on, rect, rgb, ribbon, spline, sstep

PINK = '#f4a19c'
PINK_DARK = '#c4606b'
PINK_LIGHT = '#ffd3c6'

SPECIES = {
    'syrian': dict(
        back='#dc8a37', cap='#a35a26', tick='#432318', pale='#f3bd72', belly='#fff3e2', muzzle='#ffe3bd',
        ear='#7d564c', ear_in='#c98a83', rim='#d8a386', flash=1, stripe=0, brow=0,
        head=(1.0, 1.0), eye=0.42, eyes=(1.42, 0.30), ears=1.02, ear_at=(1.95, 2.02), ear_lean=-30, snout=1.0, mask=0,
    ),
    'campbell': dict(
        back='#a9805c', cap='#775543', tick='#33231b', pale='#d9b887', belly='#f3e8d6', muzzle='#f0dfc2',
        ear='#83685a', ear_in='#cf958b', rim='#d9bfa2', flash=0, stripe=0.75, brow=0,
        head=(0.98, 0.99), eye=0.46, eyes=(1.36, 0.26), ears=0.92, ear_at=(1.72, 2.04), ear_lean=-26, snout=0.94, mask=1,
    ),
    'winter-white': dict(
        back='#8f8a8e', cap='#605a62', tick='#2b262c', pale='#bdb7b8', belly='#fffdf8', muzzle='#f4f0ec',
        ear='#726970', ear_in='#c3979a', rim='#e4dcd8', flash=0, stripe=1.0, brow=0,
        head=(1.07, 0.98), eye=0.45, eyes=(1.42, 0.24), ears=0.80, ear_at=(1.80, 1.98), ear_lean=-30, snout=0.96, mask=1,
    ),
    'roborovski': dict(
        back='#d3a86f', cap='#b98a55', tick='#6b4d38', pale='#fff6e8', belly='#fffaf1', muzzle='#fffaf1',
        ear='#b59a8c', ear_in='#e8b9ad', rim='#f4e6da', flash=0, stripe=0, brow=1,
        head=(1.02, 1.0), eye=0.50, eyes=(1.40, 0.18), ears=1.06, ear_at=(1.78, 2.02), ear_lean=-28, snout=0.92, mask=2,
    ),
    'chinese': dict(
        back='#8f7163', cap='#5f4742', tick='#231a1b', pale='#bda28f', belly='#f1e9df', muzzle='#e2d3c5',
        ear='#4d4244', ear_in='#9c7674', rim='#efe5d9', flash=0, stripe=1.0, brow=0,
        head=(0.88, 1.05), eye=0.46, eyes=(1.20, 0.42), ears=1.14, ear_at=(1.56, 2.18), ear_lean=-20, snout=1.12, mask=0,
    ),
}


# One drawn unit is a centimetre for a Syrian. The others are smaller: standing, hunched as they do, they
# measure about 8 (Campbell's), 7.6 (Winter White), 4 (Roborovski) and 9.4 cm (Chinese) from nose to rump.
SIZE = {'syrian': 1.0, 'campbell': 0.70, 'winter-white': 0.65, 'roborovski': 0.37, 'chinese': 0.69}
SEED = 1.4  # a striped sunflower seed in its shell, cm


def shaded(cv, albedo, light, texture, grain=0.055, soft=0.075, at=(0.33, 0.47, 0.71)):
    """Fur in four tones: the shadows turn plum, the lit side turns towards the lamp."""
    # white fur throws light back, so its shadows stay pale
    pale = (albedo.min(-1, keepdims=True) ** 1.5)
    return cv.tones(light, [
        albedo * (rgb('#86606f') * (1 - pale) + rgb('#cfb0b4') * pale),
        albedo * (rgb('#cda9a6') * (1 - pale) + rgb('#ead8d4') * pale),
        albedo,
        1 - (1 - albedo) * (1 - rgb('#ffd2a0') * 0.27),
    ], at=at, grain=grain, soft=soft, texture=texture)


def eye(cv, x, y, r, tilt=0, shine=(-0.30, 0.36), lid='#33191a', rim='#f2cfa8', closed=False):
    """A black bead: thin pale lid, warm light from below, one crisp lamp in it."""
    if closed:
        p = spline([(x - r * 1.05, y + r * 0.10), (x - r * 0.45, y - r * 0.30), (x + r * 0.45, y - r * 0.30), (x + r * 1.05, y + r * 0.12)], closed=False)
        cv.over(cv.mask(ribbon(p, r * 0.32, (0.25, 0.25))), lid)
        return
    put = lambda k, j=1.0: move(spline([(-1.06 * k, -0.04 * k), (-0.72 * k, 0.70 * k * j), (0.04, 1.0 * k * j), (0.76 * k, 0.66 * k * j), (1.04 * k, -0.06 * k), (0.70 * k, -0.74 * k), (0, -0.98 * k), (-0.72 * k, -0.72 * k)]), x, y, tilt, r)
    cv.over(cv.soft(cv.mask(put(1.30)), r * 0.13), rim, 0.60)
    cv.over(cv.mask(put(1.13)), lid)
    ball = cv.mask(put(1.0))
    cv.over(ball, '#140a10')
    gx, gy = cv.grid()
    low = sstep(0.30, 1.0, np.sqrt(((gx - x) / r) ** 2 + ((gy - y) / r) ** 2)) * sstep(0.15, -0.9, (gy - y) / r)
    cv.over(ball * low, '#80493a', 0.66)
    sx, sy = x + shine[0] * r, y + shine[1] * r
    cv.over(cv.mask(move(ellipse(0, 0, r * 0.29, r * 0.24), sx, sy, 28)), '#ffffff', 0.98)
    cv.over(cv.mask(ellipse(x + r * 0.32, y - r * 0.40, r * 0.09)), '#ffe9cf', 0.6)


def ear_front(cv, sp, side, x, y, s, lean, fur):
    """One ear from the front: a cupped leaf, open to the side, with a fold at the inner edge and a tuft at the root."""
    put = lambda p: move(p, x, y, lean * side, s, flip=side < 0)
    shape = spline([(-0.40, -0.72), (-0.72, -0.12), (-0.66, 0.50), (-0.20, 0.94), (0.36, 0.92), (0.78, 0.50), (0.86, -0.08), (0.52, -0.66), (0.05, -0.95)])
    inner = spline([(-0.22, -0.66), (-0.48, -0.10), (-0.44, 0.40), (-0.10, 0.72), (0.30, 0.70), (0.60, 0.36), (0.66, -0.08), (0.40, -0.56), (0.04, -0.82)])
    deep = spline([(-0.12, -0.60), (-0.30, -0.12), (-0.18, 0.26), (0.12, 0.34), (0.36, 0.06), (0.36, -0.36), (0.14, -0.70)])
    m = cv.mask(put(shape), rough=0.006 * s)
    cv.lay(m, cv.tones(cv.dome(m, 0.42 * s), [mix(sp['ear'], '#2a1420', 0.4), sp['ear'], sp['rim']], at=(0.40, 0.66), grain=0.03, soft=0.10))
    n = cv.soft(cv.mask(put(inner)), 0.035 * s)
    cv.over(n, cv.tones(1 - cv.dome(n, 0.8 * s), [mix(sp['ear_in'], '#6b2f42', 0.45), sp['ear_in'], mix(sp['ear_in'], '#ffe0d0', 0.5)], at=(0.30, 0.58), grain=0.03, soft=0.12))
    cv.over(cv.soft(cv.mask(put(deep)), 0.12 * s) * m, mix(sp['ear_in'], '#4a1d30', 0.72), 0.75)
    root = cv.mask(put(ellipse(-0.05, -0.62, 0.62, 0.42)))
    ang = np.full((cv.h, cv.w), 90 + lean * side * 0.5, np.float32)
    cv.hairs(root, ang, 100, 0.52 * s, 0.038 * s, 0.09, bend=14, seed=11 + side, colour=mix(sp['back'], sp['pale'], 0.6), alpha=0.8, spread=20)
    return m


def pinks(dark=0.0):
    return [mix(PINK_DARK, '#5b2436', dark), mix(PINK, '#5b2436', dark * 0.7), mix(PINK_LIGHT, '#5b2436', dark * 0.6)]


def digits(cv, put, fingers, s, thick, tip, dark=0.0):
    """Fingers or toes, one after the other, each with a small pale nail."""
    for a, b in fingers:
        a, b = np.array(a, float), np.array(b, float)
        d = (b - a) / np.linalg.norm(b - a)
        side = np.array([-d[1], d[0]])
        knuckle = a + (b - a) * 0.55 + side * 0.02
        f = cv.mask(put(capsule(a, knuckle, thick, thick * 0.92)), put(capsule(knuckle, b, thick * 0.92, tip)))
        cv.lay(cv.mask(put(capsule(b + d * tip * 0.5, b + d * tip * 2.1, tip * 0.42, tip * 0.10))), mix('#ffeade', '#5b2436', dark * 0.6), 0.9)
        cv.shadow(f, 0.012, -0.02, 0.03, 0.55, '#a8485a')
        cv.lay(f, cv.tones(cv.dome(f, thick * s * 1.05), pinks(dark), at=(0.42, 0.74), grain=0.02, soft=0.10))


def hand(cv, x, y, side, s, spread=1.0, turn=0, dark=0.0):
    """A small pink hand seen from the back: a soft palm and four fingers."""
    put = lambda p: move(p, x, y, turn, s, flip=side < 0)
    palm = cv.mask(put(spline([(-0.34, 0.62), (-0.43, 0.05), (-0.30, -0.26), (0.0, -0.36), (0.30, -0.24), (0.42, 0.06), (0.32, 0.62)])))
    cv.shadow(palm, 0.02, -0.08, 0.07, 0.42)
    cv.lay(palm, cv.tones(cv.dome(palm, 0.42 * s), pinks(dark), at=(0.40, 0.76), grain=0.03, soft=0.09))
    digits(cv, put, [((-0.27, -0.10), (-0.46 * spread, -0.60)), ((0.28, -0.08), (0.46 * spread, -0.54)), ((-0.10, -0.20), (-0.16 * spread, -0.80)), ((0.10, -0.20), (0.17 * spread, -0.78))], s, 0.145, 0.105, dark)


def seed(cv, x, y, length, turn=0):
    """A sunflower seed with its stripes. length in cm, about 1.3 in life."""
    s = length / 2
    put = lambda p: move(p, x, y, turn, s)
    m = cv.mask(put(spline([(0, 1.0, 1), (0.36, 0.42), (0.52, -0.25), (0.32, -0.84), (0, -1.0), (-0.32, -0.84), (-0.52, -0.25), (-0.36, 0.42)])))
    cv.shadow(m, 0.04, -0.08, 0.06, 0.45)
    cv.lay(m, cv.tones(cv.dome(m, 0.5 * s), ['#160d12', '#2b1d20', '#51403f'], at=(0.36, 0.72), grain=0.04, soft=0.07))
    stripes = [spline([(k * 0.08, 0.84), (k * 0.34, 0.25), (k * 0.42, -0.3), (k * 0.26, -0.84)], closed=False) for k in (-1.0, -0.40, 0.24, 0.90)]
    for p, w in zip(stripes, (0.08, 0.11, 0.13, 0.07)):
        cv.over(cv.mask(put(ribbon(p, w, (0.15, 0.3)))) * m, '#f6ead2', 0.94)


def head_front(cv, sp, c=0.0, x=0.0, y=0.0, s=1.0, look=(0, 0), closed=False, whiskers=True):
    """The face. c is how full the cheeks are, 0 to 1. s = 1 draws a head of about 5.4 cm."""
    w, hh = sp['head']
    at = lambda px, py: (x + px * w * s, y + py * hh * s)
    P = lambda pts: [at(*p[:2]) for p in pts]
    sym = lambda half: P(list(half) + [(-px, py) for px, py in reversed(half) if px > 0.01])
    both = lambda pts: [P(pts), P([(-px, py) for px, py in pts])]

    skull = sym([(0, 2.46), (0.94, 2.36), (1.68, 1.94), (2.20, 1.18), (2.48, 0.22), (2.50, -0.78), (2.20, -1.68), (1.50, -2.32), (0.70, -2.60), (0, -2.60)])
    pouch = [spline([(px * q * w * s + x, py * s + y) for px, py in [
        (1.35, 0.00), (2.20 + 0.74 * c, 0.05 + 0.34 * c), (2.52 + 1.46 * c, -0.68 + 0.18 * c), (2.50 + 1.86 * c, -1.42 - 0.10 * c),
        (2.12 + 1.86 * c, -2.02 - 0.62 * c), (1.34 + 1.30 * c, -2.36 - 0.92 * c), (0.62 + 0.40 * c, -2.30 - 0.66 * c), (0.7, -1.2)]]) for q in (-1, 1)]

    guides = [(x, y + 0.6 * s, 90), (x, y + 2.2 * s, 90)]
    for q in (-1, 1):
        a = lambda deg: deg if q > 0 else 180 - deg
        guides += [(x + q * gx * s, y + gy * s, a(d)) for gx, gy, d in [
            (0.9, 1.5, 66), (1.9, 1.0, 28), (1.1, -0.2, 14), (2.4, -0.3, -12), (2.6 + 0.8 * c, -1.1, -34), (2.3 + 1.1 * c, -2.2, -62), (1.3, -1.7, -40), (0.5, -2.3, -80)]]
    flow = cv.flow(guides, 1.0 * s)
    fur = cv.streak(flow, 0.5 * s, 0.045 * s, 3)

    ex, ey = sp['ear_at']
    for q in (-1, 1):
        ear_front(cv, sp, q, x + q * ex * w * s, y + ey * hh * s, sp['ears'] * s, sp['ear_lean'], fur)

    throat = ellipse(x, y - (1.55 + 0.35 * c) * s, (1.4 + 0.9 * c) * s, (1.05 + 0.42 * c) * s)
    solid = cv.join(cv.mask(spline(skull)), cv.mask(*pouch), cv.mask(throat), blur=0.16 * s)
    m = cv.furry(solid, fur, 0.75, 0.035 * s, 0.26)
    cv.shadow(m, 0.06 * s, -0.12 * s, 0.14 * s, 0.38)

    albedo = np.broadcast_to(rgb(sp['back'])[None, None, :], (cv.h, cv.w, 3)).copy()

    def tint(paths, colour, blur=0.2, amount=0.9, alpha=1.0, edge=0.2):
        nonlocal albedo
        k = (cv.furry(cv.mask(*[spline(p) for p in paths]), fur, amount, blur * s, edge) * alpha)[..., None]
        albedo = albedo * (1 - k) + rgb(colour)[None, None, :] * k

    # the darker cap between the ears runs down to the nose in a point
    tint([sym([(0, 3.0), (1.5, 2.9), (1.42, 1.95), (0.74, 1.15), (0.40, 0.35), (0.26, -0.30), (0, -0.45)])], sp['cap'], 0.24, 1.4, 0.55 if not sp['mask'] == 2 else 0.35)
    if sp['stripe']:
        tint([sym([(0, 3.2), (0.42 * sp['stripe'], 3.1), (0.30 * sp['stripe'], 2.0), (0.14, 1.25), (0, 0.95)])], sp['tick'], 0.07, 1.3, 0.85)
    if sp['brow']:
        tint(both([(0.72, 0.60), (0.80, 1.22), (1.22, 1.48), (1.78, 1.22), (2.02, 0.72), (1.72, 0.45), (1.16, 0.40)]), '#fffaf0', 0.12, 1.0, 1.0)
    else:
        tint(both([(0.80, 0.55), (1.35, 0.98), (2.02, 0.70), (2.08, 0.02), (1.42, -0.32), (0.86, 0.0)]), sp['pale'], 0.2, 0.8, 0.55)

    # muzzle, cheeks and chin
    if sp['mask'] == 0:
        tint([sym([(0, -0.50), (0.60, -0.50), (1.20 + 0.15 * c, -0.92), (1.72 + 0.75 * c, -1.62), (1.95 + 1.05 * c, -2.5 - 0.5 * c), (1.2 + 0.6 * c, -3.6), (0, -3.6)])], sp['muzzle'], 0.18, 1.1)
        tint([sym([(0, -1.40), (0.75, -1.46), (1.20 + 0.45 * c, -2.0 - 0.1 * c), (1.40 + 0.9 * c, -3.0), (0.8, -3.7), (0, -3.7)])], sp['belly'], 0.2, 0.9)
    elif sp['mask'] == 1:
        tint([sym([(0, -0.62), (0.52, -0.52), (1.16 + 0.1 * c, -0.72), (1.92 + 0.5 * c, -0.72 - 0.1 * c), (2.9 + 1.2 * c, -0.95 - 0.1 * c), (3.2 + 1.8 * c, -2.4), (1.6, -3.8), (0, -3.8)])], sp['muzzle'], 0.18, 1.3)
        tint([sym([(0, -1.35), (0.85, -1.30), (1.7 + 0.6 * c, -1.55 - 0.1 * c), (2.6 + 1.2 * c, -2.0), (1.6, -3.8), (0, -3.8)])], sp['belly'], 0.22, 1.0)
    else:
        tint([sym([(0, -0.30), (0.42, -0.10), (0.92, 0.10), (1.6, -0.18), (2.25 + 0.3 * c, -0.05), (3.0 + 1.4 * c, -0.45), (3.2 + 1.8 * c, -2.4), (1.6, -3.8), (0, -3.8)])], sp['muzzle'], 0.13, 1.2)
    if sp['flash']:
        # a thin dark streak runs from the ear down the crease behind the cheek, a pale line follows it
        for off, colour, widths, alpha in [(0.34, '#fff0d6', (0.05, 0.30, 0.42, 0.34, 0.05), 0.9), (0.0, sp['tick'], (0.10, 0.34, 0.42, 0.34, 0.04), 0.9)]:
            for q in (-1, 1):
                line = spline(P([(q * (2.06 + 0.10 * c + off * 0.5), 0.95), (q * (2.30 + 0.42 * c + off), 0.10), (q * (2.32 + 0.78 * c + off), -0.85), (q * (2.10 + 0.92 * c + off), -1.70), (q * (1.72 + 0.90 * c + off), -2.45 - 0.15 * c)]), closed=False)
                k = (cv.furry(cv.mask(ribbon(line, np.array(widths) * s)), fur, 1.5, 0.05 * s, 0.24) * alpha)[..., None]
                albedo = albedo * (1 - k) + rgb(colour)[None, None, :] * k

    light = cv.dome(solid, 2.5 * s, 1.0, 0.10, FRONT)
    for q in (-1, 1):
        cm = cv.mask(ellipse(x + q * (1.62 + 1.12 * c) * w * s, y - (1.42 + 0.22 * c) * s, (1.05 + 0.52 * c) * s, (1.02 + 0.50 * c) * s))
        f = cv.soft(cm, 0.15 * s) * (0.35 + 0.45 * c)
        light = light * (1 - f) + cv.dome(cm, (1.05 + 0.5 * c) * s, 1.0, 0.10, FRONT) * f
    muz = cv.mask(spline(sym([(0, -0.36), (0.58, -0.62), (0.86, -1.18), (0.50, -1.70), (0, -1.74)])))
    f = cv.soft(muz, 0.09 * s) * 0.55
    light = light * (1 - f) + (cv.dome(muz, 0.72 * s, 1.0, 0.1, FRONT) + 0.03) * f
    cv.lay(m, shaded(cv, albedo, light, fur))
    for q in (-1, 1):  # the crease between muzzle and cheek
        crease = spline(P([(q * 0.98, -0.78), (q * 1.06, -1.32), (q * 0.74, -1.86)]), closed=False)
        cv.multiply(cv.soft(cv.mask(ribbon(crease, 0.15 * s, (0.1, 0.1))), 0.07 * s) * m, '#b07c70', 0.40)

    cv.hairs(m * (solid > 0.5), flow, 1500, 0.30 * s, 0.036 * s, 0.11, light=0.6, alpha=0.55, seed=1)
    ring = solid * (nd.gaussian_filter(solid, 0.10 * s * cv.s) < 0.74)
    cv.hairs(ring, flow, 1500, 0.20 * s, 0.040 * s, 0.09, light=0.55, alpha=0.9, seed=2, only=False, spread=18, bend=20)

    for q in (-1, 1):
        px, py = sp['eyes']
        eye(cv, x + (q * px * w + look[0]) * s, y + (py + look[1]) * s, sp['eye'] * s, tilt=q * -10, closed=closed)

    # nose and mouth
    nx, ny = x, y - 0.86 * s * sp['snout']
    lip = '#8a4a45'
    cv.over(cv.mask(ribbon(np.array([[nx, ny - 0.18 * s], [nx, ny - 0.52 * s]]), 0.06 * s, (0.7, 0.7))), lip, 0.8)
    for q in (-1, 1):
        p = spline([(nx, ny - 0.50 * s), (nx + q * 0.18 * s, ny - 0.66 * s), (nx + q * 0.42 * s, ny - 0.62 * s)], closed=False)
        cv.over(cv.mask(ribbon(p, 0.065 * s, (0.8, 0.05))), lip, 0.8)
    n = cv.mask(spline([(nx + a * s, ny + b * s) for a, b in [(0, 0.20), (0.22, 0.22), (0.36, 0.08), (0.28, -0.12), (0.09, -0.25), (-0.09, -0.25), (-0.28, -0.12), (-0.36, 0.08), (-0.22, 0.22)]]))
    cv.shadow(n, 0.0, -0.05 * s, 0.06 * s, 0.35)
    cv.lay(n, cv.tones(cv.dome(n, 0.24 * s), ['#b9535f', '#f08a90', '#ffc3ba'], at=(0.42, 0.74), grain=0.02, soft=0.08))
    for q in (-1, 1):
        cv.over(cv.mask(move(ellipse(0, 0, 0.068 * s, 0.040 * s), nx + q * 0.155 * s, ny - 0.03 * s, q * 35)), '#7d2f3c', 0.9)
    cv.over(cv.mask(ellipse(nx - 0.08 * s, ny + 0.12 * s, 0.085 * s, 0.04 * s)), '#ffffff', 0.7)

    if whiskers:
        for q in (-1, 1):
            for px, py in [(0.44, -1.10), (0.64, -1.02), (0.60, -1.26), (0.80, -1.18), (0.46, -1.34)]:
                cv.over(cv.mask(ellipse(x + q * px * s, y + py * s, 0.026 * s)), '#8d5a4c', 0.55)
            for i, (a, length, droop) in enumerate([(24, 2.1, 0.55), (13, 2.7, 0.50), (3, 2.9, 0.42), (-8, 2.8, 0.34), (-20, 2.4, 0.30)]):
                r = np.radians(a)
                p0 = np.array([x + q * 0.60 * s, y - (0.98 + 0.08 * i) * s])
                d = np.array([q * np.cos(r), np.sin(r)])
                p1, p2 = p0 + d * length * 0.55 * s + [0, 0.12 * s], p0 + d * length * s + [0, -droop * s]
                cv.lay(cv.mask(ribbon(spline([tuple(p0), tuple(p1), tuple(p2)], closed=False), 0.030 * s, (1.0, 0.05))), '#fffaf2', 0.75)
    return m


def foot_front(cv, x, y, side, s, turn=0):
    """A hind foot seen from the front: broad, with five short toes side by side."""
    put = lambda p: move(p, x, y, turn * side, s, flip=side < 0)
    sole = cv.mask(put(spline([(-0.80, 0.55), (-0.92, 0.14), (-0.78, -0.16), (-0.20, -0.30), (0.40, -0.28), (0.88, -0.10), (0.96, 0.20), (0.80, 0.55)])))
    cv.shadow(sole, 0.03, -0.14, 0.10, 0.45, ground=True)
    cv.lay(sole, cv.tones(cv.dome(sole, 0.6 * s), pinks(), at=(0.42, 0.80), grain=0.03, soft=0.09))
    digits(cv, put, [((-0.70, 0.02), (-0.98, -0.24)), ((0.74, 0.06), (1.04, -0.16)), ((-0.40, -0.12), (-0.54, -0.50)), ((0.42, -0.10), (0.58, -0.46)), ((0.0, -0.16), (0.02, -0.56))], s, 0.185, 0.150)


def sit(cv, sp, c=0.7, closed=False, seed_length=1.6, look=(0, 0), empty=False):
    """Sitting up and looking at us, a seed in both hands. About 10 units high."""
    fat = sp.get('fat', 1.0)
    mirror = lambda half: spline([(px * fat, py) for px, py in half] + [(-px * fat, py) for px, py in reversed(half) if px > 0.01])
    both = lambda pts: [spline([(q * px * fat, py) for px, py in pts]) for q in (-1, 1)]
    body = mirror([(0, 6.6), (1.7, 6.2), (2.75, 5.0), (3.45, 3.7), (4.10, 2.3), (4.05, 1.0), (3.1, 0.22), (1.6, 0.05), (0, 0.12)])
    flow = cv.flow([(0, 5, 270), (0, 2, 270), (0, 0.4, 270), (2.6, 4.6, 292), (-2.6, 4.6, 248), (3.4, 2.5, 296), (-3.4, 2.5, 244), (3.3, 0.8, 262), (-3.3, 0.8, 278), (1.4, 3, 278), (-1.4, 3, 262)], 1.6)
    fur = cv.streak(flow, 0.6, 0.05, 7)

    ground = cv.mask(ellipse(0.25, 0.02, 4.3 * fat, 0.42))
    cv.lay(cv.soft(ground, 0.22), '#2a1524', 0.42)

    solid = cv.mask(body)
    m = cv.furry(solid, fur, 0.8, 0.05, 0.26)
    albedo = np.broadcast_to(rgb(sp['back'])[None, None, :], (cv.h, cv.w, 3)).copy()

    def tint(paths, colour, blur=0.25, amount=1.0, alpha=1.0, edge=0.2):
        nonlocal albedo
        k = (cv.furry(cv.mask(*paths), fur, amount, blur, edge) * alpha)[..., None]
        albedo = albedo * (1 - k) + rgb(colour)[None, None, :] * k

    tint(both([(3.4, 4.4), (4.6, 3.0), (4.6, 0.6), (3.7, 0.6), (3.75, 2.2)]), sp['cap'], 0.4, 1.2, 0.5)
    tint(both([(1.2, 5.6), (2.35, 4.2), (2.75, 2.6), (2.5, 1.1), (1.5, 0.3), (0.4, 0.2), (0.4, 5.6)]), sp['pale'] if not sp['mask'] else sp['muzzle'], 0.3, 1.3, 0.8)
    tint([mirror([(0, 6.2), (1.1, 5.6), (1.85, 4.2), (2.15, 2.6), (1.85, 1.1), (1.0, 0.2), (0, 0.0)])], sp['belly'], 0.25, 1.2)
    light = cv.dome(solid, 3.4, 1.0, 0.10, FRONT)
    for q in (-1, 1):  # the thighs bulge out in front
        thigh = cv.mask(move(ellipse(0, 0, 1.45, 1.75), q * 2.62 * fat, 1.72, q * 14))
        f = cv.soft(thigh, 0.22) * 0.72
        light = light * (1 - f) + cv.dome(thigh, 1.5, 1.0, 0.1, FRONT) * f
    cv.lay(m, shaded(cv, albedo, light, fur))
    for q in (-1, 1):
        fold = spline([(q * 1.42 * fat, 2.75), (q * 1.20 * fat, 1.75), (q * 1.45 * fat, 0.72)], closed=False)
        cv.multiply(cv.soft(cv.mask(ribbon(fold, 0.26, (0.1, 0.2))), 0.12) * m, '#b48a86', 0.55)
    cv.hairs(m * (solid > 0.5), flow, 1700, 0.42, 0.045, 0.11, light=0.6, alpha=0.5, seed=21)
    ring = solid * (nd.gaussian_filter(solid, 0.12 * cv.s) < 0.74)
    cv.hairs(ring, flow, 1300, 0.26, 0.05, 0.09, light=0.55, alpha=0.9, seed=22, only=False, spread=20, bend=20)

    for q in (-1, 1):
        fx = q * 2.42 * fat
        coat = cv.col.copy()
        foot_front(cv, fx, 0.34, q, 0.88, turn=10)
        # the fur of the leg falls over the foot
        over = cv.furry(cv.mask(spline([(fx - 1.25, 1.75), (fx - 1.12, 0.74), (fx - 0.35, 0.62), (fx + 0.40, 0.64), (fx + 1.15, 0.80), (fx + 1.25, 1.75)])), fur, 1.6, 0.06, 0.22)
        cv.over(over * m, coat)

    # the shadow of the chin on the chest, then the head
    chin = cv.mask(ellipse(0.1, 5.3, 2.6 + 1.2 * c, 1.15 + 0.3 * c))
    cv.multiply(cv.soft(chin, 0.35) * m, '#a5787c', 0.62)
    hy = 7.25
    head_front(cv, sp, c, 0, hy, 1.0, look, closed)

    # arms: a furry sleeve from under the cheek to the seed
    sy = hy - 2.62 * sp['snout'] ** 0.5 - max(0, seed_length - 1.6) * 0.44
    if not empty:
        seed(cv, 0.02, sy, seed_length, 4)
    for q in (-1, 1):
        reach = 0.30 + 0.16 * seed_length
        sleeve = spline([(q * (2.45 + 0.3 * c) * fat, 4.40), (q * 2.45 * fat, 3.55), (q * 1.95, 3.22), (q * (reach + 0.95), sy - 0.74), (q * (reach + 0.62), sy - 0.42), (q * (reach + 0.66), sy + 0.16), (q * 1.65, 4.45)])
        sm = cv.mask(sleeve)
        cv.shadow(sm * 1.0, 0.04, -0.16, 0.14, 0.40)
        sflow = cv.flow([(q * 2.3, 3.9, 200 if q > 0 else -20), (q * 1.0, 3.8, 160 if q > 0 else 20)], 1.0)
        sfur = cv.streak(sflow, 0.4, 0.045, 31)
        a = np.broadcast_to(rgb(sp['back'])[None, None, :], (cv.h, cv.w, 3)).copy()
        gx, gy = cv.grid()
        k = sstep(2.5, 1.4, np.abs(gx) + 0.10 * sfur + (gy - 3.6) * -0.25)[..., None]
        a = a * (1 - k) + rgb(sp['belly'])[None, None, :] * k
        cv.lay(cv.furry(sm, sfur, 0.8, 0.04, 0.25), shaded(cv, a, cv.dome(sm, 0.62, 1.0, 0.12, FRONT), sfur))
        cv.hairs(sm * (sm > 0.5), sflow, 260, 0.26, 0.04, 0.10, light=0.6, alpha=0.6, seed=33 + q)
        ring = sm * (nd.gaussian_filter(sm, 0.08 * cv.s) < 0.74)
        cv.hairs(ring, sflow, 260, 0.18, 0.04, 0.08, light=0.55, alpha=0.9, seed=35 + q, only=False, spread=24)
        hand(cv, q * (reach + 0.44), sy - 0.08, q, 0.86, 0.72, turn=-q * 74)
        cv.hairs(cv.mask(ellipse(q * (reach + 0.95), sy - 0.12, 0.26, 0.42)) * (sm > 0.5), 180 if q > 0 else 0, 90, 0.34, 0.045, 0.07, light=0.6, alpha=0.95, seed=41 + q, spread=20)


def peek(cv, sp, c=0.25, closed=False, look=(0, 0)):
    """Looking out of a hole: the face, and two hands on the rim. The rim is y = 0."""
    for q in (-1, 1):
        hand(cv, q * 1.72, -0.10, q, 1.0, 0.9, turn=q * 10)
    head = Canvas((-5.4, -4.0, 5.4, 4.0), cv.s / cv.ss, ss=cv.ss)
    head_front(head, sp, c, 0, 0, 1.0, look, closed)
    chin = cv.mask(ellipse(0, 1.05, 3.1 + 1.2 * c, 1.55 + 0.2 * c))
    cv.multiply(cv.soft(chin, 0.22) * (cv.a > 0.02), '#8c4a58', 0.75)
    cv.stamp(head, 0, 2.28)


def ear_side(cv, sp, x, y, s, lean, far=False):
    """The near ear from the side, a cup that opens forward; or the far one, seen from behind."""
    put = lambda p: move(p, x, y, lean, s)
    shape = spline([(-0.46, -0.62), (-0.74, 0.10), (-0.52, 0.80), (0.05, 1.06), (0.58, 0.78), (0.76, 0.12), (0.52, -0.50), (0.06, -0.80)])
    m = cv.mask(put(shape), rough=0.006 * s)
    if far:
        cv.lay(m, cv.tones(cv.dome(m, 0.5 * s, sun=ABOVE), [mix(sp['ear'], '#2a1420', 0.5), mix(sp['ear'], '#2a1420', 0.15), sp['rim']], at=(0.42, 0.74), grain=0.03, soft=0.1))
        return
    cv.shadow(m, -0.05 * s, -0.10 * s, 0.10 * s, 0.45)
    cv.lay(m, cv.tones(cv.dome(m, 0.42 * s, sun=ABOVE), [mix(sp['ear'], '#2a1420', 0.4), sp['ear'], sp['rim']], at=(0.40, 0.66), grain=0.03, soft=0.10))
    inner = spline([(-0.22, -0.56), (-0.46, 0.06), (-0.30, 0.60), (0.08, 0.82), (0.46, 0.60), (0.60, 0.10), (0.42, -0.42), (0.08, -0.68)])
    deep = spline([(-0.16, -0.44), (-0.32, 0.0), (-0.16, 0.40), (0.12, 0.46), (0.34, 0.14), (0.30, -0.30), (0.10, -0.54)])
    n = cv.soft(cv.mask(put(inner)), 0.035 * s)
    cv.over(n, cv.tones(1 - cv.dome(n, 0.8 * s, sun=ABOVE), [mix(sp['ear_in'], '#6b2f42', 0.45), sp['ear_in'], mix(sp['ear_in'], '#ffe0d0', 0.5)], at=(0.30, 0.56), grain=0.03, soft=0.12))
    cv.over(cv.soft(cv.mask(put(deep)), 0.11 * s) * m, mix(sp['ear_in'], '#4a1d30', 0.75), 0.8)
    cv.hairs(cv.mask(put(ellipse(0.40, -0.66, 0.40, 0.26))), 112 + lean, 70, 0.46 * s, 0.035 * s, 0.09, bend=14, seed=51, colour=mix(sp['back'], sp['pale'], 0.6), alpha=0.8, spread=18)


def paw(cv, x, y, s, turn=0, long=1.0, dark=0.0):
    """A foot from the side, toes to the right. The heel is at (x, y)."""
    put = lambda p: move(p, x, y, turn, s)
    L = long
    sole = cv.mask(put(spline([(-0.20, 0.24), (-0.14, 0.03), (0.30 * L, 0.0), (0.80 * L, 0.02), (0.98 * L, 0.14), (0.86 * L, 0.36), (0.40 * L, 0.50), (0.0, 0.52)])))
    cv.lay(sole, cv.tones(cv.dome(sole, 0.28 * s, sun=ABOVE), pinks(dark), at=(0.40, 0.78), grain=0.03, soft=0.09))
    for (ax, ay), (bx, by) in [((0.62, 0.32), (1.06, 0.36)), ((0.66, 0.25), (1.22, 0.24)), ((0.62, 0.17), (1.28, 0.13)), ((0.50, 0.10), (1.10, 0.075))]:
        a, b = np.array([ax + L - 1, ay]), np.array([bx + L - 1, by])
        mid = (a + b) / 2 + [0, 0.05]
        cv.lay(cv.mask(put(capsule((b[0] + 0.06, b[1] - 0.01), (b[0] + 0.22, b[1] - 0.05), 0.04, 0.012))), mix('#ffeade', '#5b2436', dark * 0.6))
        t = cv.mask(put(capsule(a, mid, 0.10, 0.10)), put(capsule(mid, b, 0.10, 0.085)))
        cv.shadow(t, -0.01, -0.03, 0.03, 0.55, '#a8485a')
        cv.lay(t, cv.tones(cv.dome(t, 0.11 * s, sun=ABOVE), pinks(dark), at=(0.42, 0.72), grain=0.02, soft=0.1))


# how the outline of the body changes from one kind to the next (Syrian = 1)
BUILD = {
    'syrian': dict(tall=1.0, long=1.0, head=1.0, tail=0.85, belly=0),
    'campbell': dict(tall=1.0, long=0.92, head=1.02, tail=0.5, belly=1),
    'winter-white': dict(tall=1.07, long=0.93, head=1.03, tail=0.4, belly=1),
    'roborovski': dict(tall=1.02, long=0.84, head=1.10, tail=0.3, belly=2),
    'chinese': dict(tall=0.84, long=1.10, head=0.94, tail=3.2, belly=3),
}


def side(cv, name, c=0.0, step=None, closed=False, carry=False):
    """From the side, facing right. Standing, or one frame of a run (step goes from 0 to 1)."""
    sp, b = SPECIES[name], BUILD[name]
    T, L, H = b['tall'], b['long'], b['head']
    run = step is not None
    r = 1.0 if run else 0.0
    lift = r * (0.62 + 0.11 * np.sin(4 * np.pi * step)) if run else 0.0
    X = lambda x: 9.6 + (x - 9.6) * L * (1 + 0.07 * r)      # the shoulder stays, the rump moves
    Y = lambda y: 0.35 + (y - 0.35) * T * (1 - 0.10 * r) + lift
    B = lambda pts: [(X(px), Y(py)) for px, py in pts]
    back = [(10.9, 4.9), (9.4, 6.30 - 0.2 * r), (7.2, 7.20 - 0.35 * r), (4.7, 7.12 - 0.3 * r), (2.4, 6.05), (0.80, 4.25), (0.55, 2.45)]
    torso = spline(B(back + [(1.45, 1.00), (3.5, 0.42), (6.6, 0.42), (9.0, 0.62), (10.8, 1.5)]))
    hx, hy, tilt = 10.85 + 0.55 * r, Y(4.02) + 0.10 * r, 5 * r
    put = lambda pts: move(np.array(pts, float), hx, hy, tilt, 1.19 * H)
    at = lambda px, py: tuple(put([(px, py)])[0])
    n = sp['snout'] ** 1.4
    skull = spline(put([(2.34 * n, -0.52), (2.16 * n, -0.02), (1.56, 0.66), (0.72, 1.30), (-0.35, 1.78), (-1.6, 1.80), (-2.3, 0.5), (-2.0, -1.1), (-0.9, -1.92), (0.55, -1.98), (1.55, -1.66), (2.12 * n, -1.30), (2.36 * n, -0.92)]))
    pouch = put(ellipse(-0.42 - 0.55 * c, -0.72 - 0.10 * c, 1.42 + 0.86 * c, 1.18 + 0.66 * c, -8))

    guides = [(X(px), Y(py), g) for px, py, g in [(9.5, 6, 176), (7, 6.8, 183), (4.4, 6.6, 196), (2.0, 5, 226), (1.0, 3, 252), (7.6, 4.2, 198), (5, 4.6, 208), (3.2, 2.4, 226), (8, 1.4, 190), (5.6, 1.1, 194), (9.6, 2.2, 208)]]
    guides += [(*at(px, py), g) for px, py, g in [(2.1, -0.2, 158), (1.5, 0.5, 140), (0.5, 1.2, 156), (-1, 1.6, 176), (0.8, -0.7, 184), (-0.3, -0.9, 212), (1.3, -1.3, 198), (-1.4, 0.2, 200)]]
    flow = cv.flow(guides, 1.4)
    fur = cv.streak(flow, 0.6, 0.05, 61)

    if not run:
        cv.lay(cv.soft(cv.mask(ellipse(X(6.0), 0.02, 6.3 * L, 0.34)), 0.24), '#2a1524', 0.42)

    # ---- legs: only the shank and the foot come out under the coat
    def foot(phase, x, swing):
        if not run:
            return x, 0.0, 0.0
        q = (step + phase) % 1
        if q < 0.5:
            return x + swing * (1 - 4 * q), 0.0, 0.0
        q = (q - 0.5) * 2
        return x + swing * (2 * q - 1), 1.0 * np.sin(np.pi * q), -52 * np.sin(np.pi * q) * (1 - 0.7 * q)

    def limb(top, where, wide, thin, long, dark, seed):
        fx, fy, turn = where
        ankle = np.array([fx + 0.16, fy + 0.40])
        paw(cv, fx, fy, 1.0, turn, long, dark)
        mid = (np.array(top) + ankle) / 2 + [-0.15, 0]
        sm = cv.mask(ribbon(spline([top, tuple(mid), tuple(ankle)], closed=False), np.array([wide, (wide + thin) / 2, thin])))
        lf = cv.streak(np.degrees(np.arctan2(ankle[1] - top[1], ankle[0] - top[0])), 0.4, 0.045, seed)
        coat = mix(mix(sp['back'], sp['belly'], 0.55 if sp['mask'] == 0 else 0.85), '#4a2a3a', dark * 0.6)
        cv.lay(cv.furry(sm, lf, 0.8, 0.04, 0.25), shaded(cv, np.broadcast_to(rgb(coat)[None, None, :], (cv.h, cv.w, 3)), cv.dome(sm, wide * 0.6, sun=ABOVE), lf))

    hind, front = X(2.9), 9.15 + 0.5 * r
    limb((hind + 1.5, Y(2.0)), foot(0.0, hind + 1.35, 1.9), 1.5, 0.85, 1.3, 0.55, 71)
    limb((front + 1.1, Y(2.0)), foot(0.5, front + 1.25, 1.5), 1.2, 0.70, 0.85, 0.55, 72)
    limb((hind + 0.2, Y(1.9)), foot(0.5, hind, 1.9), 1.7, 0.90, 1.4, 0.0, 73)
    limb((front + 0.1, Y(2.0)), foot(0.0, front, 1.5), 1.35, 0.74, 0.9, 0.0, 74)

    # ---- tail
    tl, tx, ty = b['tail'], X(0.85), Y(2.35)
    if tl > 1.5:
        tail = spline([(tx, ty), (tx - tl * 0.40, ty - 0.75 + 0.3 * r), (tx - tl * 0.78, ty - 1.15 + 0.8 * r), (tx - tl * 1.05, ty - 1.05 + 1.2 * r)], closed=False)
        tm = cv.mask(ribbon(tail, [0.54, 0.38, 0.28, 0.12]))
    else:
        tm = cv.mask(capsule((tx, ty), (tx - tl, ty - 0.16), 0.27, 0.15))
    cv.lay(tm, cv.tones(cv.dome(tm, 0.3, sun=ABOVE), [mix(PINK_DARK, sp['ear'], 0.4), mix(PINK, sp['ear_in'], 0.4), PINK_LIGHT], at=(0.42, 0.76), grain=0.03, soft=0.1))

    ear_side(cv, sp, *at(-0.14, 1.28 + 0.36 * sp['ears']), 0.86 * sp['ears'] * H, -18 + 16 * r, far=True)

    # ---- body and head in one coat
    solid = cv.join(cv.mask(torso), cv.mask(skull), cv.mask(pouch), blur=0.26)
    m = cv.furry(solid, fur, 0.8, 0.045, 0.26)
    albedo = np.broadcast_to(rgb(sp['back'])[None, None, :], (cv.h, cv.w, 3)).copy()

    def tint(paths, colour, blur=0.25, amount=1.0, alpha=1.0, edge=0.2):
        nonlocal albedo
        k = (cv.furry(cv.mask(*paths), fur, amount, blur, edge) * alpha)[..., None]
        albedo = albedo * (1 - k) + rgb(colour)[None, None, :] * k

    tint([spline(B([(12.0, 5.9), (10, 5.7), (7, 6.0), (4.4, 5.8), (2.4, 4.7), (1.3, 3.2), (-1, 3.4), (-1, 8.6), (12.0, 8.6)]))], sp['cap'], 0.55, 1.7, 0.55)
    # the pale underside: a plain line for Syrian and Chinese, three arches for the dwarfs
    line = {0: [(11.4, 2.3), (10.0, 2.3), (8.6, 2.0), (7.0, 1.75), (5.6, 1.5), (4.9, 1.0), (3.4, 0.7), (1.5, 1.0)],
            1: [(11.6, 3.0), (10.6, 3.3), (9.7, 3.0), (9.1, 1.9), (8.2, 2.7), (7.0, 2.8), (6.0, 1.45), (5.0, 2.5), (3.7, 2.7), (2.4, 1.6), (0.9, 1.6)],
            2: [(11.6, 3.4), (10.4, 3.5), (9.3, 3.1), (8.3, 2.8), (7.0, 2.8), (5.9, 1.9), (4.8, 2.4), (3.5, 2.4), (2.2, 1.6), (0.7, 1.6)],
            3: [(11.4, 2.4), (10.0, 2.3), (8.6, 2.1), (7.0, 1.9), (5.6, 1.7), (4.3, 1.3), (2.8, 1.1), (1.1, 1.2)]}[b['belly']]
    if b['belly'] == 1:
        tint([spline(B([(px, py + 0.45) for px, py in line] + [(-0.5, -1.5), (12.8, -1.5)]))], sp['pale'] if name == 'campbell' else sp['cap'], 0.16, 1.4, 0.7)
    tint([spline(B(line + [(-0.5, -1.5), (12.8, -1.5)]))], sp['belly'], 0.16, 1.5)
    # the face
    if sp['mask'] == 0:
        tint([spline(put([(2.8, -0.70), (1.85, -0.50), (1.10, -0.75), (0.4, -1.12), (-0.5, -1.42 + 0.2 * c), (-1.5 - 0.6 * c, -1.9), (-0.8, -3.2), (3.0, -2.6)]))], sp['muzzle'], 0.12, 1.3)
    elif sp['mask'] == 1:
        tint([spline(put([(2.9, -0.72), (1.95, -0.42), (1.15, -0.52), (0.3, -0.62), (-0.7, -0.36 + 0.2 * c), (-1.7, -0.5), (-2.5, -1.6), (-1.0, -3.2), (3.0, -2.6)]))], sp['belly'], 0.12, 1.4)
    else:
        tint([spline(put([(3.0, -0.30), (2.0, 0.06), (1.50, -0.05), (0.9, -0.32), (0.1, -0.36), (-0.8, 0.05), (-1.9, -0.1), (-2.7, -1.4), (-1.0, -3.2), (3.0, -2.6)]))], sp['muzzle'], 0.12, 1.4)
    if sp['brow']:
        tint([spline(put([(0.20, 0.62), (0.36, 1.10), (0.86, 1.20), (1.30, 0.86), (1.30, 0.55), (0.80, 0.66)]))], '#fffaf0', 0.09, 1.0)
        tint([spline(put([(-2.0, 0.9), (-1.8, 1.5), (-0.9, 1.4), (-0.6, 0.9), (-1.2, 0.6)]))], '#fff3e2', 0.14, 1.3, 0.75)
    else:
        tint([spline(put([(0.10, 0.35), (0.45, 0.88), (1.10, 0.90), (1.50, 0.35), (1.10, -0.14), (0.45, -0.16)]))], sp['pale'], 0.16, 0.9, 0.55)
    if sp['flash']:
        # the dark streak starts under the ear and sweeps back over the cheek, a pale one runs behind it
        for (ox, oy), colour, widths, alpha in [((-0.46, 0.10), '#fff0d6', [0.04, 0.22, 0.40, 0.36, 0.05], 0.62), ((0, 0), sp['tick'], [0.08, 0.30, 0.46, 0.40, 0.04], 0.72)]:
            p = spline(put([(-0.62 + ox * 0.4, 0.50 + oy), (-1.02 + ox * 0.8 - 0.25 * c, -0.30 + oy), (-1.42 + ox - 0.55 * c, -1.02 + oy), (-1.95 + ox - 0.75 * c, -1.62 + oy), (-2.70 + ox - 0.75 * c, -1.98 + oy)]), closed=False)
            tint([ribbon(p, widths)], colour, 0.10, 2.4, alpha, 0.34)
    if sp['stripe']:
        w = 0.62 * sp['stripe']
        p = spline([at(0.35, 1.44), at(-0.9, 1.72)] + [(X(px), Y(py) - 0.20) for px, py in back[1:6]], closed=False)
        tint([ribbon(p, [0.12, w * 0.8, w, w * 1.05, w * 1.05, w, 0.1])], sp['tick'], 0.09, 1.6, 0.92)

    # ---- light: body, thigh, shoulder, cheek and brow are cushions of their own
    light = cv.dome(solid, 3.4 * T, 1.0, 0.10, ABOVE)
    cushions = [(move(ellipse(0, 0, 2.30, 2.25), X(3.0), Y(2.55), 14), 2.1, 0.66), (move(ellipse(0, 0, 1.35, 1.75), X(8.9), Y(2.3), -8), 1.3, 0.42),
                (pouch, 1.3 + 0.6 * c, 0.52 + 0.3 * c), (put(ellipse(0.7, 0.1, 1.75, 1.7)), 1.7, 0.35), (put(ellipse(1.75, -0.95, 0.78, 0.62)), 0.6, 0.45)]
    for shape, radius, k in cushions:
        part = cv.mask(shape)
        f = cv.soft(part, 0.20) * k
        light = light * (1 - f) + cv.dome(part, radius, 1.0, 0.1, ABOVE) * f
    gx, gy = cv.grid()
    floor = 0.13 * sstep(Y(2.6), Y(0.4), gy)  # the bedding throws some light up
    cv.lay(m, shaded(cv, albedo, light + 0.03 + floor, fur))
    # creases: behind the cheek, in front of the thigh, behind the elbow, under the lip
    for p, w, k in [(spline(put([(-1.35 - 1.0 * c, 0.50 + 0.3 * c), (-1.85 - 1.05 * c, -0.6), (-1.45 - 0.9 * c, -1.6 - 0.3 * c)]), closed=False), 0.30, 0.42),
                    (spline(B([(4.5, 4.4), (5.35, 3.1), (5.25, 1.7), (4.5, 0.7)]), closed=False), 0.34, 0.55),
                    (spline(B([(7.6, 2.8), (7.55, 1.8), (7.9, 0.9)]), closed=False), 0.28, 0.40)]:
        cv.multiply(cv.soft(cv.mask(ribbon(p, w, (0.05, 0.1))), 0.15) * m, '#a4726c', k)
    cv.hairs(m * (solid > 0.5), flow, 2300, 0.46, 0.05, 0.12, light=0.55, alpha=0.5, seed=63)
    top = cv.soft(cv.mask(spline(B([(11.5, 5.2), (9, 5.4), (6, 5.6), (3.4, 5.0), (1.8, 3.6), (-1, 3.4), (-1, 9), (11.5, 9)]))), 0.5) * m
    cv.hairs(top * (solid > 0.6), flow, 420, 0.40, 0.05, 0.10, light=0.4, alpha=0.55, seed=66, colour=mix(sp['tick'], sp['back'], 0.35))
    ring = solid * (nd.gaussian_filter(solid, 0.12 * cv.s) < 0.74)
    cv.hairs(ring, flow, 1900, 0.26, 0.05, 0.09, light=0.55, alpha=0.9, seed=64, only=False, spread=16, bend=18)

    ear_side(cv, sp, *at(-1.10, 1.46), 1.06 * sp['ears'] * H, 26 + 16 * r)

    # ---- eye, nose, mouth, whiskers
    eye(cv, *at(0.84, 0.26), sp['eye'] * 1.06 * H, tilt=-4, shine=(0.08, 0.42), closed=closed)
    nose = cv.mask(spline(put([(2.10 * n, -0.16), (2.34 * n, -0.20), (2.45 * n, -0.38), (2.38 * n, -0.60), (2.24 * n, -0.66), (2.14 * n, -0.48)])))
    cv.lay(nose, cv.tones(cv.dome(nose, 0.22, sun=ABOVE), ['#b9535f', '#f08a90', '#ffc3ba'], at=(0.42, 0.74), grain=0.02, soft=0.08))
    cv.over(cv.mask(move(ellipse(0, 0, 0.075, 0.045), *at(2.32 * n, -0.44), 40)), '#7d2f3c', 0.9)
    lip = spline(put([(2.27 * n, -0.66), (2.22 * n, -0.98), (1.98 * n, -1.18), (1.66, -1.16), (1.46, -1.04)]), closed=False)
    cv.over(cv.mask(ribbon(lip, 0.08, (0.8, 0.05))), '#8a4a45', 0.8)
    for px, py in [(1.86, -0.72), (1.62, -0.58), (2.02, -0.60), (1.72, -0.90), (1.48, -0.80)]:
        cv.over(cv.mask(ellipse(*at(px, py), 0.034)), '#8d5a4c', 0.55)
    for i, (g, length, droop) in enumerate([(66, 1.7, 0.0), (38, 2.2, 0.35), (12, 2.4, 0.5), (-14, 2.2, 0.45), (202, 2.0, 0.55), (186, 2.2, 0.35)]):
        q = np.radians(g)
        p0 = np.array(at(1.80 if g < 90 else 1.55, -0.62 - 0.05 * i))
        d = np.array([np.cos(q), np.sin(q)])
        cv.lay(cv.mask(ribbon(spline([tuple(p0), tuple(p0 + d * length * 0.55 + [0, 0.12]), tuple(p0 + d * length - [0, droop])], closed=False), 0.034, (1.0, 0.05))), '#fffaf2', 0.75)
    if carry:
        seed(cv, *at(2.62 * n, -1.06), 1.5, -72)


def sleep(cv, name):
    """Curled up on her side of the bed: a ball of fur, the nose tucked behind the hands."""
    sp, b = SPECIES[name], BUILD[name]
    fat = {'syrian': 1.0, 'winter-white': 1.05, 'chinese': 0.94}.get(name, 1.0)
    ball = spline([(-4.9, 2.1), (-4.4, 3.9), (-2.5, 5.75), (0.3, 6.75 * fat), (3.1, 6.15 * fat), (5.0, 4.2), (5.45, 2.2), (4.6, 0.55), (2.2, 0.05), (-1.6, 0.05), (-4.2, 0.55)])
    flow = cv.flow([(-3, 4.6, 30), (-1, 6, 12), (1.5, 6, -14), (3.8, 4.8, -46), (5, 2.6, -82), (3.6, 0.9, -160), (1, 3.6, -20), (2.6, 2.6, -60), (0.5, 1.2, -170), (-3, 1, -150), (-4.4, 2.6, 60)], 1.5)
    fur = cv.streak(flow, 0.6, 0.05, 81)
    cv.lay(cv.soft(cv.mask(ellipse(0.2, 0.05, 5.6, 0.42)), 0.24), '#2a1524', 0.42)
    solid = cv.mask(ball)
    m = cv.furry(solid, fur, 0.8, 0.045, 0.26)
    albedo = np.broadcast_to(rgb(sp['back'])[None, None, :], (cv.h, cv.w, 3)).copy()

    def tint(paths, colour, blur=0.25, amount=1.0, alpha=1.0, edge=0.2):
        nonlocal albedo
        k = (cv.furry(cv.mask(*paths), fur, amount, blur, edge) * alpha)[..., None]
        albedo = albedo * (1 - k) + rgb(colour)[None, None, :] * k

    tint([spline([(-4.4, 4.6), (-2.6, 5.0), (0.2, 5.75), (2.7, 5.2), (4.4, 3.6), (5.1, 1.6), (7, 2), (5, 8), (-3, 8)])], sp['cap'], 0.5, 1.7, 0.6)
    low = [(-6, 1.6), (-3.2, 1.9), (-0.6, 1.5), (1.2, 0.95), (3.0, 0.75), (4.6, 0.5), (4, -1), (-6, -1)]
    if b['belly'] in (1, 2):
        low = [(-6, 2.2), (-3.2, 2.6), (-0.8, 2.2), (0.4, 1.3), (1.6, 2.5), (3.0, 2.5), (4.2, 1.0), (5.6, 0.9), (5, -1), (-6, -1)]
    tint([spline(low)], sp['belly'], 0.18, 1.5)
    if sp['stripe']:
        w = 0.62 * sp['stripe']
        tint([ribbon(spline([(-3.0, 5.0), (-1.4, 5.95), (0.5, 6.35 * fat), (2.8, 5.75 * fat), (4.55, 4.0), (5.05, 2.2)], closed=False), [w * 0.8, w, w * 1.1, w * 1.1, w, 0.15])], sp['tick'], 0.09, 1.6, 0.92)
    light = cv.dome(solid, 3.3, 1.0, 0.10, ABOVE)
    thigh = move(ellipse(0, 0, 2.15, 1.95), 2.75, 2.2, -18)
    part = cv.mask(thigh)
    f = cv.soft(part, 0.2) * 0.62
    light = light * (1 - f) + cv.dome(part, 1.9, 1.0, 0.1, ABOVE) * f
    gx, gy = cv.grid()
    cv.lay(m, shaded(cv, albedo, light + 0.03 + 0.13 * sstep(2.4, 0.3, gy), fur))
    crease = spline([(0.85, 3.75), (0.45, 2.5), (0.95, 1.2), (2.0, 0.55)], closed=False)
    cv.multiply(cv.soft(cv.mask(ribbon(crease, 0.36, (0.05, 0.1))), 0.15) * m, '#a4726c', 0.6)
    cv.hairs(m * (solid > 0.5), flow, 2200, 0.46, 0.05, 0.12, light=0.55, alpha=0.5, seed=83)
    ring = solid * (nd.gaussian_filter(solid, 0.12 * cv.s) < 0.74)
    cv.hairs(ring, flow, 1700, 0.26, 0.05, 0.09, light=0.55, alpha=0.9, seed=84, only=False, spread=16, bend=18)
    # one hind foot sticks out
    paw(cv, 1.35, 0.02, 0.95, 176, 1.3)

    # the face rests on the hands
    head = Canvas((-5.0, -4.0, 5.0, 4.0), cv.s / cv.ss, ss=cv.ss)
    head_front(head, sp, 0.18, 0, 0, 0.98, closed=True, whiskers=True)
    cv.multiply(cv.soft(cv.mask(ellipse(-1.9, 2.05, 3.0, 2.35)), 0.4) * m, '#8c5e62', 0.55)
    cv.stamp(head, -2.45, 2.62, 13)
    for q, hx, hy, g in [(-1, -2.95, 0.42, 76), (1, -1.35, 0.30, -80)]:
        hand(cv, hx, hy, q, 0.80, 0.7, turn=g)


def sheet(names, draw, box, px, path, ground='#f4d58a'):
    from PIL import Image
    row = []
    for n in names:
        cv = Canvas(box, px, ss=2)
        draw(cv, n)
        row.append(np.asarray(on(cv.picture(), ground)))
    Image.fromarray(np.hstack(row)).save(path)


if __name__ == '__main__':
    import sys
    what, names, px, path = sys.argv[1], sys.argv[2].split(','), int(sys.argv[3]), sys.argv[4]
    c = float(sys.argv[5]) if len(sys.argv) > 5 else 0.7
    if what == 'face':
        sheet(names, lambda cv, n: head_front(cv, SPECIES[n], c), (-5.4, -4.0, 5.4, 3.8), px, path)
    if what == 'sit':
        sheet(names, lambda cv, n: sit(cv, SPECIES[n], c), (-6.2, -0.9, 6.2, 11.2), px, path)
    if what == 'side':
        sheet(names, lambda cv, n: side(cv, n, c), (-4.6, -0.8, 16.2, 8.6), px, path)
    if what == 'sleep':
        sheet(names, sleep, (-6.6, -0.8, 6.6, 7.8), px, path)
    if what == 'run':
        from PIL import Image
        ims = []
        for k in range(8):
            cv = Canvas((-4.4, -0.6, 16.6, 8.8), px, ss=2)
            side(cv, names[0], c, step=k / 8)
            ims.append(np.asarray(on(cv.picture())))
        Image.fromarray(np.vstack([np.hstack(ims[i:i + 2]) for i in range(0, 8, 2)])).save(path)
