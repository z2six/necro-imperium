"""Necro Imperium mockup toolkit: pixel sprite construction, shading, compositing, post-processing."""
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
import colorsys, math, random

# ---------------------------------------------------------------- colour utils
def hx(h):
    h = h.lstrip('#')
    return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], dtype=np.float32)

def mix(a, b, t):
    return np.asarray(a, np.float32) * (1 - t) + np.asarray(b, np.float32) * t

def make_ramp(dark, light, n=5, hue_shift=0.0, sat_boost=0.0, mid=None):
    """Hue-shifted ramp from dark to light (shadows drift cool, highlights warm by hue_shift)."""
    d = hx(dark) / 255; l = hx(light) / 255
    hd, sd, vd = colorsys.rgb_to_hsv(*d)
    hl, sl, vl = colorsys.rgb_to_hsv(*l)
    out = []
    for i in range(n):
        t = i / (n - 1)
        if mid is not None:
            m = hx(mid) / 255
            c = mix(d, m, t * 2) if t < .5 else mix(m, l, (t - .5) * 2)
        else:
            c = mix(d, l, t)
        h, s, v = colorsys.rgb_to_hsv(*c)
        h = (h + hue_shift * (t - 0.5)) % 1.0
        s = min(1, max(0, s + sat_boost * (1 - abs(t - .5) * 2)))
        out.append(np.array(colorsys.hsv_to_rgb(h, s, v)) * 255)
    return np.array(out, np.float32)

def ramp(*hexes):
    return np.array([hx(h) for h in hexes], np.float32)

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16.0

def bayer(h, w, ox=0, oy=0):
    yy, xx = np.mgrid[0:h, 0:w]
    return BAYER4[(yy + oy) % 4, (xx + ox) % 4]

