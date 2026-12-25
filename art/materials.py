"""What things are made of. Every function paints one part on a sheet, in centimetres."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as nd

from engine import ellipse, mix, move, rect, rgb, ribbon, spline, sstep

HERE = os.path.dirname(os.path.abspath(__file__))
PLUM = '#2a1524'

WOODS = {
    'birch': ('#a86a3c', '#dba066', '#f1c88f', '#fee4b4'),
    'pine': ('#a9653a', '#dc9b57', '#f0bd78', '#fbdca4'),
    'walnut': ('#4c2a22', '#7a4a34', '#9c6646', '#c08a62'),
    'dark': ('#33191c', '#563029', '#744437', '#93604b'),
    'blue': ('#28465c', '#3f6d85', '#5c92a6', '#8dbcc6'),
    'pink': ('#9c3f55', '#d5647a', '#ef8b99', '#ffb9bb'),
    'green': ('#3b5b35', '#5f8a4b', '#86ae62', '#b6d188'),
    'straw': ('#9a7330', '#cda14b', '#e6c470', '#f8e2a0'),
}


def part(cv, path, margin=0.8):
    """The window for one part and its mask."""
    paths = path if isinstance(path, list) else [path]
    w = cv.window(*paths, margin=margin)
    return w, paths


def plain(cv, path, tones, bevel=0.4, grain=0.045, soft=0.07, at=(0.40, 0.62, 0.80), shadow=0.35, drop=(0.06, -0.12, 0.16), rough=0.0, even=False, seed=0, light=0.0, sun=None):
    """Any smooth, dull thing: three or four tones, light from the lamp."""
    w, paths = part(cv, path, 0.8 + drop[2] * 2)
    m = w.mask(*paths, rough=rough, even=even, seed=seed)
    if shadow:
        w.shadow(m, *drop, alpha=shadow)
    lit = w.dome(m, bevel, **({} if sun is None else {'sun': sun})) + light
    w.lay(m, w.tones(lit, tones, at=at, grain=grain, soft=soft))
    return w, m


def wood(cv, path, kind='birch', angle=0, seed=0, bevel=0.25, shadow=0.4, drop=(0.08, -0.16, 0.2), rings=1.0, light=0.0, even=False, rough=0.0):
    """A board: grain runs along the angle, with fine year rings and now and then a knot."""
    dark, mid, base, pale = (rgb(c) for c in WOODS[kind])
    w, paths = part(cv, path, 0.8 + drop[2] * 2)
    m = w.mask(*paths, even=even, rough=rough, seed=seed)
    if shadow:
        w.shadow(m, *drop, alpha=shadow)
    px = 1 / w.s * w.ss
    long = w.streak(angle, max(3.0, 30 * px), max(0.05, 1.4 * px), seed)
    broad = w.streak(angle, max(6.0, 50 * px), max(0.35, 5 * px), seed + 1)
    x, y = w.grid()
    a = np.radians(angle)
    across = -x * np.sin(a) + y * np.cos(a) + 0.10 * broad + 0.05 * w.slow(2.5, seed)
    step = max(0.55 / rings, 7 * px)
    line = sstep(0.80, 1.0, np.abs(np.cos(np.pi * across / step))) * (0.55 + 0.45 * sstep(-0.6, 0.8, broad))
    c = base[None, None, :] * (1 + 0.035 * long[..., None] + 0.05 * broad[..., None])
    c = c * (1 - 0.55 * line[..., None]) + mid[None, None, :] * (0.55 * line[..., None])
    lit = w.dome(m, bevel) + light
    tex = 0.7 * long + 0.5 * w.tooth()
    out = w.tones(lit, [c * 0.35 + dark * 0.65, c * 0.45 + mid * 0.55, c, c * 0.45 + pale * 0.55], at=(0.38, 0.52, 0.80), grain=0.045, soft=0.07, texture=tex)
    w.lay(m, np.clip(out, 0, 1))
    return w, m


def knot(cv, x, y, r=0.35, kind='birch', angle=0):
    dark, mid, base, pale = WOODS[kind]
    w = cv.window(ellipse(x, y, r * 3), margin=0.2)
    for k, c, a in [(2.0, mid, 0.35), (1.45, dark, 0.3), (1.0, mix(dark, PLUM, 0.35), 0.75), (0.5, PLUM, 0.6)]:
        w.over(w.soft(w.mask(ellipse(x, y, r * k * 1.35, r * k * 0.75, angle)), 0.05), c, a)


def cork(cv, path, seed=0, bevel=0.3, shadow=0.4, drop=(0.08, -0.16, 0.2), light=0.0, even=False, tone=('#6d3f25', '#a56a3d', '#c98f56', '#e4b67c'), size=0.12):
    """Pressed cork: a crowd of small light and dark crumbs."""
    w, paths = part(cv, path)
    m = w.mask(*paths, even=even, rough=0.02, seed=seed)
    if shadow:
        w.shadow(m, *drop, alpha=shadow)
    px = 1 / w.s * w.ss
    crumbs = w.slow(max(size, 1.6 * px), seed + 11)
    small = w.slow(max(size * 0.45, 1.0 * px), seed + 12)
    c = rgb(tone[2])[None, None, :] * (1 + 0.10 * crumbs[..., None] + 0.05 * small[..., None])
    pits = sstep(1.0, 1.9, crumbs * 0.6 + small * 0.8)[..., None]
    c = c * (1 - 0.6 * pits) + rgb(tone[0])[None, None, :] * 0.6 * pits
    spark = sstep(1.2, 2.0, -crumbs * 0.7 + small * 0.6)[..., None]
    c = c * (1 - 0.5 * spark) + rgb(tone[3])[None, None, :] * 0.5 * spark
    out = w.tones(w.dome(m, bevel) + light, [c * rgb('#7c5866'), c * rgb('#bd9490'), c, 1 - (1 - c) * (1 - rgb('#ffdca0') * 0.25)], at=(0.36, 0.52, 0.80), grain=0.06, soft=0.08)
    w.lay(m, np.clip(out, 0, 1))
    return w, m


def clay(cv, path, colour='#d98a63', seed=0, bevel=0.8, shadow=0.42, drop=(0.10, -0.2, 0.26), light=0.0, gloss=0.0, speckle=0.5, even=False, deep=None):
    """Fired clay. gloss adds the bright line of a glaze."""
    w, paths = part(cv, path)
    m = w.mask(*paths, even=even)
    if shadow:
        w.shadow(m, *drop, alpha=shadow)
    base = rgb(colour)
    tones = [mix(base, deep or '#4a1f33', 0.55), mix(base, deep or '#4a1f33', 0.24), base, mix(base, '#fff0d2', 0.42)]
    lit = w.dome(m, bevel) + light
    c = w.tones(lit, tones, at=(0.36, 0.54, 0.80), grain=0.05, soft=0.08)
    if speckle:
        px = 1 / w.s * w.ss
        n = w.slow(max(0.05, 1.0 * px), seed + 31)
        dots = sstep(2.1, 2.7, n)[..., None] * speckle
        c = c * (1 - dots) + mix(base, '#3a1a26', 0.65)[None, None, :] * dots
    w.lay(m, c)
    if gloss:
        w.glow(sstep(0.86, 0.95, lit) * m, '#ffffff', gloss)
    return w, m


def shine(cv, points, width, alpha=0.6, colour='#ffffff', clip=None, soft=0.03):
    """A light reflex: a soft tapered line."""
    p = ribbon(spline(points, closed=False), width, (0.05, 0.05))
    w = cv.window(p, margin=0.4)
    m = w.soft(w.mask(p), soft)
    if clip is not None:
        m = m * w.mask(clip)
    w.over(m * (w.a > 0.02), colour, alpha)


def line(cv, points, width, colour, alpha=1.0, taper=(0.6, 0.6), smooth=True, lay=False, clip=None):
    p = spline(points, closed=False) if smooth and len(points) > 2 else np.array([q[:2] for q in points], float)
    r = ribbon(p, width, taper)
    w = cv.window(r, margin=0.2)
    m = w.mask(r)
    if clip is not None:
        m = m * w.mask(clip)
    (w.lay if lay else w.over)(m, colour, alpha)


def wire(cv, points, width=0.22, tones=('#5d5560', '#a79da5', '#e6dcdc'), shadow=0.35, smooth=True, taper=(1, 1)):
    """Round metal wire."""
    p = spline(points, closed=False) if smooth and len(points) > 2 else np.array([q[:2] for q in points], float)
    r = ribbon(p, width, taper)
    w = cv.window(r, margin=0.5)
    m = w.mask(r)
    if shadow:
        w.shadow(m, 0.05, -0.10, 0.07, shadow)
    w.lay(m, w.tones(w.dome(m, width * 0.55), list(tones), at=(0.44, 0.76), grain=0.03, soft=0.08))


def glass(cv, path, tint='#cfe6e6', alpha=0.16, edge=0.55, streaks=()):
    """Clear glass: a breath of colour, brighter at the border, a few slanting reflections."""
    w = cv.window(path, margin=0.3)
    m = w.mask(path)
    inner = nd.gaussian_filter(m, 0.35 * w.s)
    w.lay(m * (alpha + (1 - sstep(0.5, 0.98, inner)) * edge * 0.6), tint)
    for x0, y0, x1, y1, width, a in streaks:
        d = np.array([[x0, y0], [x1, y1], [x1 + width, y1], [x0 + width, y0]])
        w.lay(w.soft(w.mask(d), 0.05) * m, '#ffffff', a)


# ---------------------------------------------------------------- loose stuff

PAPER = ('#fff8ea', '#fbecd2', '#f3dcba', '#fffdf6', '#f8e6cf')


def flakes(cv, inside, size=1.0, density=1.0, seed=0, colours=PAPER, shade='#b98f86', loose=False, flat=True):
    """Paper bedding: torn, slightly folded flakes, one over the other. inside is a closed path.
    loose lets them stick out over the edge."""
    r = np.random.default_rng(seed)
    p = np.asarray(inside, float)
    (x0, y0), (x1, y1) = p.min(0), p.max(0)
    w = cv.window(p, margin=size * 1.5)
    m = w.mask(p)
    if flat:
        w.lay(w.soft(m, 0.04) if not loose else w.soft(m, 0.2 * size), mix(colours[2], shade, 0.30))
    n = int((x1 - x0) * (y1 - y0) / size ** 2 * 5.2 * density)
    pts = np.stack([r.uniform(x0, x1, n), r.uniform(y0, y1, n)], 1)
    ij = w.px(pts).astype(int)
    ok = (ij[:, 0] >= 0) & (ij[:, 0] < w.w) & (ij[:, 1] >= 0) & (ij[:, 1] < w.h)
    pts, ij = pts[ok], ij[ok]
    pts = pts[m[ij[:, 1], ij[:, 0]] > 0.5]
    items = []
    for x, y in pts:
        s = size * r.uniform(0.55, 1.15)
        a = r.uniform(0, 360)
        t = np.sort(r.uniform(0, 2 * np.pi, 6)) if r.random() < 0.5 else np.linspace(0, 2 * np.pi, r.integers(4, 7), endpoint=False) + r.uniform(-0.3, 0.3)
        body = np.stack([np.cos(t) * r.uniform(0.42, 0.62, len(t)), np.sin(t) * r.uniform(0.24, 0.42, len(t))], 1)
        put = lambda q: move(q, x, y, a, s)
        c = mix(rgb(colours[r.integers(len(colours))]), shade, r.uniform(0.0, 0.16))
        items.append((move(put(body), 0.03 * s, -0.11 * s), mix(shade, PLUM, 0.25), 0.30))
        items.append((put(body), c, 1.0))
        fold = np.vstack([[[-0.6, 0.0]], body[np.sin(t) > 0], [[0.6, 0.0]]]) if (np.sin(t) > 0).sum() > 1 else None
        if fold is not None:
            items.append((put(np.array([[-0.45, 0.02], [0.45, 0.04], [0.42, 0.09], [-0.42, 0.07]])), mix(c, shade, 0.5), 0.55))
        items.append((put(np.array([[-0.34, 0.12], [0.30, 0.15], [0.26, 0.20], [-0.30, 0.17]])), '#ffffff', 0.55))
    if items:
        col, al = w.strokes(items)
        w.lay(al if loose else al * m, col)


def hollow(cv, path, seed=0, lit='#b9764a', within=None):
    """A dug-out space with a soft edge: dark under the roof, warm on the floor. within limits it to another shape."""
    w = cv.window(path, margin=1.5)
    m = w.mask(path, rough=0.12, seed=seed)
    if within is not None:
        m = m * w.mask(within)
    w.multiply(w.soft(m, 0.5) * (1 - m) * (w.a > 0.02), '#9a6a66', 0.6)
    # how far below the roof each spot lies
    roof = np.clip(w.soft(nd.shift(m, (-2.4 * w.s, 0.0), order=1), 1.1), 0, 1)
    near = np.clip(w.soft(nd.shift(m, (-0.9 * w.s, 0.0), order=1), 0.5), 0, 1)
    v = 0.34 * (1 - near) + 0.66 * (1 - roof) + 0.03 * w.slow(0.7, seed + 6)
    under, solid = w.col.copy(), w.a.copy()
    w.over(w.soft(m, 0.02), w.tones(v, ['#55313a', '#7a4a42', '#a26c50', lit], at=(0.14, 0.42, 0.74), grain=0.05, soft=0.14))
    # the far wall is made of the same flakes, in the shade
    flakes(w, path, 1.7, 0.40, seed + 7, ('#8f5f53', '#a06e5b', '#7d4f48', '#ad7b66'), shade='#5a3436', flat=False)
    w.multiply(m * (1 - near), '#7a4a4e', 0.6)
    w.col[...] = w.col * m[..., None] + under * (1 - m[..., None])
    w.a[...] = solid


def straws(cv, inside, length=5.0, width=0.14, count=300, angle=0, spread=40, seed=0, colours=('#d9b45c', '#efd384', '#b98f3e', '#c9bb62', '#f7e6a8'), loose=True, bend=18, shadow=0.35):
    """Hay and straw: many thin stalks."""
    r = np.random.default_rng(seed)
    p = np.asarray(inside, float)
    w = cv.window(p, margin=length * 0.6)
    m = w.mask(p)
    ys, xs = np.where(m > 0.5)
    items = []
    for i in r.integers(0, len(ys), count):
        x, y = w.x0 + xs[i] / w.s, w.y1 - ys[i] / w.s
        a0 = np.radians(angle + r.normal(0, spread))
        L = length * r.uniform(0.5, 1.15)
        d = np.array([np.cos(a0), np.sin(a0)])
        n = np.array([-d[1], d[0]])
        b = np.radians(r.normal(0, bend)) * L * 0.25
        q = spline([tuple([x, y] - d * L / 2), tuple(np.array([x, y]) + n * b), tuple([x, y] + d * L / 2)], closed=False)
        c = rgb(colours[r.integers(len(colours))])
        items.append((ribbon(q + [0.04, -0.07], width, (0.4, 0.2)), PLUM, shadow))
        items.append((ribbon(q, width * r.uniform(0.7, 1.2), (0.4, 0.2)), mix(c, '#8a5a3a', r.uniform(0, 0.28)), 1.0))
        items.append((ribbon(q + n * width * 0.2, width * 0.25, (0.2, 0.2)), mix(c, '#fff6d0', 0.6), 0.7))
    col, a = w.strokes(items)
    w.lay(a if loose else a * m, col)


def sand(cv, path, seed=0, tones=('#a77a4d', '#d9b27a', '#f0d5a2', '#fff0cc'), bevel=1.2, shadow=0.0, light=0.0):
    w, paths = part(cv, path)
    m = w.mask(*paths)
    px = 1 / w.s * w.ss
    n = w.slow(max(0.04, 0.8 * px), seed + 41)
    c = w.tones(w.dome(m, bevel) + light, list(tones), at=(0.36, 0.54, 0.82), grain=0.10, soft=0.09, texture=n)
    grains = sstep(1.7, 2.4, w.slow(max(0.05, 1.0 * px), seed + 42))[..., None]
    c = c * (1 - 0.45 * grains) + rgb(tones[0])[None, None, :] * 0.45 * grains
    w.lay(m, c)
    return w, m


def sunflower(cv, x, y, length=1.4, turn=0, shadow=0.45):
    """One sunflower seed with its stripes: the pattern of the shop."""
    s = length / 2
    put = lambda p: move(p, x, y, turn, s)
    shape = put(spline([(0, 1.0, 1), (0.36, 0.42), (0.52, -0.25), (0.32, -0.84), (0, -1.0), (-0.32, -0.84), (-0.52, -0.25), (-0.36, 0.42)]))
    w = cv.window(shape, margin=0.5)
    m = w.mask(shape)
    if shadow:
        w.shadow(m, 0.05 * length, -0.08 * length, 0.05 * length, shadow, ground=True)
    w.lay(m, w.tones(w.dome(m, 0.5 * s), ['#160d12', '#2b1d20', '#51403f'], at=(0.36, 0.72), grain=0.04, soft=0.07))
    stripes = [spline([(k * 0.08, 0.84), (k * 0.34, 0.25), (k * 0.42, -0.3), (k * 0.26, -0.84)], closed=False) for k in (-1.0, -0.40, 0.24, 0.90)]
    for p, width in zip(stripes, (0.08, 0.11, 0.13, 0.07)):
        w.over(w.mask(put(ribbon(p, width, (0.15, 0.3)))) * m, '#f6ead2', 0.94)


def grain_of(cv, x, y, kind, size, turn, r):
    """Other things in a seed mix."""
    put = lambda p: move(p, x, y, turn, size)
    kinds = {
        'oat': ([(0, 1), (0.28, 0.3), (0.26, -0.5), (0, -1), (-0.26, -0.5), (-0.28, 0.3)], '#e8c98a'),
        'corn': ([(-0.1, 0.8), (0.55, 0.62), (0.62, -0.2), (0.1, -0.85), (-0.45, -0.45), (-0.62, 0.35)], '#f2ab2c'),
        'pea': ([(0, 0.62), (0.52, 0.34), (0.60, -0.25), (0.10, -0.62), (-0.50, -0.34), (-0.60, 0.22)], '#8fae52'),
        'pumpkin': ([(0, 1), (0.52, 0.2), (0.44, -0.62), (0, -0.92), (-0.44, -0.62), (-0.52, 0.2)], '#f0e3c0'),
        'flax': ([(0, 0.6), (0.24, 0), (0, -0.6), (-0.24, 0)], '#7a452b'),
        'wheat': ([(0, 0.85), (0.32, 0.1), (0.22, -0.7), (0, -0.85), (-0.22, -0.7), (-0.32, 0.1)], '#cf9a55'),
    }
    pts, colour = kinds[kind]
    shape = put(spline(pts))
    w = cv.window(shape, margin=0.4)
    m = w.mask(shape)
    w.shadow(m, 0.04, -0.07, 0.05, 0.4, ground=False)
    base = mix(colour, '#ffffff', r.uniform(-0.0, 0.1))
    w.lay(m, w.tones(w.dome(m, 0.45 * size), [mix(base, '#5b2a1e', 0.5), base, mix(base, '#fff6d8', 0.5)], at=(0.42, 0.76), grain=0.04, soft=0.08))
    if kind in ('oat', 'wheat', 'pumpkin'):
        w.over(w.mask(put(ribbon(np.array([[0, 0.7], [0.02, -0.7]]), 0.07, (0.3, 0.3)))) * m, mix(base, '#5b2a1e', 0.45), 0.7)


def mix_of_seeds(cv, inside, size=0.6, count=200, kinds=('oat', 'corn', 'pea', 'wheat', 'pumpkin', 'flax'), sunflowers=0.25, seed=0):
    r = np.random.default_rng(seed)
    p = np.asarray(inside, float)
    w = cv.window(p, margin=size)
    m = w.mask(p)
    ys, xs = np.where(m > 0.5)
    order = np.sort(r.integers(0, len(ys), count))
    for i in order:
        x, y = w.x0 + xs[i] / w.s, w.y1 - ys[i] / w.s
        if r.random() < sunflowers:
            sunflower(w, x, y, size * 2.1, r.uniform(0, 360), 0.35)
        else:
            grain_of(w, x, y, kinds[r.integers(len(kinds))], size * r.uniform(0.75, 1.05), r.uniform(0, 360), r)


# ---------------------------------------------------------------- words on labels

_fonts = {}


def font(name, size):
    if (name, size) not in _fonts:
        path = {'gummy': 'gummy.ttf', 'bangla': 'atma.ttf', 'text': 'text.ttf'}[name.split('-')[0]]
        f = ImageFont.truetype(os.path.join(HERE, 'fonts', path), size)
        if name.startswith('gummy'):
            f.set_variation_by_axes([float(name.split('-')[2]) if name.count('-') > 1 else 100, float(name.split('-')[1]) if '-' in name else 700])
        _fonts[name, size] = f
    return _fonts[name, size]


def words(cv, text, x, y, height, colour, name='gummy-750', turn=0, align='centre', alpha=1.0, over=True, bend=0.0):
    """Text on a label. height is the size of the letters in cm."""
    k = 4
    size = int(height * cv.s * k)
    f = font(name, max(size, 8))
    box = f.getbbox(text)
    pad = size // 3
    img = Image.new('L', (box[2] - box[0] + 2 * pad, box[3] - box[1] + 2 * pad), 0)
    ImageDraw.Draw(img).text((pad - box[0], pad - box[1]), text, fill=255, font=f)
    if turn:
        img = img.rotate(turn, Image.BICUBIC, expand=True)
    img = img.resize((max(1, img.width // k), max(1, img.height // k)), Image.LANCZOS)
    a = np.asarray(img, np.float32) / 255
    cx, cy = (x - cv.x0) * cv.s, (cv.y1 - y) * cv.s
    left = cx - {'centre': img.width / 2, 'left': pad / k, 'right': img.width - pad / k}[align]
    top = cy - img.height / 2
    i, j = int(round(top)), int(round(left))
    m = np.zeros((cv.h, cv.w), np.float32)
    y0, x0, y1, x1 = max(i, 0), max(j, 0), min(i + a.shape[0], cv.h), min(j + a.shape[1], cv.w)
    if y1 > y0 and x1 > x0:
        m[y0:y1, x0:x1] = a[y0 - i:y1 - i, x0 - j:x1 - j]
    if bend:
        yy, xx = np.mgrid[0:cv.h, 0:cv.w].astype(np.float32)
        m = nd.map_coordinates(m, [yy - bend * cv.s * (1 - ((xx - cx) / (img.width / 2)) ** 2), xx], order=1)
    (cv.over if over else cv.lay)(m, colour, alpha)
