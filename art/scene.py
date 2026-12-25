"""The burrow: rooms, lamps, tunnels, earth and what lies in it. One unit here is 10 CSS pixels."""
import numpy as np
from scipy import ndimage as nd

from engine import Canvas, capsule, ellipse, mix, move, on, rect, rgb, ribbon, spline, sstep
from materials import PLUM, line, plain, shine, straws, wire

NIGHT = dict(
    wall=['#2f1624', '#57282f', '#93473a', '#cf7a3e', '#f2ab50', '#ffd47c', '#fff0b8'], steps=(0.10, 0.22, 0.38, 0.56, 0.75, 0.93),
    floor=['#2b1521', '#5a2c30', '#96523c', '#cc8449', '#edb566'], rim='#6b3f45', rim_light='#e09a5c', spill='#e8863c', spill_alpha=0.34,
    earth=['#1c111c', '#271823', '#33202b', '#432b34'], stone=['#2a1f30', '#4a3a4a', '#6b5868', '#94808c'], root=['#33202a', '#5b3b3c', '#86594e', '#b98668'],
    tunnel=['#1a0e18', '#2f1822', '#4b272d', '#7a4338'], glow=1.0)
DAY = dict(
    wall=['#a35f38', '#c98a4e', '#e6b46c', '#f6d490', '#fce6ae', '#fff1c8', '#fff8de'], steps=(0.07, 0.16, 0.28, 0.44, 0.66, 0.92),
    floor=['#a8683f', '#c98d55', '#e2b172', '#f2ce92', '#fbe3b4'], rim='#6f4128', rim_light='#e8b478', spill='#ffe0a0', spill_alpha=0.10,
    earth=['#6f4229', '#835134', '#94603f', '#a9744f'], stone=['#7d6a66', '#a3908a', '#c4b3a8', '#e6d9cc'], root=['#8f5f3a', '#b98654', '#d8ab74', '#f0d0a0'],
    tunnel=['#5c3322', '#7d4a2f', '#a26b43', '#c89361'], glow=0.0)
MODES = {'night': NIGHT, 'day': DAY}


def cave(w, h, seed=0, wob=1.0, arch=0.62):
    """The outline of a dug room: flat floor, arched roof, soft and a little uneven. Middle of the floor is (0, 0)."""
    r = np.random.default_rng(seed)
    f = [(k, r.normal(0, 0.017 * wob), r.uniform(0, 2 * np.pi)) for k in (2, 3, 4, 5)]
    pts = []
    for a in np.linspace(-20, 200, 15):
        t = np.radians(a)
        c, s = np.cos(t), np.sin(t)
        x = np.sign(c) * abs(c) ** 0.66 * w / 2
        y = np.sign(s) * abs(s) ** 0.80 * h * arch + h * (1 - arch)
        k = 1 + sum(m * np.sin(n * t + q) for n, m, q in f)
        pts.append((x * k, max(y * k, 0.13 * h)))
    pts += [(-w * 0.435, h * 0.045), (-w * 0.33, 0.005 * h), (0, 0.0), (w * 0.33, 0.005 * h), (w * 0.435, h * 0.045)]
    return spline(pts)


# ================================================================ lamps

def physalis(cv, x, y, s, m, lit=True):
    """The papery husk of a ground cherry with a light in it. (x, y) is where it hangs from, s its height."""
    put = lambda p: move(p, x, y, 0, s)
    line(cv, [(x + 0.12 * s, y + 0.40 * s), (x + 0.04 * s, y + 0.16 * s), (x, y - 0.08 * s)], 0.050 * s, '#7a7a3c', taper=(1, 0.8), lay=True)
    line(cv, [(x + 0.105 * s, y + 0.38 * s), (x + 0.028 * s, y + 0.15 * s)], 0.016 * s, '#c3c574', 0.8, taper=(1, 0.8))
    husk = put(spline([(0.0, -0.085), (0.13, -0.02), (0.30, -0.07), (0.44, -0.24), (0.455, -0.46), (0.33, -0.70), (0.14, -0.88), (0.035, -1.06, 1), (-0.08, -0.90), (-0.30, -0.72), (-0.45, -0.48), (-0.45, -0.24), (-0.31, -0.07), (-0.13, -0.02)]))
    w = cv.window(husk, margin=0.5 * s)
    k = w.mask(husk, rough=0.007 * s)
    cols = ['#8f2a1c', '#d2501f', '#f58427', '#ffbb45', '#fff0a8'] if lit else ['#9a3520', '#cf5a2a', '#ea8135', '#f6a453', '#ffcf8c']
    gx, gy = w.grid()
    d = np.sqrt(((gx - x) / 0.46) ** 2 + ((gy - y + 0.48 * s) / 0.56) ** 2) / s
    # each panel between two ribs is a small cushion
    u = (gx - x) / (0.46 * s * np.sqrt(np.clip(1 - ((gy - y + 0.44 * s) / (0.62 * s)) ** 2, 0.05, 1)))
    panel = np.cos((np.arcsin(np.clip(u, -1, 1)) / np.pi * 6) * np.pi) * -0.045
    light = np.clip(1.06 - d * 0.88, 0, 1) if lit else w.dome(k, 0.42 * s)
    w.lay(k, w.tones(light + panel, cols, at=(0.18, 0.36, 0.58, 0.84) if lit else (0.36, 0.50, 0.68, 0.86), grain=0.06, soft=0.07))
    for q in (-0.98, -0.60, -0.20, 0.22, 0.62, 0.98):
        rib = put(spline([(q * 0.08, -0.07), (q * 0.36, -0.13), (q * 0.45, -0.40), (q * 0.31, -0.72), (q * 0.10, -0.92), (0.03, -1.03)], closed=False))
        w.multiply(w.soft(w.mask(ribbon(rib, 0.030 * s, (0.9, 0.3))), 0.007 * s) * k, '#a83a1e', 0.8)
        w.glow(w.soft(w.mask(ribbon(rib + [-0.018 * s, 0], 0.014 * s, (0.6, 0.2))), 0.005 * s) * k, '#ffd98a', 0.45)
        for t in (0.26, 0.40, 0.54, 0.68):  # the fine net between the ribs
            a = rib[int(t * (len(rib) - 1))]
            for side in (-1, 1):
                net = np.array([a, a + [0.055 * s * side, 0.030 * s], a + [0.085 * s * side, 0.012 * s]])
                w.multiply(w.mask(ribbon(net, 0.012 * s, (1, 0.2))) * k, '#b5481f', 0.5)


