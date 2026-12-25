"""A small painting engine for the pictures of the shop.

Everything is drawn in centimetres with y pointing up, so a wheel of 30 cm and a
hamster of 15 cm are right next to each other without any extra sums. A picture is
built like a paper collage: each part is a shape with a few tones, light comes from a
lamp at the top left, and the border between two tones breaks up like wax crayon.
"""
import sys

sys.path.append('/usr/lib/python3/dist-packages')  # pycairo comes with the system
import cairo
import numpy as np
from numba import njit, prange
from PIL import Image
from scipy import ndimage as nd

LIGHT = np.array([-0.42, 0.72, 0.55])
LIGHT = LIGHT / np.linalg.norm(LIGHT)
FRONT = np.array([-0.34, 0.40, 0.85])  # for faces that look at us: the lamp hangs in front of them
ABOVE = np.array([0.08, 0.76, 0.64])  # for animals seen from the side: the lamp hangs over them


def rgb(value):
    """'#ffcc00' or a tuple -> three floats."""
    if isinstance(value, str):
        value = value.lstrip('#')
        return np.array([int(value[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)
    return np.asarray(value, np.float32)


def mix(a, b, t):
    return rgb(a) * (1 - t) + rgb(b) * t


def sstep(lo, hi, x):
    t = np.clip((x - lo) / (hi - lo + 1e-9), 0, 1)
    return t * t * (3 - 2 * t)


# ---------------------------------------------------------------- shapes

def spline(points, closed=True, tension=0.5, step=14):
    """A soft curve through all points. A point written (x, y, 1) is a sharp corner."""
    p = np.array([q[:2] for q in points], float)
    corner = np.array([len(q) > 2 and bool(q[2]) for q in points])
    n = len(p)
    out = []
    for i in range(n if closed else n - 1):
        a, b = p[i], p[(i + 1) % n]
        before = p[(i - 1) % n] if closed or i > 0 else a
        after = p[(i + 2) % n] if closed or i + 2 < n else b
        k = np.linalg.norm(b - a)
        ta = (b - before) / (np.linalg.norm(b - a) + np.linalg.norm(a - before) + 1e-9) * k
        tb = (after - a) / (np.linalg.norm(after - b) + np.linalg.norm(b - a) + 1e-9) * k
        if corner[i]:
            ta = (b - a) * 0.6
        if corner[(i + 1) % n]:
            tb = (b - a) * 0.6
        t = np.linspace(0, 1, step, endpoint=False)[:, None]
        c1, c2 = a + ta * tension / 1.5, b - tb * tension / 1.5
        out.append((1 - t) ** 3 * a + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * b)
    if not closed:
        out.append(p[-1:])
    return np.vstack(out)


def ellipse(cx, cy, rx, ry=None, turn=0, start=0, end=360, n=90):
    ry = rx if ry is None else ry
    t = np.radians(np.linspace(start, end, n, endpoint=(end - start) % 360 != 0))
    x, y = rx * np.cos(t), ry * np.sin(t)
    a = np.radians(turn)
    return np.stack([cx + x * np.cos(a) - y * np.sin(a), cy + x * np.sin(a) + y * np.cos(a)], 1)


def rect(x0, y0, x1, y1, r=0.0):
    """Corners may be rounded: one radius, or four from bottom left, anticlockwise."""
    r = [r] * 4 if np.isscalar(r) else r
    if not any(r):
        return np.array([[x0, y0], [x1, y0], [x1, y1], [x0, y1]], float)
    parts = []
    for (cx, cy), rad, s in zip([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, (180, 270, 0, 90)):
        if rad == 0:
            parts.append(np.array([[cx, cy]], float))
            continue
        ox = cx + rad if cx == x0 else cx - rad
        oy = cy + rad if cy == y0 else cy - rad
        parts.append(ellipse(ox, oy, rad, rad, 0, s, s + 90, 10))
    return np.vstack(parts)


def capsule(a, b, ra, rb=None):
    """A finger, a twig: round at both ends, may get thinner."""
    rb = ra if rb is None else rb
    a, b = np.array(a, float), np.array(b, float)
    d = b - a
    ang = np.degrees(np.arctan2(d[1], d[0]))
    return np.vstack([ellipse(*b, rb, rb, 0, ang - 90, ang + 90, 12), ellipse(*a, ra, ra, 0, ang + 90, ang + 270, 12)])


def ribbon(points, width, taper=(0.0, 0.0), closed=False, bow=1.0):
    """A line with a body: width in the middle, taper gives the share left at start and end."""
    p = np.asarray(points, float)
    d = np.gradient(p, axis=0)
    d /= np.linalg.norm(d, axis=1, keepdims=True) + 1e-9
    n = np.stack([-d[:, 1], d[:, 0]], 1)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    s = s / (s[-1] + 1e-9)
    if np.isscalar(width):
        a, b = taper
        w = np.minimum(a + (1 - a) * np.minimum(s / 0.35, 1) ** 0.8, b + (1 - b) * np.minimum((1 - s) / 0.35, 1) ** 0.8) ** bow * width
    else:
        w = np.interp(s, np.linspace(0, 1, len(width)), width)
    half = (w / 2)[:, None]
    return np.vstack([p + n * half, (p - n * half)[::-1]])


def move(path, dx=0, dy=0, turn=0, scale=1.0, about=(0, 0), flip=False):
    p = np.asarray(path, float) - about
    if flip:
        p = p * [-1, 1]
    s = np.array([scale, scale] if np.isscalar(scale) else scale)
    a = np.radians(turn)
    r = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    return (p * s) @ r.T + about + [dx, dy]


# ---------------------------------------------------------------- textures

@njit(parallel=True, fastmath=True, cache=True)
def _lic(noise, ux, uy, length):
    h, w = noise.shape
    out = np.empty((h, w), np.float32)
    for i in prange(h):
        for j in range(w):
            total, weight = noise[i, j], 1.0
            for sign in (-1.0, 1.0):
                x, y = float(j), float(i)
                for k in range(1, length + 1):
                    a, b = int(y) % h, int(x) % w
                    x += sign * ux[a, b]
                    y += sign * uy[a, b]
                    f = 1.0 - k / (length + 1.0)
                    total += noise[int(y) % h, int(x) % w] * f
                    weight += f
            out[i, j] = total / weight
    return out


def _norm(a):
    a = a - a.mean()
    return (a / (a.std() + 1e-9)).astype(np.float32)


class Canvas:
    """The sheet we paint on. Size and all shapes are in centimetres."""

    def __init__(self, box, px, ss=2, seed=1):
        self.x0, self.y0, self.x1, self.y1 = box
        self.ss, self.s = ss, px * ss
        self.w = int(round((self.x1 - self.x0) * self.s / ss)) * ss
        self.h = int(round((self.y1 - self.y0) * self.s / ss)) * ss
        self.col = np.zeros((self.h, self.w, 3), np.float32)
        self.a = np.zeros((self.h, self.w), np.float32)
        self.rng = np.random.default_rng(seed)
        self._tooth = None

    def window(self, *paths, margin=1.0):
        """A smaller sheet around some paths that shares its paint with this one. Makes small parts quick."""
        p = np.vstack([np.asarray(q, float)[:, :2] for q in paths])
        k = self.ss
        x0 = max(0, int((p[:, 0].min() - margin - self.x0) * self.s) // k * k)
        y0 = max(0, int((self.y1 - p[:, 1].max() - margin) * self.s) // k * k)
        x1 = min(self.w, (int((p[:, 0].max() + margin - self.x0) * self.s) // k + 1) * k)
        y1 = min(self.h, (int((self.y1 - p[:, 1].min() + margin) * self.s) // k + 1) * k)
        w = object.__new__(Canvas)
        w.ss, w.s = self.ss, self.s
        w.x0, w.x1 = self.x0 + x0 / self.s, self.x0 + x1 / self.s
        w.y1, w.y0 = self.y1 - y0 / self.s, self.y1 - y1 / self.s
        w.w, w.h = max(x1 - x0, k), max(y1 - y0, k)
        w.col, w.a = self.col[y0:y1, x0:x1], self.a[y0:y1, x0:x1]
        w.rng = self.rng
        w._tooth = self.tooth()[y0:y1, x0:x1]
        return w

    # ------------------------------------------------ helpers

    def px(self, path):
        p = np.asarray(path, float)
        return np.stack([(p[:, 0] - self.x0) * self.s, (self.y1 - p[:, 1]) * self.s], 1)

    def grid(self):
        x = self.x0 + (np.arange(self.w, dtype=np.float32) + 0.5) / self.s
        y = self.y1 - (np.arange(self.h, dtype=np.float32) + 0.5) / self.s
        return x[None, :], y[:, None]

    def tooth(self):
        """The grain of the paper, the same for everything on the sheet."""
        if self._tooth is None:
            r = np.random.default_rng(5)
            n = r.normal(size=(self.h, self.w)).astype(np.float32)
            fine = nd.gaussian_filter(n, 0.75 * self.ss)
            wide = nd.gaussian_filter(n[::-1], 2.1 * self.ss)
            self._tooth = _norm(_norm(fine) + 0.7 * _norm(wide))
        return self._tooth

    def slow(self, size, seed=0):
        """Soft clouds of the given size in cm."""
        r = np.random.default_rng(100 + seed)
        s = max(size * self.s, 1)
        k = max(1, int(s / 4))
        small = r.normal(size=(self.h // k + 8, self.w // k + 8)).astype(np.float32)
        small = nd.gaussian_filter(small, s / k)
        big = nd.zoom(small, k, order=1)[4 * k:4 * k + self.h, 4 * k:4 * k + self.w] if k > 1 else small[4:4 + self.h, 4:4 + self.w]
        if big.shape != (self.h, self.w):
            big = np.pad(big, ((0, self.h - big.shape[0]), (0, self.w - big.shape[1])), mode='edge')
        return _norm(big)

    def streak(self, angle, length=1.0, width=0.02, seed=0):
        """Noise pulled along a direction: fur, wood, brush marks. angle in degrees, a number or a field."""
        r = np.random.default_rng(300 + seed)
        n = nd.gaussian_filter(r.normal(size=(self.h, self.w)).astype(np.float32), max(width * self.s * 0.5, 0.45))
        ang = np.radians(np.broadcast_to(np.asarray(angle, np.float32), (self.h, self.w)))
        steps = int(np.clip(length * self.s / 2, 2, 90))
        return _norm(_lic(n, np.cos(ang).astype(np.float32), -np.sin(ang).astype(np.float32), steps))

    def flow(self, guides, reach=2.0):
        """A direction field in degrees from a few (x, y, angle) guides."""
        k = 8
        x = self.x0 + (np.arange(self.w // k + 2) * k) / self.s
        y = self.y1 - (np.arange(self.h // k + 2) * k) / self.s
        X, Y = np.meshgrid(x, y)
        sx = sy = 0
        for gx, gy, ang in guides:
            d = ((X - gx) ** 2 + (Y - gy) ** 2) / reach ** 2 + 0.02
            f = 1 / d ** 1.6
            sx = sx + f * np.cos(np.radians(ang))
            sy = sy + f * np.sin(np.radians(ang))
        a = np.arctan2(sy, sx).astype(np.float32)
        c, s = (nd.zoom(f(a), k, order=1)[:self.h, :self.w] for f in (np.cos, np.sin))
        return np.degrees(np.arctan2(s, c)).astype(np.float32)

    # ------------------------------------------------ masks

    def mask(self, *paths, rough=0.0, seed=0, even=False):
        """Coverage of one or more closed paths, 0 to 1. rough moves the edge a little, in cm, like scissors do.
        It can be a field, for an edge that is calm in some places."""
        surface = cairo.ImageSurface(cairo.FORMAT_A8, self.w, self.h)
        c = cairo.Context(surface)
        c.set_antialias(cairo.ANTIALIAS_BEST)
        c.set_fill_rule(cairo.FILL_RULE_EVEN_ODD if even else cairo.FILL_RULE_WINDING)
        for path in paths:
            p = self.px(path)
            c.move_to(*p[0])
            for q in p[1:]:
                c.line_to(*q)
            c.close_path()
            if not even:
                c.fill()
        c.fill()
        surface.flush()
        m = np.ndarray((self.h, surface.get_stride()), np.uint8, surface.get_data())[:, :self.w].astype(np.float32) / 255
        if np.any(rough):
            r = np.random.default_rng(700 + seed)
            amp = rough * self.s
            size = max(float(np.max(rough)) * 5 * self.s, 2)
            k = max(1, int(size / 4))
            f = [nd.zoom(nd.gaussian_filter(r.normal(size=(self.h // k + 4, self.w // k + 4)).astype(np.float32), size / k), k, order=1) for _ in 'xy']
            f = [_norm(np.pad(g, ((0, max(0, self.h - g.shape[0])), (0, max(0, self.w - g.shape[1]))), mode='edge')[:self.h, :self.w]) * amp for g in f]
            yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
            m = nd.map_coordinates(m, [yy + f[0], xx + f[1]], order=1, mode='constant')
        return m

    def soft(self, mask, blur):
        return nd.gaussian_filter(mask, blur * self.s) if blur else mask

    def join(self, *masks, blur=0.2):
        """Melts shapes into one, with a soft neck where they meet."""
        m = nd.gaussian_filter(np.maximum.reduce(masks), blur * self.s)
        return sstep(0.40, 0.60, m)

    def furry(self, mask, streak, amount=0.5, blur=0.12, edge=0.1):
        """Lets the border of a mask break up along the hairs."""
        m = nd.gaussian_filter(mask, blur * self.s)
        return sstep(0.5 - edge, 0.5 + edge, m + streak * amount * 0.16 * (4 * m * (1 - m)) ** 0.5)

    def dome(self, mask, radius, power=1.0, smooth=0.12, sun=LIGHT):
        """Turns a flat shape into a cushion and returns the light on it (0 dark, 1 lit). radius in cm."""
        ys, xs = np.where(mask > 0.5)
        if len(ys) == 0:
            return np.zeros_like(mask)
        m = int(radius * self.s * 0.3) + 4
        a, b = max(ys.min() - m, 0), min(ys.max() + m, self.h)
        c, d = max(xs.min() - m, 0), min(xs.max() + m, self.w)
        k = max(1, int(radius * self.s / 60))  # large cushions are computed small, they are smooth anyway
        sub = nd.zoom(mask[a:b, c:d], 1 / k, order=1) if k > 1 else mask[a:b, c:d]
        dist = nd.distance_transform_edt(sub > 0.5) * k / self.s / radius
        h = np.sqrt(np.clip(1 - (1 - np.clip(dist, 0, 1)) ** 2, 0, 1)) ** power * radius
        h = nd.gaussian_filter(h, smooth * radius * self.s / k)
        gy, gx = np.gradient(h, k / self.s)
        nrm = np.sqrt(gx ** 2 + gy ** 2 + 1)
        lit = (-gx * sun[0] + gy * sun[1] + sun[2]) / nrm
        lit = np.clip(0.30 + 0.52 * lit, 0, 1)
        if k > 1:
            lit = nd.zoom(lit, ((b - a) / lit.shape[0], (d - c) / lit.shape[1]), order=1)
        out = np.full_like(mask, 0.5)
        out[a:b, c:d] = lit[:b - a, :d - c]
        return out

    # ------------------------------------------------ paint

    def lay(self, mask, colour, alpha=1.0):
        """Puts a colour (one, or a picture of colours) on the sheet where the mask is."""
        m = np.clip(mask * alpha, 0, 1)
        if m.max() <= 0:
            return
        c = colour if isinstance(colour, np.ndarray) and colour.ndim == 3 else rgb(colour)[None, None, :]
        out = m + self.a * (1 - m)
        k = (m / np.maximum(out, 1e-6))[..., None]
        self.col[...] = self.col * (1 - k) + c * k
        self.a[...] = out

    def over(self, mask, colour, alpha=1.0):
        """Paints only on what is already there."""
        m = np.clip(mask * alpha, 0, 1)[..., None]
        c = colour if isinstance(colour, np.ndarray) and colour.ndim == 3 else rgb(colour)[None, None, :]
        self.col[...] = self.col * (1 - m) + c * m

    def multiply(self, mask, colour, alpha=1.0):
        """Shade: darkens what is there with a colour."""
        m = np.clip(mask * alpha, 0, 1)[..., None]
        self.col[...] = self.col * (1 - m + rgb(colour)[None, None, :] * m)

    def glow(self, mask, colour, alpha=1.0):
        """Light: brightens what is there."""
        m = np.clip(mask * alpha, 0, 1)[..., None]
        self.col[...] = 1 - (1 - self.col) * (1 - rgb(colour)[None, None, :] * m)

    def tones(self, light, colours, at=(0.36, 0.56, 0.78), grain=0.06, soft=0.05, texture=None):
        """Three or four flat tones with a crayon border between them. colours go from dark to light."""
        v = light + (self.tooth() if texture is None else texture) * grain
        full = lambda tone: tone if isinstance(tone, np.ndarray) and tone.ndim == 3 else rgb(tone)[None, None, :]
        c = np.broadcast_to(full(colours[0]), (self.h, self.w, 3)).copy()
        for t, tone in zip(at, map(full, colours[1:])):
            k = sstep(t - soft, t + soft, v)[..., None]
            c = c * (1 - k) + tone * k
        return c

    def erase(self, mask, alpha=1.0):
        self.a[...] = self.a * (1 - np.clip(mask * alpha, 0, 1))

    def shadow(self, mask, dx=0.1, dy=-0.12, blur=0.12, alpha=0.45, colour='#2a1524', ground=False):
        """The shadow a part throws on what lies below it. With ground=True it also falls on the empty sheet."""
        m = nd.shift(mask, (-dy * self.s, dx * self.s), order=1)
        m = nd.gaussian_filter(m, blur * self.s)
        if ground:
            self.lay(m, colour, alpha)
        else:
            self.multiply(m * (self.a > 0.02), colour, alpha)

    def strokes(self, items):
        """Many small marks: each is (path, colour, alpha). Drawn in one go."""
        surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, self.w, self.h)
        c = cairo.Context(surface)
        c.set_antialias(cairo.ANTIALIAS_GOOD)
        for path, colour, alpha in items:
            p = self.px(path)
            r, g, b = rgb(colour)
            c.set_source_rgba(float(r), float(g), float(b), float(alpha))
            c.move_to(*p[0])
            for q in p[1:]:
                c.line_to(*q)
            c.close_path()
            c.fill()
        surface.flush()
        arr = np.ndarray((self.h, self.w, 4), np.uint8, surface.get_data()).astype(np.float32) / 255
        a = arr[..., 3]
        return arr[..., 2::-1] / np.maximum(a, 1e-4)[..., None], a

    def hairs(self, mask, angle, count, length, width, jitter=0.1, bend=12, light=0.5, alpha=0.75, seed=0, only=True, colour=None, spread=10):
        """Short tapered hairs that take the colour of the spot where they grow, a little lighter or darker."""
        r = np.random.default_rng(900 + seed)
        ys, xs = np.where((mask > 0.35) & (self.a > 0.97))
        if len(ys) == 0:
            return
        pick = r.integers(0, len(ys), count)
        ys, xs = ys[pick], xs[pick]
        ang = np.broadcast_to(np.asarray(angle, np.float32), (self.h, self.w))[ys, xs]
        order = np.argsort(r.random(count))
        items = []
        for i in order:
            a0 = np.radians(ang[i] + r.normal(0, spread))
            a1 = a0 + np.radians(r.normal(0, bend))
            L = length * r.uniform(0.6, 1.3)
            x, y = self.x0 + xs[i] / self.s, self.y1 - ys[i] / self.s
            mid = np.array([x + np.cos(a0) * L * 0.5, y + np.sin(a0) * L * 0.5])
            tip = mid + [np.cos(a1) * L * 0.5, np.sin(a1) * L * 0.5]
            nx, ny = -np.sin(a0), np.cos(a0)
            w = width * r.uniform(0.7, 1.3) / 2
            path = np.array([[x + nx * w * 0.5, y + ny * w * 0.5], [mid[0] + nx * w, mid[1] + ny * w], tip, [mid[0] - nx * w, mid[1] - ny * w], [x - nx * w * 0.5, y - ny * w * 0.5]])
            base = rgb(colour) if colour is not None else self.col[ys[i], xs[i]]
            k = r.normal(0, jitter) + (light - 0.5) * jitter * 2
            c = np.clip(base * (1 + k) + max(k, 0) * 0.25, 0, 1)
            items.append((path, c, alpha))
        colours, a = self.strokes(items)
        if only:
            self.over(a, colours)
        else:
            self.lay(a, colours)

    def stamp(self, other, x, y, turn=0):
        """Puts another sheet of the same scale on this one: its point (0, 0) lands on (x, y), turned by some degrees."""
        pre = np.dstack([other.col * other.a[..., None], other.a])
        a = np.radians(turn)
        # for each pixel here: where is it on the other sheet?
        yy, xx = np.mgrid[0:self.h, 0:self.w].astype(np.float32)
        dx = (xx + 0.5) / self.s + self.x0 - x
        dy = self.y1 - (yy + 0.5) / self.s - y
        ox, oy = dx * np.cos(a) + dy * np.sin(a), -dx * np.sin(a) + dy * np.cos(a)
        at = [(other.y1 - oy) * other.s - 0.5, (ox - other.x0) * other.s - 0.5]
        out = np.dstack([nd.map_coordinates(pre[..., i], at, order=1, mode='constant') for i in range(4)])
        al = out[..., 3]
        self.lay(al, out[..., :3] / np.maximum(al, 1e-4)[..., None])

    # ------------------------------------------------ done

    def picture(self, paper=0.018):
        """The finished sheet as an RGBA picture at normal size."""
        col = self.col + (self.tooth() * paper)[..., None] if paper else self.col
        a = np.clip(self.a, 0, 1)
        pre = np.dstack([np.clip(col, 0, 1) * a[..., None], a])
        k = self.ss
        if k > 1:
            pre = pre[:self.h // k * k, :self.w // k * k].reshape(self.h // k, k, self.w // k, k, 4).mean((1, 3))
        out = np.dstack([pre[..., :3] / np.maximum(pre[..., 3:], 1e-4), pre[..., 3]])
        return Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')


def on(picture, colour='#f4d58a'):
    """The picture on a plain ground, to look at it."""
    ground = Image.new('RGBA', picture.size, tuple(int(v * 255) for v in rgb(colour)) + (255,))
    return Image.alpha_composite(ground, picture).convert('RGB')
