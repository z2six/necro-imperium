"""Region stages built from art/stage.py volumes. Trial: Frostgrave Pass, the watch terrace."""
import numpy as np, math, os
from PIL import Image
from core import *
from scene import *
from stage import *


def finish(wd, path, ambient, fogs, gradek):
    export_lights(wd, path + '.lights.json')
    img = light_pass(wd, ambient)
    img = apply_fog(img, [fog_band(BH, BW, y, h, c, a, seed=s, scale=3) for (y, h, c, a, s) in fogs])
    img = img + blur_f(wd.em, 3) * .35
    img = grade(img, **gradek)
    Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').save(path + '.png', optimize=True)
    Image.fromarray(np.clip(wd.em, 0, 255).astype(np.uint8), 'RGB').save(path + '_e.png', optimize=True)


def export_lights(wd, path, x0=0):
    """the scene's point lights for the game's live glow layer: [x, y, r, '#rrggbb', strength, kind]. x is in world
    units (pixel x minus the backdrop's left margin). kind 'fire' flickers, 'lamp' breathes; big sky lights are left out"""
    import json
    out = []
    for (x, y, r, col, inten, sy, power) in wd.lights:
        if r > 160 or inten < .5: continue          # skip sky lights and small window glows
        c = [int(v) for v in np.clip(col, 0, 255)]
        kind = 'fire' if c[0] > 200 and c[1] < 200 and c[2] < 140 else 'lamp'
        out.append([round(float(x) - x0, 1), round(float(y), 1), round(float(r), 1), '#%02x%02x%02x' % tuple(c), round(float(inten), 2), kind])
    json.dump(out, open(path, 'w'))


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