def lantern(cv, x, y, s, m, lit=True):
    """A hurricane lantern, as it hangs in village houses. (x, y) is the top of the handle, s its height."""
    P = lambda pts: [(x + q[0] * s, y + q[1] * s, *q[2:]) for q in pts]
    metal = ['#5e2f22', '#a45a2c', '#dc9440', '#ffd684'] if lit else ['#6a4634', '#a87848', '#d9a868', '#f6d9a4']
    # wire handle and side tubes
    line(cv, P([(-0.235, -0.36), (-0.20, -0.10), (0, 0.0), (0.20, -0.10), (0.235, -0.36)]), 0.018 * s, '#5b4038', taper=(1, 1), lay=True)
    for q in (-1, 1):
        tube = ribbon(spline(P([(q * 0.16, -0.205), (q * 0.245, -0.25), (q * 0.262, -0.45), (q * 0.255, -0.70), (q * 0.19, -0.86)]), closed=False), 0.036 * s, (1, 1))
        plain(cv, tube, metal, 0.018 * s, shadow=0.2)
    # glass with the flame
    globe = spline(P([(-0.115, -0.30), (0.115, -0.30), (0.165, -0.44), (0.16, -0.58), (0.115, -0.70), (-0.115, -0.70), (-0.16, -0.58), (-0.165, -0.44)]))
    w = cv.window(globe, margin=0.2 * s)
    g = w.mask(globe)
    if lit:
        gx, gy = w.grid()
        d = np.sqrt(((gx - x) / 0.15) ** 2 + ((gy - y + 0.52 * s) / 0.20) ** 2) / s
        w.lay(g, w.tones(np.clip(1.15 - 0.75 * d, 0, 1), ['#e88a34', '#ffb648', '#ffdf8a', '#fff8d6'], at=(0.34, 0.55, 0.80), grain=0.05))
        flame = spline(P([(0, -0.39, 1), (0.042, -0.50), (0.030, -0.58), (0, -0.62), (-0.030, -0.58), (-0.042, -0.50)]))
        w.over(w.soft(w.mask(flame), 0.012 * s), '#ffffff', 0.95)
    else:
        w.lay(g, w.tones(w.dome(g, 0.14 * s), ['#b9c9c2', '#dbe6dc', '#f6faef'], at=(0.4, 0.7)), 0.72)
        w.over(w.mask(rect(x - 0.012 * s, y - 0.68 * s, x + 0.012 * s, y - 0.60 * s)), '#6a4a3c', 0.9)
    shine(cv, P([(-0.11, -0.60), (-0.125, -0.50), (-0.105, -0.38)]), 0.022 * s, 0.7, clip=globe)
    for a in (-0.42, -0.58):  # the wire guard
        line(cv, P([(-0.17, a), (0, a - 0.022), (0.17, a)]), 0.011 * s, '#6a4030', 0.9, taper=(1, 1), lay=True)
    # chimney, burner, tank
    for shape in ([(-0.095, -0.305), (-0.115, -0.24), (-0.07, -0.215), (-0.07, -0.15), (0.07, -0.15), (0.07, -0.215), (0.115, -0.24), (0.095, -0.305)],
                  [(-0.13, -0.69), (0.13, -0.69), (0.115, -0.77), (-0.115, -0.77)],
                  [(-0.20, -0.80), (-0.12, -0.765), (0.12, -0.765), (0.20, -0.80), (0.235, -0.90), (0.215, -0.985), (0, -1.0), (-0.215, -0.985), (-0.235, -0.90)]):
        plain(cv, spline(P(shape), tension=0.62), metal, 0.06 * s, at=(0.36, 0.52, 0.76), shadow=0.3, drop=(0, -0.012 * s, 0.012 * s))
    plain(cv, ellipse(x + 0.12 * s, y - 0.80 * s, 0.030 * s, 0.022 * s), metal, 0.02 * s, shadow=0.2)


# ================================================================ rooms

