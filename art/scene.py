"""Scene assembly: background layer generators, lighting, bloom, fog, grading."""
import numpy as np, math
from PIL import Image
from core import *

class World(Canvas):
    def __init__(self, w, h, k):
        super().__init__(w, h)
        self.k = k
        self.lit = np.zeros((h, w), np.float32)   # 1 = receives scene lighting, 0 = self-lit (sky)
        self.lights = []
        self.hi_add = []  # extra hi-res additive passes (callables)
        self.particles = []

    def blit(self, spr, x, y, em=None, alpha=1.0, tint=None, emscale=1.0, lit=1.0):
        x, y = int(round(x)), int(round(y))
        h, w = spr.shape[:2]
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 > x0 and y1 > y0:
            al = spr[y0 - y:y1 - y, x0 - x:x1 - x, 3] / 255 * alpha
            self.lit[y0:y1, x0:x1] = self.lit[y0:y1, x0:x1] * (1 - al) + lit * al
        super().blit(spr, x, y, em, alpha, tint, emscale)

    def blit_c(self, sprt, cx, by, **kw):
        rgba, em = sprt
        self.blit(rgba, cx - rgba.shape[1] // 2, by - rgba.shape[0], em, **kw)

    def light(self, x, y, r, col, inten=1.0, sy=1.0, power=1.6):
        self.lights.append((x, y, r, np.asarray(col, np.float32), inten, sy, power))

# ------------------------------------------------------------------ background generators (low-res)
def sky(wd, top, bottom, y0=0, y1=None, steps=10, mid=None):
    y1 = y1 or wd.h
    top, bottom = hx(top), hx(bottom)
    for y in range(y0, y1):
        t = (y - y0) / max(1, y1 - y0 - 1)
        tq = t * steps
        b = bayer(1, wd.w, 0, y)[0]
        q = np.floor(tq + (b - .5) * .9 + .5) / steps
        q = np.clip(q, 0, 1)[:, None]
        if mid is not None:
            m = hx(mid)
            col = np.where(q < .5, top * (1 - q * 2) + m * q * 2, m * (1 - (q - .5) * 2) + bottom * (q - .5) * 2)
        else:
            col = top * (1 - q) + bottom * q
        wd.rgb[y] = col
    wd.a[y0:y1] = 1; wd.lit[y0:y1] = 0

def stars(wd, n, ymax, seed=0, col=(220, 230, 255)):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x, y = rng.integers(0, wd.w), rng.integers(0, ymax)
        b = rng.random()
        wd.rgb[y, x] = mix(wd.rgb[y, x], col, .35 + b * .6)
        if b > .9:
            wd.em[y, x] += np.asarray(col) * .6
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                if 0 <= x + dx < wd.w and 0 <= y + dy < wd.h:
                    wd.rgb[y + dy, x + dx] = mix(wd.rgb[y + dy, x + dx], col, .3)

def moon(wd, cx, cy, r, lightc='#f4f0e0', darkc='#9aa4c0', seed=3, phase=0.0):
    yy, xx = np.mgrid[0:wd.h, 0:wd.w]
    d = np.sqrt((xx + .5 - cx) ** 2 + (yy + .5 - cy) ** 2)
    m = d <= r
    n = value_noise(wd.h, wd.w, 6, seed, 3)
    L, D = hx(lightc), hx(darkc)
    shade = np.clip(1 - ((xx - cx + r * .3) ** 2 + (yy - cy + r * .3) ** 2) / (r * r * 2.2), 0, 1)
    t = np.clip(.55 + shade * .45 - (n > .55) * .25 - (n > .62) * .15, 0, 1)
    tq = np.floor(t * 5 + (bayer(wd.h, wd.w) - .5) * .8) / 5
    col = D[None, None] * (1 - tq[..., None]) + L[None, None] * tq[..., None]
    if phase:
        m2 = np.sqrt((xx + .5 - cx - phase * r) ** 2 + (yy + .5 - cy + phase * r * .3) ** 2) <= r
        m = m & ~m2
    wd.rgb[m] = col[m]; wd.lit[m] = 0
    wd.em[m] += col[m] * .06

def cloud_layer(wd, y0, y1, cols, seed=1, scale=5, thresh=.5, light_dir=1, stretch=6, alpha=1.0, lit=0):
    h = y1 - y0
    n = value_noise(h, wd.w // stretch + 2, scale, seed, 5, .55)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((wd.w, h), Image.BICUBIC), np.float32) / 255
    fall = np.sin(np.linspace(0, math.pi, h))[:, None] ** .8
    n = n * fall
    cols = np.array([hx(c) for c in cols])
    v = (n - thresh) / (1 - thresh)
    m = v > 0
    # light from above: compare with pixels a few rows up (top edges brighter)
    up_ = np.zeros_like(v); up_[3:] = v[:-3]
    edge = np.clip((v - up_) * 6, 0, 1)
    lv = np.clip(.25 + edge * .8 + v * .5 + (bayer(h, wd.w, 0, y0) - .5) * .3, 0, .999)
    idx = (lv * len(cols)).astype(int)
    arr = cols[idx]
    reg = wd.rgb[y0:y1]
    reg[m] = reg[m] * (1 - alpha) + arr[m] * alpha
    wd.lit[y0:y1][m] = lit

def ridge(wd, base, amp, col, seed=0, freq=0.01, rough=.5, top_col=None, y_floor=None, lit=0.25, jag=1.0):
    rng = np.random.default_rng(seed)
    xs = np.arange(wd.w)
    hgt = np.zeros(wd.w)
    a = amp; f = freq
    for o in range(5):
        ph = rng.random() * 100
        hgt += np.sin(xs * f + ph) * a + np.sin(xs * f * 2.3 + ph * 1.7) * a * .4 * jag
        a *= rough; f *= 2.1
    top = (base - hgt).astype(int)
    col = hx(col); tc = hx(top_col) if top_col else None
    yf = y_floor or wd.h
    for x in xs:
        t = max(0, top[x])
        wd.rgb[t:yf, x] = col; wd.a[t:yf, x] = 1; wd.lit[t:yf, x] = lit
        if tc is not None and t < yf:
            slope = top[min(x + 1, wd.w - 1)] - top[max(x - 1, 0)]
            if slope >= 0:
                wd.rgb[t, x] = tc
                if slope > 1: wd.rgb[min(t + 1, wd.h - 1), x] = mix(col, tc, .5)
    return top

def castle_silhouette(wd, x, base, s, col, win=None, seed=0, lit=0.2, rim=None):
    """distant gothic city / cathedral silhouette, windows emissive."""
    rng = np.random.default_rng(seed)
    col = hx(col)
    parts = []
    def rect(x0, y0, x1, y1):
        x0, x1 = int(max(0, x0)), int(min(wd.w, x1)); y0, y1 = int(max(0, y0)), int(min(wd.h, y1))
        if x1 > x0 and y1 > y0:
            wd.rgb[y0:y1, x0:x1] = col; wd.a[y0:y1, x0:x1] = 1; wd.lit[y0:y1, x0:x1] = lit
            if rim is not None:
                wd.rgb[y0, x0:x1] = mix(col, hx(rim), .5)
                wd.rgb[y0:y1, x1 - 1] = mix(col, hx(rim), .35)
    def spire(cx, y0, wdt, ht):
        for i in range(int(ht)):
            hw = wdt / 2 * (i / ht)
            rect(cx - hw, y0 - ht + i, cx + hw + 1, y0 - ht + i + 1)
    # main nave
    rect(x, base - 26 * s, x + 70 * s, base)
    spire(x + 35 * s, base - 26 * s, 74 * s, 14 * s)
    # towers
    for tx, th, tw in ((x - 4 * s, 60, 14), (x + 60 * s, 52, 12), (x + 26 * s, 74, 16), (x + 90 * s, 40, 10), (x - 22 * s, 34, 9)):
        rect(tx, base - th * s, tx + tw * s, base)
        spire(tx + tw * s / 2, base - th * s, tw * s + 2, (th * .55) * s)
        if win is not None:
            for k in range(int(th * s / 9)):
                wy = int(base - th * s + 6 + k * 9)
                if rng.random() < .55:
                    wx = int(tx + tw * s / 2)
                    if 0 <= wx < wd.w and 0 <= wy < wd.h:
                        wd.rgb[wy:wy + 2, wx] = hx(win); wd.em[wy:wy + 2, wx] += hx(win) * .9
    # walls with crenellation
    for k in range(int(140 * s)):
        xx = int(x - 40 * s + k)
        if 0 <= xx < wd.w:
            hh = int(12 * s + (3 if (k // 3) % 2 else 0))
            wd.rgb[base - hh:base, xx] = col; wd.a[base - hh:base, xx] = 1; wd.lit[base - hh:base, xx] = lit

def tree_line(wd, base, col, seed=0, density=.08, hmin=10, hmax=30, lit=.2):
    rng = np.random.default_rng(seed)
    col = hx(col)
    for x in range(wd.w):
        if rng.random() < density:
            h = rng.integers(hmin, hmax)
            # dead tree silhouette: trunk + random branches
            for i in range(h):
                y = base - i
                if 0 <= y < wd.h: wd.rgb[y, x] = col; wd.lit[y, x] = lit; wd.a[y, x] = 1
            for b in range(rng.integers(2, 6)):
                by = base - rng.integers(h // 3, h)
                L = rng.integers(2, max(3, h // 3)); dx = rng.choice([-1, 1])
                for j in range(L):
                    xx, yy = x + dx * j, by - j // 2
                    if 0 <= xx < wd.w and 0 <= yy < wd.h: wd.rgb[yy, xx] = col; wd.lit[yy, xx] = lit
    return

def pine_line(wd, base, col, seed=0, density=.15, hmin=8, hmax=22, lit=.2):
    """base: one ground line for the row, or a per-column array (a ridge's top) so the trees stand on the slope"""
    rng = np.random.default_rng(seed); col = hx(col)
    for x in range(0, wd.w):
        if rng.random() < density:
            h = rng.integers(hmin, hmax)
            b = int(base[x]) if hasattr(base, '__len__') else base
            for i in range(h):
                hw = int((h - i) / h * h * .28)
                y = b - i
                if 0 <= y < wd.h:
                    x0, x1 = max(0, x - hw), min(wd.w, x + hw + 1)
                    wd.rgb[y, x0:x1] = col; wd.lit[y, x0:x1] = lit; wd.a[y, x0:x1] = 1

def ground(wd, y0, ramp_cols, seed=0, path=None, tufts=None, light_from_top=True, noise_scale=12, lit=1.0, y1=None):
    y1 = y1 or wd.h
    h = y1 - y0
    R = np.array([hx(c) for c in ramp_cols])
    n = value_noise(h, wd.w, noise_scale, seed, 4) * .7 + value_noise(h, wd.w, noise_scale * 6, seed + 1, 2) * .3
    t = np.linspace(1, 0, h)[:, None] if light_from_top else np.zeros((h, 1))
    v = n * .7 + (1 - np.linspace(0, 1, h))[:, None] * .45 - .05
    v += (bayer(h, wd.w, 0, y0) - .5) * .25
    idx = np.clip((v * (len(R) - .01)), 0, len(R) - 1).astype(int)
    wd.rgb[y0:y1] = R[idx]; wd.a[y0:y1] = 1; wd.lit[y0:y1] = lit
    if path is not None:  # path colour band
        pc = np.array([hx(c) for c in path['cols']])
        py0, py1 = path['y0'], path['y1']
        pn = value_noise(py1 - py0, wd.w, 20, seed + 5, 3)
        edge = pn > .3
        pv = np.clip(pn * 1.2 + (bayer(py1 - py0, wd.w, 0, py0) - .5) * .3, 0, .999)
        pi = (pv * len(pc)).astype(int)
        reg = wd.rgb[py0:py1]
        m = edge
        # ragged edges
        mm = m.copy(); mm[0] &= pn[0] > .55; mm[-1] &= pn[-1] > .55
        reg[mm] = pc[pi][mm]
    if tufts is not None:
        rng = np.random.default_rng(seed + 9)
        tc = [hx(c) for c in tufts['cols']]
        for _ in range(tufts['n']):
            x = rng.integers(0, wd.w); y = rng.integers(y0 + 2, y1)
            hgt = rng.integers(1, 4)
            for i in range(hgt):
                if 0 <= y - i < wd.h:
                    wd.rgb[y - i, x] = tc[min(i, len(tc) - 1)]
            if rng.random() < .5 and x + 1 < wd.w: wd.rgb[y - 1, x + 1] = tc[0]
    # top lip: lighter edge row
    wd.rgb[y0] = wd.rgb[y0] * .7 + R[-1] * .3

def scatter_pebbles(wd, y0, y1, n, cols, seed=0):
    rng = np.random.default_rng(seed); c = [hx(x) for x in cols]
    for _ in range(n):
        x, y = rng.integers(0, wd.w - 2), rng.integers(y0, y1)
        wd.rgb[y, x] = c[1]; wd.rgb[y, x + 1] = c[0]
        if y + 1 < wd.h: wd.rgb[y + 1, x] = c[0]; wd.rgb[y+1, x+1] = c[0] * .6

# ------------------------------------------------------------------ final composition
def light_pass(wd, ambient, fog=None):
    k = wd.k; H, W = wd.h * k, wd.w * k
    alb = up(wd.rgb, k)
    lit = up(wd.lit[..., None], k)
    lm = np.zeros((H, W, 3), np.float32) + np.asarray(ambient, np.float32)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    for (x, y, r, col, inten, sy, power) in wd.lights:
        x0, x1 = int(max(0, (x - r) * k)), int(min(W, (x + r) * k)); y0, y1 = int(max(0, (y - r * sy) * k)), int(min(H, (y + r * sy) * k))
        if x1 <= x0 or y1 <= y0: continue
        d = np.sqrt(((xx[y0:y1, x0:x1] - x * k) ) ** 2 + ((yy[y0:y1, x0:x1] - y * k) / sy) ** 2) / (r * k)
        f = np.clip(1 - d, 0, 1) ** power
        lm[y0:y1, x0:x1] += f[..., None] * col / 255 * inten
    out = alb * (lit * lm + (1 - lit))
    return out

def bloom(img, em_hi, thresh=200, r1=6, r2=22, s1=.8, s2=.6, bright_k=.35):
    lum = img.mean(-1, keepdims=True)
    bright = np.clip(img - thresh, 0, None) * bright_k
    src = em_hi + bright
    b1 = blur_f(src, r1); b2 = blur_f(src, r2)
    return img + em_hi * .5 + b1 * s1 + b2 * s2

def fog_band(H, W, y_center, height, col, alpha, seed=0, scale=3, k=1):
    n = value_noise(H // 4, W // 4, scale, seed, 4)
    n = np.asarray(Image.fromarray((n * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    yy = np.arange(H)[:, None].astype(np.float32)
    band = np.exp(-((yy - y_center) / height) ** 2)
    a = np.clip(band * (n * 1.4 - .2), 0, 1) * alpha
    return a[..., None], np.asarray(hx(col) if isinstance(col, str) else col, np.float32)

def apply_fog(img, fogs):
    for a, col in fogs:
        img = img * (1 - a) + col * a
    return img

def god_rays(H, W, ox, oy, col, strength=.25, n=14, seed=0, spread=.9, length=1.0):
    """soft additive light shafts from (ox,oy) fanning downward."""
    rng = np.random.default_rng(seed)
    yy, xx = np.mgrid[0:H // 4, 0:W // 4].astype(np.float32) * 4
    ang = np.arctan2(yy - oy, xx - ox)
    dist = np.sqrt((yy - oy) ** 2 + (xx - ox) ** 2)
    acc = np.zeros_like(ang)
    for i in range(n):
        a0 = math.pi / 2 + (rng.random() - .5) * 2 * spread
        w = rng.uniform(.01, .045)
        acc += np.exp(-((ang - a0) / w) ** 2) * rng.uniform(.4, 1)
    fall = np.clip(1 - dist / (max(H, W) * length), 0, 1) ** 1.5
    r = (acc * fall)
    r = np.asarray(Image.fromarray(np.clip(r * 255 / max(r.max(), 1e-3), 0, 255).astype(np.uint8)).resize((W, H), Image.BICUBIC), np.float32) / 255
    return r[..., None] * np.asarray(col, np.float32) * strength

def particles_hi(img, pts, k):
    """pts: list of (x,y,size,col,glow) in hi-res pixel coords; draws pixel squares aligned to k grid."""
    em = np.zeros_like(img)
    for x, y, s, col, g in pts:
        x = int(x // k * k); y = int(y // k * k)
        s = int(s)
        if 0 <= x < img.shape[1] - s and 0 <= y < img.shape[0] - s:
            img[y:y + s, x:x + s] = np.minimum(255, img[y:y + s, x:x + s] * .2 + np.asarray(col) * .9)
            em[y:y + s, x:x + s] += np.asarray(col) * g
    return img, em
