"""Hybrid backdrops: the 3D pipeline backdrop with parts redrawn in the game's original code-drawn pixel-art style
(art/core.py + art/scene.py of necro-alpha 0.15: stepped Bayer sky, pixel stars, flat moon, banded clouds, flat
ridge silhouettes with a lit top edge, fog bands, god rays).
Every drawn layer is cut and shaped by the 3D render's own passes (material class, depth, world position, normals),
so a drawn mountain is exactly where the 3D mountain is and the near scene still hides its foot: nothing floats.

usage: NI3D_OLDART=<game art dir> hybrid.py <pipeline dir with final.png, final_e.png, D.npz> <outdir>"""
import sys, os, math
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OLD = os.environ.get('NI3D_OLDART', '/home/claude/oldart')     # the game's art/ folder (core.py, scene.py)
sys.path.insert(1, OLD)
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
import core as OC
import scene as OS
from pixel.convert import to_oklab, from_oklab

W, H = 520, 480
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def hexs(c): c = np.clip(np.asarray(c), 0, 255).astype(int); return '#%02x%02x%02x' % tuple(c)
def lum(c): return (np.asarray(c, np.float32)[..., :3] * [0.299, 0.587, 0.114]).sum(-1)
def bayer_full(): return np.tile(B4, (H // 4 + 1, W // 4 + 1))[:H, :W]


def majority(lbl, mask, r=1, it=1):
    """clean speckles: each masked pixel takes the most common label among its masked neighbours"""
    for _ in range(it):
        best = lbl.copy(); bestn = np.zeros(lbl.shape, int)
        for v in np.unique(lbl[mask]):
            n = ndi.uniform_filter(((lbl == v) & mask).astype(np.float32), 2 * r + 1)
            upd = mask & (n > bestn); best[upd] = v; bestn = np.where(upd, n, bestn)
        lbl = np.where(mask, best, lbl)
    return lbl


class Scene:
    def __init__(self, d, name='final'):
        global W, H
        self.img = np.asarray(Image.open(f'{d}/{name}.png').convert('RGB'), np.float32)
        H, W = self.img.shape[:2]
        self.em = np.asarray(Image.open(f'{d}/{name}_e.png').convert('RGB'), np.float32)
        self.D = D = dict(np.load(f'{d}/D.npz'))
        m = D['mat']; pos = D['pos']; rows = np.mgrid[0:H, 0:W][0]
        self.sky = m == 0; self.moon = m == 20; self.mtn = m == 18
        far_y = float(os.environ.get('NI3D_FAR_Y', '50'))     # world y beyond which scenery is redrawn as painted far field (bridge: 240)
        self.far = (pos[..., 1] > far_y) & ~self.sky & ~self.mtn & ~self.moon
        self.lane = (rows >= 330) & (pos[..., 1] < 14.3) & (pos[..., 2] < 1.6) & np.isin(m, [1, 15, 16, 22]) & ~self.sky
        self.emissive = lum(self.em) > 6
        ys, xs = np.nonzero(self.moon)
        self.moon_c = (xs.mean() + .5, ys.mean() + .5, math.sqrt(len(xs) / math.pi))
        sk = self.sky & (rows < 30); self.sky_top = self.img[sk].mean(0)
        sk = self.sky & (rows > rows[self.sky].max() - 14); self.sky_bot = self.img[sk].mean(0)
        if self.mtn.any():
            self.hz = int(np.nonzero(self.mtn.any(1))[0].max()) + 1     # the mountains' foot: the drawn horizon
        else:                                                           # no mountains (Ashen, Greywall): the sky's foot
            self.hz = int(np.nonzero((self.sky | self.moon).any(1))[0].max()) + 1

    # ---------------------------------------------------------------- old-style layers, each masked by the 3D passes
    def old_sky(self, out, em, clouds=True, aurora=False, stars=110):
        wd = OS.World(W, H, 1)
        top, bot = self.sky_top * 0.92, self.sky_bot
        OS.sky(wd, hexs(top), hexs(bot), 0, self.hz, steps=14, mid=hexs(top * .55 + bot * .45))
        OS.stars(wd, stars, self.hz - 30, seed=3, col=(205, 215, 240))
        if aurora: self._aurora(wd, 40, ['#3affb0', '#2ad0c8', '#7a9aff'], 5)
        if clouds:
            c0 = top * 1.25; c1 = bot * 0.95
            cols = [hexs(c0 * (1 - t) + c1 * t) for t in (0.0, 0.33, 0.66, 1.0)]
            OS.cloud_layer(wd, 14, 96, cols, seed=4, scale=4, thresh=.56, stretch=6, alpha=.85)
        cx, cy, r = self.moon_c
        OS.moon(wd, cx, cy, r, '#e8ecf4', '#9aa6c4', seed=5)
        sel = self.sky | self.moon
        out[sel] = wd.rgb[sel]; em[sel] = np.maximum(em[sel], wd.em[sel])

    def _aurora(self, wd, y0, cols, seed):          # the game's aurora painter (backgrounds.py), on our horizon
        rng = np.random.default_rng(seed)
        for band in range(3):
            ph = rng.random() * 9; amp = rng.uniform(8, 16); yb = y0 + band * 12
            c = OC.hx(cols[band % len(cols)])
            for x in range(W):
                yc = yb + amp * math.sin(x * .012 + ph) + 5 * math.sin(x * .05 + ph * 2)
                L = int(24 + 16 * math.sin(x * .03 + ph))
                for j in range(L):
                    y = int(yc - j)
                    if 0 <= y < self.hz:
                        a = (1 - j / L) ** 1.5 * .35 * (.6 + .4 * math.sin(x * .2 + band))
                        wd.rgb[y, x] = OC.mix(wd.rgb[y, x], c, a); wd.em[y, x] += c * a * .25

    def flat_layers(self, out, mask, bands, tones, edge=True, haze=(0.0, 0.35), fog=None, pal_from=None, min_size=6):
        """redraw `mask` as flat depth layers, the way the old ridges were painted: each layer is one flat colour per
        tone (snow / rock, lit / shade) with a lighter top edge where it stands against something farther away.
        The layers come from the 3D depth; the tones from the 3D colour, cleaned of speckle."""
        D = self.D; dep = D['depth']; src = pal_from if pal_from is not None else self.img
        q = np.quantile(dep[mask], np.linspace(0, 1, bands + 1)[1:-1]); band = np.digitize(dep, q)
        band = majority(band, mask, 1, 2)
        L = lum(src)
        tone = np.zeros((H, W), int)
        if tones >= 2:
            for b in range(bands):
                mb = mask & (band == b)
                if mb.sum() < 10: continue
                t = np.quantile(L[mb], [1 / tones * k for k in range(1, tones)])
                tone[mb] = np.digitize(L[mb], t)
            tone = majority(tone, mask, 1, 2)
        lbl = np.where(mask, band * 10 + tone, -1)
        res = out.copy()
        fogc = np.asarray(fog if fog is not None else self.sky_bot, np.float32)
        for v in np.unique(lbl[mask]):
            mv = lbl == v; b = v // 10
            c = np.median(src[mv], 0)
            k = haze[0] + (haze[1] - haze[0]) * (b / max(1, bands - 1))      # far layers lean to the fog colour
            res[mv] = c * (1 - k) + fogc * k
        if edge:   # lit top edge, only on a real silhouette: the pixel above is sky or clearly farther away
            up_sky = np.zeros((H, W), bool); up_sky[1:] = self.sky[:-1] | self.moon[:-1]
            up_dep = np.zeros((H, W)); up_dep[1:] = dep[:-1]
            top = mask & (up_sky | (up_dep > dep * 1.12))
            res[top] = np.clip(res[top] * 1.18 + 14, 0, 255)
        out[mask] = res[mask]

    def posterize(self, out, zone, Lstep=0.022, cstep=0.012):
        """back to pixel-art steps after the smooth fog and rays: Bayer-dithered lightness steps, rounded chroma"""
        lab = to_oklab(out[zone] / 255); b = bayer_full()[zone]
        lab[:, 0] = np.floor(lab[:, 0] / Lstep + b) * Lstep
        lab[:, 1:] = np.round(lab[:, 1:] / cstep) * cstep
        out[zone] = np.clip(from_oklab(lab), 0, 1) * 255

    def old_fog(self, out, bands, zone=None):
        fogs = [OS.fog_band(H, W, y, h, c, a, seed=s, scale=3) for (y, h, c, a, s) in bands]
        f = OS.apply_fog(out.copy(), fogs)
        if zone is None: out[:] = f
        else: out[zone] = f[zone]

    def rays(self, out, strength=.16, zone=None):
        cx, cy, r = self.moon_c
        g = OS.god_rays(H, W, cx, cy, OC.hx('#c8d4f0'), strength=strength, n=14, seed=7, spread=.8, length=.9)
        if zone is None: out += g
        else: out[zone] += g[zone]

    def old_ground(self, out, lines=True):
        """the lane redrawn like the old ground(): value noise + Bayer-dithered steps of a snow ramp; the 3D light
        (moon shadows, warm pools) stays, as the step index and a hue tint. Drift lines follow world y, so they
        recede with the lane."""
        m = self.lane; lab = to_oklab(self.img[m] / 255.0)
        n = OC.value_noise(H, W, 10, 6, 4) * .7 + OC.value_noise(H, W, 60, 7, 2) * .3
        Ls = lab[:, 0] + (n[m] - .5) * .05 + (bayer_full()[m] - .5) * .045
        lv = np.linspace(lab[:, 0].min(), lab[:, 0].max(), 7)
        idx = np.clip(np.round((Ls - lv[0]) / (lv[1] - lv[0])), 0, 6)
        lab2 = lab.copy(); lab2[:, 0] = lv[0] + idx * (lv[1] - lv[0])
        lab2[:, 1:] = np.round(lab2[:, 1:] / 0.012) * 0.012
        out[m] = np.clip(from_oklab(lab2), 0, 1) * 255
        if lines:
            y = self.D['pos'][..., 1]; x = self.D['pos'][..., 0]
            for y0, amp, ph in ((1.2, .5, 0), (5.5, .6, 2), (10.5, .5, 4)):
                yl = y0 + amp * np.sin(x * .45 + ph)
                ln = m & (np.abs(y - yl) < 0.32 + 0.004 * (y + 33))
                out[ln] *= .9

    def palette_snap(self, out, ref, k=40, zone=None, keep=None):
        """snap colours to the old backdrop's palette (k-means of the old bg_frost.png), emissive pixels kept"""
        R = np.asarray(Image.open(ref).convert('RGB'), np.float32).reshape(-1, 3) / 255
        lab = to_oklab(R); rng = np.random.default_rng(0)
        C = lab[rng.choice(len(lab), k, replace=False)]
        for _ in range(20):
            d = ((lab[:, None] - C[None]) ** 2).sum(-1); a = d.argmin(1)
            for j in range(k):
                if (a == j).any(): C[j] = lab[a == j].mean(0)
        zone = np.ones((H, W), bool) if zone is None else zone
        cur = to_oklab(out / 255)
        warm = (cur[..., 2] > 0.012) | (cur[..., 1] > 0.03)         # lamp and fire light keeps its own colours
        sel = zone & ~self.emissive & ~warm & ~(keep if keep is not None else np.zeros((H, W), bool))
        px = cur[sel]
        # match the lightness range first, so the night scene keeps its values, then take the nearest old colour
        d = ((px[:, None, 1:] - C[None, :, 1:]) ** 2).sum(-1) * 4 + (px[:, None, 0] - C[None, :, 0]) ** 2
        out[sel] = np.clip(from_oklab(C[d.argmin(1)]), 0, 1) * 255


def build(sc, v):
    out = sc.img.copy(); em = sc.em.copy()
    mtn_zone = sc.mtn; far = sc.far; back = sc.sky | sc.moon | sc.mtn | sc.far
    hz = sc.hz
    fogc = sc.sky_bot * 1.1 + 10
    fog_bands = [(hz - 6, 14, hexs(fogc), .45, 1), (hz + 70, 40, hexs(fogc * .95), .35, 2)]
    if v in (1, 2, 3, 4, 5, 6, 7, 9, 10): sc.old_sky(out, em, clouds=v != 9, aurora=v == 9)
    if v == 8: sc.old_sky(out, em, clouds=False, stars=0)          # keep the 3D sky colours: only the moon redrawn
    if v == 8: out[sc.sky] = sc.img[sc.sky]
    if v in (2, 3, 4, 5, 6, 7, 8, 9):
        sc.flat_layers(out, mtn_zone, bands=4, tones=3, haze=(0.0, 0.3), fog=fogc)
    if v == 10:
        sc.flat_layers(out, mtn_zone, bands=5, tones=1, haze=(0.0, 0.45), fog=fogc)
        sc.flat_layers(out, far, bands=4, tones=1, haze=(0.05, 0.4), fog=fogc)
    if v in (3, 4, 5, 6, 7, 9):
        sc.flat_layers(out, far, bands=3, tones=2, haze=(0.05, 0.3), fog=fogc)
    if v in (4, 5, 6, 7, 9, 10):
        sc.old_fog(out, fog_bands, zone=back)
        sc.rays(out, .14, zone=back)
        sc.posterize(out, back)
    if v in (6, 7): sc.old_ground(out)
    if v in (5, 7):
        sc.palette_snap(out, os.path.join(ROOT, 'ref/bg_frost.png'), zone=~back)
    return np.clip(out, 0, 255).astype(np.uint8), np.clip(em, 0, 255).astype(np.uint8)


NAMES = {
    1: ('Drawn sky', 'the old stepped sky, pixel stars, flat moon and banded clouds; everything else 3D'),
    2: ('+ drawn mountains', '1, plus the 3D mountains repainted as flat ridge layers (exact 3D shapes, lit top edges)'),
    3: ('+ drawn valley', '2, plus the far forest and valley as flat silhouette layers'),
    4: ('+ old fog and rays', '3, plus the old fog bands and moon rays on the far scenery'),
    5: ('+ old palette (near)', '4, with the near 3D scene snapped to the old Frostgrave palette (lamp light kept)'),
    6: ('+ old ground', '4, with the lane redrawn in the old dithered ground style and drift lines'),
    7: ('Old ground + old palette', '6, with the near 3D scene snapped to the old Frostgrave palette (lamp light kept)'),
    8: ('Mountains only', 'the 3D sky kept; only the moon and the mountains drawn the old way'),
    9: ('Aurora night', '3 with fog, under the old aurora instead of clouds'),
    10: ('Pure silhouettes', 'drawn sky; mountains and valley as single-colour layers, the most like the old backdrops'),
}

if __name__ == '__main__':
    d, out_dir = sys.argv[1], sys.argv[2]; os.makedirs(out_dir, exist_ok=True)
    sc = Scene(d)
    tiles = []
    for v in range(1, 11):
        im, e = build(sc, v)
        Image.fromarray(im).save(f'{out_dir}/hybrid_{v:02d}.png'); Image.fromarray(e).save(f'{out_dir}/hybrid_{v:02d}_e.png')
        Image.fromarray(im).resize((W * 2, H * 2), Image.NEAREST).save(f'{out_dir}/hybrid_{v:02d}_x2.png')
        tiles.append((v, im)); print('version', v, 'colours', len(np.unique(im.reshape(-1, 3), axis=0)))
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 20)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 15)
    cols, pad, th = 5, 12, 62
    sheet = Image.new('RGB', (pad + cols * (W + pad), pad + 2 * (H + th + pad)), (26, 27, 34)); dr = ImageDraw.Draw(sheet)
    import textwrap
    for i, (v, im) in enumerate(tiles):
        x = pad + (i % cols) * (W + pad); y = pad + (i // cols) * (H + th + pad)
        name, desc = NAMES[v]
        dr.text((x, y), f'{v}. {name}', fill=(235, 235, 245), font=F)
        for j, line in enumerate(textwrap.wrap(desc, 66)[:2]): dr.text((x, y + 24 + j * 17), line, fill=(165, 170, 185), font=f)
        sheet.paste(Image.fromarray(im), (x, y + th))
    sheet.save(f'{out_dir}/hybrid_all.png'); print('saved', sheet.size)
