"""Paints the pictures of the site into public/art and writes their sizes to src/data/pictures.json.

    python build.py list goods        names of all jobs of one kind
    python build.py goods:chakka-30   paints one
    python build.py copies:all        makes the smaller copies of the goods again, without painting
    python build.py all               paints everything (about half an hour)
"""
import fcntl
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

import builder
import goods
import goods_food  # noqa: F401  (registers its drawings)
import goods_rest  # noqa: F401
import rooms
import scene
from engine import Canvas
from hamsters import SEED, SIZE, SPECIES, peek, side, sit, sleep
from materials import sunflower

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / 'public/art'
SIZES = ROOT / 'src/data/pictures.json'
QUALITY = 52


def store(picture, name, width, quality=QUALITY):
    if picture.width != width:
        picture = picture.resize((width, round(picture.height * width / picture.width)), Image.LANCZOS)
    path = OUT / f'{name}.avif'
    path.parent.mkdir(parents=True, exist_ok=True)
    picture.save(path, quality=quality, speed=3, subsampling='4:2:0')
    print(f'{path.relative_to(ROOT)}  {picture.width}x{picture.height}  {path.stat().st_size / 1024:.0f} KB')


def fade(picture, px, units=1.1):
    """The glow of a lamp must end before the picture does, or you see a rectangle."""
    a = np.asarray(picture).copy()
    h, w = a.shape[:2]
    n = units * px
    ramp = lambda size: np.clip(np.minimum(np.arange(size) + 0.5, size - np.arange(size) - 0.5) / n, 0, 1)
    k = ramp(h)[:, None] * ramp(w)[None, :]
    k = k * k * (3 - 2 * k)
    solid = a[..., 3] >= 250  # earth, stones and strings stay as they are
    a[..., 3] = np.where(solid, a[..., 3], a[..., 3] * k)
    return Image.fromarray(a, 'RGBA')


def note(name, box):
    """Remembers the space a picture takes in centimetres: left, bottom, right, top. Several jobs may run at once, so the file is locked."""
    with open(SIZES, 'a+') as file:
        fcntl.flock(file, fcntl.LOCK_EX)
        file.seek(0)
        sizes = json.loads(file.read() or '{}')
        sizes[name] = [round(v, 2) for v in box]
        file.truncate(0)
        file.write('{\n' + ',\n'.join(f'  {json.dumps(k)}: {json.dumps(sizes[k])}' for k in sorted(sizes)) + '\n}\n')


def paint(box, width, draw, ss=2):
    cv = Canvas(box, width / (box[2] - box[0]), ss=ss)
    draw(cv)
    return cv.picture()


# ---------------------------------------------------------------- jobs

STEPS = 6          # how full the cheeks can be
FRAMES = 8         # one run
PEEK = (-5.6, -0.9, 5.6, 6.3)
SIT = (-6.3, -0.9, 6.3, 11.3)
SIDE = (-4.7, -0.7, 15.3, 8.7)
RUN = (-4.4, -0.5, 16.2, 8.7)
SLEEP = (-6.6, -0.8, 6.6, 7.8)
EYES = (-3.2, 6.6, 3.2, 8.7)   # part of SIT
DIVIDER = (-1.8, -builder.BED, 1.8, 1.8)
SIT_LOOKS = {'0': (0.55, False), '1': (0.80, False), '2': (1.0, False), 'blink': (0.55, True)}


# The smaller copies of a product, width: quality. The list of widths is also in src/lib/art.ts.
COPIES = {640: 46, 420: 42, 280: 46, 160: 50}


def copies(big, name):
    for width, quality in COPIES.items():
        store(big, f'goods/{name}-{width}', width, quality)


def job_goods(name):
    draw, box, _ = goods.GOODS[name]
    big = paint(box, 960, draw)
    store(big, f'goods/{name}-960', 960)
    copies(big, name)
    note(name, box)


def job_copies(name):
    for one in goods.GOODS if name == 'all' else [name]:
        copies(Image.open(OUT / f'goods/{one}-960.avif').convert('RGBA'), one)