def room(cv, path, lamp, m, reach=11.0, floor=2.2, seed=0, kind='physalis', lamp_size=4.6, strength=1.0, scratches=26):
    """A dug room with a lamp. lamp = (x, y) of the string. reach is how far the light gets."""
    r = np.random.default_rng(seed)
    p = np.asarray(path)
    x0, y0, x1, y1 = p[:, 0].min(), p[:, 1].min(), p[:, 0].max(), p[:, 1].max()
    inside = cv.mask(path, rough=0.10, seed=seed)
    gx, gy = cv.grid()
    lx, ly = lamp[0], lamp[1] - lamp_size * 0.55
    # warm light creeps into the earth around the room
    spill = cv.soft(inside, 1.5) * (1 - inside)
    cv.lay(np.clip(spill * 1.5, 0, 1), m['spill'], m['spill_alpha'])
    # the cut edge of the earth
    edge = sstep(0.12, 0.55, cv.soft(cv.mask(ribbon(np.vstack([path, path[:1]]), 1.05), rough=0.12, seed=seed + 1), 0.12))
    e_light = np.clip(0.42 + 0.34 * (ly - gy) / (y1 - y0) + 0.16 * cv.slow(0.5, seed + 2) * 0.5, 0, 1)
    cv.lay(edge, cv.tones(e_light, [mix(m['rim'], PLUM, 0.45), m['rim'], mix(m['rim'], m['rim_light'], 0.45), m['rim_light']], at=(0.30, 0.52, 0.72), grain=0.10))
    # the wall behind
    d = np.sqrt((gx - lx) ** 2 + ((gy - ly) * 1.05) ** 2)
    depth = nd.distance_transform_edt(inside > 0.5) / cv.s
    light = strength / (1 + (d / reach) ** 2.1)
    light = light * (0.55 + 0.45 * sstep(0, 2.6, depth)) + 0.035 * cv.slow(1.6, seed + 3) + 0.02 * cv.slow(0.45, seed + 4)
    strata = cv.streak(3 + 5 * np.sin(gx / 9), 5.0, 0.30, seed + 5)
    cv.lay(inside, cv.tones(light + 0.018 * strata, m['wall'], at=m['steps'], grain=0.030, soft=0.055))
    # claw marks, three or four at a time, where she dug
    items = []
    for i in range(scratches):
        cx, cy = r.uniform(x0 + 1, x1 - 1), r.uniform(y0 + floor + 1, y1 - 0.8)
        a, n = r.uniform(50, 130), r.integers(3, 5)
        for k in range(n):
            off = (k - n / 2) * 0.34
            q = move(spline([(off, -0.55), (off + 0.06, 0), (off + 0.02, 0.55 + 0.1 * k)], closed=False), cx, cy, a - 90, r.uniform(0.7, 1.3))
            items += [(ribbon(q + [0.05, -0.05], 0.17, (0.1, 0.2)), m['wall'][-2], 0.30), (ribbon(q, 0.15, (0.1, 0.2)), m['wall'][1], 0.42)]
    if items:
        col, a = cv.strokes(items)
        cv.over(a * inside * sstep(0.05, 0.5, light), col, 0.8)
    # little stones that stick in the wall
    for i in range(7):
        sx, sy = r.uniform(x0 + 1.2, x1 - 1.2), r.uniform(y0 + floor + 1.4, y1 - 1.2)
        if np.hypot(sx - lx, sy - ly) > lamp_size * 0.9:
            pebble(cv, sx, sy, r.uniform(0.22, 0.5), m, r, clip=inside, tone=0.35)
    # floor of trodden earth
    fl = np.vstack([[[x0 - 1, y0 - 1], [x1 + 1, y0 - 1]], spline([(x1 + 1, y0 + floor * 1.25), (x1 * 0.6, y0 + floor * 1.02), (0, y0 + floor * 0.94), (x0 * 0.6, y0 + floor * 1.02), (x0 - 1, y0 + floor * 1.25)], closed=False)])
    f = cv.mask(fl, rough=0.08, seed=seed + 6) * inside
    fall = strength / (1 + (np.abs(gx - lx) / (reach * 1.15)) ** 2.0) * (0.80 + 0.20 * sstep(y0, y0 + floor, gy))
    cv.multiply(cv.soft(f, 0.35) * (1 - f) * inside, m['wall'][0], 0.45)
    cv.over(f, cv.tones(fall + 0.05 * cv.slow(0.3, seed + 7), m['floor'], at=(0.20, 0.38, 0.58, 0.80), grain=0.08))
    crumbs = []
    for i in range(150):
        cx, cy = r.uniform(x0 + 0.6, x1 - 0.6), y0 + r.uniform(0.15, floor * 0.95)
        s = r.uniform(0.05, 0.16)
        crumbs += [(ellipse(cx + 0.03, cy - 0.04, s * 1.3, s * 0.8, n=10), m['floor'][0], 0.45), (ellipse(cx, cy, s * 1.2, s * 0.75, r.uniform(0, 180), n=10), m['floor'][r.integers(2, 5)], 0.9)]
    col, a = cv.strokes(crumbs)
    cv.over(a * f, col)
    # the roof keeps its shadow
    near = (1 - sstep(0.0, 1.9, depth)) * inside
    cv.multiply(near * sstep(y0 + floor, y1, gy + 1.5), m['wall'][0], 0.72 if m['glow'] else 0.45)
    thin = (1 - sstep(0.0, 0.34, depth)) * inside
    cv.multiply(thin, m['wall'][0], 0.6)
    # root hairs through the roof
    for i in range(9):
        t = r.uniform(0.12, 0.88)
        rx = x0 + (x1 - x0) * t
        col_ = np.where((np.abs(p[:, 0] - rx) < 1.2) & (p[:, 1] > (y0 + y1) / 2))[0]
        if len(col_) == 0 or abs(rx - lamp[0]) < 1.6:
            continue
        ry = p[col_, 1].max()
        L = r.uniform(0.8, 2.6)
        q = [(rx, ry + 0.5), (rx + r.normal(0, 0.25), ry - L * 0.4), (rx + r.normal(0, 0.5), ry - L)]
        line(cv, q, r.uniform(0.09, 0.17), m['root'][1], 0.95, taper=(1, 0.1), lay=True)
        line(cv, [(a - 0.03, b) for a, b in q], 0.05, m['root'][3], 0.6, taper=(1, 0.1))
    # the lamp
    if kind:
        roof = float(p[np.abs(p[:, 0] - lamp[0]) < 1.5, 1].max()) + 0.3
        top = min(lamp[1], roof - 1.5) + 0.2
        lamp = (lamp[0], top - 0.2)
        line(cv, [(lamp[0] - 0.5, roof), (lamp[0] - 0.1, (roof + top) / 2 + 0.2), (lamp[0], top - 0.2)], 0.17, m['root'][1], taper=(1, 0.8), lay=True)
        if m['glow']:
            halo = np.exp(-((gx - lx) ** 2 + (gy - ly) ** 2) / (2 * (lamp_size * 0.62) ** 2))
            cv.glow(halo * inside, '#ffd070', 0.62)
        (physalis if kind == 'physalis' else lantern)(cv, lamp[0], lamp[1], lamp_size, m, bool(m['glow']))
    return inside


