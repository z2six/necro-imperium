"""Region stages built from art/stage.py volumes. Trial: Frostgrave Pass, the watch terrace."""
import numpy as np, math, os
from PIL import Image
from core import *
from scene import *
from stage import *


def finish(wd, path, ambient, fogs, gradek):
    img = light_pass(wd, ambient)
    img = apply_fog(img, [fog_band(BH, BW, y, h, c, a, seed=s, scale=3) for (y, h, c, a, s) in fogs])
    img = img + blur_f(wd.em, 3) * .35
    img = grade(img, **gradek)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').save(path + '.png', optimize=True)
    Image.fromarray(np.clip(wd.em, 0, 255).astype(np.uint8), 'RGB').save(path + '_e.png', optimize=True)


def torch(wd, x, y, rng, s=.6):
    """a wall torch: bracket, flame, warm light"""
    for j in range(5): wd.rgb[y + j, x] = hx('#1a1210'); wd.lit[y + j, x] = 1
    fh = int(9 * s) + 3
    for j in range(fh):
        t = j / fh; hw = 2.2 * (1 - t) ** .7
        for xx in range(int(x - hw), int(x + hw) + 1):
            if rng.random() < 1 - t * .5:
                c = mix((200, 80, 24), (255, 236, 180), np.clip((1 - abs(xx - x) / max(hw, 1)) * (1 - t) * 1.5, 0, 1))
                wd.rgb[y - j, xx] = c; wd.em[y - j, xx] += c * .95; wd.lit[y - j, xx] = 0
    wd.light(x, y - 4, 70, (255, 150, 70), .95)


def win(wd, x, y, w, h, col='#ffc070', k=.9):
    c = np.array(hx(col), np.float32)
    wd.rgb[y:y + h, x:x + w] = c; wd.em[y:y + h, x:x + w] += c * k; wd.lit[y:y + h, x:x + w] = 0
    wd.rgb[y:y + 1, x:x + w] *= .6   # lintel shadow
    wd.light(x + w / 2, y + h / 2, 30, c, .35)


