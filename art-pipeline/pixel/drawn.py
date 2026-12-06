"""Drawn sprites: pixel art built from flat 2D shapes, not from a 3D render.

A sprite is a stack of shapes (polygons, ellipses, tapered limbs, strokes, single pixels) drawn back to front at
the sprite's own pixel size. Each shape is filled from a colour ramp (4-6 hand-picked, hue-shifted tones) and shaded
the way a pixel artist would, in hard bands from one light direction:

  * a lit edge on the side facing the light, a shadow band on the far side, a deep accent where the far edge ends
    (bands follow the shape's own outline, measured along the light direction);
  * cast shadows: a shape marked cast=k darkens what lies behind it for k pixels away from the light
    (a hood over a face, an arm over a robe);
  * lines: an outline outside the silhouette (dark, or 'sel-out': lighter on the lit side) and optional inner lines
    where one part overlaps another.

Shapes can carry hand-made shading too (extra polygons in a darker or lighter tone of the same ramp). Glowing ramps go
to the emissive map. Nothing here is 3D: forms read as drawn planes, not as rendered volumes.

Coordinates are pixels, y down; the sprite is w x h. Shapes are rasterised 4x supersampled and kept where at least
half covered, so edges are clean single-pixel steps."""
import math
import numpy as np
from PIL import Image, ImageDraw
from pixel.convert import to_oklab, from_oklab


def hexrgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.float32) / 255


def ramp(*stops, n=None):
    """a colour ramp from hex stops (dark to light); with n, resampled to n tones in OKLab"""
    c = np.array([hexrgb(s) for s in stops])
    if n is None or n == len(c): return c
    lab = to_oklab(c); t = np.linspace(0, 1, len(c)); tt = np.linspace(0, 1, n)
    out = np.stack([np.interp(tt, t, lab[:, i]) for i in range(3)], -1)
    return np.clip(from_oklab(out), 0, 1)


class Shape:
    def __init__(self, mask, ramp_name, tone, opts):
        self.mask = mask; self.ramp = ramp_name; self.tone = tone
        self.shade = opts.get('shade', 'band')       # 'band', 'flat' or 'rim' (lit edge only)
        self.lit = opts.get('lit', 1)                 # lit edge width in px (0: none)
        self.dark = opts.get('dark', 0.58)            # relative position along the light where the shadow starts
        self.deep = opts.get('deep', True)            # a deeper accent on the far edge
        self.cast = opts.get('cast', 0)               # px of cast shadow thrown on shapes behind
        self.line = opts.get('line', True)            # takes inner lines where something in front overlaps it
        self.group = opts.get('group', None)
        self.glow = opts.get('glow', False)
        self.outline = opts.get('outline', True)      # joins the silhouette's outline
        self.rim = opts.get('rim', False)             # takes the sprite's rim light (a second light from behind)
        self.tex = opts.get('tex', [])
        self.mk = opts.get('mk', True)                # draws inner lines on the shapes it overlaps
        self.jag = opts.get('jag', 0.12)              # 'cluster': how ragged the light/shadow boundary is
        self.nscale = opts.get('nscale', 1.2)         # 'cluster': size of the raggedness
        self.hi = opts.get('hi', None)                # 'cluster': a light cluster where rel < hi
        self.deep2 = opts.get('deep2', None)          # 'cluster': a second, darker shadow where rel > deep2
        self.gdir = opts.get('gdir', (0, -1))         # 'grad': direction in which tones rise (fire, glow)
        self.grange = opts.get('grange', None)        # 'grad': (low tone, high tone)
        self.seed = opts.get('seed', None)
        self.noff = opts.get('noff', (0, 0))         # shift of the shape's noise (texture follows a moving part)                # texture passes: mottle, streak, alt (colour patches), speck