def pebble(cv, x, y, s, m, r, clip=None, tone=0.0):
    pts = [(np.cos(t) * r.uniform(0.85, 1.12) * 1.25, np.sin(t) * r.uniform(0.80, 1.1) * 0.85) for t in np.linspace(0, 2 * np.pi, 7, endpoint=False)]
    p = move(spline(pts), x, y, r.uniform(-30, 30), s)
    w = cv.window(p, margin=s + 0.3)
    k = w.mask(p)
    if clip is not None:
        i0, j0 = int(round((cv.y1 - w.y1) * cv.s)), int(round((w.x0 - cv.x0) * cv.s))
        k = k * clip[i0:i0 + w.h, j0:j0 + w.w]
    w.shadow(k, 0.10 * s, -0.22 * s, 0.14 * s, 0.5)
    cols = [mix(c, m['wall'][2], tone) for c in m['stone']]
    (w.over if clip is not None else w.lay)(k, w.tones(w.dome(k, s), cols, at=(0.36, 0.54, 0.80), grain=0.08))


# ================================================================ earth

def periodic(size, scale, seed):
    """Soft noise that fits to itself on all sides. scale in pixels."""
    n = np.random.default_rng(seed).normal(size=(size, size)).astype(np.float32)
    n = nd.gaussian_filter(n, scale, mode='wrap')
    return (n - n.mean()) / (n.std() + 1e-9)


def earth(mode, css=480, px=1.6):
    """The ground of every page: a square that repeats."""
    m = MODES[mode]
    cv = Canvas((0, 0, css / 10, css / 10), px * 10, ss=1)
    n = cv.w
    tooth = periodic(n, 0.8, 1) * 0.8 + periodic(n, 2.2, 2) * 0.7
    cv._tooth = tooth / tooth.std()
    big, mid = periodic(n, 60 * px, 3), periodic(n, 16 * px, 4)
    layers = nd.gaussian_filter(np.random.default_rng(5).normal(size=(n, n)).astype(np.float32), (2.6 * px, 46 * px), mode='wrap')
    layers = layers / layers.std()
    e = m['earth']
    v = 0.5 + 0.075 * big + 0.075 * mid + 0.085 * layers
    cv.lay(np.ones((n, n), np.float32), cv.tones(v, [mix(e[0], e[1], 0.45), e[1], mix(e[1], e[2], 0.55), mix(e[1], e[2], 0.95)], at=(0.36, 0.56, 0.72), grain=0.055, soft=0.10))
    r = np.random.default_rng(8)
    S = css / 10
    wrap = lambda path: [np.asarray(path) + [dx, dy] for dx in (-S, 0, S) for dy in (-S, 0, S)]
    items = []
    for i in range(620):  # clods and crumbs
        x, y, s = r.uniform(0, S), r.uniform(0, S), r.choice([0.06, 0.09, 0.14, 0.24], p=[0.5, 0.3, 0.15, 0.05]) * r.uniform(0.7, 1.2)
        pts = [(np.cos(t) * r.uniform(0.8, 1.15) * 1.2, np.sin(t) * r.uniform(0.75, 1.1) * 0.85) for t in np.linspace(0, 2 * np.pi, 7, endpoint=False)]
        body = move(spline(pts, step=4), x, y, r.uniform(0, 180), s)
        light = r.random() < 0.62
        for q in wrap(body):
            if q[:, 0].max() < 0 or q[:, 0].min() > S or q[:, 1].max() < 0 or q[:, 1].min() > S:
                continue
            items.append((q + [0.25 * s, -0.35 * s], e[0], 0.55))
            items.append((q, mix(e[2], e[3], r.uniform(0.1, 1.0)) if light else mix(e[0], e[1], 0.3), 0.85))
            if light and s > 0.12:
                items.append((move(q, -0.10 * s, 0.22 * s, 0, 0.5, about=q.mean(0)), mix(e[3], '#ffffff', 0.10), 0.6))
    for i in range(16):  # hair-thin roots
        x, y, a = r.uniform(0, S), r.uniform(0, S), r.uniform(200, 340)
        c = [(x, y)]
        for k in range(4):
            a += r.normal(0, 24)
            c.append((c[-1][0] + np.cos(np.radians(a)) * r.uniform(0.7, 1.5), c[-1][1] + np.sin(np.radians(a)) * r.uniform(0.7, 1.5)))
        th = ribbon(spline(c, closed=False), 0.075, (0.8, 0.1))
        for q in wrap(th):
            items.append((q, mix(e[3], m['root'][2], 0.35), 0.55))
    col, a = cv.strokes(items)
    cv.over(a, col)
    return cv


