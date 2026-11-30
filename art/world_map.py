"""World map: one tall painted scroll, from your crypt at the bottom up through the eight regions of the kingdom to
Aurelgard, the crown city, under the night sky at the top. Simple pixel art made rich with a hill-shaded height field,
cast shadows, point lights, emissive windows and fires, bloom, fog and per-region colour grading (the mockup 3/4
approach). The game adds live particles, flicker and drifting fog over it (ui/worldmap.ts, from the fx data here).
Writes game/public/assets/worldmap.png and game/src/content/worldmap.ts.
Usage: python3 art/world_map.py"""
import numpy as np, math, os, json
from scipy.ndimage import gaussian_filter, binary_dilation
from core import hx, mix, bayer, value_noise, blur_f, grade, to_img, up

W, H = 180, 2640
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
rng = np.random.default_rng(11)

# bands, as distance from the bottom edge (d), bottom to top
BANDS = [('home', 0, 90), ('frost', 90, 380), ('ash', 380, 670), ('eclipse', 670, 960), ('marsh', 960, 1250),
         ('sunspire', 1250, 1540), ('iron', 1540, 1830), ('cathedral', 1830, 2120), ('capital', 2120, 2520), ('sky', 2520, H)]
BI = {n: (a, b) for n, a, b in BANDS}
REGIONS = ['frost', 'ash', 'eclipse', 'marsh', 'sunspire', 'iron', 'cathedral', 'capital1', 'capital2', 'capital3']
CAP = {'capital1': (2120, 2250), 'capital2': (2250, 2390), 'capital3': (2390, 2520)}
HORIZON = 2520            # the land ends here; above is the night sky
WALL_D = 945              # the Greywall, the kingdom's wall
CITYWALL_D = 2138         # Aurelgard's outer wall
PALACE_D = 2470

def road_x(d):
    x = W / 2 + 40 * math.sin(d / 70 + .6) + 10 * math.sin(d / 23)
    if d > 2120: x = mix(x, W / 2, min(1, (d - 2120) / 120))     # the royal way runs straight to the palace
    return float(x)

yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
D = H - 1 - yy
B = bayer(H, W)
def vn(scale, seed, oct=4, p=.5): return value_noise(H, W, scale, seed=seed, octaves=oct, persistence=p)
n_big = vn(6, 1); n_mid = vn(24, 2); n_fine = vn(70, 3, 2); n_warp = vn(10, 4)
ROAD = np.array([road_x(d) for d in range(H)], np.float32)      # by d
rx_img = ROAD[np.clip(D.astype(int), 0, H - 1)]
road_dist = np.abs(xx - rx_img)

