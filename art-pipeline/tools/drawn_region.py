"""The drawn far field for the regions without mountains (the Ashen Hamlet, Greywall): the sky and the far country
repainted with the game's original painters (art/scene.py), cut and shaped by the 3D passes, as drawn_backdrop.py does
for Frostgrave.
  sky       the old stepped gradient from the 3D sky's own top and bottom colours, a few stars, banded clouds in the
            region's colours; the sun, moon or eclipse painted flat at the 3D disc's pixel (an eclipse: a black disc in
            a thin bright ring; its soft corona is the game's live glow, written to moon.json)
  far field everything beyond NI3D_FAR_Y (world y): receding flat bands along the 3D depth contours, each with a row
            of the old round trees on its crest (the 3D crests carry the hedgerows and copses that plan them)
usage: NI3D_OLDART=<game art dir> [NI3D_FAR_Y=..] drawn_region.py <conv dir> <name> <outdir> <region: ash|bog|eclipse> [bands]"""
import sys, os, math, json
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from tools import hybrid as HY
OS, OC = HY.OS, HY.OC

REGION = {
    'ash': dict(stars=0, clouds=[(0.08, 0.30, 3, .42, 5), (0.22, 0.62, 4, .45, 6)], ring=None, glow='#ffb070',
                disc=('#ffd8a8', '#e09a68'), fog_k=1.0),
    'bog': dict(stars=25, star_col=(200, 214, 190), clouds=[(0.10, 0.40, 3, .45, 7)], ring=None, glow='#cfe0bc',
                disc=('#e4ecd0', '#a4b48e'), fog_k=1.0),
    'eclipse': dict(stars=60, star_col=(230, 200, 200), clouds=[(0.30, 0.75, 4, .5, 6)], ring=(255, 120, 110), glow='#ff5a48',
                    disc=None, fog_k=1.0),
}


