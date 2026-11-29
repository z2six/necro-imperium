import numpy as np, math, os, json
from PIL import Image
from core import *
from scene import *
from ui import *
import sprites as S
import font as F

ENEMY_FNS = {S.militia, S.footman, S.crossbowman, S.priest, S.hound, S.boss_knight}

class AssetLog:
    """Collects every rendered asset so each mockup can export an asset sheet + manifest."""
    def __init__(self, name):
        self.name = name; self.items = []
    def add(self, cat, label, rgba):
        self.items.append((cat, label, rgba))
        return rgba

def mk(fn, T, log=None, label=None, rs=None, **kw):
    rs = rs or {}
    sb, m = fn(T, **kw)
    if fn in ENEMY_FNS: sb.flip()
    rgba, em = sb.render(m.mats, **rs)
    if log is not None: log.add('units' if fn not in ENEMY_FNS else 'enemies', label or fn.__name__, rgba)
    return rgba, em

def mkp(fn, T, log=None, label=None, rs=None, cat='props', **kw):
    rs = rs or {}
    sb, m = fn(T, **kw)
    rgba, em = sb.render(m.mats, **rs)
    if log is not None: log.add(cat, label or fn.__name__, rgba)
    return rgba, em

def flipx(sp):
    return sp[0][:, ::-1].copy(), sp[1][:, ::-1].copy()