def coin(cv, x, y, s, m, turn=0):
    """An old copper coin: raised rim, a wreath and the Bangla number one, worn flat in places."""
    dim = 0.0 if not m['glow'] else 0.22
    dark, mid, light, top = [mix(c, PLUM, dim) for c in ('#6b3f28', '#b3713c', '#d99a55', '#ffdca0')]
    disc = ellipse(x, y, s, s * 0.98, turn)
    w = cv.window(disc, margin=0.4)
    k = w.mask(disc)
    w.shadow(k, 0.06, -0.14, 0.12, 0.5, ground=True)
    worn = w.slow(0.34 * s, 3)
    w.lay(k, w.tones(0.50 + 0.05 * worn + 0.16 * (w.dome(k, s) - 0.5), [dark, mid, light], at=(0.36, 0.56), grain=0.07))
    rim = [disc, ellipse(x, y, s * 0.88, s * 0.86, turn)]
    r = w.mask(*rim, even=True)
    w.over(r, w.tones(w.dome(r, 0.06 * s), [dark, mid, light, top], at=(0.32, 0.46, 0.66), grain=0.04))

    def raised(path):  # struck metal: light on one side, shade on the other
        p = move(path, x, y, turn, s)
        q = w.mask(p)
        w.multiply(w.mask(move(p, 0.030 * s, -0.040 * s)) * k, dark, 0.55)
        w.glow(w.mask(move(p, -0.022 * s, 0.030 * s)) * k, top, 0.55)
        w.over(q * k, light, 0.95)

    for i in range(13):
        t = np.radians(-60 + i * 300 / 12 - 90 + 90)
        leaf = spline([(0, 0.13, 1), (0.055, 0), (0, -0.13, 1), (-0.055, 0)])
        raised(move(leaf, np.cos(t - np.pi / 2 + np.radians(30)) * 0.69, np.sin(t - np.pi / 2 + np.radians(30)) * 0.68, np.degrees(t) - 60))
    from materials import words
    words(w, '১', x + 0.03 * s, y - 0.045 * s, 0.92 * s, dark, 'bangla', alpha=0.75)
    words(w, '১', x, y, 0.92 * s, top, 'bangla', alpha=0.9)
    patina = sstep(0.8, 1.7, worn)
    w.over(patina * k, mix('#6f9a84', PLUM, dim), 0.55)