def frost_bridge(ns, out):
    """The frozen bridge: a stone bridge across the gorge under the aurora. Lamp pillars along its far parapet, the
    gorge's far wall with a frozen fall, your crypt on the cliff end, the foe coming out of a tunnel in the rock."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(11)
    sky(wd, '#060910', '#2a3a4a', 0, 330, steps=16, mid='#101a26'); stars(wd, 170, 220, seed=13, col=(210, 225, 240))
    aurora(wd, 70, ['#3affb0', '#2ad0c8', '#7a9aff'], seed=5)
    # far wall of the gorge: a cliff face with pines on its lip and a frozen waterfall
    top = ridge(wd, 190, 22, '#1c2632', seed=41, freq=.02, top_col='#3e4e60', y_floor=345, jag=1.1, lit=.2)
    yy, xx = np.mgrid[0:BH, 0:BW]
    cliff = (yy > top[None, :] + 4) & (yy < 345)
    n = value_noise(BH, BW, 6, 42, 3); strata = (np.sin(xx * .09 + n * 6) * .5 + .5)
    wd.rgb[cliff] = (C('#1a222c') * (1 + (strata[..., None] - .5) * .3) * (1 - (yy[..., None] - 200) / 600))[cliff]
    pine_line(wd, top + 3, '#121a22', seed=44, density=.35, hmin=10, hmax=22, lit=.15)
    fall = (np.abs(xx - 330 - np.sin(yy * .05) * 3) < 9 + (yy - 200) * .04) & (yy > top[330] + 2) & (yy < 345)
    wd.rgb[fall] = (C('#9ec4d8') * (0.85 + (value_noise(BH, BW, 2, 43, 2)[..., None] - .5) * .3))[fall]; wd.em[fall] += C('#2a6a7a') * .3
    PAR, FLOOR = 334, 352
    # far below in the gorge: an older, lower bridge on tall arches, half lost in the mist
    deck = 286
    fill(wd, mask_poly([(90, deck), (430, deck), (430, deck + 6), (90, deck + 6)]), '#2c3844', .3)
    for x in range(100, 430, 46):
        m = (xx >= x) & (xx < x + 46) & (yy >= deck + 6) & (yy < 345)
        hole = ((xx - (x + 23)) ** 2 / 17. ** 2 + (yy - (deck + 30)) ** 2 / 22. ** 2 < 1) | ((np.abs(xx - (x + 23)) < 17) & (yy > deck + 30))
        fill(wd, m & ~hole, '#26313c', .3)
    # the cliff end on the left, where the crypt stands
    rockL = mask_poly([(-10, FLOOR + 8), (-10, 150), (30, 140), (70, 170), (96, 230), (110, 300), (122, FLOOR + 8)])
    rockface(wd, rockL, '#3a4654', seed=50, snow='#dce6ee')
    wd.blit_c(mkpine(ns, 80), 60, 176); wd.blit_c(mkpine(ns, 60, 9), 90, 236)
    # the tunnel on the right
    rockR = mask_poly([(410, FLOOR + 8), (404, 260), (420, 180), (470, 120), (530, 100), (530, FLOOR + 8)])
    rockface(wd, rockR, '#3a4654', seed=61, snow='#dce6ee')
    am = arch(wd, 478, FLOOR + 6, 46, 64, '#06080a', frame='#4a5460')
    gl = np.clip(1 - np.sqrt(((xx - 478) / 30.) ** 2 + ((yy - FLOOR) / 40.) ** 2), 0, 1)[..., None] ** 1.6
    wd.rgb[am] = (wd.rgb * (1 - gl * .7) + C('#ffa060') * gl * .7)[am]; wd.em[am] += (C('#ff8040') * gl * .35)[am]
    wd.light(478, FLOOR - 8, 80, (255, 150, 70), .8)
    # the far parapet with lamp pillars every so often
    box(wd, 96, 430, PAR, PAR + 5, .03, '#4a5664', '#66727f', '#323b46', seed=70, snow='#e0e8f0')        # rail
    box(wd, 96, 430, FLOOR - 5, FLOOR, .03, '#46525f', '#5e6a77', '#2e3742', seed=71)                     # plinth
    for x in range(100, 428, 7): box(wd, x, x + 3, PAR + 5, FLOOR - 5, .03, '#46525f', '#5e6a77', '#2e3742', seed=72 + x)  # balusters
    for x in range(120, 420, 64):
        box(wd, x, x + 10, PAR - 26, FLOOR, .05, '#4e5a68', '#6c7886', '#343d48', seed=x, brick=(10, 6), snow='#e4ecf2')
        lm = mask_poly([(x + 2, PAR - 36), (x + 8, PAR - 36), (x + 9, PAR - 27), (x + 1, PAR - 27)]); fill(wd, lm, '#1a1612', 1)
        c = C('#ffc070'); wd.rgb[PAR - 34:PAR - 29, x + 3:x + 7] = c; wd.em[PAR - 34:PAR - 29, x + 3:x + 7] += c * .9; wd.lit[PAR - 34:PAR - 29, x + 3:x + 7] = 0
        wd.light(x + 5, PAR - 30, 46, (255, 180, 100), .6)
    # deck
    fl = yy >= FLOOR
    nn = blur_f(value_noise(BH, BW, 24, 81, 4)[..., None], 3)[..., 0]
    t = np.clip((yy - FLOOR) / (BH - FLOOR), 0, 1)[..., None]
    wd.rgb[fl] = (C('#c6d2de') * (1.04 - t * .14 + (nn[..., None] - .5) * .1))[fl]; wd.a[fl] = 1; wd.lit[fl] = 1
    lane = fl & (np.abs(yy - 410 + (nn - .5) * 10) < 20 + (nn - .5) * 26)
    flagstones(wd, lane, ['#56606c', '#5e6874', '#4e5864', '#66707c'], '#262c34', size=1.2, seed=82)
    for (cx, cy, rx, ry) in [(200, FLOOR + 2, 70, 6), (360, FLOOR + 2, 50, 6)]: drift(wd, cx, cy, rx, ry, '#e4eaf0', seed=cx)
    # near parapet: just its snowy top along the bottom edge
    box(wd, -20, 540, 470, 490, .02, '#3a4450', '#5a6470', '#2a313a', seed=90, snow='#e8eef4')
    finish(wd, os.path.join(out, 'bg_frost_1'), (0.72, 0.84, 0.95), [(300, 40, '#6a8a9a', .45, 3), (338, 14, '#a8c8d4', .35, 4)],
           dict(sat=.95, contrast=1.06, gain=(.98, 1.0, 1.03)))


def mkpine(ns, h, seed=None):
    S, T, mkp, RSP = ns['S'], ns['T'], ns['mkp'], ns['RSP']
    return mkp(S.snow_pine, T, None, rs=RSP, h=h, seed=seed or 70 + h)


def frost_tower(ns, out):
    """The last guard's tower: a ruined courtyard at the foot of the great round watchtower, storm overhead, the
    beacon burning at its top, a stair rising to its door."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(21)
    sky(wd, '#0a0e16', '#5a6474', 0, 330, steps=14, mid='#242c38')
    cloud_layer(wd, 0, 120, ['#161a22', '#20262e', '#2a313c', '#363e4a'], seed=21, scale=3, thresh=.36, stretch=5)
    cloud_layer(wd, 80, 230, ['#262c34', '#343c46', '#444e5a', '#56606c'], seed=22, scale=4, thresh=.45, stretch=6, alpha=.9)
    for i, (b, a, c, tc) in enumerate([(250, 30, '#343e4c', '#6a7686'), (290, 16, '#232a34', '#4a5462')]):
        top = ridge(wd, b, a, c, seed=50 + i, freq=.02 + i * .008, top_col=tc, y_floor=332, jag=1.5, lit=.15)
    yy, xx = np.mgrid[0:BH, 0:BW]
    FLOOR = 352
    # courtyard walls: back wall broken in places so the storm shows through
    wall_top = 270 + (value_noise(1, BW, 30, 30, 3)[0] * 30).astype(int)
    wall_top[140:200] = 300 + (value_noise(1, 60, 6, 31, 2)[0] * 20).astype(int)     # the breach
    m = (yy >= wall_top[None, :]) & (yy < FLOOR)
    fill(wd, m, '#3a4250', 1, tex=5, seed=32)
    courses(wd, m, 270, FLOOR, 8, None, stagger=18)
    for x in range(BW):
        t = wall_top[x]
        if 0 <= t < BH: wd.rgb[t:t + 2, x] = C('#dfe6ee')      # snow on the broken top
    # the tower, centre right, with its beacon
    cylinder(wd, 360, 46, 40, FLOOR - 30, '#5a6474', '#262c36', course=9, seed=33)
    for k in range(-40, 44, 12): box(wd, 360 + k, 360 + k + 7, 28, 40, .1, '#4a5462', '#5e6876', '#2a313a', seed=k)
    for y in (90, 150, 210): win(wd, 352, y, 5, 10)
    fire_c = C('#ffb050')
    for j in range(22):
        hw = 14 * (1 - j / 22) ** .7
        for x in range(int(360 - hw), int(360 + hw) + 1):
            if rng.random() < .85 - j / 40:
                c = mix((220, 90, 30), (255, 236, 180), np.clip((1 - abs(x - 360) / max(hw, 1)) * (1 - j / 22) * 1.4, 0, 1))
                wd.rgb[26 - j, x] = c; wd.em[26 - j, x] += c; wd.lit[26 - j, x] = 0
    wd.light(360, 20, 150, (255, 150, 70), .8)
    # its plinth and the stair up to the door, facing us
    box(wd, 300, 420, FLOOR - 30, FLOOR + 2, .06, '#46505e', '#5e6876', '#2e3540', seed=34, brick=(20, 8), snow='#e0e8ee')
    for i in range(6):
        w = 60 - i * 6
        box(wd, 360 - w / 2, 360 + w / 2, FLOOR + 14 - (i + 1) * 7, FLOOR + 14 - i * 7, .05, '#4e5866', '#6a7584', '#353d48', seed=40 + i, snow='#e4eaf0')
    arch(wd, 360, FLOOR - 30, 16, 26, '#0c0a0c', frame='#5a6474')
    torch(wd, 340, FLOOR - 44, rng, .5); torch(wd, 380, FLOOR - 44, rng, .5)
    # a lean-to with crates on the left, a banner on the wall at right
    box(wd, 120, 190, 318, FLOOR, .08, '#4a3a2c', '#5e4a38', '#2e241c', seed=50, snow='#e2e8ee')
    for (x0, w, yb, hh) in [(130, 18, FLOOR + 6, 14), (150, 16, FLOOR + 8, 12)]:
        box(wd, x0, x0 + w, yb - hh, yb, .07, '#5a4434', '#6e5644', '#3a2c22', seed=x0, snow='#e2e8ee')
    ban = mask_poly([(470, 290), (488, 290), (488, 336), (479, 328), (470, 336)]); fill(wd, ban, '#2a4a8a', 1, tex=3, seed=51)
    # yard floor: big flags under snow, the trodden way to the tower stair
    fl = yy >= FLOOR
    nn = blur_f(value_noise(BH, BW, 24, 61, 4)[..., None], 3)[..., 0]
    t = np.clip((yy - FLOOR) / (BH - FLOOR), 0, 1)[..., None]
    wd.rgb[fl] = (C('#c4ced8') * (1.03 - t * .14 + (nn[..., None] - .5) * .1))[fl]; wd.a[fl] = 1; wd.lit[fl] = 1
    lane = fl & ((np.abs(yy - 410 + (nn - .5) * 10) < 20 + (nn - .5) * 26) | ((np.abs(xx - 360) < 34 - (yy - FLOOR) * .1) & (yy < 400)))
    flagstones(wd, lane, ['#545e6a', '#5c6672', '#4c5662', '#646e7a'], '#242a32', size=.9, seed=62)
    rubble(wd, 196, 236, 346, 356, ['#3e4754', '#4a5462'], 4, seed=63)
    finish(wd, os.path.join(out, 'bg_frost_2'), (0.78, 0.82, 0.92), [(250, 50, '#8a94a2', .4, 5), (340, 14, '#c0c8d2', .3, 6)],
           dict(sat=.85, contrast=1.06, gain=(.98, .99, 1.03)))