def job_peek(name):
    """Six steps from slim to stuffed: a strip for the bag button and large ones for the bag page."""
    strip = []
    for i in range(STEPS):
        big = paint(PEEK, 640, lambda cv: peek(cv, SPECIES[name], i / (STEPS - 1)))
        store(big, f'hamsters/{name}-peek-{i}', 640)
        strip.append(np.asarray(big.resize((208, round(big.height * 208 / big.width)), Image.LANCZOS)))
    row = Image.fromarray(np.hstack(strip), 'RGBA')
    store(row, f'hamsters/{name}-cheeks', row.width)
    note('peek', PEEK)


def job_sit(name):
    size = SEED / SIZE[name]
    for look, (cheeks, closed) in SIT_LOOKS.items():
        pic = paint(SIT, 840, lambda cv: sit(cv, SPECIES[name], cheeks, closed, size, empty=look == '2'))
        if look == 'blink':  # only the strip with the eyes is needed
            x0, y0, x1, y1 = EYES
            s = 840 / (SIT[2] - SIT[0])
            pic = pic.crop((round((x0 - SIT[0]) * s), round((SIT[3] - y1) * s), round((x1 - SIT[0]) * s), round((SIT[3] - y0) * s)))
            store(pic, f'hamsters/{name}-blink', pic.width)
            note('blink', EYES)
        else:
            store(pic, f'hamsters/{name}-sit-{look}-840', 840)
            store(pic, f'hamsters/{name}-sit-{look}-520', 520)
    note('sit', SIT)


def job_side(name):
    pic = paint(SIDE, 900, lambda cv: side(cv, name))
    store(pic, f'hamsters/{name}-side-900', 900)
    store(pic, f'hamsters/{name}-side-300', 300)
    note('side', SIDE)


def job_run(name):
    row = [np.asarray(paint(RUN, 264, lambda cv: side(cv, name, 0.0, step=i / FRAMES))) for i in range(FRAMES)]
    pic = Image.fromarray(np.hstack(row), 'RGBA')
    store(pic, f'hamsters/{name}-run', pic.width)
    note('run', RUN)


def job_sleep(name):
    pic = paint(SLEEP, 840, lambda cv: sleep(cv, name))
    store(pic, f'hamsters/{name}-sleep-840', 840)
    store(pic, f'hamsters/{name}-sleep-520', 520)
    note('sleep', SLEEP)


def job_faces(name):
    """All five faces in a row, for the chooser."""
    order = ['syrian', 'campbell', 'winter-white', 'roborovski', 'chinese']
    row = [np.asarray(paint(PEEK, 240, lambda cv: peek(cv, SPECIES[n], 0.35))) for n in order]
    pic = Image.fromarray(np.hstack(row), 'RGBA')
    store(pic, 'hamsters/faces', pic.width)


def job_rooms(name):
    layout, mode = name.split('-')
    for room in rooms.LAYOUT[layout]:
        if room != 'size':
            job_room(f'{layout}-{room}-{mode}')


def job_room(name):
    layout, room, mode = name.split('-')
    widths = {'phone': (1170, 780), 'wide': (None, None)}[layout]
    w = rooms.LAYOUT[layout][room]['w'] + 2 * rooms.SIDE
    big, small = widths if widths[0] else ((1320, 760) if room == 'stage' else (round(w * 20), round(w * 11)))
    cv, box = rooms.paint_room(layout, room, mode, big / (39 if layout == 'phone' else w), 1)
    pic = fade(cv.picture(), cv.s)
    store(pic, f'rooms/{layout}-{room}-{mode}-2', big, 46)
    store(pic, f'rooms/{layout}-{room}-{mode}-1', small, 46)
    note(f'{layout}-{room}', box)


