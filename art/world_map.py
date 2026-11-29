"""World map: one tall pixel-art painting the player scrolls up through, from their crypt at the bottom to the fog
beyond the kingdom's wall. Writes game/public/assets/worldmap.png (native pixels, the game upscales it) and
game/src/content/worldmap.ts (road nodes and region bands, as fractions of the image).
Usage: python3 art/world_map.py"""
import numpy as np, math, os, json
from core import hx, mix, bayer, value_noise, blur_f, vignette, grade, to_img, up, radial

W, H = 180, 960
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(7)

# bands as distance from the bottom edge (d), bottom to top
BANDS = [('home', 0, 70), ('frost', 70, 330), ('ash', 330, 590), ('eclipse', 590, 830), ('beyond', 830, 960)]
REGION_BANDS = {'frost': (70, 330), 'ash': (330, 590), 'eclipse': (590, 830)}

def road_x(d):
    return W / 2 + 42 * math.sin(d / 68 + .6) + 11 * math.sin(d / 21)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
D = (H - 1 - yy)                                    # distance from bottom
n1 = value_noise(H, W, 10, seed=1); n2 = value_noise(H, W, 30, seed=2); n3 = value_noise(H, W, 4, seed=3)
B = bayer(H, W)
rgb = np.zeros((H, W, 3), np.float32); em = np.zeros((H, W, 3), np.float32)

def band_mask(a, b, soft=16):
    """1 inside [a,b) with a dithered, noisy edge"""
    e = (n2 - .5) * soft * 1.4
    lo = np.clip((D - a + e) / soft + .5, 0, 1); hi = np.clip((b - D + e) / soft + .5, 0, 1)
    return (np.minimum(lo, hi) > B).astype(np.float32)

def paint(mask, base):
    m = mask[..., None]
    rgb[:] = rgb * (1 - m) + base * m

def ramp_pick(r, t):
    t = np.clip(t, 0, .999) * (len(r) - 1)
    i = t.astype(int); f = t - i
    return r[i] * (1 - f[..., None]) + r[np.minimum(i + 1, len(r) - 1)] * f[..., None]

R = {
    'home': np.array([hx('#0d1013'), hx('#141a1c'), hx('#1b2524'), hx('#22302c')]),
    'frost': np.array([hx('#4a5566'), hx('#6c7889'), hx('#8f9cad'), hx('#b4c0cd'), hx('#d6dee7')]),
    'ash': np.array([hx('#171211'), hx('#261b17'), hx('#38281f'), hx('#4b3526'), hx('#5c4130')]),
    'eclipse': np.array([hx('#1a1316'), hx('#2a2024'), hx('#3a2e31'), hx('#4a3c3d'), hx('#5c4b4a')]),
    'beyond': np.array([hx('#2a2c33'), hx('#3a3d45'), hx('#4c5059'), hx('#5e636c')]),
}
shade = n1 * .65 + n3 * .35 + (B - .5) * .18
for i, (name, a, b) in enumerate(BANDS):  # each band paints from its lower edge up; the next one overwrites above it
    paint(np.ones((H, W), np.float32) if i == 0 else band_mask(a, 4000), ramp_pick(R[name], shade))

# ---------------------------------------------------------------- side ridges (mountains in the pass, hills further up)
for side in (0, 1):
    for d0 in range(60, 940, 2):
        k = value_noise(1, 600, 30, seed=11 + side)[0][d0 % 600]
        width = 10 + 22 * k + (14 if 70 < d0 < 330 else 0) + (8 if 590 < d0 < 830 else 0)
        y = H - 1 - d0
        x0, x1 = (0, int(width)) if side == 0 else (int(W - width), W)
        rock = hx('#262b33') if d0 < 330 else hx('#1e1816') if d0 < 590 else hx('#231a1d') if d0 < 830 else hx('#30333a')
        lit = hx('#9aa6b6') if d0 < 330 else hx('#4a3628') if d0 < 590 else hx('#5a3a3c') if d0 < 830 else hx('#555a63')
        for x in range(x0, x1):
            t = (x - x0) / max(1, x1 - x0); t = t if side == 0 else 1 - t
            c = mix(rock, lit, max(0, .55 - abs(t - .7)) * 1.2 + (n1[y, x] - .5) * .3)
            rgb[y:y + 2, x] = c
        if d0 < 330 and d0 > 70:  # snow caps on ridge crests
            xc = x1 - 1 if side == 0 else x0
            rgb[y:y + 2, max(0, xc - 1):min(W, xc + 2)] = hx('#dfe7ef')