def ammonite(cv, x, y, s, m, turn=0):
    """A small fossil, curled up like a sleeper."""
    dim = 0.0 if not m['glow'] else 0.24
    cols = [mix(c, PLUM, dim) for c in ('#5f4a4c', '#a07f6d', '#cba98a', '#f3dcb6')]
    turns = 2.7
    t = np.linspace(0, 2 * np.pi * turns, 260)
    rad = 0.060 * np.exp(0.163 * t)
    c = np.stack([np.cos(t) * rad, np.sin(t) * rad], 1)
    wide = rad * 0.90
    wide[-26:] = wide[-26:] * np.sqrt(np.clip(1 - np.linspace(0, 0.97, 26) ** 2, 0, 1))
    d = np.gradient(c, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    whole = move(np.vstack([c + n * wide[:, None] / 2, (c - n * wide[:, None] / 2)[::-1]]), x, y, turn, s)
    w = cv.window(whole, margin=0.5)
    k = w.mask(whole)
    w.shadow(k, 0.08, -0.16, 0.14, 0.5, ground=True)
    # each round is a tube of its own: the older rounds lie under the younger
    for lo in range(0, 259, 20):
        hi = min(lo + 24, 259)
        part = move(np.vstack([(c + n * wide[:, None] / 2)[lo:hi + 1], (c - n * wide[:, None] / 2)[lo:hi + 1][::-1]]), x, y, turn, s)
        q = w.mask(part)
        mid = c[(lo + hi) // 2]
        a = np.radians(turn)
        up = mid[0] * np.sin(a) + mid[1] * np.cos(a)
        lit = 0.50 + 0.20 * up / (np.hypot(*mid) + 1e-6)
        w.lay(q, w.tones(np.full((w.h, w.w), lit, np.float32) + 0.03 * w.slow(0.1 * s, 2), cols, at=(0.34, 0.50, 0.68), grain=0.07))
    for i in range(30, 250, 7):  # ribs, bent forward
        q = np.array([c[i] - n[i] * wide[i] * 0.46, c[min(i + 3, 259)], c[i] + n[i] * wide[i] * 0.46])
        rib = move(spline([tuple(e) for e in q], closed=False), x, y, turn, s)
        th = 0.10 * rad[i] * s + 0.02
        w.multiply(w.soft(w.mask(ribbon(rib, th, (0.5, 0.5))), 0.012 * s) * k, '#8a6a62', 0.75)
        w.glow(w.soft(w.mask(ribbon(rib + [-0.03 * s * rad[i], 0.05 * s * rad[i]], th * 0.7, (0.5, 0.5))), 0.012 * s) * k, '#ffe9c4', 0.30)
    seam = move(np.vstack([(c - n * wide[:, None] / 2)[60:]]), x, y, turn, s)
    w.multiply(w.soft(w.mask(ribbon(seam, 0.045 * s, (0.4, 0.8))), 0.018 * s) * k, '#6a4a4c', 0.85)


def worm(cv, x, y, s, m):
    """An earthworm on its way."""
    dim = 0.12 if m['glow'] else 0
    c = spline([(x - 2.6 * s, y - 0.3 * s), (x - 1.6 * s, y + 0.45 * s), (x - 0.4 * s, y + 0.1 * s), (x + 0.5 * s, y - 0.55 * s), (x + 1.7 * s, y - 0.1 * s), (x + 2.5 * s, y + 0.75 * s)], closed=False)
    p = ribbon(c, np.array([0.22, 0.42, 0.46, 0.46, 0.44, 0.34, 0.12]) * s)
    w, k = plain(cv, p, [mix(q, PLUM, dim) for q in ('#8f4350', '#cf6f72', '#ee9a90', '#ffcfc0')], 0.24 * s, at=(0.36, 0.50, 0.74), shadow=0.0)
    for i in range(4, len(c) - 4, 3):
        d = c[i + 1] - c[i - 1]
        n = np.array([-d[1], d[0]]) / np.linalg.norm(d)
        w.multiply(w.mask(ribbon(np.array([c[i] - n * 0.22 * s, c[i] + d * 0.1, c[i] + n * 0.22 * s]), 0.05 * s, (1, 1))) * k, '#b0545c', 0.55)
    saddle = ribbon(c[44:56], 0.50 * s, (0.9, 0.9))
    w.over(w.mask(saddle), mix('#f7b3a4', PLUM, dim), 0.7)


def marble(cv, x, y, s, m):
    """A glass marble somebody lost."""
    dim = 0.15 if m['glow'] else 0
    b = ellipse(x, y, s)
    w, k = plain(cv, b, [mix(q, PLUM, dim) for q in ('#2f6b6a', '#4f9f95', '#8fd0bd', '#d8f4e4')], 0.95 * s, at=(0.32, 0.50, 0.80), shadow=0.0)
    for q, c in ((-0.25, '#f7c23c'), (0.12, '#e57b8d')):
        swirl = move(ribbon(spline([(-0.85, q), (-0.3, q + 0.32), (0.3, q - 0.30), (0.88, q + 0.05)], closed=False), 0.26, (0.1, 0.1)), x, y, 28, s)
        w.over(w.soft(w.mask(swirl), 0.03 * s) * k, mix(c, PLUM, dim), 0.85)
    w.glow(w.soft(w.mask(ellipse(x - 0.36 * s, y + 0.42 * s, 0.20 * s, 0.13 * s, 35)), 0.02), '#ffffff', 0.95)


def button(cv, x, y, s, m, turn=0):
    dim = 0.2 if m['glow'] else 0
    P = lambda a, b, r: move(ellipse(0, 0, r), x + (a * np.cos(turn) - b * np.sin(turn)) * s, y + (a * np.sin(turn) + b * np.cos(turn)) * s, 0, s)
    holes = [P(a, b, 0.12) for a in (-0.2, 0.2) for b in (-0.2, 0.2)]
    w, k = plain(cv, [ellipse(x, y, s)] + holes, [mix(q, PLUM, dim) for q in ('#9a3f55', '#d5647a', '#f0929d', '#ffc9c4')], 0.22 * s, at=(0.34, 0.52, 0.80), even=True, shadow=0.0)
    ring = [ellipse(x, y, s * 0.70), ellipse(x, y, s * 0.60)]
    w.multiply(w.soft(w.mask(*ring, even=True), 0.03) * k, '#a84c60', 0.5)


def shard(cv, x, y, s, m, turn=0):
    """A piece of a painted clay pot."""
    dim = 0.22 if m['glow'] else 0
    p = move(spline([(-1.1, -0.35, 1), (-0.75, 0.55, 1), (0.10, 0.80), (0.95, 0.55, 1), (0.62, -0.10, 1), (0.92, -0.62, 1), (-0.15, -0.45)]), x, y, turn, s)
    w, k = plain(cv, p, [mix(q, PLUM, dim) for q in ('#7a3a28', '#b8603c', '#d98a5c', '#f2b98c')], 0.35 * s, at=(0.34, 0.50, 0.80), shadow=0.0)
    for q in (0.42, 0.10, -0.22):
        band = [(px, q + 0.10 * np.sin(px * 9) * (1 if abs(q - 0.10) < 0.01 else 0.12)) for px in np.linspace(-1.2, 1.1, 24)]
        w.over(w.mask(move(ribbon(np.array(band), 0.09, (1, 1)), x, y, turn, s)) * k, mix('#33191f', PLUM, dim), 0.72)


def root(cv, pts, width, m, seed=0, branches=5, depth=2):
    """A root that gets thinner and forks."""
    r = np.random.default_rng(seed)
    c = spline(pts, closed=False)
    n = np.linspace(1, 0.12, 9) * width
    p = ribbon(c, n)
    w = cv.window(p, margin=width + 0.4)
    k = w.mask(p, rough=0.02)
    w.shadow(k, 0.10, -0.18, 0.18, 0.45, ground=True)
    a = np.degrees(np.arctan2(c[-1][1] - c[0][1], c[-1][0] - c[0][0]))
    w.lay(k, w.tones(w.dome(k, width * 0.6), m['root'], at=(0.36, 0.52, 0.76), grain=0.10, texture=w.streak(a, 1.0, 0.06, seed) if width > 0.3 else None))
    if depth:
        for i in range(branches):
            j = int(len(c) * r.uniform(0.18, 0.88))
            d = c[min(j + 3, len(c) - 1)] - c[max(j - 3, 0)]
            g = np.degrees(np.arctan2(d[1], d[0])) + r.choice([-1, 1]) * r.uniform(28, 62)
            wd = np.interp(j / len(c), np.linspace(0, 1, 9), n) * 0.55
            L = r.uniform(2.0, 5.5) * (0.55 if depth == 1 else 1) * (width / 0.8) ** 0.5
            q = [tuple(c[j])]
            for step in range(3):
                g += r.normal(0, 16)
                q.append((q[-1][0] + np.cos(np.radians(g)) * L / 3, q[-1][1] + np.sin(np.radians(g)) * L / 3))
            if wd > 0.045:
                root(cv, q, wd, m, seed * 13 + i + 1, 3, depth - 1)


def tunnel(cv, pts, width, m, seed=0, ends=(2.2, 2.2), warm=(1.0, 1.0), door=0.0):
    """A corridor between two rooms. Its ends fade out, so it opens into whatever lies there.
    door = 1: the rim stops at the wall of the room and the light of the room falls into the mouth."""
    c = spline(pts, closed=False, step=20)
    p = ribbon(c, width, (1, 1))
    w = cv.window(p, margin=2.5)
    k = w.mask(p, rough=0.16, seed=seed)
    # how far along the way is each spot
    gx, gy = w.grid()
    from scipy.spatial import cKDTree
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(c, axis=0), axis=1))])
    yy, xx = np.meshgrid(gy[:, 0], gx[0], indexing='ij')
    at = s[cKDTree(c).query(np.stack([xx.ravel(), yy.ravel()], 1))[1]].reshape(xx.shape).astype(np.float32)
    at = w.soft(at, 0.35) + 0.22 * w.slow(0.35, seed + 9) * (np.minimum(at, s[-1] - at) < 3)
    fade = sstep(0.1, ends[0], at) * sstep(0.1, ends[1], s[-1] - at)
    # the rim of cut earth
    rim = sstep(0.15, 0.6, w.soft(w.mask(ribbon(c, width + 1.15, (1, 1)), rough=0.14, seed=seed + 1), 0.12)) * (1 - k)
    light = 0.40 + 0.10 * w.slow(0.5, seed + 2)
    at_wall = [(0.2 + door * (0.8 * e - 0.2), e + 1.2) for e in ends]
    cut = sstep(*at_wall[0], at) * sstep(*at_wall[1], s[-1] - at)
    w.lay(rim * cut, w.tones(light, [mix(m['rim'], PLUM, 0.4), m['rim'], mix(m['rim'], m['rim_light'], 0.35)], at=(0.36, 0.58), grain=0.12))
    glow = warm[0] * np.exp(-at / 3.2) + warm[1] * np.exp(-(s[-1] - at) / 3.2)
    mouth = door * (warm[0] * np.exp(-at / 1.7) + warm[1] * np.exp(-(s[-1] - at) / 1.7))
    inner = w.dome(k, width * 0.55, sun=np.array([0.0, -0.62, 0.70]))  # light collects on the floor of the corridor
    v = 0.21 + 0.46 * glow + 0.55 * mouth + 0.46 * (inner - 0.45) + 0.03 * w.slow(0.6, seed + 4)
    t = m['tunnel']
    w.lay(k * fade, w.tones(v, [t[0], t[1], t[2], t[3], mix(t[3], m['rim_light'], 0.6), m['wall'][-2]], at=(0.14, 0.27, 0.44, 0.66, 1.0), grain=0.06))
    near = (1 - sstep(0, 0.45, nd.distance_transform_edt(k > 0.5) / w.s)) * k * (cut if door else fade)
    w.multiply(near, t[0], 0.5)