def frost_terrace(ns, out):
    """The watch terrace on Frostgrave Pass: you hold a walled terrace high on the pass. Behind you the bastion your
    crypt is cut into; ahead the gatehouse the living pour out of; between them a parapet you look over into the valley
    far below, and a stair climbing the back wall to the gatehouse door."""
    S, T, mkp, RSP, SPR = ns['S'], ns['T'], ns['mkp'], ns['RSP'], ns['SPR']
    PINE = {h: mkp(S.snow_pine, T, None, rs=RSP, h=h, seed=70 + h) for h in (60, 80, 110)}
    wd = World(BW, BH, 1); rng = np.random.default_rng(7)

    # sky and the far world, all of it *below* eye level beyond the parapet so the terrace reads as high up
    sky(wd, '#10141c', '#8a96a6', 0, 330, steps=16, mid='#3a4452'); stars(wd, 110, 200, seed=3, col=(200, 210, 230))
    moon(wd, 330, 78, 14, '#c4ccd8', '#7e8896', seed=5)
    cloud_layer(wd, 40, 150, ['#232a34', '#303844', '#3e4754', '#525c6a'], seed=4, scale=4, thresh=.56, stretch=6, alpha=.85)
    for i, (b, a, c, tc) in enumerate([(236, 40, '#6a7686', '#a8b4c2'), (262, 28, '#4e5a68', '#86929f'), (286, 18, '#38424e', '#5e6a78')]):
        top = ridge(wd, b, a, c, seed=10 + i, freq=.02 + i * .008, top_col=tc, y_floor=332, jag=1.4, lit=.15)
        if i: pine_line(wd, top + 3, c, seed=20 + i, density=.25, hmin=5 + i * 2, hmax=10 + i * 3, lit=.15)
    # the valley floor far below with a village's lights
    rect = lambda x0, y0, x1, y1, col: fill(wd, mask_poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), col, .15)
    rect(0, 298, BW, 332, '#2a323c')
    for k in range(24):
        x = int(rng.integers(120, 420)); y = int(rng.integers(302, 316))
        rect(x, y - 3, x + 4, y, '#1c2229'); win(wd, x + 1, y - 2, 1, 1, '#ffb860', .8)

    # back parapet: a thin wall you look over, with merlons; the floor starts at its foot
    PAR, FLOOR = 318, 352
    stone_f, stone_t, stone_s = '#4e5866', '#6a7584', '#363e4a'
    box(wd, -40, BW + 40, PAR, FLOOR, .03, stone_f, stone_t, stone_s, seed=11, brick=(16, 7), snow='#d6dee8')
    merlons(wd, -6, BW, PAR - 13, 13, 15, 9, .03, stone_f, stone_t, stone_s, snow='#e2e8ee', seed=40)

    # the stair up the back wall to the gatehouse door
    stairs(wd, 286, FLOOR, 10, 14, 10, .09, '#6a7584', '#4a5462', '#353d48', wall='#48525f', seed=60, snow='#dfe6ee')
    box(wd, 426, 446, FLOOR - 100, FLOOR, .05, '#4a5462', '#6a7584', '#353d48', seed=75, brick=(10, 7), snow='#dfe6ee')  # landing

    # the gatehouse on the right: the living come out of its arch
    g = box(wd, 446, 560, 40, FLOOR + 6, .14, '#475161', '#5e6a7a', '#2c333e', seed=80, brick=(18, 8))
    arch(wd, 492, FLOOR + 6, 44, 62, '#0c0a0c', frame='#5e6878')
    am = arch(wd, 492, FLOOR + 6, 44, 62, '#0c0a0c')
    yy, xx = np.mgrid[0:BH, 0:BW]
    gl = np.clip(1 - np.sqrt(((xx - 492) / 26.) ** 2 + ((yy - (FLOOR + 2)) / 40.) ** 2), 0, 1)[..., None] ** 1.5
    fire_c = np.array(hx('#ff9048'), np.float32)
    wd.rgb[am] = (wd.rgb * (1 - gl * .8) + fire_c * gl * .8)[am]; wd.em[am] += (fire_c * gl * .45)[am]
    for x in range(474, 512, 6):      # portcullis raised: teeth hanging under the arch
        for y in range(FLOOR - 56 + (x % 3), FLOOR - 46):
            if am[y, x]: wd.rgb[y, x] = hx('#1a1614'); wd.lit[y, x] = 1
    wd.light(492, FLOOR - 6, 90, (255, 140, 60), .9)
    arch(wd, 456 + 7, FLOOR - 100, 14, 26, '#0e0c0e', frame='#5a6474')   # stair door
    win(wd, 459, FLOOR - 122, 7, 10)
    for y in (120, 186): win(wd, 488, y, 4, 9); win(wd, 520 - 10, y, 4, 9)
    for k in range(0, 120, 12): box(wd, 446 + k, 446 + k + 7, 30, 40, .14, '#475161', '#5e6a7a', '#2c333e', seed=90 + k)
    icicles(wd, 446, 560, 41, '#c8d6e4', seed=8)
    torch(wd, 464, FLOOR - 24, rng)

    # the bastion on the left the crypt is cut into: rock below, masonry tower above, a banner
    box(wd, -40, 58, -10, FLOOR + 4, .16, '#3e4652', '#566070', '#2a313b', seed=100, brick=(20, 9))
    # a plinth the bastion stands on, stepping out toward us
    box(wd, -40, 76, 262, FLOOR + 4, .10, '#434b57', '#5c6676', '#2c333d', seed=104, brick=(22, 10), snow='#dfe6ee')
    for y in (60, 120, 180): win(wd, 24, y, 5, 10)
    icicles(wd, -10, 58, 0, '#c8d6e4', seed=9)
    ban = mask_poly([(66, 40), (80, 44), (80, 120), (73, 112), (66, 120)])
    fill(wd, ban, '#1f5a4a', 1, tex=3, seed=103); wd.em[ban] += np.array(hx('#1a6a50'), np.float32) * .25
    torch(wd, 96, FLOOR - 30, rng, .5)

    # floor: snow over flagstones, a trodden lane where the paving shows, the parapet's moon shadow
    yy, xx = np.mgrid[0:BH, 0:BW]
    fl = yy >= FLOOR
    n = blur_f(value_noise(BH, BW, 24, 121, 4)[..., None], 3)[..., 0]; n2 = value_noise(BH, BW, 5, 122, 2)
    snow = np.array(hx('#d2dae4'), np.float32)
    t = np.clip((yy - FLOOR) / (BH - FLOOR), 0, 1)[..., None]
    shade = 1.04 - t * .12 + (n[..., None] - .5) * .10 + (bayer(BH, BW, 0, 0)[..., None] - .5) * .03
    wd.rgb[fl] = (snow * shade)[fl]; wd.a[fl] = 1; wd.lit[fl] = 1
    lane = fl & (np.abs(yy - 408 + (n2 - .5) * 14) < 22 + (n - .5) * 30)
    flagstones(wd, lane, ['#5e6876', '#687280', '#56606d', '#707a88'], '#2a3038', size=1.0, seed=120)
    edge = fl & ~lane & (np.abs(yy - 408 + (n2 - .5) * 14) < 26 + (n - .5) * 30)
    wd.rgb[edge] = wd.rgb[edge] * .9   # slush at the lane's edge
    # moon is behind the wall: the parapet and merlons throw a shadow toward us
    sh = np.zeros((BH, BW), bool)
    sh |= fl & (yy < FLOOR + 7 + (n2 * 3).astype(int))
    for x0 in range(-6, BW, 24): sh |= fl & (yy < FLOOR + 11 + (n2 * 2).astype(int)) & (xx >= x0 + 2 + (yy - FLOOR) // 4) & (xx < x0 + 17 + (yy - FLOOR) // 4)
    wd.rgb[sh] *= np.array([.8, .83, .9], np.float32)
    for (cx, cy, rx, ry) in [(150, FLOOR + 3, 80, 8), (330, FLOOR + 2, 50, 6), (30, FLOOR + 8, 60, 12)]:
        drift(wd, cx, cy, rx, ry, '#e4eaf0', seed=int(cx))
    # crates stacked by the gate and a brazier at the parapet: things standing on the terrace, with shadows
    for (x0, w, yb, hh) in [(404, 22, FLOOR + 10, 16), (420, 18, FLOOR + 12, 14), (410, 14, FLOOR - 6, 12)]:
        box(wd, x0, x0 + w, yb - hh, yb, .07, '#5a4434', '#6e5644', '#3a2c22', seed=x0, snow='#e2e8ee')
        sm = mask_poly([(x0, yb), (x0 + w, yb), (x0 + w - 4, yb + 3), (x0 - 4, yb + 3)]); wd.rgb[sm] *= .8
    B = mkp(S.brazier, T, None, rs=ns['RSE']); wd.blit_c(B, 200, FLOOR + 6); wd.light(200, FLOOR - 12, 70, (255, 150, 70), .9)
    # footprints along the lane
    for k in range(40):
        x = int(rng.integers(100, 470)); y = int(rng.integers(392, 428))
        if lane[y, x]: continue
        wd.rgb[y, x:x + 2] *= .82

    finish(wd, os.path.join(out, 'bg_frost'), (0.86, 0.9, 1.0),
           [(310, 26, '#9aa6b4', .45, 1), (330, 10, '#c4ccd6', .3, 2)],
           dict(sat=.9, contrast=1.06, gain=(.98, 1.0, 1.03)))


def trial(ns, out):
    os.makedirs(out, exist_ok=True)
    frost_terrace(ns, out)