# ---------------------------------------------------------------- noise
def value_noise(h, w, scale, seed=0, octaves=4, persistence=0.5):
    rng = np.random.default_rng(seed)
    total = np.zeros((h, w), np.float32); amp = 1.0; norm = 0
    for o in range(octaves):
        gs = max(2, int(scale * (2 ** o)))
        gh = max(2, int(h / max(1, (w / gs))) + 2) if w > 0 else 2
        g = rng.random((max(2, int(h * gs / w) + 2), gs + 2)).astype(np.float32)
        im = Image.fromarray((g * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        total += np.asarray(im, np.float32) / 255 * amp
        norm += amp; amp *= persistence
    return np.clip(total / norm, 0, 1)

# ---------------------------------------------------------------- materials
class Mat:
    def __init__(self, ramp, emissive=False, tex=0.0, spec=0.0, outline=None, glow=1.0):
        self.ramp = np.asarray(ramp, np.float32)
        self.emissive = emissive  # True -> fixed bright colour, contributes to bloom
        self.tex = tex            # noise amount (index offset)
        self.spec = spec          # extra highlight bias for metal
        self.outline = outline
        self.glow = glow

# ---------------------------------------------------------------- sprite builder
POSE = {'warp': None, 'pad': 0}  # set by the animation-frame builder; identity by default

class SB:
    """Sprite builder: primitives write material id + surface normal + shade offset."""
    def W(self, x, y):
        P = self.pad
        if self.warp is None: return x + P, y + P
        x, y = self.warp(x, y)
        return x + P, y + P
    def __init__(self, w, h, seed=0):
        self.warp = POSE['warp']; self.pad = POSE['pad']
        w, h = w + 2 * self.pad, h + self.pad
        self.w, self.h = w, h
        self.mat = np.full((h, w), -1, np.int32)
        self.n = np.zeros((h, w, 3), np.float32); self.n[..., 2] = 1
        self.off = np.zeros((h, w), np.float32)
        self.alpha = np.zeros((h, w), np.float32)
        self.rng = np.random.default_rng(seed)
        yy, xx = np.mgrid[0:h, 0:w]
        self.X = xx + 0.5; self.Y = yy + 0.5

    def _put(self, mask, mat, n, shade=0.0, only_empty=False, alpha=1.0):
        if only_empty:
            mask = mask & (self.mat < 0)
        self.mat[mask] = mat
        self.n[mask] = n[mask] if n.ndim == 3 else n
        self.off[mask] = shade
        self.alpha[mask] = alpha

    def ellipse(self, cx, cy, rx, ry, mat, shade=0.0, bulge=1.0, only_empty=False, flat=False, alpha=1.0):
        cx, cy = self.W(cx, cy)
        dx = (self.X - cx) / max(rx, .01); dy = (self.Y - cy) / max(ry, .01)
        d2 = dx * dx + dy * dy
        m = d2 <= 1.0
        nz = np.sqrt(np.clip(1 - d2, 0, 1)) * (1.0 / bulge)
        n = np.stack([dx, dy, nz + (2 if flat else 0)], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        self._put(m, mat, n, shade, only_empty, alpha)

    def capsule(self, x0, y0, x1, y1, r0, r1=None, mat=0, shade=0.0, only_empty=False, alpha=1.0, flatten=1.0):
        if r1 is None: r1 = r0
        x0, y0 = self.W(x0, y0); x1, y1 = self.W(x1, y1)
        ax, ay = x1 - x0, y1 - y0
        L2 = ax * ax + ay * ay + 1e-6
        t = np.clip(((self.X - x0) * ax + (self.Y - y0) * ay) / L2, 0, 1)
        px = x0 + ax * t; py = y0 + ay * t
        dx = self.X - px; dy = self.Y - py
        r = r0 + (r1 - r0) * t
        d = np.sqrt(dx * dx + dy * dy)
        m = d <= r + 0.05
        q = np.clip(d / np.maximum(r, .01), 0, 1)
        nz = np.sqrt(1 - q * q) * flatten + 0.15
        n = np.stack([dx / np.maximum(r, .01), dy / np.maximum(r, .01), nz], -1)
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        self._put(m, mat, n, shade, only_empty, alpha)

    def poly(self, pts, mat, normal=(0, 0, 1), shade=0.0, only_empty=False, grad=None, alpha=1.0):
        pts = [self.W(x, y) for x, y in pts]
        im = Image.new('L', (self.w, self.h), 0)
        ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=255)
        m = np.asarray(im) > 0
        n = np.zeros((self.h, self.w, 3), np.float32); n[...] = normal
        if grad is not None:  # grad=(axis_dx, axis_dy, strength): bends normal across shape for cloth roundness
            gx, gy, s = grad
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            cx, cy = (min(xs) + max(xs)) / 2, (min(ys) + max(ys)) / 2
            span = max(max(xs) - min(xs), max(ys) - min(ys), 1) / 2
            u = ((self.X - cx) * gx + (self.Y - cy) * gy) / span
            n = n.copy(); n[..., 0] += gx * u * s; n[..., 1] += gy * u * s
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        self._put(m, mat, n, shade, only_empty, alpha)

    def rect(self, x, y, w, h, mat, normal=(0, 0, 1), shade=0.0, only_empty=False):
        self.poly([(x, y), (x + w, y), (x + w, y + h), (x, y + h)], mat, normal, shade, only_empty)

    def line(self, x0, y0, x1, y1, mat, shade=0.0, normal=(0, 0, 1), only_empty=False):
        x0, y0 = self.W(x0, y0); x1, y1 = self.W(x1, y1)
        n = max(abs(x1 - x0), abs(y1 - y0)) * 2 + 1
        for i in range(int(n) + 1):
            t = i / n
            x = int(x0 + (x1 - x0) * t); y = int(y0 + (y1 - y0) * t)
            self._px(x, y, mat, shade, normal, only_empty)

    def px(self, x, y, mat, shade=0.0, normal=(0, 0, 1), only_empty=False):
        x, y = self.W(x + .5, y + .5)
        self._px(x - .5, y - .5, mat, shade, normal, only_empty)

    def _px(self, x, y, mat, shade=0.0, normal=(0, 0, 1), only_empty=False):
        x, y = int(math.floor(x + 1e-6)), int(math.floor(y + 1e-6))
        if 0 <= x < self.w and 0 <= y < self.h:
            if only_empty and self.mat[y, x] >= 0: return
            self.mat[y, x] = mat; self.n[y, x] = normal; self.off[y, x] = shade; self.alpha[y, x] = 1

    def erase(self, mask_fn):
        m = mask_fn(self.X - self.pad, self.Y - self.pad)
        self.mat[m] = -1

    def erase_px(self, x, y):
        x, y = self.W(x + .5, y + .5); x, y = int(x), int(y)
        if 0 <= x < self.w and 0 <= y < self.h: self.mat[y, x] = -1

    def flip(self):
        self.mat = self.mat[:, ::-1].copy(); self.n = self.n[:, ::-1].copy(); self.n[..., 0] *= -1
        self.off = self.off[:, ::-1].copy(); self.alpha = self.alpha[:, ::-1].copy()
        return self

    # ---------------------------------------------------------------- render
    def render(self, mats, light=(-0.55, -0.65, 0.55), ambient=0.18, levels=None, dither=0.22,
               outline='selout', outline_col=None, rim=None, rim_dir=(1, 0), rim_strength=0.8,
               ao=True, inner_lines=True, texk=0.45):
        """Returns (rgba float32 HxWx4 in 0..255, emissive float HxWx3)."""
        self.texk = texk
        H, W = self.h, self.w
        L = np.array(light, np.float32); L /= np.linalg.norm(L)
        rgb = np.zeros((H, W, 3), np.float32); a = np.zeros((H, W), np.float32)
        em = np.zeros((H, W, 3), np.float32)
        lam = np.clip((self.n * L).sum(-1), 0, 1)
        # half-lambert for softer pixel-art forms
        lam = (lam * 0.75 + 0.25 * (self.n[..., 2]))
        bay = bayer(H, W) - 0.5
        filled = self.mat >= 0
        # simple ambient occlusion: count empty neighbours far away -> nothing; pixels deep inside slightly darker at bottom
        for mid, mt in mats.items():
            m = self.mat == mid
            if not m.any(): continue
            R = mt.ramp; nlev = len(R)
            if mt.emissive:
                v = np.clip(lam * 0.6 + 0.4, 0, 1) * (nlev - 1) + self.off
                idx = np.clip(np.round(v), 0, nlev - 1).astype(int)
                rgb[m] = R[idx[m]]; em[m] = R[idx[m]] * mt.glow
                a[m] = self.alpha[m]
                continue
            v = (ambient + (1 - ambient) * lam) + mt.spec * np.clip(lam - .7, 0, 1) * 2
            v = v * (nlev - 1) + self.off
            if mt.tex:
                v = v + (self.rng.random((H, W)) - .5) * mt.tex * self.texk
            v = v + bay * dither
            idx = np.clip(np.floor(v + .5), 0, nlev - 1).astype(int)
            rgb[m] = R[idx[m]]; a[m] = self.alpha[m]
        # interior contour lines between different materials (darken lower/right side pixel)
        if inner_lines:
            for dy, dx in ((0, 1), (1, 0)):
                sh = np.full_like(self.mat, -1)
                sh[dy:, dx:] = self.mat[:H - dy, :W - dx]
                edge = filled & (sh >= 0) & (sh != self.mat)
                for mid, mt in mats.items():
                    if mt.emissive: continue
                    mm = edge & (self.mat == mid)
                    rgb[mm] = rgb[mm] * 0.78
        # rim light
        if rim is not None:
            rx, ry = rim_dir
            sh = np.full_like(self.mat, -1)
            ys, xs = int(np.sign(ry)), int(np.sign(rx))
            src = self.mat
            sh_full = np.pad(src, 1, constant_values=-1)
            nb = sh_full[1 + ys:1 + ys + H, 1 + xs:1 + xs + W]
            edge = filled & (nb < 0)
            for mid, mt in mats.items():
                if mt.emissive: continue
                mm = edge & (self.mat == mid)
                rgb[mm] = rgb[mm] * (1 - rim_strength * .6) + np.asarray(rim, np.float32) * rim_strength * .75
        # outline
        if outline:
            pad = np.pad(self.mat, 1, constant_values=-1)
            prgb = np.pad(rgb, ((1, 1), (1, 1), (0, 0)))
            out_m = np.zeros((H, W), bool); out_c = np.zeros((H, W, 3), np.float32); cnt = np.zeros((H, W), np.float32)
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                nbm = pad[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
                nbc = prgb[1 + dy:1 + dy + H, 1 + dx:1 + dx + W]
                hit = (~filled) & (nbm >= 0)
                out_m |= hit; out_c[hit] += nbc[hit]; cnt[hit] += 1
            if outline == 'selout':
                base = out_c / np.maximum(cnt, 1)[..., None]
                col = base * 0.28 + (np.asarray(outline_col, np.float32) * 0.5 if outline_col is not None else 0)
            else:
                col = np.zeros((H, W, 3), np.float32) + np.asarray(outline_col if outline_col is not None else (8, 6, 12), np.float32)
            rgb[out_m] = col[out_m]; a[out_m] = 1.0
        return np.dstack([rgb, a * 255]), em

# ---------------------------------------------------------------- layer canvas
class Canvas:
    """Low-res world canvas with albedo, emissive and light-occlusion info."""
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.em = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)

    def blit(self, spr, x, y, em=None, alpha=1.0, tint=None, emscale=1.0):
        """spr: HxWx4 float (0..255 rgb, 0..255 alpha). x,y top-left."""
        x, y = int(math.floor(x + 1e-6)), int(math.floor(y + 1e-6))
        h, w = spr.shape[:2]
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0: return
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
        al = s[..., 3:4] / 255 * alpha
        c = s[..., :3]
        if tint is not None:
            c = c * np.asarray(tint, np.float32)
        self.rgb[y0:y1, x0:x1] = self.rgb[y0:y1, x0:x1] * (1 - al) + c * al
        self.a[y0:y1, x0:x1] = np.maximum(self.a[y0:y1, x0:x1], al[..., 0])
        if em is not None:
            e = em[y0 - y:y1 - y, x0 - x:x1 - x] * emscale
            self.em[y0:y1, x0:x1] = self.em[y0:y1, x0:x1] * (1 - al) + e * al
        else:
            self.em[y0:y1, x0:x1] *= (1 - al)

    def blit_c(self, sprt, cx, by, **kw):
        """blit sprite tuple (rgba, em) anchored at bottom-centre."""
        rgba, em = sprt
        self.blit(rgba, cx - rgba.shape[1] // 2, by - rgba.shape[0], em, **kw)

    def fill_rect(self, x, y, w, h, col, alpha=1.0):
        x0, y0, x1, y1 = max(0, x), max(0, y), min(self.w, x + w), min(self.h, y + h)
        self.rgb[y0:y1, x0:x1] = self.rgb[y0:y1, x0:x1] * (1 - alpha) + np.asarray(col, np.float32) * alpha
        self.a[y0:y1, x0:x1] = 1

    def add_em(self, x, y, col):
        if 0 <= x < self.w and 0 <= y < self.h:
            self.em[y, x] += col

def shadow_sprite(w, h, alpha=110):
    yy, xx = np.mgrid[0:h, 0:w]
    dx = (xx + .5 - w / 2) / (w / 2); dy = (yy + .5 - h / 2) / (h / 2)
    m = dx * dx + dy * dy <= 1
    s = np.zeros((h, w, 4), np.float32); s[..., 3] = m * alpha
    s[..., :3] = (6, 4, 10)
    return s

def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

def up(arr, k):
    return np.repeat(np.repeat(arr, k, 0), k, 1)

def blur(arr, r):
    """Gaussian blur on float HxWx3 via PIL per channel (handles >255 by scaling)."""
    mx = max(float(arr.max()), 1.0)
    out = []
    for c in range(arr.shape[2]):
        im = Image.fromarray(np.clip(arr[..., c] / mx * 255, 0, 255).astype(np.uint8))
        out.append(np.asarray(im.filter(ImageFilter.GaussianBlur(r)), np.float32) / 255 * mx)
    return np.stack(out, -1)

def blur_f(arr, r):
    """Float gaussian blur: downsample, scipy blur, bilinear upsample."""
    from scipy.ndimage import gaussian_filter, zoom
    h, w = arr.shape[:2]
    k = max(1, int(r // 4))
    small = arr[::k, ::k].astype(np.float32) if k > 1 else arr.astype(np.float32)
    b = gaussian_filter(small, sigma=(r / k, r / k, 0))
    if k > 1:
        im = [np.asarray(Image.fromarray(b[..., c]).resize((w, h), Image.BILINEAR), np.float32) for c in range(b.shape[2])]
        b = np.stack(im, -1)
    return b

def radial(h, w, cx, cy, r, power=2.0, sx=1.0, sy=1.0):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - cx) / sx) ** 2 + ((yy - cy) / sy) ** 2) / r
    return np.clip(1 - d, 0, 1) ** power

def vignette(h, w, strength=0.5, power=2.2):
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    d = np.sqrt(((xx - w / 2) / (w / 2)) ** 2 + ((yy - h / 2) / (h / 2)) ** 2) / 1.414
    return 1 - strength * np.clip(d, 0, 1) ** power

def grade(img, lift=(0, 0, 0), gain=(1, 1, 1), gamma=1.0, sat=1.0, contrast=1.0):
    x = np.clip(img / 255, 0, None)
    x = x * np.asarray(gain, np.float32) + np.asarray(lift, np.float32) * (1 - x)
    x = np.clip(x, 0, None) ** (1 / gamma)
    lum = (x * np.array([.299, .587, .114], np.float32)).sum(-1, keepdims=True)
    x = lum + (x - lum) * sat
    x = (x - .5) * contrast + .5
    return np.clip(x * 255, 0, 255)

def tonemap_add(base, add):
    """soft additive: avoids harsh clipping."""
    s = base + add
    return 255 * (1 - np.exp(-s / 255 * 1.1)) / (1 - np.exp(-1.1)) * 0.92 + np.minimum(s, 255) * 0.08 if False else np.clip(s, 0, 255)