# ================================================================ up there

def grass(mode, width=96, height=7.2, px=16, seed=3):
    """A strip of grass that repeats sideways. y = 0 is the edge of the earth."""
    m = MODES[mode]
    r = np.random.default_rng(seed)
    cv = Canvas((0, -2.6, width, height - 2.6), px, ss=2)
    night = mode == 'night'
    greens = [('#0f2a2a', '#1a3f38', '#2f6247', '#5a8f58')] if night else [('#3f7a36', '#5f9f42', '#8bc152', '#cbe57a')]
    g = greens[0]
    # sod: dark earth held together by roots
    edge = [(x, -0.9 + 0.35 * np.sin(x / width * 2 * np.pi * 5) + 0.22 * np.sin(x / width * 2 * np.pi * 11 + 1)) for x in np.linspace(0, width, 97)]
    sod = np.vstack([[[0, 0.30], [width, 0.30]], np.array(edge)[::-1]])
    k = cv.mask(sod)
    e = m['earth']
    top = [mix(e[0], g[0], 0.35), mix(e[1], g[1], 0.35), mix(e[2], g[1], 0.45)]
    cv.lay(k, cv.tones(0.5 + 0.12 * cv.slow(0.4, 3), top, at=(0.42, 0.60), grain=0.12))
    items = []
    for i in range(int(width * 5)):  # roots hanging down
        x = r.uniform(0, width)
        L = r.uniform(0.5, 1.9)
        q = spline([(x, -0.5), (x + r.normal(0, 0.12), -0.5 - L * 0.5), (x + r.normal(0, 0.3), -0.5 - L)], closed=False, step=6)
        for dx in (-width, 0, width):
            items.append((ribbon(q + [dx, 0], 0.07, (1, 0.1)), mix(m['root'][1], m['root'][2], r.random()), 0.75))
    for layer, (n, h0, h1, tone) in enumerate([(6.5, 2.0, 4.4, 0), (8.5, 1.4, 3.4, 1), (9.0, 0.9, 2.5, 2)]):
        for i in range(int(width * n)):
            x = r.uniform(0, width)
            clump = 0.62 + 0.38 * np.sin(x / width * 2 * np.pi * 7 + layer) * np.sin(x / width * 2 * np.pi * 3 + 2 * layer)
            h = r.uniform(h0, h1) * (0.62 + 0.5 * clump)
            lean = r.normal(0.12, 0.42)
            q = spline([(x, r.uniform(-0.75, 0.0)), (x + lean * 0.25, h * 0.5), (x + lean, h)], closed=False, step=7)
            c = mix(g[tone], g[tone + 1], r.uniform(0, 1))
            for dx in (-width, 0, width):
                if -3 < x + dx < width + 3:
                    items.append((ribbon(q + [dx, 0], r.uniform(0.13, 0.24), (1, 0.05), bow=0.8), c, 1.0))
        spots = int(width * 0.14) if layer == 1 else 0
        for i in range(spots):  # a few flowers and seed heads
            x, h = (i + r.uniform(0.2, 0.8)) * width / spots, r.uniform(2.9, 4.1)
            st = spline([(x, 0), (x + 0.1, h * 0.6), (x + 0.3, h)], closed=False, step=8)
            items.append((ribbon(st, 0.10, (1, 0.6)), g[1], 1.0))
            if i % 3:
                for t in np.linspace(0, 2 * np.pi, 7, endpoint=False):
                    items.append((move(ellipse(0.26, 0, 0.21, 0.12, n=12), x + 0.3, h, np.degrees(t)), '#c9b7d8' if night else '#ffffff', 1.0))
                items.append((ellipse(x + 0.3, h, 0.15, n=12), '#d8a844' if night else '#ffc93c', 1.0))
            else:
                for t in range(7):
                    items.append((move(ellipse(0, 0, 0.17, 0.09, n=10), x + 0.22 + 0.04 * t, h - 0.55 + t * 0.17, 70 - (t % 2) * 40), mix('#c9a45a', g[0], 0.35 if night else 0.0), 1.0))
    col, a = cv.strokes(items)
    cv.lay(a, col)
    return cv