# ---------------------------------------------------------------- road
road_pts = []
for d in np.arange(0, 940, .5):
    x = road_x(d); y = H - 1 - d
    road_pts.append((x, y, d))
road = np.zeros((H, W), np.float32)
for x, y, d in road_pts:
    xi, yi = int(x), int(y)
    road[yi, max(0, xi - 3):min(W, xi + 4)] = 1
edge = np.zeros_like(road)
edge[:, 1:] += road[:, :-1]; edge[:, :-1] += road[:, 1:]
edge = ((edge > 0) & (road == 0)).astype(np.float32)
dirt = ramp_pick(np.array([hx('#2c2420'), hx('#3d322a'), hx('#4e4134'), hx('#5d4e3e')]), n3 * .7 + B * .3)
snowroad = ramp_pick(np.array([hx('#7f8a99'), hx('#9aa6b5'), hx('#b3bfcc')]), n3 * .7 + B * .3)
stone = ramp_pick(np.array([hx('#3a3436'), hx('#4a4446'), hx('#5c5456')]), n3 * .7 + B * .3)
rb = np.where((D > 70) & (D < 330), 1, np.where(D >= 590, 2, 0))[..., None]
rcol = np.where(rb == 1, snowroad, np.where(rb == 2, stone, dirt))
rgb[:] = np.where(road[..., None] > 0, rcol, rgb)
rgb[:] = np.where(edge[..., None] > 0, rgb * .55, rgb)
# wheel ruts
for x, y, d in road_pts[::3]:
    if int(d) % 9 < 5:
        for o in (-2, 2):
            xi = int(x) + o
            if 0 <= xi < W: rgb[int(y), xi] *= .82

def near_road(x, y, r=9):
    d = H - 1 - y
    return abs(x - road_x(d)) < r

# ---------------------------------------------------------------- sprites
def px(x, y, c, a=1.0):
    if 0 <= x < W and 0 <= y < H: rgb[y, x] = rgb[y, x] * (1 - a) + np.asarray(c, np.float32) * a

def glow(x, y, c, r, k=1.0):
    g = radial(H, W, x, y, r, power=2.0) * k
    em[:] += g[..., None] * np.asarray(c, np.float32)

def pine(x, y, h, snow=True, burnt=False):
    trunk = hx('#2a1f1a') if not burnt else hx('#140f0e')
    dark = hx('#14201f') if not burnt else hx('#1a1513')
    mid = hx('#1f2f2c') if not burnt else hx('#241c18')
    for i in range(h):
        w = max(0, int((i + 1) * .45))
        for dx in range(-w, w + 1):
            c = mid if dx < 0 else dark
            if snow and (i % 3 == 0) and dx < 0: c = hx('#c7d2dd')
            if burnt and (i + dx) % 3 == 0: continue
            px(x + dx, y - h + i, c)
    px(x, y, trunk); px(x, y + 1, trunk)