def flames(wd, fx, fy, s, rng, light=True):
    fh = int(14 * s)
    for j in range(fh):
        t = j / fh; hw = 4 * s * (1 - t) ** .6 * (0.8 + 0.4 * math.sin(j * 1.3 + fx)); sway = math.sin(j * .5 + fx) * 1.5 * t
        for x in range(int(fx - hw + sway), int(fx + hw + sway) + 1):
            y = int(fy - j)
            if 0 <= y < BH and 0 <= x < BW and rng.random() < 1 - t * .6:
                core = 1 - abs(x - fx - sway) / max(hw, 1)
                c = mix((190, 70, 20), (255, 230, 170), np.clip(core * (1 - t) * 1.4, 0, 1))
                wd.rgb[y, x] = c; wd.em[y, x] += c * .9; wd.lit[y, x] = 0
    if light: wd.light(fx, fy, 60 * s, (255, 140, 60), 1.0)


def smoke_col(wd, fx, fy, rng, n=110, col0=(60, 44, 36), col1=(34, 30, 30), drift=.5, k=.5):
    for j in range(n):
        y = int(fy - 8 - j)
        if y < 0: break
        cx = fx + j * drift + math.sin(j * .12) * 4; r = 2 + j * .12
        for x in range(int(cx - r), int(cx + r) + 1):
            if 0 <= x < BW and rng.random() < .85 - j / (n * 1.45):
                t = j / n; c = mix(col0, col1, min(1, t * 2))
                wd.rgb[y, x] = mix(wd.rgb[y, x], c, k * (1 - t * .5))


def dirt_floor(wd, FLOOR, col, seed, dark=.14):
    yy, xx = np.mgrid[0:BH, 0:BW]
    fl = yy >= FLOOR
    nn = blur_f(value_noise(BH, BW, 20, seed, 4)[..., None], 2)[..., 0]
    t = np.clip((yy - FLOOR) / (BH - FLOOR), 0, 1)[..., None]
    wd.rgb[fl] = (C(col) * (1.02 - t * dark + (nn[..., None] - .5) * .22 + (bayer(BH, BW, 0, 0)[..., None] - .5) * .04))[fl]; wd.a[fl] = 1; wd.lit[fl] = 1
    return fl, nn, yy, xx