# small pieces of the scene: box in units of 10 px, width of the picture in px
BITS = {
    'hole-lit': ((-6.2, -1.0, 6.2, 8.6), 420, lambda cv, m: rooms.hole(cv, m, True)),
    'hole-dark': ((-6.2, -1.0, 6.2, 8.6), 420, lambda cv, m: rooms.hole(cv, m, False)),
    'nest': ((-5.6, -0.9, 5.6, 6.3), 360, rooms.empty_nest),
    'sign': ((-7.2, -0.9, 7.2, 8.8), 430, lambda cv, m: rooms.signboard(cv, 13.2, 5.6)),
    'sign-long': ((-12.4, -0.9, 12.4, 10.0), 740, lambda cv, m: rooms.signboard(cv, 23.4, 6.8, seed=5)),
    'frame': ((-12, -12, 12, 12), 480, rooms.frame),
    'plank': ((-45, -0.2, 45, 2.0), 1200, lambda cv, m: rooms.plank(cv)),
    'way': ((0, -3.7, 7, 25.9), 210, rooms.edge_way),
    'way-in': ((0, -3, 13, 19), 390, rooms.way_in),
    'niche-1': ((-9.6, -1.4, 9.6, 17.4), 560, lambda cv, m: rooms.niche(cv, m, 17.6, 15.6, 4)),
    'niche-2': ((-9.6, -1.4, 9.6, 17.4), 560, lambda cv, m: rooms.niche(cv, m, 17.6, 15.6, 11)),
    'niche-3': ((-9.6, -1.4, 9.6, 17.4), 560, lambda cv, m: rooms.niche(cv, m, 17.6, 15.6, 23)),
} | {name: ((-3.4, -2.2, 3.4, 2.2), 170, draw) for name, draw in rooms.FINDS.items()}


def job_bits(name):
    bit, mode = name.rsplit('-', 1)
    box, width, draw = BITS[bit]
    pic = paint(box, width, lambda cv: draw(cv, scene.MODES[mode]))
    if bit.startswith(('hole', 'niche')):
        pic = fade(pic, width / (box[2] - box[0]), 0.9)
    store(pic, f'scene/{name}', width, 38 if bit.startswith('niche') else QUALITY)  # three hollows are behind the first products of the shop: they must be light
    note(bit, box)


def job_layer(mode):
    """Corridors, roots and finds between the rooms of the wide burrow."""
    w, h = rooms.LAYOUT['wide']['size']
    pic = paint((0, 0, w, h), 2160, lambda cv: rooms.wide_layer(cv, scene.MODES[mode]), ss=1)
    store(pic, f'scene/between-{mode}-2', 2160, 44)
    store(pic, f'scene/between-{mode}-1', 1440, 44)


def job_ground(mode):
    store(scene.earth(mode).picture().convert('RGB'), f'scene/earth-{mode}', 768, 40)
    strip = scene.grass(mode).picture()
    store(strip, f'scene/grass-{mode}', strip.width, 38)


def job_sky(name):
    if name in ('moon', 'sun'):
        cv = getattr(scene, name)()
    elif name == 'seed':  # the handle of every slider
        cv = Canvas((-1.0, -1.0, 1.0, 1.0), 60, ss=2)
        sunflower(cv, 0, 0, 1.75, 90, 0.5)
    else:
        cv = Canvas((-6, -1, 6, 5.2), 30)
        rooms.cloud(cv, int(name[-1]))
    pic = cv.picture()
    store(pic, f'scene/{name}', {'moon': 192, 'sun': 192, 'seed': 120}.get(name, 320), 60)


def job_icons(_):
    """The little face in the browser tab and on the home screen of a phone: cheeks full, that is the name of the shop."""
    tab = paint((-3.9, -0.8, 3.9, 7.0), 256, lambda cv: peek(cv, SPECIES['syrian'], 0.35))
    tab.resize((64, 64), Image.LANCZOS).save(ROOT / 'public/favicon.png', optimize=True)
    big = Canvas((-5.6, -2.5, 5.6, 8.7), 512 / 11.2, ss=2)
    m = scene.MODES['night']
    gx, gy = big.grid()
    big.lay(np.ones((big.h, big.w), np.float32), big.tones(1.0 - 0.055 * np.hypot(gx + 2.6, gy - 6.4), m['wall'], at=m['steps'], grain=0.03, soft=0.06))
    peek(big, SPECIES['syrian'], 1.0)
    big.picture().convert('RGB').resize((180, 180), Image.LANCZOS).save(ROOT / 'public/apple-touch-icon.png', optimize=True)
    print('public/favicon.png public/apple-touch-icon.png')