def house(x, y, w=7, h=5, burnt=True, lit=True):
    for j in range(h):
        for i in range(w):
            c = (hx('#5a463a') if i < w // 2 else hx('#3a2c24')) if burnt else (hx('#7a6656') if i < w // 2 else hx('#54443a'))
            if (i + j) % 5 == 0 and burnt: c = hx('#1a1210')
            px(x + i, y - j, c)
    for i in range(-1, w + 1):  # roof
        for j in range(max(1, (w + 2) // 2 - abs(i - w // 2))):
            if burnt and (i * 7 + j) % 4 == 0: continue
            px(x + i, y - h - j, (hx('#6a3c2a') if i < w // 2 else hx('#4a2a1e')) if not burnt else (hx('#4a3024') if i < w // 2 else hx('#2e1e18')))
    if lit:
        wx, wy = x + w // 2, y - h // 2
        px(wx, wy, hx('#ffb35c')); glow(wx, wy, hx('#ff7a2a'), 9, .55)

def grave(x, y):
    c = hx('#5a6266'); d = hx('#323a3e')
    px(x, y - 2, c); px(x, y - 1, c); px(x - 1, y - 1, d); px(x + 1, y - 1, c); px(x, y, d)

def stone_block(x, y, w, h, base, lit):
    for j in range(h):
        for i in range(w):
            c = mix(base, lit, .3 + .4 * ((i + j * 3) % 5 == 0) + (n1[min(H - 1, max(0, y - j)), min(W - 1, max(0, x + i))] - .5) * .5)
            if j % 3 == 0 or (i + (j // 3) * 3) % 6 == 0: c = c * .7
            px(x + i, y - j, c)

def tower(x, y, w=9, h=22, base='#3c4048', lit='#7e8794', roofc='#2a2f38'):
    stone_block(x - w // 2, y, w, h, hx(base), hx(lit))
    for i in range(-w // 2 - 1, w // 2 + 2, 2): px(x + i, y - h - 1, hx(lit)); px(x + i, y - h, hx(base))
    px(x, y - h // 2, hx('#ffd27a')); glow(x, y - h // 2, hx('#ffb050'), 10, .5)

def banner_pole(x, y, c):
    for j in range(8): px(x, y - j, hx('#2a2420'))
    for j in range(4):
        for i in range(1, 5 - (j == 3)): px(x + i, y - 7 + j, c)

# ---------------------------------------------------------------- home: your crypt
cx, cy = int(road_x(10)), H - 1 - 14
stone_block(cx - 13, cy + 6, 27, 9, hx('#1c2422'), hx('#3a4a44'))
for i in range(-9, 10):  # pediment
    for j in range(max(0, 7 - abs(i) * 7 // 9)):
        px(cx + i, cy - 3 - j, hx('#26322e') if i < 0 else hx('#1a2220'))
for i in (-9, -4, 4, 9):
    for j in range(8): px(cx + i, cy + 5 - j, hx('#4a5c55'))
for j in range(6):
    for i in range(-2, 3): px(cx + i, cy + 5 - j, hx('#0a1210'))
px(cx, cy + 2, hx('#6effcd')); glow(cx, cy + 2, hx('#2be0a6'), 22, .9); glow(cx, cy - 8, hx('#2be0a6'), 40, .25)
for k in range(26):
    gx = int(rng.integers(6, W - 6)); gy = int(H - 1 - rng.integers(4, 62))
    if not near_road(gx, gy, 8) and abs(gx - cx) > 16: grave(gx, gy)

# ---------------------------------------------------------------- frost: pines, graves in snow, frozen stream
for k in range(150):
    d = rng.uniform(80, 325); x = rng.uniform(20, W - 20); y = H - 1 - d
    if not near_road(x, y, 10): pine(int(x), int(y), int(rng.integers(6, 12)))
for k in range(30):
    d = rng.uniform(80, 320); x = rng.uniform(14, W - 14)
    if not near_road(x, H - 1 - d, 7): grave(int(x), int(H - 1 - d))
for d in range(90, 320):  # frozen stream
    x = int(W * .22 + 10 * math.sin(d / 17)); y = H - 1 - d
    if not near_road(x, y, 6):
        for o in range(-1, 2): px(x + o, y, hx('#a9c8dc') if o else hx('#d8ecf6'), .85)

# ---------------------------------------------------------------- ash: burnt fields, houses, embers, smoke
for d in range(340, 585, 6):  # furrowed fields
    for x in range(14, W - 14):
        y = H - 1 - d
        if not near_road(x, y, 8) and n2[y, x] > .45: rgb[y, x] *= .7
for k in range(26):
    d = rng.uniform(345, 580); x = rng.uniform(16, W - 24); y = H - 1 - d
    if not near_road(x, y, 14) and not near_road(x + 7, y, 14): house(int(x), int(y), int(rng.integers(6, 10)), int(rng.integers(4, 7)), lit=rng.random() < .7)
for k in range(60):
    d = rng.uniform(340, 585); x = rng.uniform(12, W - 12); y = H - 1 - d
    if not near_road(x, y, 6): pine(int(x), int(y), int(rng.integers(5, 9)), snow=False, burnt=True)
for k in range(140):
    d = rng.uniform(335, 588); x = int(rng.uniform(8, W - 8)); y = int(H - 1 - d)
    px(x, y, hx('#ff9a3c')); em[y, x] += hx('#ff7a2a') * .9

# ---------------------------------------------------------------- eclipse: barricades, tents, the wall
for k in range(40):
    d = rng.uniform(600, 760); x = rng.uniform(14, W - 14); y = int(H - 1 - d)
    if not near_road(x, y, 9):
        for i in range(-3, 4):  # spiked barricade
            px(int(x) + i, y, hx('#3a2a20'));
            if i % 2 == 0: px(int(x) + i, y - 1, hx('#5a3e2a')); px(int(x) + i, y - 2, hx('#2a1e18'))
for k in range(14):
    d = rng.uniform(610, 750); x = rng.uniform(16, W - 20); y = int(H - 1 - d)
    if not near_road(x, y, 12):
        for j in range(5):
            for i in range(-j, j + 1): px(int(x) + i, y - 5 + j, hx('#6a3a36') if i < 0 else hx('#4a2a28'))
wall_d = 790
for x in range(0, W):
    y = int(H - 1 - wall_d - 2 * math.sin(x / 9))
    gate = abs(x - road_x(wall_d)) < 6
    for j in range(14 if not gate else 3):
        c = mix(hx('#3e3438'), hx('#7a6a6a'), .25 + .4 * (((x // 4) + (j // 3)) % 2) + (n1[y - j, x] - .5) * .4)
        if j % 3 == 0: c *= .72
        px(x, y - j, c)
    if not gate and x % 4 < 2: px(x, y - 14, hx('#7a6a6a')); px(x, y - 15, hx('#5a4c4e'))
for tx in (int(road_x(wall_d)) - 11, int(road_x(wall_d)) + 11, 18, W - 18):
    tower(tx, int(H - 1 - wall_d + 2), 9, 24, '#3a3034', '#86727a', '#2a2226')
glow(int(road_x(wall_d)), int(H - 1 - wall_d - 6), hx('#ff5a4a'), 30, .35)

# ---------------------------------------------------------------- beyond the wall: faint spires and marsh in fog
for k in range(9):
    x = int(rng.uniform(20, W - 20)); y = int(H - 1 - rng.uniform(860, 940))
    h = int(rng.integers(14, 30))
    for j in range(h):
        w = max(0, 2 - j * 2 // h)
        for i in range(-w, w + 1): px(x + i, y - j, hx('#3a3e48'), .7)

# ---------------------------------------------------------------- landmarks on the road (mid boss + boss lairs)
NODES = {}
REG = [('frost', '#9aa6b6'), ('ash', '#ff8a3c'), ('eclipse', '#ff5a4a')]
for rid, gc in REG:
    a, b = REGION_BANDS[rid]
    gate, mid, boss = a + 16, (a + b) / 2, b - 34
    NODES[rid] = [{'w': 1, 'd': gate}, {'w': 15, 'd': mid}, {'w': 30, 'd': boss}]
    # boss lair beside the road
    bd = boss; bx = int(road_x(bd)); by = int(H - 1 - bd)
    side = 1 if bx < W / 2 else -1
    lx = bx + side * 18
    if rid == 'frost': tower(lx, by + 4, 9, 22)
    elif rid == 'ash':
        house(lx - 6, by + 4, 12, 10, burnt=False, lit=True)
        for j in range(10): px(lx, by - 12 - j, hx('#3a2e2a'))  # chapel spire
        px(lx, by - 22, hx('#ffd27a')); glow(lx, by - 20, hx('#ffb050'), 16, .8)
    else:
        stone_block(lx - 8, by + 4, 16, 14, hx('#3a2e32'), hx('#86727a'))
        for i in range(-8, 9, 3): px(lx + i, by - 11, hx('#86727a'))
        glow(lx, by - 4, hx('#ff5a4a'), 14, .6)
    md = mid; mx = int(road_x(md)); my = int(H - 1 - md)
    side = -1 if mx > W / 2 else 1
    if rid == 'frost': house(mx + side * 14 - 3, my + 3, 7, 5, burnt=False, lit=True)          # huntmaster's lodge
    elif rid == 'ash':                                                                          # mother mire's bog
        for j in range(-5, 6):
            for i in range(-9, 10):
                if (i / 9) ** 2 + (j / 5) ** 2 < 1: px(mx + side * 16 + i, my + j, mix(hx('#1e2a1a'), hx('#3e5a2a'), .5 + (n3[my + j, mx + i] - .5)), .9)
        glow(mx + side * 16, my, hx('#8aff6a'), 12, .35)
    else: tower(mx + side * 15, my + 3, 7, 16, '#3a3034', '#86727a')                           # exorcist's shrine

# ---------------------------------------------------------------- light, grade, finish
night = vignette(H, W, .55, 2.0)
rgb *= night[..., None]
# cold light in the pass, fire light in the hamlet, crimson at the wall
tint = np.ones((H, W, 3), np.float32)
tint[:] = np.where(((D > 70) & (D < 330))[..., None], [.86, .93, 1.05], tint)
tint[:] = np.where(((D >= 330) & (D < 590))[..., None], [1.08, .92, .8], tint)
tint[:] = np.where(((D >= 590) & (D < 830))[..., None], [1.08, .84, .86], tint)
rgb *= tint
# fog beyond the wall
fog = np.clip((D - 815) / 120, 0, 1) ** 1.2 * (.65 + .35 * n2)
rgb[:] = rgb * (1 - fog[..., None]) + hx('#8a909a') * fog[..., None] * .55
# smoke over the hamlet
smoke = np.clip(1 - np.abs(D - 470) / 140, 0, 1) * np.clip(n2 * 1.4 - .55, 0, 1) * .45
rgb[:] = rgb * (1 - smoke[..., None]) + hx('#5a4c46') * smoke[..., None]
bloom = blur_f(em, 3) * .9 + em * .6
rgb[:] = np.clip(rgb + bloom, 0, 255)
rgb[:] = grade(rgb, lift=(.02, .02, .03), gain=(1, 1, 1.02), sat=.92, contrast=1.06)
# quantise lightly with the bayer matrix so gradients stay pixel-art
q = 6.0
rgb[:] = np.floor(rgb / q + B[..., None] * .9) * q

out = os.path.join(ROOT, 'game', 'public', 'assets', 'worldmap.png')
to_img(rgb).save(out)
to_img(up(rgb, 3)).save(os.path.join(ROOT, 'shots', 'worldmap-art-x3.png')) if os.path.isdir(os.path.join(ROOT, 'shots')) else None

# node positions as fractions of the image (x from left, y from top)
nodes = {rid: [{'w': n['w'], 'x': round(road_x(n['d']) / W, 4), 'y': round((H - 1 - n['d']) / H, 4)} for n in ns] for rid, ns in NODES.items()}
bands = {rid: {'top': round((H - 1 - b) / H, 4), 'bottom': round((H - 1 - a) / H, 4)} for rid, (a, b) in REGION_BANDS.items()}
crypt = {'x': round(cx / W, 4), 'y': round(cy / H, 4)}
ts = ('// Generated by art/world_map.py: road nodes and region bands on worldmap.png, as fractions (x from the left, y from the top).\n'
      f'export const WORLDMAP = {{ w: {W}, h: {H}, crypt: {json.dumps(crypt)},\n'
      f'  nodes: {json.dumps(nodes)} as Record<string, {{ w: number; x: number; y: number }}[]>,\n'
      f'  bands: {json.dumps(bands)} as Record<string, {{ top: number; bottom: number }}>,\n'
      f'  wallY: {round((H - 1 - wall_d) / H, 4)} }};\n')
open(os.path.join(ROOT, 'game', 'src', 'content', 'worldmap.ts'), 'w').write(ts)
print('worldmap', W, H, '->', out)