def ash_street(ns, out):
    """The burning hamlet: a cobbled street between timber houses with their gables to the street, roofs alight,
    a well in the square; the crypt by the old cemetery wall, the living coming through the village gate."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(31)
    sky(wd, '#0e0c0c', '#4a3024', 0, 330, steps=12, mid='#2a201c')
    cloud_layer(wd, 20, 140, ['#0e0c0c', '#161414', '#1e1b1a', '#2a2522'], seed=3, scale=3, thresh=.35, stretch=5)
    cloud_layer(wd, 110, 230, ['#1a1514', '#2a201c', '#3a2a22', '#4e3428'], seed=8, scale=4, thresh=.42, stretch=5)
    ridge(wd, 286, 14, '#1e1714', seed=4, freq=.02, top_col='#3a2a22', y_floor=340)
    FLOOR = 350
    # far row: small dark houses and the chapel spire, burning
    for x in range(80, 440, 26):
        ridge_ = gable_house(wd, x, x + 20, 292, 14, 10, .04, '#2a201a', '#201812', '#24160f', '#1a100c', seed=x)
        if rng.random() < .6: flames(wd, ridge_[0] + rng.uniform(-4, 4), ridge_[1] + 6, rng.uniform(.6, 1.0), rng)
    wd.light(260, 260, 260, (255, 120, 50), .35)       # the whole hamlet glows
    # houses along the street, gables to us, side walls toward the centre
    specs = [(104, 176, 120, 44), (180, 232, 92, 32), (296, 352, 100, 36), (356, 426, 128, 46)]
    fires = []
    for i, (x0, x1, wh, rh) in enumerate(specs):
        yb = FLOOR - 2
        wins = [(int(x0 + 9), int(yb - wh + 16), 7, 10, '#ffb050'), (int(x1 - 16), int(yb - wh + 16), 7, 10, '#ffb050'),
                (int(x0 + 9), int(yb - wh + 52), 7, 10, '#ff9a40'), (int(x1 - 16), int(yb - wh + 52), 7, 10, '#ff9a40')]
        r_ = gable_house(wd, x0, x1, yb, wh, rh, .12, '#6a5444', '#4a3a30', '#4e2e22', '#36201a', timber='#24170f', seed=100 + i, wins=wins,
                         door=((x0 + x1) / 2 - 6, 12, 22, '#1a100c'))
        # an upper floor that juts out over the street: a dark beam line with corbels
        jy = int(yb - wh * .5); wd.rgb[jy:jy + 3, int(x0) - 2:int(x1) + 2] = C('#1a100a')
        if i in (0, 3, 1): fires.append((r_[0] + rng.uniform(-8, 8), r_[1] + rh * .4, 2.6 if i != 1 else 1.8))
    # the gate on the right: a timber gatehouse the living come through
    box(wd, 428, 530, 220, FLOOR + 4, .1, '#4a3a2e', '#5e4a3a', '#30241c', seed=140)
    for x in range(428, BW, 6): wd.rgb[220:FLOOR + 4, x] *= .8
    am = arch(wd, 478, FLOOR + 4, 40, 58, '#0c0806')
    gl = np.clip(1 - np.sqrt(((np.mgrid[0:BH, 0:BW][1] - 478) / 26.) ** 2 + ((np.mgrid[0:BH, 0:BW][0] - FLOOR) / 40.) ** 2), 0, 1)[..., None] ** 1.5
    wd.rgb[am] = (wd.rgb * (1 - gl * .8) + C('#ff8a40') * gl * .8)[am]; wd.em[am] += (C('#ff7030') * gl * .4)[am]
    for k in range(0, 104, 9): box(wd, 428 + k, 428 + k + 5, 210, 220, .1, '#4a3a2e', '#5e4a3a', '#30241c', seed=150 + k)
    # the cemetery wall on the left behind the crypt
    box(wd, -20, 104, 300, FLOOR, .06, '#4a4038', '#5e544a', '#2e2822', seed=160, brick=(16, 7))
    for x in (6, 40, 74): box(wd, x, x + 10, 286, 300, .06, '#4a4038', '#5e544a', '#2e2822', seed=170 + x)
    # the street
    fl, nn, yy, xx = dirt_floor(wd, FLOOR, '#3a2c22', 181)
    lane = fl & (np.abs(yy - 410 + (nn - .5) * 10) < 26 + (nn - .5) * 20)
    cobbles(wd, lane, ['#5a4a40', '#625246', '#4e4038', '#6a584a'], '#241a14', seed=182, size=1.5)
    # the well in the square, between the houses
    cylinder(wd, 262, 16, FLOOR - 14, FLOOR + 6, '#7a6a5a', '#3a3028', course=5, seed=190)
    fill(wd, mask_poly([(246, FLOOR - 14), (278, FLOOR - 14), (276, FLOOR - 18), (248, FLOOR - 18)]), '#140c0a', .5)
    for x in (248, 274): fill(wd, mask_poly([(x, FLOOR - 14), (x + 2, FLOOR - 14), (x + 2, FLOOR - 40), (x, FLOOR - 40)]), '#2a1a12', 1)
    gable_house(wd, 244, 280, FLOOR - 40, 0, 8, .05, '#2a1a12', '#2a1a12', '#5a3424', '#3a2018', seed=191)
    # puddles catch the fire
    for (cx, cy, rx) in [(160, 446, 30), (380, 452, 26)]:
        pm = ((xx - cx) / rx) ** 2 + ((yy - cy) / 4.) ** 2 < 1
        wd.rgb[pm] = wd.rgb[pm] * .5 + C('#ff9a50') * .3; wd.em[pm] += C('#ff7a30') * .12
    for (x, y, s_) in fires: smoke_col(wd, x, y - 20, rng, n=160, k=.55); flames(wd, x, y, s_, rng)
    for x in (200, 330): torch(wd, x, FLOOR - 30, rng, .5)
    finish(wd, os.path.join(out, 'bg_ash'), (0.82, 0.7, 0.6), [(300, 36, '#3a2a22', .35, 1), (346, 12, '#5a4030', .3, 2)],
           dict(sat=.95, contrast=1.08, gain=(1.03, .98, .94)))


def ash_bog(ns, out):
    """Mother Mire's bog: a plank boardwalk on posts over black water, drowned trees, a stilt hut, lanterns,
    sick green fog; the hamlet burns far off."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(41)
    sky(wd, '#0a0c0a', '#4a4a2c', 0, 330, steps=12, mid='#20241a')
    cloud_layer(wd, 30, 160, ['#121410', '#1a1e16', '#24281e', '#323626'], seed=31, scale=3, thresh=.4, stretch=5)
    ridge(wd, 268, 14, '#1a1c14', seed=33, freq=.02, top_col='#2e3222', y_floor=300)
    for x in range(30, 200, 32):
        r_ = gable_house(wd, x, x + 14, 296, 8, 6, .03, '#1a1612', '#141210', '#1e1612', '#16100c', seed=x)
        if rng.random() < .8: flames(wd, r_[0], r_[1] + 4, rng.uniform(.4, .6), rng)
    yy, xx = np.mgrid[0:BH, 0:BW]
    FLOOR = 356
    # the water: from the far shore down to the boardwalk
    tree_line(wd, 300, '#0c100c', seed=35, density=.05, hmin=10, hmax=26)
    WL = 300
    # stilt hut standing in the water, centre right
    for x in (318, 330, 356, 368): fill(wd, mask_poly([(x, 300), (x + 3, 300), (x + 3, 326), (x, 326)]), '#1e1810', 1)
    fill(wd, mask_poly([(310, 298), (378, 298), (378, 302), (310, 302)]), '#3a2e22', 1)
    r_ = gable_house(wd, 316, 372, 298, 26, 20, .06, '#4a3e2e', '#30281e', '#3a3a24', '#26261a', timber='#1a140c', seed=200, wins=[(326, 280, 5, 6, '#ffc060'), (356, 280, 5, 6, '#ffc060')])
    smoke_col(wd, 360, 250, rng, n=60, col0=(70, 80, 60), col1=(40, 46, 36), drift=.3, k=.35)
    # drowned trees
    DT = ns['mkp'](ns['S'].dead_tree, dict(ns['T'], bark=ns['Mat'](ns['make_ramp']('#080c0a', '#2a3428', 5), tex=.6)), None, rs=ns['RSP'], h=110, w=80, seed=22)
    for (x, y) in [(90, 330), (220, 322), (450, 334)]: wd.blit_c(DT, x, y)
    water = (yy >= WL) & (yy < FLOOR)
    reflect(wd, water, WL, '#1a2418', k=.62)
    # lily scum and fireflies
    sc = water & (value_noise(BH, BW, 5, 210, 2) > .66); wd.rgb[sc] = wd.rgb[sc] * .5 + C('#3a5a2a') * .5
    for k in range(26):
        x, y = int(rng.integers(10, 510)), int(rng.integers(200, 340)); c = C('#d0ff80')
        wd.rgb[y, x] = c; wd.em[y, x] += c; wd.lit[y, x] = 0
    # the boardwalk: a rail of posts and rope along its far edge, then the deck
    for x in range(4, BW, 40):
        box(wd, x, x + 5, FLOOR - 30, FLOOR + 2, .04, '#4a3a2a', '#5e4a36', '#2e2418', seed=220 + x)
        if (x // 40) % 3 == 1:
            c = C('#ffcf80'); wd.rgb[FLOOR - 40:FLOOR - 33, x:x + 5] = c; wd.em[FLOOR - 40:FLOOR - 33, x:x + 5] += c * .9; wd.lit[FLOOR - 40:FLOOR - 33, x:x + 5] = 0
            wd.light(x + 2, FLOOR - 36, 55, (255, 200, 120), .7)
    for x in range(BW):    # sagging rope between posts
        y = int(FLOOR - 24 + 3 * math.sin(((x - 4) % 40) / 40 * math.pi))
        wd.rgb[y, x] = C('#2a2016')
    deck = yy >= FLOOR
    planks(wd, deck & (yy < 470), ['#5a4634', '#624c38', '#4e3c2c', '#6a5240'], '#1a120c', seed=230, plank=1.1, board=7)
    # under the near edge: the deck's beam and black water
    fill(wd, (yy >= 470) & (yy < 474), '#3a2c20', 1); fill(wd, yy >= 474, '#0c120c', .5)
    # a glow of the marsh light on the water
    wd.light(240, 330, 120, (120, 255, 140), .35)
    finish(wd, os.path.join(out, 'bg_ash_1'), (0.7, 0.8, 0.62), [(290, 40, '#4a5a3a', .45, 1), (344, 18, '#6a7a4e', .35, 2)],
           dict(sat=.9, contrast=1.08, gain=(.96, 1.02, .9)))


def ash_chapel(ns, out):
    """The lantern chapel: a walled churchyard before the chapel's steps and doors, its bell tower and rose window
    lit; graves on either side of the path; dusk the colour of embers."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(51)
    sky(wd, '#0e0a0a', '#6a3a26', 0, 330, steps=14, mid='#2e1c18')
    cloud_layer(wd, 40, 170, ['#1a1210', '#2a1c16', '#3a261c', '#503224'], seed=41, scale=4, thresh=.42, stretch=6)
    ridge(wd, 290, 12, '#1e1612', seed=43, freq=.02, top_col='#36261c', y_floor=340)
    yy, xx = np.mgrid[0:BH, 0:BW]
    FLOOR = 352
    # the chapel: a big gabled nave facing us, a square bell tower at its left shoulder
    box(wd, 196, 226, 40, FLOOR - 40, .1, '#5a4a40', '#6e5c50', '#3a3028', seed=300, brick=(12, 8))
    spire_m = mask_poly([(193, 40), (229, 40), (211, -10)]); fill(wd, spire_m, '#3a2a22', 1, tex=3, seed=301)
    win(wd, 206, 60, 10, 14, '#ffd27a'); wd.light(211, 66, 80, (255, 200, 120), .6)
    ridge_ = gable_house(wd, 220, 380, FLOOR - 40, 96, 60, .14, '#6a584a', '#44382e', '#4a2e24', '#341e18', seed=302,
                         wins=[(236, FLOOR - 120, 8, 26, '#ffc46a'), (356, FLOOR - 120, 8, 26, '#ffc46a')])
    rose = ((xx - 300) ** 2 + (yy - (FLOOR - 160)) ** 2) < 15 ** 2
    ang = np.arctan2(yy - (FLOOR - 160), xx - 300); rr = np.sqrt((xx - 300) ** 2 + (yy - (FLOOR - 160)) ** 2)
    rc = np.where(((ang * 8 / math.pi) % 2 < 1)[..., None], C('#ffb050'), C('#ffe09a'))
    rc[rr < 5] = C('#e8701a'); rc[np.abs(rr - 10) < .8] = C('#3a2418')
    wd.rgb[rose] = rc[rose]; wd.em[rose] += rc[rose] * .9; wd.lit[rose] = 0; wd.light(300, FLOOR - 160, 90, (255, 180, 90), .7)
    # great doors at the top of the steps, open, light pouring out
    am = arch(wd, 300, FLOOR - 40, 34, 52, '#ffcf80', frame='#7a6656'); wd.em[am] += C('#ffb050') * .7; wd.lit[am] = 0
    for i in range(5):
        w = 96 - i * 10
        box(wd, 300 - w / 2, 300 + w / 2, FLOOR + 10 - (i + 1) * 10, FLOOR + 10 - i * 10, .06, '#6a5a4c', '#86745e', '#40342a', seed=310 + i)
    wd.light(300, FLOOR - 20, 140, (255, 180, 100), .9)
    # churchyard wall, low, with a lych gate on the right
    box(wd, -20, 196, FLOOR - 18, FLOOR, .04, '#4e4038', '#6a5a4e', '#2e2620', seed=320, brick=(14, 6))
    box(wd, 380, 540, FLOOR - 18, FLOOR, .04, '#4e4038', '#6a5a4e', '#2e2620', seed=321, brick=(14, 6))
    gable_house(wd, 446, 506, FLOOR - 18, 30, 16, .06, '#2a1c14', '#1e140e', '#4a2c20', '#2e1a14', seed=322)
    fill(wd, mask_poly([(452, FLOOR - 46), (500, FLOOR - 46), (500, FLOOR), (452, FLOOR)]), '#120a08', .6)
    for x in (452, 498): fill(wd, mask_poly([(x, FLOOR - 48), (x + 4, FLOOR - 48), (x + 4, FLOOR), (x, FLOOR)]), '#3a2618', 1)
    # yard: dark grass, the flagstone path to the steps, graves either side
    fl, nn, _, _ = dirt_floor(wd, FLOOR, '#2e2a1e', 330)
    path = fl & ((np.abs(yy - 410 + (nn - .5) * 8) < 22) | ((np.abs(xx - 300) < 40 - (yy - FLOOR) * .2) & (yy < 400)))
    flagstones(wd, path, ['#6a5a4c', '#62544a', '#5a4c42', '#72624e'], '#241a14', size=1.0, seed=331)
    for i, (x, y) in enumerate([(40, 370), (90, 364), (150, 372), (120, 460), (420, 366), (470, 372), (60, 462), (450, 464)]):
        if path[y, x]: continue
        sc = 1 + (y - 352) / 90; w = int(10 * sc); h_ = int(14 * sc)
        fill(wd, mask_poly([(x + 2, y), (x + w + 6, y), (x + w + 2, y + 3), (x - 2, y + 3)]), '#141210', .6)   # shadow
        box(wd, x, x + w, y - h_ + w // 2, y, .03, '#6a6460', '#86807a', '#3e3a36', seed=340 + i)
        cap = ((xx - (x + w / 2)) ** 2 / (w / 2) ** 2 + (yy - (y - h_ + w // 2)) ** 2 / (w / 2) ** 2 < 1) & (yy <= y - h_ + w // 2)
        fill(wd, cap, '#6a6460', 1); wd.rgb[cap & (xx < x + w / 2)] *= 1.15
        wd.rgb[y - h_ + w // 2 + 2:y - h_ + w // 2 + 3, x + 2:x + w - 2] *= .6     # carved line
    for x in (150, 450): torch(wd, x, FLOOR - 26, rng, .5)
    finish(wd, os.path.join(out, 'bg_ash_2'), (0.86, 0.68, 0.56), [(300, 30, '#4a2c22', .35, 3), (346, 12, '#6a4030', .3, 4)],
           dict(sat=.95, contrast=1.08, gain=(1.04, .97, .92)))


def eclipse_sun(wd, ex, ey, er):
    yy, xx = np.mgrid[0:BH, 0:BW]; d = np.sqrt((xx - ex) ** 2 + (yy - ey) ** 2)
    ringm = (d > er - 1.5) & (d < er + 1.5); wd.rgb[ringm] = (255, 120, 110); wd.em[ringm] += (255, 70, 60)
    corona = np.clip(1 - (d - er) / (er * 1.5), 0, 1) * (d >= er); wd.rgb += (corona ** 2)[..., None] * np.array([70, 18, 18])
    wd.rgb[d < er - 1.5] = (10, 6, 8)
    wd.lights.append((ex, ey, er * 9, np.array([200, 60, 60], np.float32), .35, 1, 1.4))


def red_sky(wd, v):
    sky(wd, '#0e0a0c', ['#4a2a2c', '#5a2a26', '#3a1a20'][v], 0, 330, steps=14, mid='#24161a'); stars(wd, 60, 160, seed=9 + v, col=(230, 200, 200))
    eclipse_sun(wd, *[(330, 80, 20), (150, 90, 26), (260, 60, 30)][v])
    cloud_layer(wd, 110, 210, ['#1a1012', '#24161a', '#301c20', '#3e2428'], seed=12 + v, scale=4, thresh=.5, stretch=6, alpha=.85)


def camp_fires(wd, y0, y1, n, rng, x0=0, x1=BW):
    for _ in range(n):
        x, y = int(rng.integers(x0, x1)), int(rng.integers(y0, y1)); c = C('#ff9a50')
        wd.rgb[y, x] = c; wd.em[y, x] += c; wd.lit[y, x] = 0
        if rng.random() < .4 and x + 1 < BW: wd.rgb[y, x + 1] = c * .7; wd.em[y, x + 1] += c * .5


STONE = ('#5a4e50', '#726466', '#3a3034')


def eclipse_breach(ns, out):
    """The breach in the Greywall: the kingdom's wall towers across the field, torn open in the middle; through the
    gap the plain and the burning siege camps; stakes and a barricade across the breach, rubble everywhere."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(61)
    red_sky(wd, 0)
    yy, xx = np.mgrid[0:BH, 0:BW]
    FLOOR = 352
    for i, (b, a, c, tc) in enumerate([(270, 18, '#2a1c20', '#3e2a2e'), (300, 10, '#1e1418', '#2e2024')]):
        ridge(wd, b, a, c, seed=30 + i, freq=.018 + i * .006, top_col=tc, y_floor=340, jag=1.1, lit=.15)
    camp_fires(wd, 300, 330, 40, rng, 200, 340)
    fill(wd, (yy >= 312) & (yy < 340) & (xx > 180) & (xx < 350), '#1a1214', .3)
    camp_fires(wd, 314, 336, 30, rng, 190, 340)
    # the wall: two great sections with broken ends facing the breach
    WT = 150
    f, t, sd = STONE
    pre_rgb, pre_em, pre_lit = wd.rgb.copy(), wd.em.copy(), wd.lit.copy()
    box(wd, -40, 196, WT, FLOOR, .1, f, t, sd, seed=400, brick=(20, 9))
    box(wd, 334, 560, WT, FLOOR, .1, f, t, sd, seed=401, brick=(20, 9))
    for x in range(-36, 196, 16): box(wd, x, x + 9, WT - 12, WT, .1, f, t, sd, seed=410 + x + 40)
    for x in range(338, BW, 16): box(wd, x, x + 9, WT - 12, WT, .1, f, t, sd, seed=420 + x)
    # ragged broken edges: stepped bites out of the inner ends, back to what lies behind the wall
    for (cx, side) in [(196, -1), (334, 1)]:
        for y in range(WT - 12, FLOOR - 30):
            depth_ = (1 - (y - WT + 12) / (FLOOR - 30 - WT + 12)) ** 1.4 * 46
            step = int(depth_ + (math.sin(y * .7) > .2) * 6 + ((y // 9) % 2) * 5)
            for k in range(step):
                x = cx - 1 - k if side < 0 else cx + k
                if 0 <= x < BW:
                    wd.rgb[y, x] = pre_rgb[y, x]; wd.em[y, x] = pre_em[y, x]; wd.lit[y, x] = pre_lit[y, x]
            x = cx - 1 - step if side < 0 else cx + step                 # the broken face catches a little light
            if 0 <= x < BW and step > 0: wd.rgb[y, x] *= 1.25
    wd.rgb[:FLOOR - 30, 196:334] = pre_rgb[:FLOOR - 30, 196:334]; wd.em[:FLOOR - 30, 196:334] = pre_em[:FLOOR - 30, 196:334]; wd.lit[:FLOOR - 30, 196:334] = pre_lit[:FLOOR - 30, 196:334]
    # arrow slits and a gate tower on the right end
    for x in (40, 110, 400, 470):
        for y in (190, 250): fill(wd, mask_poly([(x, y), (x + 3, y), (x + 3, y + 12), (x, y + 12)]), '#140c0e', .5)
    # the rubble slope filling the breach
    slope = mask_poly([(170, FLOOR + 6), (184, 316), (214, 300), (250, 312), (290, 296), (324, 306), (352, 322), (364, FLOOR + 6)])
    rockface(wd, slope, '#5a4a4c', seed=430, cell=12)
    rubble(wd, 150, 380, 344, 360, ['#4e4244', '#5e5052'], 12, seed=431)
    # barricade of stakes across the breach, banners on the walls
    STK = ns['mkp'](ns['S'].bone_palisade, dict(ns['T'], wood=ns['Mat'](ns['make_ramp']('#0e0a0a', '#5a4a44', 5), tex=1.0),
                    bloodblade=ns['Mat'](ns['ramp']('#b03040', '#ff6070', '#ffd0d0'), emissive=True)), None, rs=ns['RSE'], w=70, h=40)
    for x in (210, 270, 320): wd.blit_c(STK, x, FLOOR + 4)
    for x in (60, 140, 380, 460):
        b_ = mask_poly([(x, WT + 10), (x + 14, WT + 10), (x + 14, WT + 70), (x + 7, WT + 62), (x, WT + 70)])
        fill(wd, b_, '#7a1a20', 1, tex=3, seed=x); wd.rgb[WT + 10:WT + 70, x + 6:x + 8] = C('#c8a040')
    for x in (100, 420): torch(wd, x, FLOOR - 30, rng, .6)
    fl, nn, _, _ = dirt_floor(wd, FLOOR, '#4e3a36', 440)
    rubble(wd, 20, 160, 356, 376, ['#5a4c4e', '#4e4244'], 8, seed=441); rubble(wd, 380, 500, 356, 376, ['#5a4c4e', '#4e4244'], 8, seed=442)
    lane = fl & (np.abs(yy - 410 + (nn - .5) * 10) < 24 + (nn - .5) * 20)
    wd.rgb[lane] *= .85
    for k in range(60):     # trampled ruts
        y = int(rng.integers(390, 432)); x = int(rng.integers(0, 500)); wd.rgb[y, x:x + int(rng.integers(6, 20))] *= .75
    finish(wd, os.path.join(out, 'bg_eclipse'), (0.8, 0.62, 0.62), [(300, 30, '#3a2024', .4, 1), (344, 12, '#4a2a2c', .3, 2)],
           dict(sat=.95, contrast=1.08, gain=(1.04, .95, .95)))


def eclipse_rampart(ns, out):
    """On the Greywall itself: the wall-walk between two towers, the outer parapet before you and, far below past
    the merlons, the plain covered in the king's camps."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(71)
    red_sky(wd, 1)
    yy, xx = np.mgrid[0:BH, 0:BW]
    for i, (b, a, c, tc) in enumerate([(240, 22, '#2a1c20', '#3e2a2e'), (262, 12, '#1e1418', '#2e2024')]):
        ridge(wd, b, a, c, seed=33 + i, freq=.018 + i * .006, top_col=tc, y_floor=330, jag=1.1, lit=.15)
    fill(wd, (yy >= 270) & (yy < 330), '#1e1416', .3)
    camp_fires(wd, 272, 326, 120, rng)
    for x in (150, 300, 400):        # siege towers out on the plain
        fill(wd, mask_poly([(x, 316), (x + 10, 316), (x + 8, 284), (x + 2, 284)]), '#120c0e', .3)
    FLOOR, PAR = 352, 318
    f, t, sd = STONE
    box(wd, -40, 560, PAR, FLOOR, .04, f, t, sd, seed=500, brick=(18, 7))
    merlons(wd, -4, BW, PAR - 22, 22, 16, 10, .04, f, t, sd, seed=510)
    # towers at both ends with doors onto the walk
    box(wd, -40, 70, 40, FLOOR + 4, .14, f, t, sd, seed=520, brick=(20, 9))
    box(wd, 446, 560, 40, FLOOR + 4, .14, f, t, sd, seed=521, brick=(20, 9))
    for x in range(-36, 70, 14): box(wd, x, x + 8, 28, 40, .14, f, t, sd, seed=530 + x + 40)
    for x in range(450, BW, 14): box(wd, x, x + 8, 28, 40, .14, f, t, sd, seed=540 + x)
    arch(wd, 490, FLOOR + 4, 34, 52, '#0c0808', frame='#7a6a6c')
    gl = np.clip(1 - np.sqrt(((xx - 490) / 22.) ** 2 + ((yy - FLOOR) / 34.) ** 2), 0, 1)[..., None] ** 1.5
    am = (np.abs(xx - 490) < 17) & (yy > FLOOR - 50) & (yy < FLOOR + 4)
    wd.rgb[am] = (wd.rgb * (1 - gl * .7) + C('#ff8a50') * gl * .7)[am]
    for y in (100, 170, 240): win(wd, 24, y, 4, 10, '#ff9a50'); win(wd, 500, y, 4, 10, '#ff9a50')
    for x in (120, 250, 380): torch(wd, x, PAR - 4, rng, .6)
    # banners hung over the outer face, cut by the merlons
    for x in (180, 330):
        b_ = mask_poly([(x, PAR - 2), (x + 14, PAR - 2), (x + 14, FLOOR - 4), (x + 7, FLOOR - 10), (x, FLOOR - 4)])
        fill(wd, b_, '#7a1a20', 1, tex=3, seed=x); wd.rgb[PAR - 2:FLOOR - 8, x + 6:x + 8] = C('#c8a040')
    deck = yy >= FLOOR
    flagstones(wd, deck & (yy < 468), ['#5a4c4c', '#625454', '#544646', '#6a5a5a'], '#241a1c', size=1.0, seed=550)
    nn = value_noise(BH, BW, 14, 551, 3); wd.rgb[deck & (yy < 468)] *= (1 + (nn[deck & (yy < 468)] - .5) * .15)[:, None]
    merlons(wd, -10, BW, 468, 14, 24, 14, .02, '#4a3e40', '#625456', '#30282a', seed=560)       # inner parapet tops at the bottom
    fill(wd, (yy >= 474), '#2a2022', 1)
    finish(wd, os.path.join(out, 'bg_eclipse_1'), (0.8, 0.6, 0.62), [(280, 40, '#3a2024', .4, 3), (330, 14, '#4a2a2c', .3, 4)],
           dict(sat=.95, contrast=1.08, gain=(1.04, .95, .96)))


def eclipse_keep(ns, out):
    """Hadrik's keep: the inner court before the keep, a grand stair to its doors, arcades on either side, the
    eclipse right above the keep."""
    wd = World(BW, BH, 1); rng = np.random.default_rng(81)
    red_sky(wd, 2)
    yy, xx = np.mgrid[0:BH, 0:BW]
    FLOOR = 352
    f, t, sd = STONE
    # the keep, filling the middle: buttresses, tall lit windows, a crenellated top
    box(wd, 150, 370, 110, FLOOR - 30, .1, f, t, sd, seed=600, brick=(22, 10))
    for x in range(152, 370, 16): box(wd, x, x + 10, 96, 110, .1, f, t, sd, seed=610 + x)
    for x in (150, 220, 290, 360):
        box(wd, x - 6, x + 6, 120, FLOOR - 30, .12, f, t, sd, seed=620 + x)
    for x in (176, 246, 316):
        for y in (150, 220):
            win(wd, x + 6, y, 8, 24, '#ff9a50'); wd.rgb[y:y + 3, x + 6:x + 14] *= .6
    box(wd, 130, 390, FLOOR - 30, FLOOR - 10, .08, f, t, sd, seed=630)
    am = arch(wd, 260, FLOOR - 30, 30, 46, '#ffb070', frame='#8a7a7c'); wd.em[am] += C('#ff9a50') * .6; wd.lit[am] = 0
    wd.light(260, FLOOR - 40, 120, (255, 140, 80), .8)
    for i in range(5):
        w = 110 - i * 12
        box(wd, 260 - w / 2, 260 + w / 2, FLOOR + 14 - (i + 1) * 8, FLOOR + 14 - i * 8, .06, '#6a5c5e', '#82726e', '#40363a', seed=640 + i)
    # arcades left and right: a covered walk on arches
    for (x0, x1) in [(-20, 130), (390, 540)]:
        box(wd, x0, x1, 230, FLOOR, .08, f, t, sd, seed=650 + x0 + 20, brick=(18, 8))
        for x in range(x0 + 6, x1 - 16, 28):
            arch(wd, x + 12, FLOOR, 20, 50, '#140c0e', frame='#7a6a6c')
        gable_house(wd, x0, x1, 230, 0, 18, .08, f, sd, '#4a2a2a', '#321c1e', seed=660 + x0 + 20)
    # red banners on the keep
    for x in (196, 306):
        b_ = mask_poly([(x, 116), (x + 18, 116), (x + 18, 200), (x + 9, 190), (x, 200)])
        fill(wd, b_, '#8a1a22', 1, tex=3, seed=x); wd.rgb[118:196, x + 8:x + 10] = C('#d0a848')
    for x in (150, 370): torch(wd, x, FLOOR - 20, rng, .6)
    fl, nn, _, _ = dirt_floor(wd, FLOOR, '#4a3c3a', 670, dark=.1)
    court = fl
    flagstones(wd, court, ['#5e5050', '#665858', '#564848', '#6e6060'], '#261c1e', size=.8, seed=671)
    wd.rgb[court] *= (1 + (nn[court] - .5) * .12)[:, None]
    finish(wd, os.path.join(out, 'bg_eclipse_2'), (0.82, 0.6, 0.6), [(300, 30, '#3a2024', .35, 5), (344, 12, '#4a2a2c', .3, 6)],
           dict(sat=.95, contrast=1.08, gain=(1.05, .95, .95)))


def trial(ns, out):
    os.makedirs(out, exist_ok=True)
    only = os.environ.get('STAGE', '1')
    for k, f in STAGES.items():
        if only == '1' or k in only.split(','): f(ns, out)


# stages now delivered by the 3D art pipeline (art/imported/...): not repainted here, their files are copied as is
IMPORTED = {'frost'}

STAGES = {'frost': frost_terrace, 'frost_1': frost_bridge, 'frost_2': frost_tower, 'ash': ash_street, 'ash_1': ash_bog, 'ash_2': ash_chapel, 'eclipse': eclipse_breach, 'eclipse_1': eclipse_rampart, 'eclipse_2': eclipse_keep}