def sheet(log, path, bg=(24, 20, 30), scale=4, maxw=470, title=None):
    """Contact sheet of every asset in a mockup, grouped by category, nearest-neighbour upscaled."""
    cats = {}
    for cat, label, rgba in log.items:
        cats.setdefault(cat, []).append((label, rgba))
    order = ['structures', 'units', 'enemies', 'props', 'vfx', 'icons', 'ui']
    blocks = []; y = 4; W = maxw
    for cat in sorted(cats, key=lambda c: order.index(c) if c in order else 99):
        items = sorted(cats[cat], key=lambda t: -t[1].shape[0]) if cat not in ('icons',) else cats[cat]
        x = 4; rowh = 0; placed = []
        yt = y; y += 13
        for label, rgba in items:
            h, w = rgba.shape[:2]
            if x + w + 4 > W:
                x = 4; y += rowh + 5; rowh = 0
            placed.append((x, y, label, rgba)); x += w + 5; rowh = max(rowh, h)
        y += rowh + 8
        blocks.append((cat, yt, placed))
    H = y + 2
    ui = UI(W, H); ui.rgb[:] = bg; ui.a[:] = 1
    for cat, yt, placed in blocks:
        ui.text(cat.upper(), 4, yt, fill=(255, 214, 120), outline=None)
        ui.rgb[yt + 9, 4:W - 4] = (60, 50, 70)
        for x, yy, label, rgba in placed:
            h, w = rgba.shape[:2]
            chk = ((np.add.outer(np.arange(h) // 4, np.arange(w) // 4)) % 2)[..., None] == 0
            ui.rgb[yy:yy + h, x:x + w] = np.where(chk, (34, 30, 42), (40, 36, 50))
            ui.blit(rgba, x, yy)
    img = up(ui.rgb, scale)
    to_img(img).save(path)
    # export every asset as an individual native-resolution RGBA PNG + manifest
    d = os.path.join(os.path.dirname(path), 'assets'); os.makedirs(d, exist_ok=True)
    man = {}; seen = set()
    for cat, label, rgba in log.items:
        slug = ''.join(c if c.isalnum() else '_' for c in label.lower()).strip('_')
        fn = f'{cat}__{slug}.png'
        if fn in seen: continue
        seen.add(fn)
        Image.fromarray(np.clip(rgba, 0, 255).astype(np.uint8), 'RGBA').save(os.path.join(d, fn))
        man.setdefault(cat, []).append(label)
    json.dump(man, open(os.path.join(os.path.dirname(path), 'manifest.json'), 'w'), indent=1)
    return img

class Stages:
    """Captures the scene at each build step -> breakdown strip proving the screenshot is assembled from layers."""
    def __init__(self): self.s = []
    def world(self, name, wd):
        self.s.append((name, up(np.clip(wd.rgb, 0, 255), wd.k).copy()))
    def hi(self, name, img):
        self.s.append((name, np.clip(img, 0, 255).copy()))
    def save(self, path, cols=3, tw=640):
        from PIL import Image as I
        ims = []
        for name, im in self.s:
            p = to_img(im); r = tw / p.width
            p = p.resize((tw, int(p.height * r)), I.LANCZOS)
            ims.append((name, np.asarray(p, np.float32)))
        th = max(a.shape[0] for _, a in ims)
        rows = (len(ims) + cols - 1) // cols
        out = np.zeros((rows * (th + 40) + 10, cols * (tw + 10) + 10, 3), np.float32) + (18, 15, 24)
        for i, (name, a) in enumerate(ims):
            r, c = divmod(i, cols)
            x, y = 10 + c * (tw + 10), 10 + r * (th + 40)
            out[y + 30:y + 30 + a.shape[0], x:x + a.shape[1]] = a
            t = F.render_text(f'{i + 1}. {name}'.upper(), (255, 214, 120), None, None, None, False, 3, 1)
            hh, ww = t.shape[:2]; ww = min(ww, out.shape[1] - x)
            al = t[:hh, :ww, 3:4] / 255
            out[y:y + hh, x:x + ww] = out[y:y + hh, x:x + ww] * (1 - al) + t[:hh, :ww, :3] * al
        to_img(out).save(path)

def vfx_samples(log, cols):
    """Render standalone VFX sprites for the sheet. cols: dict of colours."""
    for name, fn in (('slash arc', lambda w: slash_arc(w, 14, 14, 12, -1.9, .4, cols['slash'], thick=3)),
                     ('impact burst', lambda w: burst(w, 14, 14, 11, cols['burst'], seed=2)),
                     ('soul bolt', lambda w: bolt(w, 1, 14, 27, 14, cols['bolt'], core=(240, 255, 250), trail=2.5)),
                     ('harvest ring', lambda w: ring(w, 14, 14, 11, 4, cols['ring'], em=.9)),
                     ('holy bolt', lambda w: bolt(w, 1, 14, 27, 14, cols['holy'], core=(255, 255, 230), trail=2))):
        w = World(28, 28, 1); fn(w)
        a = (w.rgb.max(-1) > 8).astype(np.float32) * 255
        log.add('vfx', name, np.dstack([w.rgb, a]))

def soul_trail(pts_list, x0, y0, x1, y1, k, n=18, col=(110, 255, 210), seed=0, arc=-30, size=None):
    rng = np.random.default_rng(seed)
    size = size or k
    for i in range(n):
        t = i / n
        x = x0 + (x1 - x0) * t; y = y0 + (y1 - y0) * t + math.sin(t * math.pi) * arc
        a = (1 - t) ** .5
        pts_list.append((x * k + rng.normal(0, 2), y * k + rng.normal(0, 2), size, tuple(np.asarray(col) * (.4 + .6 * a)), .9 * a))

def motes(pts, W, H, n, ys, col, k, seed=0, glow=.7, size=None):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        x = rng.uniform(0, W); y = rng.uniform(*ys)
        s = size or k
        pts.append((x, y, s, tuple(np.asarray(col) * rng.uniform(.5, 1)), glow * rng.uniform(.4, 1)))

def slash_arc(wd, cx, cy, r, a0, a1, col, thick=2, em=1.2):
    for i in range(60):
        t = i / 59
        a = a0 + (a1 - a0) * t
        w = thick * math.sin(t * math.pi)
        for j in range(int(w) + 1):
            rr = r - j
            x = int(cx + math.cos(a) * rr); y = int(cy + math.sin(a) * rr * .8)
            if 0 <= x < wd.w and 0 <= y < wd.h:
                c = np.asarray(col, np.float32) * (0.6 + 0.4 * t)
                wd.rgb[y, x] = np.minimum(255, wd.rgb[y, x] * .3 + c)
                wd.em[y, x] += c * em
                wd.lit[y, x] = 0

def bolt(wd, x0, y0, x1, y1, col, core=(255, 255, 255), em=1.2, trail=1.0, width=1):
    n = int(max(abs(x1 - x0), abs(y1 - y0))) + 1
    for i in range(n):
        t = i / max(1, n - 1)
        x = int(x0 + (x1 - x0) * t); y = int(y0 + (y1 - y0) * t)
        c = np.asarray(col, np.float32) * (t ** trail)
        if t > .85: c = np.asarray(core, np.float32)
        for dy in range(-(width // 2), width // 2 + 1):
            if 0 <= x < wd.w and 0 <= y + dy < wd.h:
                wd.rgb[y + dy, x] = np.maximum(wd.rgb[y + dy, x], c)
                wd.em[y + dy, x] += c * em; wd.lit[y + dy, x] = 0

def burst(wd, cx, cy, r, col, em=1.0, rays=10, seed=0):
    rng = np.random.default_rng(seed)
    for i in range(rays):
        a = i / rays * math.tau + rng.uniform(-.2, .2)
        L = r * rng.uniform(.5, 1)
        for j in range(int(L)):
            x = int(cx + math.cos(a) * j); y = int(cy + math.sin(a) * j)
            if 0 <= x < wd.w and 0 <= y < wd.h:
                c = np.asarray(col, np.float32) * (1 - j / L)
                wd.rgb[y, x] = np.maximum(wd.rgb[y, x], c); wd.em[y, x] += c * em; wd.lit[y, x] = 0
    for y in range(int(cy - 2), int(cy + 3)):
        for x in range(int(cx - 2), int(cx + 3)):
            if (x - cx) ** 2 + (y - cy) ** 2 <= 5 and 0 <= x < wd.w and 0 <= y < wd.h:
                wd.rgb[y, x] = (255, 255, 255); wd.em[y, x] += np.asarray(col) * em * 1.2; wd.lit[y, x] = 0

def ring(wd, cx, cy, rx, ry, col, em=1.0, thick=1):
    for i in range(int(rx * 8)):
        a = i / (rx * 8) * math.tau
        for t in range(thick):
            x = int(cx + math.cos(a) * (rx - t)); y = int(cy + math.sin(a) * (ry - t * ry / rx))
            if 0 <= x < wd.w and 0 <= y < wd.h:
                wd.rgb[y, x] = np.maximum(wd.rgb[y, x], col); wd.em[y, x] += np.asarray(col, np.float32) * em; wd.lit[y, x] = 0

def hp_pip(ui, x, y, w, frac, col=(220, 60, 70), back=(20, 10, 14)):
    ui.rgb[y:y + 3, x:x + w] = (8, 4, 8); ui.a[y:y + 3, x:x + w] = 1
    ui.rgb[y + 1, x + 1:x + w - 1] = back
    fw = int((w - 2) * frac)
    ui.rgb[y + 1, x + 1:x + 1 + fw] = col

def save_hd(img, path):
    to_img(img).save(path)