class Sprite:
    def __init__(self, w, h, ramps, light=(-0.75, -1.0), ss=4, rim=None, k=1.0):
        """rim: (direction toward the rim light, ramp, tone, width): a coloured edge on shapes marked rim=True.
        k: draw everything k times bigger (the same design at a higher resolution)"""
        self.rim = rim; self.k = k; self.warp = None; self.noff = (0, 0)   # warp: optional (x, y) -> (x, y) applied to every coordinate
        w, h = int(round(w * k)), int(round(h * k))
        self.w, self.h, self.ss = w, h, ss
        self.ramps = {k: (ramp(*v) if isinstance(v, (list, tuple)) and isinstance(v[0], str) else np.asarray(v, np.float32))
                      for k, v in ramps.items()}
        L = np.array(light, np.float32); self.L = L / np.linalg.norm(L)   # direction toward the light (screen)
        self.shapes = []; self.glows = set(k for k in ramps if k.startswith('glow'))

    # ------------------------------------------------------------ rasterising
    def _raster(self, draw_fn):
        S = self.ss; im = Image.new('L', (self.w * S, self.h * S), 0); d = ImageDraw.Draw(im)
        draw_fn(d, S)
        a = np.asarray(im, np.float32).reshape(self.h, S, self.w, S).mean((1, 3)) / 255
        return a >= 0.5

    def _add(self, mask, r, tone, o):
        o = dict(o); o.setdefault('glow', r in self.glows); o.setdefault('noff', self.noff)
        s = Shape(mask, r, tone, o); self.shapes.append(s); return s

    def _w(self, pts):
        return [self.warp(x, y) for x, y in pts] if self.warp else list(pts)

    def poly(self, pts, r, tone=2, **o):
        k = self.k; pts = [(x * k, y * k) for x, y in self._w(pts)]
        return self._add(self._raster(lambda d, S: d.polygon([(x * S, y * S) for x, y in pts], fill=255)), r, tone, o)

    def ellipse(self, c, rx, ry, r, tone=2, **o):
        c = self._w([c])[0]; k = self.k; x, y = c[0] * k, c[1] * k; rx, ry = rx * k, ry * k
        return self._add(self._raster(lambda d, S: d.ellipse([(x - rx) * S, (y - ry) * S, (x + rx) * S, (y + ry) * S], fill=255)), r, tone, o)

    def limb(self, a, b, wa, wb, r, tone=2, cap=True, **o):
        """a tapered limb from a (width wa) to b (width wb), round ends"""
        a, b = self._w([a, b]); k = self.k; a, b = np.array(a, float) * k, np.array(b, float) * k; wa, wb = wa * k, wb * k; d = b - a; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
        pts = [a + n * wa / 2, b + n * wb / 2, b - n * wb / 2, a - n * wa / 2]
        def fn(dr, S):
            dr.polygon([(p[0] * S, p[1] * S) for p in pts], fill=255)
            if cap:
                for c, w in ((a, wa), (b, wb)):
                    dr.ellipse([(c[0] - w / 2) * S, (c[1] - w / 2) * S, (c[0] + w / 2) * S, (c[1] + w / 2) * S], fill=255)
        return self._add(self._raster(fn), r, tone, o)

    def stroke(self, pts, w, r, tone=2, **o):
        """a polyline of width w (float widths per point allowed)"""
        k = self.k; pts = [(x * k, y * k) for x, y in self._w(pts)]
        ws = [v * k for v in (w if isinstance(w, (list, tuple)) else [w] * len(pts))]
        def fn(dr, S):
            for (p, q), wa, wb in zip(zip(pts, pts[1:]), ws, ws[1:]):
                p, q = np.array(p, float), np.array(q, float); d = q - p; n = np.array([-d[1], d[0]]) / (np.linalg.norm(d) + 1e-9)
                poly = [p + n * wa / 2, q + n * wb / 2, q - n * wb / 2, p - n * wa / 2]
                dr.polygon([(v[0] * S, v[1] * S) for v in poly], fill=255)
            for p, ww in zip(pts, ws):
                if ww > 1.2: dr.ellipse([(p[0] - ww / 2) * S, (p[1] - ww / 2) * S, (p[0] + ww / 2) * S, (p[1] + ww / 2) * S], fill=255)
        return self._add(self._raster(fn), r, tone, o)

    def cut(self, shape, pts):
        """cut a hole (or a notch) out of a shape"""
        k = self.k; pts = [(x * k, y * k) for x, y in self._w(pts)]
        shape.mask &= ~self._raster(lambda d, S: d.polygon([(x * S, y * S) for x, y in pts], fill=255))

    def pix(self, pts, r, tone=2, **o):
        m = np.zeros((self.h, self.w), bool); k = self.k
        for x, y in self._w(pts):
            x, y = x * k, y * k
            if 0 <= int(y) < self.h and 0 <= int(x) < self.w: m[int(y), int(x)] = True
        o.setdefault('shade', 'flat'); o.setdefault('line', False); o.setdefault('mk', False)
        return self._add(m, r, tone, o)

    def pix_pair(self, pt, r, tone=2, **o):
        """two pixels side by side from one rounded anchor: an eye that never splits or tilts (owner, review 20261206-1303)"""
        m = np.zeros((self.h, self.w), bool); k = self.k
        x, y = self._w([pt])[0]; x, y = int(x * k), int(y * k)
        for xx in (x, x + 1):
            if 0 <= y < self.h and 0 <= xx < self.w: m[y, xx] = True
        o.setdefault('shade', 'flat'); o.setdefault('line', False); o.setdefault('mk', False)
        sh = self._add(m, r, tone, o); sh.top = True; return sh

    def tpl(self, rows, origin, key, **o):
        """a hand-pixelled template: rows of characters, key maps a character to (ramp, tone); '.' is empty"""
        x0, y0 = self._w([origin])[0]; groups = {}; wp, self.warp = self.warp, None   # templates move, never stretch
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch in key: groups.setdefault(ch, []).append((x0 + i / self.k, y0 + j / self.k))
        out = []
        for ch, pts in groups.items():
            r, t = key[ch]; out.append(self.pix(pts, r, t, **o))
        self.warp = wp
        return out

    # ------------------------------------------------------------ shading
    def _walk(self, mask, sgn, K=None):
        """steps along the light direction (sgn +1 toward the light) until each pixel leaves the mask"""
        K = K or max(self.w, self.h); H, W = mask.shape
        yy, xx = np.indices(mask.shape); dist = np.full(mask.shape, K, np.int32); alive = mask.copy()
        for k in range(1, K):
            x = np.rint(xx + sgn * self.L[0] * k).astype(int); y = np.rint(yy + sgn * self.L[1] * k).astype(int)
            inside = (x >= 0) & (x < W) & (y >= 0) & (y < H)
            m = np.zeros_like(mask); m[inside] = mask[y[inside], x[inside]]
            out = alive & ~m; dist[out] = k; alive &= m
            if not alive.any(): break
        return dist

    def _shift(self, mask, k):
        """mask moved k px away from the light"""
        H, W = mask.shape; yy, xx = np.indices(mask.shape)
        x = np.rint(xx - self.L[0] * k).astype(int); y = np.rint(yy - self.L[1] * k).astype(int)
        ok = (x >= 0) & (x < W) & (y >= 0) & (y < H); m = np.zeros_like(mask); m[ok] = mask[y[ok], x[ok]]
        return m

    def _field(self, scale, seed):
        rng = np.random.default_rng(seed); f = rng.standard_normal((self.h, self.w))
        r = max(1, int(round(scale)))
        for _ in range(2):   # box blur twice: soft blobs about scale px across
            p = np.pad(f, r, mode='wrap'); c = np.cumsum(np.cumsum(p, 0), 1)
            c = np.pad(c, ((1, 0), (1, 0)))
            f = (c[2 * r + 1:, 2 * r + 1:] - c[:-2 * r - 1, 2 * r + 1:] - c[2 * r + 1:, :-2 * r - 1] + c[:-2 * r - 1, :-2 * r - 1])[:self.h, :self.w]
        return (f - f.mean()) / (f.std() + 1e-9)

    def _field2(self, sx, sy, seed):
        """noise blurred sx px across and sy px down (sy > sx: vertical streaks, like folds in hanging cloth)"""
        rng = np.random.default_rng(seed); f = rng.standard_normal((self.h, self.w))
        for ax, r in ((1, max(1, int(round(sx)))), (0, max(1, int(round(sy))))):
            for _ in range(2):
                p = np.pad(f, [(r, r) if a == ax else (0, 0) for a in (0, 1)], mode='wrap')
                c = np.cumsum(p, ax); c = np.concatenate([np.zeros_like(np.take(c, [0], ax)), c], ax)
                n = f.shape[ax]
                f = np.take(c, np.arange(2 * r + 1, 2 * r + 1 + n), ax) - np.take(c, np.arange(0, n), ax)
        return (f - f.mean()) / (f.std() + 1e-9)

    def _roll(self, f, s):
        dx, dy = s.noff
        return np.roll(f, (int(dy), int(dx)), (0, 1)) if (dx or dy) else f

    def _clean(self, t, mask):
        """a pixel whose tone matches none of its 4 neighbours takes the most common neighbour tone (no orphans)"""
        t = t.copy()
        nb = [np.roll(t, sh, ax) for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
        nm = [np.roll(mask, sh, ax) for sh, ax in ((1, 0), (-1, 0), (1, 1), (-1, 1))]
        same = np.zeros(t.shape, np.int32); cnt = np.zeros(t.shape, np.int32)
        for a, m in zip(nb, nm): same += (a == t) & m; cnt += m
        orph = mask & (same == 0) & (cnt >= 2)
        if orph.any():
            stack = np.stack([np.where(m, a, -99) for a, m in zip(nb, nm)], -1)
            for y, x in zip(*np.nonzero(orph)):
                v = stack[y, x]; v = v[v > -99]
                if len(v): t[y, x] = np.bincount(v - v.min()).argmax() + v.min()
        return t

    def scatter(self, region, n, r, tones, seed=0, **o):
        """loose particles (dust, embers, wisps) inside a box region (x0, y0, x1, y1)"""
        rng = np.random.default_rng(seed); x0, y0, x1, y1 = region; pts = {}
        for _ in range(n):
            x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); t = tones[rng.integers(len(tones))]
            pts.setdefault(t, []).append((x, y))
            if rng.random() < 0.35: pts[t].append((x + 1, y))
        return [self.pix(p, r, t, outline=False, **o) for t, p in pts.items()]

    def _texture(self, t, s, tx, vis, rmap, i):
        kind = tx['kind']; seed = tx.get('seed', i * 7 + 3); k = self.k
        if kind == 'mottle':            # patches a tone up and a tone down
            f = self._roll(self._field(tx.get('scale', 2) * k, seed), s); thr = tx.get('thr', 0.9)
            up, dn = tx.get('up', True), tx.get('down', True)
            if up: t = np.where(vis & (f > thr), t + 1, t)
            if dn: t = np.where(vis & (f < -thr), t - 1, t)
        elif kind == 'folds':           # vertical fold clusters in hanging cloth: a tone up on the ridges, down in the valleys
            f = self._roll(self._field2(tx.get('sx', 1) * k, tx.get('sy', 5) * k, seed), s); thr = tx.get('thr', 0.8)
            if tx.get('up', True): t = np.where(vis & (f > thr), t + 1, t)
            if tx.get('down', True): t = np.where(vis & (f < -thr), t - 1, t)
            t = np.where(vis, self._clean(t, vis), t)
        elif kind == 'alt':             # patches drawn from another ramp (colour variation)
            if 'sy' in tx: f = self._roll(self._field2(tx.get('sx', 1.5) * k, tx['sy'] * k, seed), s)
            else: f = self._roll(self._field(tx.get('scale', 3) * k, seed), s)
            sel = vis & (f > tx.get('thr', 0.5))
            if i in rmap: sel = sel | rmap[i][1]
            rmap[i] = (tx['ramp'], sel)
        elif kind in ('streak', 'speck'):
            rng = np.random.default_rng(seed); ys, xs = np.nonzero(vis)
            if not len(ys): return t
            n = int(tx.get('n', 10) * (k if kind == 'streak' else k * k)); dt = tx.get('dt', -1)
            d = np.array(tx.get('dir', (0, 1)), float); d /= np.linalg.norm(d)
            lo, hi = tx.get('len', (3, 8)); jit = tx.get('jitter', 0.25)
            t = t.copy()
            for j in rng.integers(0, len(ys), n):
                y, x = float(ys[j]), float(xs[j])
                L = 1 if kind == 'speck' else int(rng.integers(lo, hi + 1) * k)
                dd = d + rng.normal(0, jit, 2)
                for q in range(L):
                    yi, xi = int(round(y + dd[1] * q)), int(round(x + dd[0] * q))
                    if 0 <= yi < self.h and 0 <= xi < self.w and vis[yi, xi]: t[yi, xi] += dt
        return t

    def render(self, outline='dark', inner=True, outline_col=None, selout_k=1, halo=0.0, dither=False, deep_k=2):
        H, W = self.h, self.w
        owner = np.full((H, W), -1, np.int32)
        for i, s in enumerate(self.shapes): owner[s.mask] = i
        for i, s in enumerate(self.shapes):                                # shapes marked top (a raised eye) stay on top
            if getattr(s, 'top', False): owner[s.mask] = i
        tone = np.zeros((H, W), np.int32); rmap = {}
        for i, s in enumerate(self.shapes):
            vis = owner == i
            if not vis.any(): continue
            n = len(self.ramps[s.ramp]); t = np.full((H, W), s.tone, np.int32)
            if s.shade == 'cluster' and not s.glow:
                f = self._walk(s.mask, +1); e = self._walk(s.mask, -1)
                rel = f / np.maximum(f + e, 1) + self._roll(self._field(s.nscale * self.k, s.seed if s.seed is not None else i * 13 + 1), s) * s.jag
                t = np.where(rel > s.dark, t - 1, t)
                if s.deep2 is not None: t = np.where(rel > s.deep2, t - 1, t)
                if s.hi is not None: t = np.where(rel < s.hi, t + 1, t)
                t = self._clean(t, s.mask)
            elif s.shade == 'grad':
                ys, xs = np.nonzero(s.mask); d = np.array(s.gdir, float); d /= np.linalg.norm(d)
                yy, xx = np.indices((H, W)); u = xx * d[0] + yy * d[1]
                lo_, hi_ = u[s.mask].min(), u[s.mask].max(); u = (u - lo_) / max(hi_ - lo_, 1)
                u = u + self._roll(self._field(s.nscale * self.k, s.seed if s.seed is not None else i * 13 + 1), s) * s.jag
                a_, b_ = s.grange or (0, n - 1)
                t = np.clip(np.floor(a_ + u * (b_ - a_ + 1)), a_, b_).astype(np.int32)
                t = self._clean(t, s.mask)
            if s.shade in ('band', 'rim') and not s.glow:
                f = self._walk(s.mask, +1); e = self._walk(s.mask, -1)
                rel = f / np.maximum(f + e, 1)
                if s.shade == 'band':
                    sh = rel > s.dark
                    if dither:
                        yy, xx = np.indices((H, W)); edge = np.abs(rel - s.dark) < 0.06
                        sh = np.where(edge, ((yy + xx) % 2 == 0), sh)
                    t = np.where(sh, t - 1, t)
                    if s.deep: t = np.where((e <= 1) & (rel > 0.75) & (f + e > 4), s.tone - deep_k, t)
                if s.lit: t = np.where((f <= s.lit) & (f + e > 2), s.tone + 1, t)
            for tx in s.tex: t = self._texture(t, s, tx, vis, rmap, i)
            tone[vis] = np.clip(t[vis], 0, n - 1)
        # cast shadows from shapes in front
        for j, s in enumerate(self.shapes):
            if not s.cast: continue
            cm = np.zeros((H, W), bool)
            for k in range(1, s.cast + 1): cm |= self._shift(s.mask, k)
            hit = cm & (owner >= 0) & (owner < j) & ~s.mask
            for i in np.unique(owner[hit]):
                if self.shapes[i].glow or (s.group is not None and self.shapes[i].group == s.group): continue
                sel = hit & (owner == i); tone[sel] = np.maximum(tone[sel] - 1, 0)
        # inner lines: the back part darkens where a front part of another group overlaps it
        if inner:
            line = np.zeros((H, W), bool)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                no = np.roll(owner, (dy, dx), (0, 1))
                line |= (owner >= 0) & (no > owner)
            for i, s in enumerate(self.shapes):
                if not s.line or s.glow: continue
                sel = line & (owner == i)
                if not sel.any(): continue
                # only against other groups
                ok = np.zeros_like(sel)
                for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                    no = np.roll(owner, (dy, dx), (0, 1))
                    gi = s.group
                    ok |= sel & (no > i) & np.array([[(self.shapes[v].mk and (gi is None or self.shapes[v].group != gi)) if v >= 0 else False
                                                       for v in row] for row in no])
                tone[ok] = 0
        rgb = np.zeros((H, W, 3), np.float32); glow = np.zeros((H, W), bool)
        for i, s in enumerate(self.shapes):
            vis = owner == i
            if vis.any():
                R = self.ramps[s.ramp]; rgb[vis] = R[np.clip(tone[vis], 0, len(R) - 1)]
                if i in rmap:
                    alt, sel = rmap[i]; sel = sel & vis; R2 = self.ramps[alt]
                    rgb[sel] = R2[np.clip(tone[sel], 0, len(R2) - 1)]
                if s.glow: glow |= vis
        if self.rim:
            rd, rr, rt, rw = self.rim; keep = self.L
            self.L = np.array(rd, np.float32) / np.linalg.norm(rd)
            for i, s in enumerate(self.shapes):
                if not s.rim: continue
                f2 = self._walk(s.mask, +1)
                sel = (owner == i) & (f2 <= rw)
                rgb[sel] = self.ramps[rr][rt]
            self.L = keep
        solid = owner >= 0
        if halo > 0 and glow.any():
            near = np.zeros_like(glow)
            for dy in (-1, 0, 1):
                for dx in (-1, 0, 1): near |= np.roll(glow, (dy, dx), (0, 1))
            spill = near & solid & ~glow
            gc = rgb[glow].mean(0); rgb[spill] = rgb[spill] * (1 - halo) + gc * halo
        # outline
        pad = 1; sol = np.pad(solid, pad); col = np.pad(rgb, ((pad, pad), (pad, pad), (0, 0)))
        own = np.pad(owner, pad, constant_values=-1); tn = np.pad(tone, pad)
        if outline:
            ring = np.zeros_like(sol); src = np.full(sol.shape, -1, np.int32); lit_side = np.zeros_like(sol)
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                ns = np.roll(sol, (dy, dx), (0, 1)); no = np.roll(own, (dy, dx), (0, 1))
                new = ~sol & ns & (src < 0); src[new] = no[new]; ring |= ~sol & ns
                # the neighbour inside lies at (-dy, -dx) from the ring pixel; the ring is on the lit side if it points toward the light
                if (-dx * self.L[0] + -dy * self.L[1]) < -0.3: lit_side |= new
            for q in zip(*np.nonzero(ring)):
                s = self.shapes[src[q]]
                if not s.outline: continue
                R = self.ramps[s.ramp]
                if outline_col is not None and not (outline == 'selout' and lit_side[q]):
                    col[q] = hexrgb(outline_col)
                elif outline == 'selout' and lit_side[q]:
                    col[q] = R[min(selout_k, len(R) - 1)]
                else:
                    c = to_oklab(R[0][None])[0]; c[0] *= 0.6; c[1:] *= 0.7; col[q] = np.clip(from_oklab(c[None])[0], 0, 1)
            alpha = sol | (ring & (np.array([[self.shapes[v].outline if v >= 0 else False for v in row] for row in src])))
        else:
            alpha = sol
        gl = np.pad(glow, pad)
        rgba = np.dstack([(col * 255 + .5).astype(np.uint8), (alpha * 255).astype(np.uint8)]); rgba[~alpha] = 0
        e = np.zeros_like(col); e[gl] = col[gl]
        return Image.fromarray(rgba, 'RGBA'), Image.fromarray((e * 255 + .5).astype(np.uint8))


def preview(img, k=6, bg=(40, 44, 56)):
    b = Image.new('RGBA', img.size, bg + (255,)); b.alpha_composite(img)
    return b.convert('RGB').resize((img.width * k, img.height * k), Image.NEAREST)