def job_home(name):
    box = builder.home_box(name)
    for layer in ('back', 'front'):
        pic = paint(box, 1300, lambda cv: builder.home(cv, name, layer))
        store(pic, f'builder/{name}-{layer}-2', 1300, 48)
        store(pic, f'builder/{name}-{layer}-1', 760, 48)
    note(f'home-{name}', box)


def job_bed(name):
    for dug in (False, True):
        box, look = builder.bed_box(dug), 'dug' if dug else 'plain'
        pic = paint(box, 760, lambda cv: builder.bed(cv, name, dug))
        store(pic, f'builder/{name}-{look}', 760, 46)
        note(f'bed-{look}', box)


def job_wheel(name):
    box = builder.wheel_box(name)
    for layer in ('back', 'marks', 'front'):
        store(paint(box, 480, lambda cv: builder.wheel_layer(cv, name, layer)), f'builder/{name}-{layer}', 480)
    note(f'wheel-{name}', box)


def job_divider(name):
    store(paint(DIVIDER, 44, builder.divider), 'builder/divider', 44)
    note('divider', DIVIDER)


def job_boxes(_):
    """Writes pictures.json again from nothing, without painting."""
    SIZES.write_text('{}')
    for name, (_draw, box, _px) in goods.GOODS.items():
        note(name, box)
    for name, box in (('peek', PEEK), ('blink', EYES), ('sit', SIT), ('side', SIDE), ('run', RUN), ('sleep', SLEEP)):
        note(name, box)
    for bit, (box, _, _) in BITS.items():
        note(bit, box)
    for layout in ('phone', 'wide'):
        for room in rooms.LAYOUT[layout]:
            if room != 'size':
                note(f'{layout}-{room}', rooms.box_of(layout, room))
    for name in builder.HOMES:
        note(f'home-{name}', builder.home_box(name))
    for name in builder.WHEELS:
        note(f'wheel-{name}', builder.wheel_box(name))
    note('bed-plain', builder.bed_box(False))
    note('bed-dug', builder.bed_box(True))
    note('divider', DIVIDER)


MODE_NAMES = list(scene.MODES)
JOBS = {'goods': (job_goods, lambda: list(goods.GOODS)), 'copies': (job_copies, list), 'peek': (job_peek, lambda: list(SPECIES)), 'sit': (job_sit, lambda: list(SPECIES)),
        'side': (job_side, lambda: list(SPECIES)), 'run': (job_run, lambda: list(SPECIES)), 'sleep': (job_sleep, lambda: list(SPECIES)),
        'faces': (job_faces, lambda: ['all']), 'rooms': (job_rooms, lambda: [f'{a}-{b}' for a in ('phone', 'wide') for b in MODE_NAMES]), 'room': (job_room, list),
        'bits': (job_bits, lambda: [f'{b}-{m}' for m in MODE_NAMES for b in BITS]), 'layer': (job_layer, lambda: MODE_NAMES), 'ground': (job_ground, lambda: MODE_NAMES),
        'sky': (job_sky, lambda: ['moon', 'sun', 'seed', 'cloud-1', 'cloud-2']), 'icons': (job_icons, lambda: ['all']), 'home': (job_home, lambda: list(builder.HOMES)), 'bed': (job_bed, lambda: list(builder.BEDS)),
        'wheel': (job_wheel, lambda: list(builder.WHEELS)), 'divider': (job_divider, lambda: ['all']), 'boxes': (job_boxes, lambda: ['all'])}

if __name__ == '__main__':
    what = sys.argv[1]
    if what == 'list':
        print('\n'.join(f'{sys.argv[2]}:{n}' for n in JOBS[sys.argv[2]][1]()))
    elif what == 'all':
        for kind, (_, names) in JOBS.items():
            for n in names():
                subprocess.run([sys.executable, __file__, f'{kind}:{n}'], check=True)
    else:
        for job in sys.argv[1:]:
            kind, n = job.split(':', 1)
            JOBS[kind][0](n)