def smooth(a, b, t): return np.clip((t - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((t - a) / (b - a), 0, 1))
Dw = D + (n_warp - .5) * 26                                     # ragged region borders
WT = {}
for name, a, b in BANDS:
    WT[name] = smooth(a - 12, a + 12, Dw) * (1 - smooth(b - 12, b + 12, Dw)) if name != 'home' else 1 - smooth(78, 102, Dw)
tot = sum(WT.values()) + 1e-6
for k in WT: WT[k] = WT[k] / tot

# ---------------------------------------------------------------- height field
edge = np.abs(xx - W / 2) / (W / 2)                             # 0 centre, 1 edge
valley = np.exp(-(road_dist / 26) ** 2)
mount = {'home': .3, 'frost': 1.0, 'ash': .35, 'eclipse': .45, 'marsh': .05, 'sunspire': .9, 'iron': .55, 'cathedral': .35,
         'capital': .3, 'sky': .9}
mk = sum(WT[k] * mount[k] for k in WT)
hills = vn(3, 5, 3, .4)                                          # broad hills
ridged = 1 - np.abs(vn(9, 7, 3, .45) - .5) * 2                  # sharp mountain crests
thr = .3 + .35 * vn(4, 12, 2)
mside = np.clip((edge - thr) / (1 - thr), 0, 1) ** 1.3
h = hills * .55 + n_big * .2 + mk * mside * (.9 + ridged * .9) - valley * .25
h = gaussian_filter(h, 1.6)
# sunspire: stepped cliffs / terraces
terr = gaussian_filter(np.floor(h * 6 + (n_big - .5) * .8) / 6, .6)
h = h * (1 - WT['sunspire'] * .85) + terr * WT['sunspire'] * .85
# the capital sits on a hill that rises to the palace
h = h + WT['capital'] * np.clip((D - 2380) / 140, 0, 1) * .5 * np.exp(-((xx - W / 2) / 60) ** 2)
# marsh: low, wet ground; channels and pools wind through it
h = h - WT['marsh'] * .3
chan = np.abs(vn(4, 6, 3) - .5)
water = (WT['marsh'] > .55) & ((chan < .045) | (n_big + n_fine * .2 > .78)) & (road_dist > 5)
def river(dc, amp=6, wid=4.5):
    yc = dc + amp * np.sin(xx / 17) + 3 * np.sin(xx / 7)
    return np.abs(D - yc) < wid + (n_fine - .5) * 2
rivers = river(1236, 6, 4.5) | river(1822, 5, 4)           # under the cliffs of Sunspire, under the cathedral meadows
frozen = river(240, 8, 2.5) & (xx < W * .55 + (n_big - .5) * 40)                   # a frozen stream in the pass
moat = np.abs(D - (CITYWALL_D - 14)) < 3.5 + (n_fine - .5) * 1.5
water = water | rivers | moat
HP = h * 34                                                     # height in pixels
HP = np.where(water, np.minimum(HP, gaussian_filter(HP, 3)) - 2, HP)
HP = gaussian_filter(HP, .7)
gy, gx = np.gradient(HP)
nrm = np.stack([-gx, -gy, np.full_like(HP, 1.0)], -1); nrm /= np.linalg.norm(nrm, axis=-1, keepdims=True)
L = np.array([-.5, -.7, .5]); L /= np.linalg.norm(L)
lam = np.clip(nrm @ L, 0, 1)
# cast shadows: march toward the light (up-left) and see if the land rises above the ray
sh = np.zeros_like(HP)
step = np.array([.55, .75]); step /= np.abs(step).max()
for k in range(1, 16):
    oy, ox = int(round(k * step[1])), int(round(k * step[0]))
    shifted = np.full_like(HP, -1e9); shifted[oy:, ox:] = HP[:H - oy, :W - ox]
    sh = np.maximum(sh, (shifted - HP - k * .55 * 1.0) > 0)
sh = gaussian_filter(sh.astype(np.float32), 1.2)
cav = np.clip((gaussian_filter(HP, 5) - HP) / 5, -1, 1)        # hollows darker, crests lighter
shade = np.clip(.28 + lam * .7 - sh * .22 - cav * .2 + (n_mid - .5) * .08, 0, 1)
shade = shade * .85 + np.clip(HP / 70, 0, 1) * .15

# ---------------------------------------------------------------- terrain colour per biome
RAMPS = {
    'home': ['#07090a', '#0d1213', '#141c1b', '#1b2624', '#23302d', '#2c3b36'],
    'frost': ['#1a2230', '#2a3546', '#45526a', '#6c7b92', '#9aa9bf', '#c6d3e2', '#e9f0f6'],
    'ash': ['#0f0b0a', '#1b1411', '#2a1e17', '#3a2a1f', '#4e3827', '#634631', '#77573a'],
    'eclipse': ['#100a0c', '#1d1215', '#2b1b1f', '#3a2629', '#4b3334', '#5e4241', '#70524e'],
    'marsh': ['#080d0b', '#0f1812', '#17231a', '#203022', '#2b3e2a', '#394f31', '#4a5f39'],
    'sunspire': ['#24161a', '#3e2a26', '#5e4232', '#80603e', '#a07e50', '#c2a068', '#e2c690'],
    'iron': ['#151314', '#211e1d', '#2e2a27', '#3c3631', '#4c443c', '#5e5448', '#706454'],
    'cathedral': ['#141611', '#1f2318', '#2b3120', '#38402a', '#485334', '#5b6740', '#717d4e'],
    'capital': ['#0b0d16', '#121624', '#1a2032', '#232b40', '#2e384f', '#3b4660', '#4a5672'],
    'sky': ['#0b0d16', '#121624', '#1a2032', '#232b40', '#2e384f', '#3b4660', '#4a5672'],
}
def pick(rmp, t):
    r = np.array([hx(c) for c in rmp], np.float32)
    t = np.clip(t, 0, .999) * len(r)
    return r[t.astype(int)]
tq = shade + (B - .5) * .12 + (n_fine - .5) * .05
rgb = np.zeros((H, W, 3), np.float32)
for k, w in WT.items():
    if w.max() < 1e-3: continue
    c = pick(RAMPS[k], tq)
    rgb += c * w[..., None]
# the hard pixel look: snap blends back onto a coarse grid
rgb = np.floor(rgb / 4 + B[..., None] * .8) * 4

# biome surface detail ------------------------------------------------
def band_m(name, lo=.5): return WT[name] > lo
# frost: snow drifts lighter on lit slopes, ice on the stream
snow = band_m('frost') & (shade > .45)
rgb[snow] = mix(rgb[snow], hx('#eef3f8'), .35)
# ash: patchwork of burnt fields with furrows
field_id = (np.floor((xx + (n_mid - .5) * 30) / 26) * 7 + np.floor((D + (n_mid - .5) * 30) / 22) * 3) % 5
furrow = ((D + xx * .35 * (field_id % 2 * 2 - 1)) % 3 < 1)
fm = band_m('ash') & (road_dist > 8) & (n_mid > .35) & (edge + (n_big - .5) * .5 < .78)
fcols = np.array([hx('#3a2a1c'), hx('#4a3522'), hx('#2a1e17'), hx('#553c24'), hx('#33261c')])
rgb[fm] = mix(rgb[fm], fcols[field_id[fm].astype(int)], .55)
rgb[fm & furrow] *= .78
# marsh: moss tones on land
mo = band_m('marsh') & ~water
rgb[mo] = mix(rgb[mo], hx('#3a4a26'), (np.clip(n_fine[mo] - .45, 0, 1) * .9)[..., None])
# sunspire: grass caps on terrace tops
gt = band_m('sunspire') & (np.abs(gy) + np.abs(gx) < .25) & (n_mid > .4)
rgb[gt] = mix(rgb[gt], hx('#6a7a34') * (.6 + shade[gt][..., None] * .7), .7)
# iron: scorched mud and wheel tracks
im = band_m('iron') & (n_mid < .45)
rgb[im] *= .82
# cathedral: soft meadow with flower specks
cm = band_m('cathedral') & (n_fine > .78) & (B > .9) & (n_mid > .55)
rgb[cm] = mix(rgb[cm], hx('#c8c090'), .5)
# capital: paved plazas
pv = band_m('capital') & (((xx.astype(int) % 6 == 0) | (D.astype(int) % 5 == 0))) & (n_mid > .5)
rgb[pv] *= .85

# water ---------------------------------------------------------------
wcol = np.zeros((H, W, 3), np.float32)
for k, c0, c1 in (('marsh', '#10282a', '#2e5a52'), ('frost', '#7d98b2', '#cfe3f0'), ('ash', '#1a1a1e', '#3a3e48'),
                  ('eclipse', '#160d10', '#3a2228'), ('sunspire', '#1a3a4a', '#5a9ab0'), ('iron', '#121416', '#2e3236'),
                  ('cathedral', '#1a2a30', '#4a6a72'), ('capital', '#0a0f1c', '#24304a'), ('home', '#08100e', '#1a2a26'),
                  ('sky', '#0a0f1c', '#24304a')):
    ripple = ((D.astype(int) + (xx // 5).astype(int)) % 4 == 0) * .5 + n_fine * .5
    wcol += mix(hx(c0), hx(c1), ripple[..., None] * .8) * WT[k][..., None]
shore = binary_dilation(water, iterations=1) & ~water
rgb[water] = wcol[water]
rgb[shore] = rgb[shore] * .6
fz = frozen & ~water
rgb[fz] = mix(hx('#a9c6dc'), hx('#e2f0f8'), ((xx[fz] + D[fz]) % 7 < 2).astype(np.float32)[..., None])
water = water | fz

# cloud shadows drift over the land
cloud = np.clip((vn(5, 8, 3) - .55) * 3, 0, 1)
rgb *= (1 - cloud[..., None] * .28)

# ---------------------------------------------------------------- road
road = (road_dist < 3.4 + (n_fine - .5) * 1.2) & (D < HORIZON - 6)
road_edge = binary_dilation(road, iterations=1) & ~road
RC = {'home': '#2e2a26', 'frost': '#a6b2c0', 'ash': '#4e3e30', 'eclipse': '#4a3a38', 'marsh': '#3e3a2a', 'sunspire': '#c49a62',
      'iron': '#3e3630', 'cathedral': '#a89c80', 'capital': '#5a5c6a', 'sky': '#5a5c6a'}
rc = sum(WT[k][..., None] * hx(RC[k]) for k in WT)
rc = rc * (.82 + n_fine[..., None] * .3 + (B[..., None] - .5) * .12)
cobble = (D >= 1830) & (((xx.astype(int) + D.astype(int) // 2 * 3) % 4 == 0) | (D.astype(int) % 3 == 0))
rc = np.where(cobble[..., None], rc * .82, rc)
rgb[road] = rc[road]
rgb[road_edge & ~water] *= .55
rut = road & (np.abs(road_dist - 1.6) < .5) & (D.astype(int) % 7 < 4)
rgb[rut] *= .85
bridge = road & water
rgb[bridge] = mix(hx('#4a3a2c'), hx('#6e5640'), (D[bridge].astype(int) % 2 == 0).astype(np.float32)[..., None])
rgb[binary_dilation(bridge, iterations=1) & water] = hx('#2a2018')

# ---------------------------------------------------------------- props (stamps with outline + cast shadow)
EM = np.zeros((H, W, 3), np.float32)
LIGHTS = []        # (x, y, r, col, k): lights the land in the light pass
FLICK = []         # (x, y, r, hexcol): the game flickers these
occ = (road_dist < 6) | water
PROPM = np.zeros((H, W), bool)
class Stamp:
    def __init__(s, w, h):
        s.w, s.h = w, h; s.c = np.zeros((h, w, 3), np.float32); s.a = np.zeros((h, w), np.float32); s.e = np.zeros((h, w, 3), np.float32)
    def p(s, x, y, col, e=0.0):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < s.w and 0 <= y < s.h:
            s.c[y, x] = hx(col) if isinstance(col, str) else col; s.a[y, x] = 1
            if e: s.e[y, x] = (hx(col) if isinstance(col, str) else np.asarray(col)) * e
    def rect(s, x0, y0, x1, y1, col, e=0.0):
        for y in range(int(y0), int(y1)):
            for x in range(int(x0), int(x1)): s.p(x, y, col, e)
PROPS = []
CUR = [0, 0]
def place(st, cx=None, by=None, shadow=True, outline='#06070a', key=0):
    if cx is None: cx, by = CUR
    PROPS.append((by, key, st, int(cx - st.w // 2), int(by - st.h + 1), shadow, outline))

def draw_props():
    for by, _, st, x0, y0, shadow, outline in sorted(PROPS, key=lambda p: (p[0], p[1])):
        if shadow:   # cast shadow: the silhouette sheared down-right, squashed onto the ground
            for j in range(st.h):
                for i in range(st.w):
                    if st.a[j, i]:
                        hgt = st.h - 1 - j
                        sx, sy = x0 + i + int(hgt * .7) + 1, y0 + st.h - 1 - int(hgt * .35)
                        if 0 <= sx < W and 0 <= sy < H and not water[sy, sx]: rgb[sy, sx] *= .62
        if outline:
            m = st.a > 0
            o = binary_dilation(m, iterations=1, structure=np.array([[0, 1, 0], [1, 1, 1], [0, 1, 0]])) & ~m
            oc = hx(outline)
            for j, i in zip(*np.where(o)):
                X, Y = x0 + i, y0 + j
                if 0 <= X < W and 0 <= Y < H: rgb[Y, X] = mix(rgb[Y, X], oc, .75)
        for j, i in zip(*np.where(st.a > 0)):
            X, Y = x0 + i, y0 + j
            if 0 <= X < W and 0 <= Y < H:
                rgb[Y, X] = st.c[j, i]; EM[Y, X] += st.e[j, i]; PROPM[Y, X] = True
                occ[Y, X] = True
    PROPS.clear()

def free(x, y, r=3):
    x0, x1, y0, y1 = int(max(0, x - r)), int(min(W, x + r + 1)), int(max(0, y - r)), int(min(H, y + 1))
    return 0 < x < W - 1 and 2 < y < H - 2 and not occ[y0:y1, x0:x1].any()
def claim(x, y, rx, ry):
    occ[int(max(0, y - ry)):int(min(H, y + 2)), int(max(0, x - rx)):int(min(W, x + rx + 1))] = True

# ---- stamp builders (all tiny: the art is in the light)
def pine(hgt, snow=False, burnt=False, dark='#13201d', lit='#24392f'):
    """tiered conifer: each bough tier flares out then steps back in, lit from the left, snow on the tier tops"""
    st = Stamp(hgt + 4, hgt + 2); c = st.w // 2
    D_, L_ = hx(dark), hx(lit); HI = mix(L_, hx('#ffffff'), .18); SH = mix(D_, hx('#000000'), .35)
    if burnt: D_, L_, HI, SH = hx('#120d0c'), hx('#1e1714'), hx('#2a201b'), hx('#080606')
    for i in range(hgt):
        tier, j = i // 3, i % 3
        w = int(tier * .9 + j * .8 + (1 if i == hgt - 1 else 0))
        for dx in range(-w, w + 1):
            if burnt and (i + dx) % 3 == 0 and abs(dx) == w and w > 0: continue
            col = L_ if dx < 0 else D_
            if dx <= -w + 1 and dx < 0 and j < 2: col = HI
            if j == 2 and abs(dx) >= w - 1: col = SH if dx > 0 else D_          # shadow under each bough
            if snow and (j == 0 or (j == 1 and dx <= -w + 1)) and dx <= 0: col = hx('#e2eaf2') if dx < 0 else hx('#b8c6d4')
            if snow and j == 0 and 0 < dx < w: col = hx('#9aaabb')
            st.p(c + dx, i, col)
    st.p(c, hgt, '#2a1d17'); st.p(c, hgt + 1, '#1e140f'); return st

def oak(r, dark='#1e2e1a', mid='#2f4526', lit='#4a6632', hi='#6a8a40'):
    """round broadleaf tree: shaded canopy with a lit upper-left crown"""
    st = Stamp(r * 2 + 3, r * 2 + 4); cx, cy = r + 1, r + 1
    for y in range(st.h):
        for x in range(st.w):
            dxn, dyn = (x - cx) / r, (y - cy) / (r * .92)
            d = dxn * dxn + dyn * dyn + (((x * 7 + y * 3) % 5) - 2) * .05
            if d <= 1:
                l = -dxn * .6 - dyn * .7 + (.3 if ((x + y * 2) % 4 == 0) else 0)
                st.p(x, y, hi if l > .75 else lit if l > .2 else mid if l > -.45 else dark)
    for j in range(3): st.p(cx, cy + r + j - 1, '#2a1d17')
    return st

def dead_tree(hgt, col='#1a1412', lit='#2e2420'):
    st = Stamp(9, hgt + 1); c = 4
    for j in range(hgt): st.p(c, hgt - j, lit if j % 3 else col)
    for (by, dx, L) in ((hgt // 2, -1, 3), (hgt // 3, 1, 3), (hgt * 2 // 3, 1, 2), (hgt * 3 // 4, -1, 2)):
        for k in range(L): st.p(c + dx * (k + 1), hgt - by - k // 2 - 1, col)
    return st

def bush(r, col='#1e2e1e', lit='#34482c'):
    st = Stamp(r * 2 + 1, r + 2)
    for j in range(r + 1):
        for i in range(-r, r + 1):
            if (i / r) ** 2 + ((j - r) / (r + .5)) ** 2 <= 1: st.p(r + i, j + 1, lit if i < 0 and j < r * .6 else col)
    return st

def house(w, hh, wall=('#6a5646', '#463830'), roof=('#6a3a2a', '#3e2219'), lit=True, burnt=False, fire=False, chimney=False):
    rh = (w + 3) // 2
    st = Stamp(w + 2, hh + rh + 3)
    base = st.h - 1
    for j in range(hh):
        for i in range(w):
            col = wall[0] if i < w // 2 else wall[1]
            if burnt and (i * 3 + j * 5) % 7 == 0: col = '#120c0a'
            st.p(1 + i, base - j, col)
    for j in range(rh + 1):
        x0, x1 = j, w + 1 - j
        for i in range(x0, x1 + 1):
            if burnt and (i * 5 + j) % 4 == 0: continue
            st.p(i, base - hh - j, roof[0] if i <= (w + 1) // 2 else roof[1])
    if chimney: st.p(w - 1, base - hh - rh + 1, '#2a2220'); st.p(w - 1, base - hh - rh, '#2a2220')
    if lit:
        st.p(1 + w // 2, base - hh // 2, '#ffc46a', 1.0)
        if w >= 7: st.p(2, base - hh // 2, '#ffb050', .8)
    if fire:
        for k in range(4):
            fx = 1 + (k * 3 + w // 3) % max(1, w)
            for j in range(2 + k % 2):
                st.p(fx, base - hh - rh // 2 - j, ['#ffe09a', '#ffa040', '#e2601a'][min(j, 2)], 1.2)
    return st

def tent(col=('#6a3a36', '#3e2220'), w=7):
    st = Stamp(w + 2, w // 2 + 3); base = st.h - 1
    for j in range(w // 2 + 2):
        for i in range(j, w + 1 - j):
            st.p(1 + i - 1 + 1, base - j, col[0] if i < (w + 1) // 2 else col[1])
    st.p(1 + w // 2, base, '#0a0607'); st.p(1 + w // 2, base - 1, '#0a0607')
    return st

def tower(w, hh, stone=('#8a8f9a', '#4c515c'), cap=None, fire=None, win='#ffcf7a', crenel=True):
    st = Stamp(w + 2, hh + 6); base = st.h - 1
    for j in range(hh):
        for i in range(w):
            col = stone[0] if i < w // 2 else stone[1]
            if j % 3 == 0 and (i + j // 3) % 3 == 0: col = mix(hx(col), hx('#000000'), .25)
            st.p(1 + i, base - j, col)
    if crenel:
        for i in range(0, w, 2): st.p(1 + i, base - hh, stone[0])
    if cap:
        for j in range(4):
            for i in range(j, w + 2 - j): st.p(i, base - hh - 1 - j, cap[0] if i <= w // 2 else cap[1])
    if win:
        for k in range(max(1, hh // 7)): st.p(1 + w // 2, base - 3 - k * 6, win, 1.0)
    if fire:
        for j in range(4):
            for i in range(-1 + j // 2, 2 - j // 2):
                st.p(1 + w // 2 + i, base - hh - 1 - j, ['#fff0c0', '#ffc050', '#ff8a2a', '#e05a1a'][j], 1.4)
    return st

def grave(cross=False):
    st = Stamp(3, 4)
    if cross: st.p(1, 0, '#8a9296'); st.p(0, 1, '#8a9296'); st.p(1, 1, '#8a9296'); st.p(2, 1, '#5a6266'); st.p(1, 2, '#5a6266'); st.p(1, 3, '#3a4246')
    else: st.p(1, 1, '#8a9296'); st.p(0, 2, '#8a9296'); st.p(1, 2, '#6a7276'); st.p(2, 2, '#4a5256'); st.p(1, 3, '#3a4246'); st.p(0, 3, '#5a6266')
    return st

def lamp(col='#ffd27a'):
    st = Stamp(1, 4); st.p(0, 1, '#2a2420'); st.p(0, 2, '#2a2420'); st.p(0, 3, '#2a2420'); st.p(0, 0, col, 1.3); return st

def stilt_hut():
    st = house(6, 3, wall=('#4a4030', '#2e2820'), roof=('#5a5a36', '#363620'), lit=True)
    s2 = Stamp(st.w, st.h + 3); s2.c[:st.h] = st.c; s2.a[:st.h] = st.a; s2.e[:st.h] = st.e
    for x in (1, st.w - 2):
        for j in range(3): s2.p(x, st.h + j, '#1e1810')
    return s2

def cannon():
    st = Stamp(7, 4)
    for i in range(5): st.p(1 + i, 1, '#3a3c40' if i < 4 else '#121314')
    st.p(2, 0, '#5a5e64'); st.p(3, 0, '#5a5e64')
    st.p(1, 2, '#3a2a1e'); st.p(2, 3, '#2a1e16'); st.p(4, 2, '#3a2a1e'); st.p(4, 3, '#2a1e16')
    return st

def palisade(w):
    st = Stamp(w, 4)
    for i in range(w):
        st.p(i, 3, '#3a2a20'); st.p(i, 2, '#4e3a2a')
        if i % 2 == 0: st.p(i, 1, '#6a4e36'); st.p(i, 0, '#8a6a4a')
    return st

def crate_stack():
    st = Stamp(5, 4); st.rect(0, 1, 5, 4, '#5a4230'); st.rect(1, 0, 4, 1, '#7a5a3e'); st.p(2, 2, '#3a2a1e'); return st

def banner(col='#b0303a'):
    st = Stamp(4, 8)
    for j in range(8): st.p(0, j, '#2a2420')
    for j in range(4):
        for i in range(1, 4 - (j == 3)): st.p(i, j + 1, col)
    return st

# ---------------------------------------------------------------- landmarks (bigger, hand placed)
def big_building(w, hh, wall, roof, wins, wincol='#ffcf7a', spires=(), rose=None, door=True):
    rh = w // 3 + 2
    sh = max([s[2] for s in spires] + [0])
    st = Stamp(w + 2, hh + rh + sh + 4); base = st.h - 1
    for j in range(hh):
        for i in range(w):
            col = wall[0] if i < w * .45 else wall[1]
            if j % 4 == 0: col = mix(hx(col), hx('#000000'), .18)
            st.p(1 + i, base - j, col)
    for j in range(rh):
        for i in range(j, w + 2 - j): st.p(i, base - hh - j, roof[0] if i <= w // 2 else roof[1])
    for (sx, sw, sh2) in spires:
        for j in range(sh2):
            ww = max(0, int(sw * (1 - j / sh2) / 2 + .5))
            for i in range(-ww, ww + 1): st.p(1 + sx + i, base - hh - j, wall[0] if i <= 0 else wall[1])
        st.p(1 + sx, base - hh - sh2, '#e8d090', .6)
    for (wx, wy) in wins: st.p(1 + wx, base - wy, wincol, 1.0)
    if rose:
        rx, ry, rr, rc = rose
        for j in range(-rr, rr + 1):
            for i in range(-rr, rr + 1):
                if i * i + j * j <= rr * rr + 1:
                    cc = rc[(abs(i) + abs(j)) % len(rc)]
                    st.p(1 + rx + i, base - ry + j, cc, 1.1)
    if door:
        for j in range(3): st.p(1 + w // 2, base - j, '#0c0808'); st.p(w // 2, base - j, '#0c0808')
    return st

def city_wall(d, col=('#7a7a88', '#4a4a58'), gate_col='#ffb050', towers=True, hgt=8, crimson=False):
    """a wall across the whole map at distance d, gate on the road"""
    gx = road_x(d)
    for x in range(W):
        yb = int(H - 1 - d - 1.5 * math.sin(x / 11))
        gate = abs(x - gx) < 5
        hh = 3 if gate else hgt
        for j in range(hh):
            c = mix(hx(col[1]), hx(col[0]), .35 + .5 * (j / hh) + (n_fine[min(H - 1, yb), x] - .5) * .3)
            if j % 3 == 0 or (x + (j // 3) * 3) % 6 == 0: c = c * .72
            if gate and j < 3: c = hx('#141010')
            rgb[yb - j, x] = c; occ[yb - j, x] = True
        if not gate:
            if x % 3 < 2: rgb[yb - hh, x] = hx(col[0]); occ[yb - hh, x] = True
            for k in range(1, 4): rgb[min(H - 1, yb + k), x] *= .6 + k * .1    # shadow at its foot
    for k in (-1, 1):
        sx = int(gx + k * 7); by = int(H - 1 - d)
        place(tower(5, hgt + 6, stone=col, fire=True if not crimson else None, win=gate_col), sx, by + 1, key=1)
    if towers:
        for tx in (14, W - 14, 50, W - 50):
            if abs(tx - gx) > 18: place(tower(5, hgt + 4, stone=col, win=gate_col), tx, int(H - 1 - d + 1), key=1)
    LIGHTS.append((gx, H - 1 - d - 4, 22, hx(gate_col), .8)); FLICK.append((gx, H - 1 - d - 4, 10, gate_col))

# helpers to scatter within a band
def scatter(name, n, fn, minroad=8, r=3, d_lo=None, d_hi=None, xs=(4, W - 4), test=None):
    a, b = BI[name]
    a = d_lo if d_lo is not None else a + 10; b = d_hi if d_hi is not None else b - 10
    tries = 0; k = 0
    while k < n and tries < n * 30:
        tries += 1
        d = rng.uniform(a, b); x = rng.uniform(*xs); y = H - 1 - d
        if abs(x - road_x(d)) < minroad or not free(int(x), int(y), r): continue
        if test and not test(x, y, d): continue
        CUR[:] = [int(x), int(y)]; fn(int(x), int(y), d); k += 1

def light(x, y, r, col, k=1.0, flick=True):
    LIGHTS.append((x, y, r, hx(col), k))
    if flick: FLICK.append((x, y, max(4, r // 3), col))

NODES = {}
def nodes_for(rid, a, b):
    NODES[rid] = [{'w': 1, 'd': a + 22}, {'w': 15, 'd': (a + b) / 2}, {'w': 30, 'd': b - 34}]
    entrance(rid, a)
    return [(int(road_x(n['d'])), int(H - 1 - n['d'])) for n in NODES[rid]]
LMK = {}      # road node (x, y) -> its landmark's centre, for the map pins
LABEL = {}    # region -> where its name plaque sits (the settlement or the entrance)
def beside(x, y, off=20):
    side = 1 if x < W / 2 else -1
    LMK[(x, y)] = (int(x + side * off), y - 7)
    return int(x + side * off), y
def entrance(rid, a):
    d = a + 46; x = road_x(d); side = -1 if x > W / 2 else 1
    LABEL.setdefault(rid, (x + side * 44, H - 1 - d))

# ================================================================ HOME: your crypt among graves
cx, cy = int(road_x(30)), H - 1 - 30
crypt = big_building(21, 8, ('#3a4a44', '#1e2a26'), ('#26322e', '#141c1a'), [(10, 4)], wincol='#6effcd', door=True)
place(crypt, cx, cy + 6, key=2); claim(cx, cy, 14, 22)
light(cx, cy + 3, 34, '#2be0a6', 1.2); EM[cy + 2:cy + 5, cx - 1:cx + 2] += hx('#2be0a6') * .9
for k in range(40):
    gx_ = int(rng.uniform(6, W - 6)); gy_ = int(H - 1 - rng.uniform(6, 84))
    if free(gx_, gy_, 2) and abs(gx_ - road_x(H - 1 - gy_)) > 7: place(grave(rng.random() < .3), gx_, gy_); claim(gx_, gy_, 2, 3)
for k in range(10): scatter('home', 1, lambda x, y, d: place(dead_tree(int(rng.integers(8, 14))), x, y), d_lo=10, d_hi=88)
for (lx, ld) in ((cx - 16, 18), (cx + 16, 18)):
    place(lamp('#6effcd'), lx, H - 1 - ld); light(lx, H - 1 - ld - 3, 14, '#2be0a6', .7)

# ================================================================ I. FROSTGRAVE PASS
a, b = BI['frost']; (g1, m1, b1) = nodes_for('frost', a, b)
x, y = beside(*b1, 20); place(tower(8, 26, stone=('#a8b2c0', '#5a6474'), cap=('#3a4454', '#222a36'), fire=True), x, y, key=2); claim(x, y, 7, 34)
light(x, y - 28, 26, '#ffb050', 1.0)
x, y = beside(*m1, 18); place(house(9, 5, wall=('#7a6a5a', '#4e4236'), roof=('#dfe8f0', '#9aa6b4'), chimney=True), x, y, key=2); claim(x, y, 7, 12)
light(x, y - 3, 18, '#ffb050', .8)
scatter('frost', 260, lambda x, y, d: (place(pine(int(rng.integers(6, 13)), snow=True, dark='#16241f', lit='#2b4038')), claim(x, y, 2, 4)), minroad=7, r=2)
scatter('frost', 30, lambda x, y, d: (place(grave(rng.random() < .4)), claim(x, y, 2, 3)), minroad=6, r=2)
for d in range(a + 40, b - 20, 46):     # torches marking the road through the snow
    x_ = int(road_x(d) + (6 if (d // 46) % 2 else -6)); y_ = H - 1 - d
    place(lamp('#ffb050'), x_, y_); light(x_, y_ - 3, 12, '#ff9a3c', .55)

# ================================================================ II. ASHEN HAMLET
a, b = BI['ash']; (g2, m2, b2) = nodes_for('ash', a, b)
x, y = beside(*m2, 22)   # Mother Mire's bog: a green pool and drowned trees
bog = (((xx - x) / 13) ** 2 + ((yy - y) / 7) ** 2 + (n_fine - .5) * .6) < 1
rgb[bog] = mix(hx('#14200f'), hx('#3a5a22'), n_fine[bog][..., None]); EM[bog] += hx('#3aff6a') * .06 * n_fine[bog][..., None]
occ[bog] = True; light(x, y, 22, '#8aff6a', .6)
for k in range(5): place(dead_tree(int(rng.integers(7, 11)), '#14180f', '#24301a'), x + int(rng.integers(-10, 11)), y + int(rng.integers(-3, 4)))
x, y = beside(*b2, 21)   # the lantern chapel
chapel = big_building(12, 9, ('#8a7a6a', '#54483e'), ('#5a2e22', '#361a14'), [(3, 4), (8, 4)], spires=[(9, 4, 12)])
place(chapel, x, y, key=2); claim(x, y, 9, 30); light(x + 3, y - 24, 22, '#ffd27a', 1.0); light(x, y - 4, 20, '#ffb050', .8)
def ash_house(x, y, d):
    burning = rng.random() < .45
    place(house(int(rng.integers(6, 10)), int(rng.integers(4, 6)), burnt=True, lit=rng.random() < .7, fire=burning,
                wall=('#5e4a3c', '#3a2c24'), roof=('#4a3024', '#2e1e18')), x, y); claim(x, y, 6, 10)
    if burning: light(x, y - 8, 22, '#ff7a2a', 1.0)
# the hamlet itself: a cluster of homes by the road where the region begins, then a few farmsteads
vd = a + 78; vside = -1 if road_x(vd) > W / 2 else 1; vx, vy = road_x(vd) + vside * 30, H - 1 - vd
LABEL['ash'] = (vx + vside * 10, vy + 32)
k = 0
for t_ in range(400):
    if k >= 18: break
    ang = rng.uniform(0, 6.283); rr = math.sqrt(rng.random())
    hx_, hy_ = vx + math.cos(ang) * 30 * rr, vy + math.sin(ang) * 26 * rr
    if abs(hx_ - road_x(H - 1 - hy_)) < 9 or not free(int(hx_), int(hy_), 5) or not (6 < hx_ < W - 6): continue
    CUR[:] = [int(hx_), int(hy_)]; ash_house(int(hx_), int(hy_), 0); k += 1
place(tower(3, 9, stone=('#6a5646', '#3e3026'), cap=('#4a2a1e', '#2a1810'), win='#ffc46a'), int(vx), int(vy) + 2, key=1)   # the hamlet's bell tower
scatter('ash', 7, ash_house, minroad=10, r=6)
scatter('ash', 70, lambda x, y, d: place(pine(int(rng.integers(5, 9)), burnt=True)), minroad=7, r=2)
scatter('ash', 40, lambda x, y, d: place(palisade(int(rng.integers(4, 8)))), minroad=9, r=4, test=lambda x, y, d: rng.random() < .5)

# ================================================================ III. GREYWALL BARRICADES
a, b = BI['eclipse']; (g3, m3, b3) = nodes_for('eclipse', a, b)
city_wall(WALL_D, col=('#7a6a6e', '#463a3e'), gate_col='#ff6a4a', hgt=10, crimson=True)
x, y = beside(*b3, 22)
keep = big_building(14, 12, ('#6e5e62', '#3e3236'), ('#3a2226', '#22141a'), [(3, 6), (10, 6), (7, 9)], wincol='#ff8a5a',
                    spires=[(2, 5, 9), (12, 5, 9)], door=True)
place(keep, x, y, key=2); claim(x, y, 10, 34); light(x, y - 8, 26, '#ff6a4a', 1.0)
x, y = beside(*m3, 18); place(tower(6, 16, stone=('#8a7a7e', '#4e4246'), win='#ff8a5a'), x, y, key=2); claim(x, y, 5, 22); light(x, y - 10, 16, '#ff6a4a', .7)
scatter('eclipse', 40, lambda x, y, d: (place(palisade(int(rng.integers(5, 9)))), claim(x, y, 5, 4)), minroad=8, r=4, d_hi=WALL_D - 22)
scatter('eclipse', 18, lambda x, y, d: (place(tent()), claim(x, y, 5, 6)), minroad=10, r=5, d_hi=WALL_D - 22)
scatter('eclipse', 10, lambda x, y, d: (place(banner('#a02a32')), claim(x, y, 2, 8)), minroad=8, r=3, d_hi=WALL_D - 22)
def campfire(x, y, d, col='#ff8a3c'):
    for (i, j, c) in ((0, 0, '#ffe09a'), (-1, 0, '#ff9a3c'), (1, 0, '#ff9a3c'), (0, -1, '#ffb050')):
        rgb[y + j, x + i] = hx(c); EM[y + j, x + i] += hx(c) * 1.1
    occ[y - 2:y + 2, x - 2:x + 3] = True; light(x, y, 18, col, .9)
scatter('eclipse', 10, campfire, minroad=9, r=3, d_hi=WALL_D - 22)
scatter('eclipse', 60, lambda x, y, d: place(dead_tree(int(rng.integers(6, 11)), '#1a1012', '#2e1e22')), minroad=7, r=2)
scatter('eclipse', 20, lambda x, y, d: place(pine(int(rng.integers(5, 9)), burnt=True)), minroad=7, r=2, d_lo=WALL_D + 2, d_hi=b - 4)

# ================================================================ IV. BLACKFEN MARSH
a, b = BI['marsh']; (g4, m4, b4) = nodes_for('marsh', a, b)
x, y = beside(*m4, 22)
hospice = big_building(13, 7, ('#6a6a56', '#3e3e30'), ('#3a4a2e', '#22301c'), [(3, 3), (6, 3), (9, 3)], wincol='#c8ff8a')
place(hospice, x, y, key=2); claim(x, y, 9, 20); light(x, y - 4, 22, '#9aff6a', .8)
x, y = beside(*b4, 21)   # the sunken shrine: half drowned, glowing
shrine_w = (((xx - x) / 15) ** 2 + ((yy - y + 2) / 8) ** 2) < 1
rgb[shrine_w] = mix(hx('#0b1714'), hx('#1d332a'), n_fine[shrine_w][..., None]); water |= shrine_w
shrine = big_building(10, 8, ('#5a6a5e', '#34403a'), ('#2a3a32', '#16221c'), [(5, 5)], wincol='#6effcd', spires=[(5, 3, 8)], door=False)
place(shrine, x, y, key=2); claim(x, y, 8, 26); light(x, y - 8, 26, '#2be0a6', 1.1)
def drowned(x, y, d):
    place(dead_tree(int(rng.integers(7, 13)), '#0e1410', '#1e2a1e'), x, y)
    for i in (-2, -1, 1, 2):
        if 0 <= x + i < W: rgb[y + 1, x + i] = mix(rgb[y + 1, x + i], hx('#3a5a4a'), .5)
scatter('marsh', 50, drowned, minroad=7, r=2, test=lambda x, y, d: water[int(y), int(x)] or rng.random() < .3)
scatter('marsh', 9, lambda x, y, d: (place(stilt_hut()), claim(x, y, 5, 12), light(x, y - 6, 14, '#c8ff8a', .6)), minroad=10, r=5)
scatter('marsh', 60, lambda x, y, d: place(bush(int(rng.integers(2, 4)), '#16221a', '#2a3a26')), minroad=6, r=2)
for k in range(46):  # will-o-wisps baked as faint green motes (the game adds moving fireflies)
    d = rng.uniform(a + 10, b - 10); x_ = int(rng.uniform(4, W - 4)); y_ = int(H - 1 - d)
    EM[y_, x_] += hx('#9aff8a') * .9; rgb[y_, x_] = hx('#c8ffb0')

# ================================================================ V. SUNSPIRE WATCH
a, b = BI['sunspire']; (g5, m5, b5) = nodes_for('sunspire', a, b)
x, y = beside(*b5, 20)
spire = tower(7, 40, stone=('#f0d8a8', '#a8845a'), cap=('#c84a32', '#7a2a1e'), fire=True, win='#fff0c0')
place(spire, x, y, key=2); claim(x, y, 6, 48); light(x, y - 44, 34, '#ffd27a', 1.3)
x, y = beside(*m5, 20); place(tower(6, 18, stone=('#e8cc98', '#a07a50'), fire=True), x, y, key=2); claim(x, y, 5, 26); light(x, y - 22, 22, '#ffb050', 1.0)
for d in range(a + 40, b - 50, 58):    # the beacon chain along the cliffs
    side = -1 if (d // 58) % 2 else 1
    x_ = int(road_x(d) + side * 15); y_ = H - 1 - d
    if free(x_, y_, 4): place(tower(4, 10, stone=('#e0c490', '#9a764e'), fire=True, crenel=False), x_, y_); claim(x_, y_, 4, 16); light(x_, y_ - 13, 18, '#ffb050', .9)
scatter('sunspire', 40, lambda x, y, d: place(pine(int(rng.integers(7, 12)), dark='#22301a', lit='#3e5224')), minroad=7, r=2)
scatter('sunspire', 26, lambda x, y, d: place(oak(int(rng.integers(3, 5)), '#2a2a14', '#46461c', '#6a6a28', '#8e8a3a')), minroad=7, r=4)
scatter('sunspire', 30, lambda x, y, d: place(bush(2, '#3a4a20', '#5a6e2a')), minroad=6, r=2)

# ================================================================ VI. IRON MARCH
a, b = BI['iron']; (g6, m6, b6) = nodes_for('iron', a, b)
x, y = beside(*m6, 22)
foundry = big_building(15, 8, ('#4a4442', '#2a2624'), ('#2a2a2c', '#18181a'), [(3, 3), (7, 3), (11, 3)], wincol='#ff8a3c',
                       spires=[(3, 2, 10), (11, 2, 12)])
place(foundry, x, y, key=2); claim(x, y, 10, 30); light(x, y - 4, 28, '#ff7a2a', 1.2)
for sx in (x - 5, x + 3):
    EM[y - 25:y - 20, sx:sx + 2] += hx('#ff7a2a') * .5
x, y = beside(*b6, 20)
for k in range(6): place(cannon(), x + (k % 3) * 8 - 8, y - (k // 3) * 6); claim(x + (k % 3) * 8 - 8, y - (k // 3) * 6, 4, 4)
place(banner('#c8a040'), x + 12, y - 4); place(crate_stack(), x - 14, y - 2)
light(x, y - 4, 20, '#ff9a3c', .7)
def war_tent(x, y, d):
    place(tent(('#6a6050', '#3e3830'), int(rng.choice([7, 9]))), x, y); claim(x, y, 5, 6)
scatter('iron', 34, war_tent, minroad=10, r=5)
def forge(x, y, d):
    place(house(7, 4, wall=('#4a4442', '#2a2624'), roof=('#2e2c2c', '#1a1818'), lit=True, chimney=True), x, y); claim(x, y, 6, 10)
    light(x, y - 3, 18, '#ff7a2a', .9)
scatter('iron', 10, forge, minroad=10, r=6)
scatter('iron', 16, campfire, minroad=9, r=3)
scatter('iron', 14, lambda x, y, d: (place(crate_stack()), claim(x, y, 3, 4)), minroad=7, r=3)
scatter('iron', 30, lambda x, y, d: place(dead_tree(int(rng.integers(5, 9)), '#141212', '#262222')), minroad=7, r=2)

# ================================================================ VII. CATHEDRAL OF DAWN
a, b = BI['cathedral']; (g7, m7, b7) = nodes_for('cathedral', a, b)
x, y = beside(*b7, 24)
cath = big_building(32, 16, ('#bab09a', '#6e6452'), ('#5a6a8a', '#363e56'), [(4, 6), (8, 6), (24, 6), (28, 6), (4, 11), (28, 11)], wincol='#ffe0a0',
                    spires=[(3, 5, 28), (29, 5, 28), (16, 7, 18)], rose=(16, 9, 3, ['#ff6a8a', '#6ab0ff', '#ffd27a', '#b07aff']))
place(cath, x, y, key=2); claim(x, y, 15, 52); light(x, y - 6, 30, '#ffd27a', .8)
x, y = beside(*m7, 20)
cloister = big_building(14, 6, ('#d8ccb0', '#8e8068'), ('#4a5a78', '#2e3650'), [(3, 3), (7, 3), (11, 3)], wincol='#ffe0a0')
place(cloister, x, y, key=2); claim(x, y, 10, 20); light(x, y - 3, 20, '#ffd27a', .9)
for d in range(a + 16, b - 10, 14):   # candle-lit pilgrim road
    for side in (-5, 5):
        x_ = int(road_x(d) + side); y_ = H - 1 - d
        if free(x_, y_, 1): place(lamp('#ffe0a0'), x_, y_, shadow=False); light(x_, y_ - 3, 10, '#ffd27a', .45, flick=(d // 14) % 2 == 0)
scatter('cathedral', 60, lambda x, y, d: place(bush(int(rng.integers(2, 4)), '#2e3a20', '#4c5e30')), minroad=8, r=3)
scatter('cathedral', 46, lambda x, y, d: place(oak(int(rng.integers(3, 6)))), minroad=8, r=4)
scatter('cathedral', 16, lambda x, y, d: (place(house(int(rng.integers(6, 8)), 4, wall=('#c8bca0', '#8a7e66'), roof=('#4a5a78', '#2e3650'))), claim(x, y, 6, 10)), minroad=10, r=6)

# ================================================================ VIII. AURELGARD, THE CROWN CITY (three stages)
cap_nodes = {k: nodes_for(k, *v) for k, v in CAP.items()}
city_wall(CITYWALL_D, col=('#8a90a2', '#4a5064'), gate_col='#ffcf7a', hgt=12)
city_wall(2382, col=('#8a90a2', '#4a5064'), gate_col='#ffcf7a', hgt=9, towers=False)    # the inner wall
# lower city: dense rooftops in lanes, lanterns
def townhouse(x, y, d):
    rc_ = [('#6a3a3a', '#3e2222'), ('#3a4a6a', '#222c40'), ('#5a4a3a', '#36281e'), ('#4a3a5a', '#2a2036')][int(rng.integers(0, 4))]
    place(house(int(rng.integers(5, 9)), int(rng.integers(4, 7)), wall=('#9a96a0', '#5a5868'), roof=rc_, lit=rng.random() < .75), x, y); claim(x, y, 5, 10)
scatter('capital', 120, townhouse, minroad=8, r=4, d_lo=CITYWALL_D + 8, d_hi=2372)
for d in range(CITYWALL_D + 12, 2372, 18):
    for side in (-6, 6):
        x_ = int(road_x(d) + side); y_ = H - 1 - d
        if free(x_, y_, 1): place(lamp('#ffcf7a'), x_, y_, shadow=False); light(x_, y_ - 3, 12, '#ffb050', .5, flick=False)
# the palace on its hill, framed against the sky
px_, py_ = int(road_x(PALACE_D)), H - 1 - PALACE_D
palace = big_building(52, 20, ('#7a8098', '#3a4056'), ('#2a3460', '#161c3a'), [(6, 7), (12, 7), (18, 7), (32, 7), (38, 7), (44, 7), (26, 13), (9, 13), (42, 13), (22, 4), (30, 4)],
                      wincol='#ffd890', spires=[(4, 7, 34), (48, 7, 34), (26, 11, 48), (15, 5, 24), (37, 5, 24)])
place(palace, px_, py_ + 14, key=3); claim(px_, py_, 26, 80)
light(px_, py_ - 6, 44, '#ffcf7a', .8)
scatter('capital', 30, lambda x, y, d: place(pine(int(rng.integers(8, 13)), dark='#121a24', lit='#1e2a38')), minroad=10, r=2, d_lo=2392, d_hi=2500)
for k in range(6): place(banner('#c8a040'), int(road_x(2392 + k * 16) + (8 if k % 2 else -8)), int(H - 1 - 2392 - k * 16))
draw_props()

# ================================================================ THE SKY above Aurelgard
sky_m = D >= HORIZON + (np.sin(xx / 13) * 3 + (n_mid - .5) * 10)
t = np.clip((D - HORIZON) / (H - HORIZON), 0, 1)
skyc = mix(hx('#3a3a5a'), hx('#080a14'), (t ** .6)[..., None])
skyc = np.floor(skyc / 5 + B[..., None] * .9) * 5
# distant mountains on the horizon
mtn = (D < HORIZON + 30 + 24 * value_noise(H, W, 3, seed=21) * (1 - np.abs(xx - W / 2) / W)) & (D >= HORIZON - 4)
skyc[mtn] = mix(hx('#141828'), hx('#262c44'), np.clip((D[mtn] - HORIZON) / 50, 0, 1)[..., None])
rgb[sky_m & ~PROPM] = skyc[sky_m & ~PROPM]
st_rng = np.random.default_rng(5)
for k in range(120):
    sx, sy = int(st_rng.integers(0, W)), int(st_rng.integers(0, H - HORIZON - 40))
    if not PROPM[sy, sx] and sky_m[sy, sx]:
        bri = st_rng.random(); rgb[sy, sx] = mix(rgb[sy, sx], hx('#dfe8ff'), .4 + bri * .6)
        if bri > .85: EM[sy, sx] += hx('#bfd0ff') * .8
# the moon behind the palace
mx_, my_, mr = W * .72, 34, 11
md = np.sqrt((xx - mx_) ** 2 + (yy - my_) ** 2)
mm = (md < mr) & ~PROPM
rgb[mm] = mix(hx('#a8b0c8'), hx('#f4f0e0'), np.clip(1 - md[mm] / mr + (n_fine[mm] - .5) * .5, 0, 1)[..., None])
EM += (np.clip(1 - md / 40, 0, 1) ** 2)[..., None] * hx('#6070a0') * .35
LIGHTS.append((mx_, my_ + 60, 120, hx('#8090c0'), .35))

# ================================================================ LIGHT, ATMOSPHERE, GRADE
AMB = {'home': (.58, .7, .7), 'frost': (.78, .86, 1.04), 'ash': (.8, .64, .56), 'eclipse': (.84, .58, .6), 'marsh': (.62, .8, .68),
       'sunspire': (1.12, 1.0, .86), 'iron': (.85, .74, .68), 'cathedral': (1.02, .96, .84), 'capital': (.6, .66, .9), 'sky': (1, 1, 1)}
amb = sum(WT[k][..., None] * np.array(AMB[k], np.float32) for k in WT)
lm = amb.copy()
for (lx, ly, r, col, k) in LIGHTS:
    x0, x1, y0, y1 = int(max(0, lx - r)), int(min(W, lx + r + 1)), int(max(0, ly - r)), int(min(H, ly + r + 1))
    if x1 <= x0 or y1 <= y0: continue
    dd = np.sqrt((xx[y0:y1, x0:x1] - lx) ** 2 + (yy[y0:y1, x0:x1] - ly) ** 2) / r
    f = np.clip(1 - dd, 0, 1) ** 1.7
    lm[y0:y1, x0:x1] += f[..., None] * col / 255 * k * .9
lm = np.floor(lm * 16 + (B[..., None] - .5) * .9) / 16            # banded light, the pixel-art way
img = rgb * lm
# water mirrors the light
refl = blur_f(EM, 2) * 1.2 + (lm - amb).clip(0) * 60
img = np.where(water[..., None], img + refl * .5, img)

# fog: border mists, marsh fog, forge smoke, the haze over the city
def fog(dc, hh, col, alpha, seed, scale=4):
    nn = value_noise(H, W, scale, seed=seed, octaves=4)
    band = np.exp(-((D - dc) / hh) ** 2)
    return np.clip(band * (nn * 1.5 - .3), 0, 1)[..., None] * alpha, hx(col)
fogs = [fog(BI['frost'][1], 22, '#c8d2de', .55, 31), fog(BI['ash'][1], 20, '#5a4a40', .5, 32), fog(BI['eclipse'][1] + 20, 20, '#5a3a40', .45, 33),
        fog(1100, 120, '#5a8a6a', .38, 34, 6), fog(BI['marsh'][1], 22, '#7a9a7a', .5, 35), fog(BI['sunspire'][1], 22, '#f0d8b0', .45, 36),
        fog(1690, 130, '#2a2626', .42, 37, 5), fog(BI['iron'][1], 22, '#4a4444', .5, 38), fog(BI['cathedral'][1], 20, '#d8d0c0', .4, 39),
        fog(2250, 90, '#2a3050', .25, 40, 6), fog(HORIZON + 6, 14, '#4a5070', .45, 41), fog(60, 50, '#2a4a44', .35, 42)]
for a_, c_ in fogs: img = img * (1 - a_) + c_ * a_

# god rays: dawn over the Sunspire, light pouring from the cathedral's sky
def rays(oy, ox, col, strength, spread, length, seed):
    from scene import god_rays
    r = god_rays(H, W, ox, oy, col, strength=strength, n=12, seed=seed, spread=spread, length=length)
    return r
img = img + rays(H - 1 - BI['sunspire'][1] - 10, W * .85, hx('#ffd8a0'), .35, .7, .12, 3) * WT['sunspire'][..., None]
img = img + rays(H - 1 - BI['cathedral'][1] - 10, W * .3, hx('#fff0c8'), .25, .6, .1, 4) * WT['cathedral'][..., None]

# bloom from every emissive pixel
img = img + EM * .7 + blur_f(EM, 2) * .9 + blur_f(EM, 7) * .7

# per-region grade, then a soft edge vignette (sides only: the map scrolls)
gk = {'frost': dict(sat=.9, gain=(.97, 1, 1.04)), 'ash': dict(sat=.85, gain=(1.05, .97, .9)), 'eclipse': dict(sat=.85, gain=(1.05, .93, .95)),
      'marsh': dict(sat=.9, gain=(.94, 1.04, .96)), 'sunspire': dict(sat=1.05, gain=(1.06, 1.0, .9)), 'iron': dict(sat=.8, gain=(1.02, .97, .94)),
      'cathedral': dict(sat=.98, gain=(1.04, 1.02, .94)), 'capital': dict(sat=.92, gain=(.96, .98, 1.06)), 'home': dict(sat=.9), 'sky': dict(sat=.95)}
out = np.zeros_like(img)
for k, w in WT.items():
    if w.max() < 1e-3: continue
    out += grade(img, contrast=1.06, **gk[k]) * w[..., None]
side = 1 - .32 * np.clip((np.abs(xx - W / 2) / (W / 2) - .55) / .45, 0, 1) ** 1.6
out *= side[..., None]
out = np.floor(out / 5 + B[..., None] * .85) * 5
out = np.clip(out, 0, 255)

dst = os.path.join(ROOT, 'game', 'public', 'assets', 'worldmap.png')
to_img(out).save(dst)
if os.path.isdir(os.path.join(ROOT, 'shots')):
    to_img(up(out, 3)).save(os.path.join(ROOT, 'shots', 'worldmap-art-x3.png'))

# ---------------------------------------------------------------- data for the game
f4 = lambda v: round(float(v), 4)
def node_out(n):
    x, y = int(road_x(n['d'])), int(H - 1 - n['d']); o = {'w': n['w'], 'd': round(n['d']), 'x': f4(road_x(n['d']) / W), 'y': f4((H - 1 - n['d']) / H)}
    if (x, y) in LMK: o.update(lx=f4(LMK[(x, y)][0] / W), ly=f4(LMK[(x, y)][1] / H))
    return o
nodes = {rid: [node_out(n) for n in ns] for rid, ns in NODES.items()}
labels = {k: {'x': f4(v[0] / W), 'y': f4(v[1] / H)} for k, v in LABEL.items()}
road_s = [f4(road_x(d) / W) for d in range(0, H, 4)]
bands = {n: {'top': f4((H - 1 - b_) / H), 'bottom': f4((H - 1 - a_) / H)} for n, a_, b_ in BANDS if n not in ('home', 'sky')}
bands.update({k: {'top': f4((H - 1 - b_) / H), 'bottom': f4((H - 1 - a_) / H)} for k, (a_, b_) in CAP.items()})
FX = {'frost': 'snow', 'ash': 'embers', 'eclipse': 'ash', 'marsh': 'fireflies', 'sunspire': 'motes', 'iron': 'sparks', 'cathedral': 'dust',
      'capital': 'lanterns', 'home': 'souls'}
zones = [{'top': f4((H - 1 - b_) / H), 'bottom': f4((H - 1 - a_) / H), 'kind': FX[n]} for n, a_, b_ in BANDS if n in FX]
flick = [[f4(x / W), f4(y / H), f4(r / W), c] for (x, y, r, c) in FLICK]
crypt_xy = {'x': f4(cx / W), 'y': f4(cy / H)}
ts = ('// Generated by art/world_map.py: road nodes, region bands, and the live FX layer for worldmap.png.\n'
      '// All positions are fractions of the image (x from the left, y from the top).\n'
      f'export const WORLDMAP = {{ w: {W}, h: {H}, crypt: {json.dumps(crypt_xy)},\n'
      f'  nodes: {json.dumps(nodes)} as Record<string, {{ w: number; d: number; x: number; y: number; lx?: number; ly?: number }}[]>,\n'
      f'  labels: {json.dumps(labels)} as Record<string, {{ x: number; y: number }}>,\n'
      f'  /** the road: x (fraction) every 4 map pixels up from the bottom edge */\n  road: {json.dumps(road_s)},\n'
      f'  bands: {json.dumps(bands)} as Record<string, {{ top: number; bottom: number }}>,\n'
      f'  wallY: {f4((H - 1 - WALL_D) / H)}, horizonY: {f4((H - 1 - HORIZON) / H)},\n'
      f'  fx: {{ zones: {json.dumps(zones)} as {{ top: number; bottom: number; kind: string }}[],\n'
      f'    lights: {json.dumps(flick)} as [number, number, number, string][] }} }};\n')
open(os.path.join(ROOT, 'game', 'src', 'content', 'worldmap.ts'), 'w').write(ts)
print('worldmap', W, H, '->', dst, 'lights', len(FLICK))