def moon(px=16):
    """A waxing moon, nearly full."""
    cv = Canvas((-5, -5, 5, 5), px, ss=2)
    disc = ellipse(0, 0, 4.0)
    k = cv.mask(disc)
    seas = np.clip(sum(cv.soft(cv.mask(ellipse(x, y, a, b, t)), 0.25) for x, y, a, b, t in [(-1.3, 1.5, 1.1, 0.8, 20), (0.6, 1.4, 0.8, 0.65, 0), (1.6, 0.5, 0.7, 0.9, 10), (-1.9, -0.2, 0.8, 1.2, 10), (0.4, -0.2, 0.9, 0.5, 30), (-0.6, -1.9, 0.5, 0.4, 0)]), 0, 1)
    light = cv.dome(k, 4.0) * 0.35 + 0.52 - seas * 0.22 + 0.03 * cv.slow(0.5, 2)
    cv.lay(k, cv.tones(light, ['#b9a58f', '#dcc9a5', '#f6e6bf', '#fffbe8'], at=(0.36, 0.52, 0.72), grain=0.06))
    shade = k * sstep(-0.2, 1.4, np.hypot(cv.grid()[0] + 1.9, cv.grid()[1] - 0.9) - 4.0)
    cv.over(shade, '#3b3348', 0.80)
    return cv


def sun(px=16):
    cv = Canvas((-7, -7, 7, 7), px, ss=2)
    r = np.random.default_rng(2)
    items = []
    for i in range(18):
        a, L = i * 20 + r.normal(0, 2), r.uniform(1.5, 2.4) if i % 2 else r.uniform(0.9, 1.4)
        q = move(np.array([[4.35, 0], [4.35 + L * 0.5, 0.05], [4.35 + L, 0]]), 0, 0, a)
        items.append((ribbon(q, 0.62, (0.8, 0.25)), mix('#ffc42e', '#ff9f2a', r.random() * 0.6), 1.0))
    col, a = cv.strokes(items)
    cv.lay(a, col)
    k = cv.mask(ellipse(0, 0, 3.75), rough=0.04)
    cv.lay(k, cv.tones(cv.dome(k, 3.75) + 0.05, ['#f59a1f', '#ffb92e', '#ffd84d', '#fff1a0'], at=(0.34, 0.50, 0.76), grain=0.07))
    return cv


if __name__ == '__main__':
    import sys
    from PIL import Image
    S = sys.argv[1]
    for mode in ('night', 'day'):
        m = MODES[mode]
        tile = earth(mode).picture(0)
        tile.convert('RGB').save(f'{S}/earth-{mode}.png')
        W, H = 1560, 1100
        ground = Image.new('RGB', (W, H))
        t = tile.convert('RGB').resize((960, 960), Image.LANCZOS)
        for x in range(0, W, 960):
            for y in range(0, H, 960):
                ground.paste(t, (x, y))
        cv = Canvas((0, 0, W / 20, H / 20), 20, ss=1)
        room(cv, move(cave(33, 27, 5), 19, 4), (11, 26.5), m, reach=14, floor=4.0, seed=2, lamp_size=5.6)
        room(cv, move(cave(27, 20, 8), 62, 26), (66, 43.0), m, reach=11, floor=3.0, seed=4, kind='lantern', lamp_size=6.4)
        room(cv, move(cave(20, 14, 9), 64, 4), (58, 15.6), m, reach=9, floor=2.4, seed=5, lamp_size=3.6)
        tunnel(cv, [(33.5, 13), (39, 13.5), (42, 20), (45, 28), (51, 30.5)], 4.6, m, 1)
        tunnel(cv, [(34, 7.4), (42, 5.0), (49, 7.4), (56, 7.2)], 3.8, m, 2)
        root(cv, [(41, 55), (42, 47), (39, 41), (41, 35), (38.6, 31)], 1.0, m, 3)
        root(cv, [(76, 26), (73, 22), (74, 19), (70, 17.6)], 0.6, m, 9)
        r = np.random.default_rng(4)
        for x, y, s in [(44, 41, 1.6), (47, 43.4, 0.9), (45.8, 39.4, 0.6), (41, 9.5, 1.1), (48, 15, 0.8), (77, 8, 1.2), (3, 46, 1.4), (8, 49, 0.8)]:
            pebble(cv, x, y, s, m, r)
        coin(cv, 44, 12.4, 1.5, m, 10)
        ammonite(cv, 50, 20.4, 2.4, m, 30)
        worm(cv, 24, 44, 1.5, m)
        marble(cv, 33, 42, 1.1, m)
        button(cv, 50, 12, 1.0, m, 0.4)
        shard(cv, 13, 41, 1.7, m, 16)
        pic = cv.picture()
        ground.paste(pic, (0, 0), pic)
        ground.save(f'{S}/scene-{mode}.png')
        g = grass(mode, 40).picture()
        sky = Image.new('RGB', g.size, '#151a30' if mode == 'night' else '#8fd0ea')
        sky.paste(g, (0, 0), g)
        sky.save(f'{S}/grass-{mode}.png')
    print('done')