def crest_trees(wd, base, col, seed=0, density=0.15, hmin=3, hmax=10):
    """the old painters' trees along a crest that varies per column: round-crowned trees and hedges in stretches
    (a slow noise switches stretches on and off), a few bare dead trees between (art/scene.py tree_line's shape)"""
    rng = np.random.default_rng(seed); col = np.asarray(col, np.float32)
    W, H = wd.w, wd.h
    on = np.convolve(rng.random(W + 40), np.ones(41) / 41, 'valid')[:W] > 0.5
    def put(x, y):
        if 0 <= x < W and 0 <= y < H: wd.rgb[y, x] = col; wd.lit[y, x] = .1; wd.a[y, x] = 1
    for x in range(W):
        b = int(base[x])
        if b >= H - 1: continue
        if on[x]:
            if rng.random() < density * 2.2:                 # hedge / crown: a lumpy blob of pixels
                h = rng.uniform(hmin * 0.5, hmax * 0.6); r = max(1.0, h * 0.55)
                for dy in range(int(h) + 1):
                    w = int(round(r * math.sqrt(max(0, 1 - ((dy - h / 2) / (h / 2 + .01)) ** 2)) + rng.uniform(-.4, .4)))
                    for dx in range(-w, w + 1): put(x + dx, b - dy)
        elif rng.random() < density * 0.25:                  # a lone bare tree
            h = int(rng.uniform(hmin, hmax))
            for i in range(h): put(x, b - i)
            for k in range(rng.integers(2, 5)):
                by = b - rng.integers(max(1, h // 3), max(2, h)); L = rng.integers(2, max(3, h // 3)); dx = rng.choice([-1, 1])
                for j in range(L): put(x + dx * j, by - j // 2)


def drawn_far(sc, out, bands=4, haze=(0.08, 0.42), fogc=None, seed=40):
    W, H = HY.W, HY.H
    far = sc.far; dep = sc.D['depth']; back = sc.sky | sc.moon | sc.far
    if far.sum() < 30: return
    q = np.quantile(dep[far], np.linspace(0, 1, bands + 1)[1:-1]); band = np.digitize(dep, q)
    band = HY.majority(band, far, 2, 2)
    fogc = np.asarray(fogc if fogc is not None else sc.sky_bot, np.float32)
    cols = []
    for b in range(bands):
        mb = far & (band == b)
        c = np.median(sc.img[mb], 0) if mb.sum() > 20 else np.median(sc.img[far], 0)
        k = haze[0] + (haze[1] - haze[0]) * b / max(1, bands - 1)
        cols.append(c * (1 - k) + fogc * k)
    rows = np.arange(H)[:, None]
    bottom = np.where(far.any(0), H - 1 - np.argmax(far[::-1], 0), -1)
    canvas = out.copy()
    for b in range(bands - 1, -1, -1):
        R = far & (band <= b)
        has = R.any(0)
        top = np.where(has, np.argmax(R, 0), H).astype(float)
        top = ndi.median_filter(top, 9, mode='nearest'); top = ndi.gaussian_filter1d(top, 1.2, mode='nearest')
        top = np.round(top).astype(int)
        fill = (rows >= top[None]) & (rows <= bottom[None]) & far
        canvas[fill] = cols[b]
        edge = fill & (rows == top[None])
        canvas[edge] = np.clip(cols[b] * 1.12 + 8, 0, 255)
        wd = OS.World(W, H, 1)
        near = 1 - b / max(1, bands - 1)
        # the old tree line along the crest, broken into stretches (hedgerows and copses, not a wall of trees)
        base = np.where(has, top, H)
        crest_trees(wd, base, cols[b] * 0.78, seed=seed + b, density=0.10 + 0.10 * near, hmin=2 + 3 * near, hmax=5 + 8 * near)
        pm = (wd.a > 0) & back & (rows <= bottom[None])
        canvas[pm] = wd.rgb[pm]
    out[back] = canvas[back]


def build(d, name, out_dir, region, bands=4):
    R = REGION[region]
    sc = HY.Scene(d, name)
    out = sc.img.copy(); em = sc.em.copy()
    W, H = HY.W, HY.H
    hz = sc.hz
    # the sky
    wd = OS.World(W, H, 1)
    top, bot = sc.sky_top * 0.95, sc.sky_bot
    OS.sky(wd, HY.hexs(top), HY.hexs(bot), 0, hz, steps=14, mid=HY.hexs(top * .55 + bot * .45))
    if R['stars']: OS.stars(wd, R['stars'] * W // 520, max(10, hz - 40), seed=9, col=R['star_col'])
    for (a, b, sca, th, sd) in R['clouds']:
        c0 = top * 1.35 + 4; c1 = bot * 1.05
        cols = [HY.hexs(c0 * (1 - t) + c1 * t) for t in (0.0, 0.33, 0.66, 1.0)]
        OS.cloud_layer(wd, int(hz * a), int(hz * b), cols, seed=sd, scale=sca, thresh=th, stretch=6, alpha=.85)
    cx, cy, r = sc.moon_c
    if os.environ.get('NI3D_MOON_C'):               # a disc cut by the frame: its centroid is wrong, give it
        cx, cy, r = map(float, os.environ['NI3D_MOON_C'].split(','))
    yy, xx = np.mgrid[0:H, 0:W]; dd = np.sqrt((xx - cx + .5) ** 2 + (yy - cy + .5) ** 2)
    if R['ring']:                                   # the eclipse: a black disc in a thin bright ring (the original's)
        ring = (dd > r - 1.6) & (dd < r + 1.2)
        wd.rgb[dd <= r - 1.6] = (10, 6, 8)
        if os.environ.get('NI3D_CORONA'):           # a painted corona: stepped bands of the glow colour, fading out
            cw, cs, nb = os.environ['NI3D_CORONA'].split(','); cw, cs, nb = float(cw), float(cs), int(nb)
            gc = np.array([int(R['glow'][i:i + 2], 16) for i in (1, 3, 5)], np.float32)
            for k in range(nb):
                band = (dd >= r + 1.2 + cw * k / nb) & (dd < r + 1.2 + cw * (k + 1) / nb)
                a = cs * (1 - k / nb)
                wd.rgb[band] = (wd.rgb[band] * (1 - a) + gc * a).astype(wd.rgb.dtype)
                wd.em[band] = np.maximum(wd.em[band], gc * a * 0.7)
        wd.rgb[ring] = R['ring']; wd.em[ring] = np.maximum(wd.em[ring], np.array(R['ring']) * 0.8)
        disc = dd < r + 1.2
    else:
        OS.moon(wd, cx, cy, r, R['disc'][0], R['disc'][1], seed=5)
        disc = dd < r + 0.5
    sel = sc.sky | sc.moon                          # the disc only where the 3D shows sky or disc: the wall stays in front
    out[sel] = wd.rgb[sel]; em[sel] = np.maximum(em[sel], wd.em[sel])
    # the far country
    fogc = sc.sky_bot * 1.05 + 6
    drawn_far(sc, out, bands=bands, fogc=fogc)
    back = sc.sky | sc.moon | sc.far
    sc.old_fog(out, [(hz - 4, 10, HY.hexs(fogc), .3, 1)], zone=back)
    sc.posterize(out, back & ~sc.sky & ~sc.moon)
    img = np.clip(out, 0, 255).astype(np.uint8)
    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(img).save(f'{out_dir}/{name}.png'); Image.fromarray(np.clip(em, 0, 255).astype(np.uint8)).save(f'{out_dir}/{name}_e.png')
    json.dump(dict(x=round(cx, 1), y=round(cy, 1), r=round(r, 1), glow=R['glow'], corona=os.environ.get('NI3D_CORONA'),
                   note='disc centre and radius in backdrop pixels; draw a soft additive glow here (slow breathing)'),
              open(f'{out_dir}/moon.json', 'w'), indent=1)
    return img


if __name__ == '__main__':
    a = sys.argv[1:]
    build(a[0], a[1], a[2], a[3], int(a[4]) if len(a) > 4 else 4); print('done')
