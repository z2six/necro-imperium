"""Glimpse actors: small characters and creatures that move through a stage (walk in, run across, rise from water),
drawn as pixel art at the backdrop's density and lit by the place they are in.

A Glimpse is a timeline of frames. Each frame lists draws: (sprite name, frame index, x, y). The sprites are kept as
strips, one per animation, so the game draws them at the timeline's positions. Pixels of the backdrop that stand in
front of the actor (a wall it peeps from behind, the water it rises out of) are given as `front`, a cutout drawn after
the sprites.

Format (`<stem>.glimpse.json`, kind "actor", MADD 2.7):
  sprites   {name: {png, em, w, h, frames, over}} strips, frames side by side, transparent background; `over`: drawn
            above `front` (the sprite has come out in front of it);
            `clip` [x, y, w, h]: drawn only inside that box (a figure inside a window); `z`: layer, lower first
            (default 0; draws within a frame are drawn in z order, then list order)
  front     {png, x, y} or absent              backdrop cutout drawn over the sprites
  peek      {fps, frames: [[draw, ...], ...], clickable: [i...], loop: [a, b] or absent, hit: [dx, dy, w, h]}
            draw = {s, f, x, y}; an empty list is an empty frame. `loop`: frames a..b repeat until the click
            (an actor that stays). `hit` is relative to the first draw of the clicked frame.
  startle   {fps, frames: [[draw...]...]}      draws are RELATIVE to the first draw of the clicked peek frame
  keepsake  {id, png, dx, dy}                  where the keepsake lies, relative the same way
  variants  [{name, peek, startle, keepsake}]  instead of one peek/startle/keepsake: several versions sharing the
            sprites (the farm runner: full bucket one way, empty the other); the game picks one each time
"""
import os, json
import numpy as np
from PIL import Image


def hx(h):
    """'#rrggbb' or '#rrggbbaa'"""
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in range(0, len(h), 2)], np.float32)


def grid(rows, pal, emit=''):
    """char rows -> (rgba uint8, emit mask)"""
    H, W = len(rows), max(len(r) for r in rows)
    a = np.zeros((H, W, 4), np.uint8); e = np.zeros((H, W), bool)
    for j, r in enumerate(rows):
        for i, ch in enumerate(r):
            if ch in '. ': continue
            v = np.asarray(pal[ch], np.float32)
            a[j, i, :3] = np.clip(v[:3], 0, 255).astype(np.uint8); a[j, i, 3] = int(v[3]) if len(v) > 3 else 255
            e[j, i] = ch in emit
    return a, e


def mirror(rows): return [r[::-1] for r in rows]


def halo(r, colour, amax):
    """a soft round glow (rgba, emit mask), radius r px, alpha amax at the centre falling off to 0"""
    n = 2 * r + 1; yy, xx = np.mgrid[0:n, 0:n] - r
    d = np.sqrt(xx ** 2 + yy ** 2) / r
    a = np.clip(1 - d, 0, 1) ** 1.6 * amax
    q = np.round(a / 255 * 6) / 6 * 255                       # stepped, like the disc halos (MADD 6)
    img = np.zeros((n, n, 4), np.uint8); img[..., :3] = hx(colour)[:3]; img[..., 3] = q.astype(np.uint8)
    return img, img[..., 3] > 0


def lit(pal, light, k=0.35, keep=''):
    """tint a palette towards the place's light colour (multiply blend at strength k); keys in `keep` stay as drawn"""
    L = hx(light) / 255.0
    out = {}
    for c, v in pal.items():
        v = hx(v) if isinstance(v, str) else v
        rgb = v[:3] if c in keep else v[:3] * ((1 - k) + k * L * 1.6)
        out[c] = np.concatenate([rgb, v[3:]])
    return out


class Stage:
    def __init__(self, png, em_png, canvas):
        self.BG = np.array(Image.open(png).convert('RGB')); self.BGE = np.array(Image.open(em_png).convert('RGB'))
        self.C = canvas                                       # x0, y0, x1, y1: the part of the stage the Glimpse uses
        self.FRONT = np.zeros(self.BG.shape[:2], bool)
        self.lib = {}                                          # name -> list of (rgba, emit)
        self.over = set()                                      # sprites drawn above `front` (they are in front of it)
        self.clip = {}                                         # name -> (x, y, w, h): drawn only inside that box
        self.z = {}                                            # name -> layer (default 0); lower is drawn first

    def add(self, name, frames, pal, emit=''):
        self.lib[name] = [grid(f, pal, emit) for f in frames]

    def add_img(self, name, imgs):
        self.lib[name] = imgs

    def render(self, draws, front=True):
        cx0, cy0, cx1, cy1 = self.C
        img = self.BG.copy(); em = self.BGE.copy()
        for s, f, x, y in sorted(draws, key=lambda d: self.z.get(d[0], 0)):
            a, e = self.lib[s][f]
            H, W = a.shape[:2]
            kx, ky, kw, kh = self.clip.get(s, (-9999, -9999, 99999, 99999))
            for j in range(H):
                Y = y + j
                if not cy0 <= Y < cy1: continue
                for i in range(W):
                    X = x + i
                    if not cx0 <= X < cx1 or a[j, i, 3] == 0: continue
                    if not (kx <= X < kx + kw and ky <= Y < ky + kh): continue
                    if front and s not in self.over and self.FRONT[Y, X]: continue
                    al = a[j, i, 3] / 255.0
                    img[Y, X] = (a[j, i, :3] * al + img[Y, X] * (1 - al)).astype(np.uint8)
                    em[Y, X] = a[j, i, :3] if e[j, i] else (em[Y, X] * (1 - al)).astype(np.uint8)
        return img[cy0:cy1, cx0:cx1], em[cy0:cy1, cx0:cx1]

    def write(self, out, stem, peek, clickable, startle, keepsake, hit, loop=None, note='', variants=None):
        """peek: [[(s,f,x,y)...]...] absolute; startle: [[...]...] absolute for ONE click frame `keepsake['click']`;
        written relative to that click frame's first draw. variants: a list of dicts (name, peek, click, stl, ks, hit,
        loop): several Glimpses sharing the sprites (the game picks one each time); written as `variants`."""
        os.makedirs(out, exist_ok=True)
        V = variants or [dict(name=None, peek=peek, click=clickable, stl=startle, ks=keepsake, hit=hit, loop=loop)]
        used = sorted({d[0] for v in V for fr in v['peek'] + v['stl'] for d in fr})
        J = dict(kind='actor', note=note, sprites={})
        for s in used:
            fr = self.lib[s]; H = max(a.shape[0] for a, _ in fr); W = max(a.shape[1] for a, _ in fr)
            col = np.zeros((H, W * len(fr), 4), np.uint8); emc = np.zeros_like(col)
            for i, (a, e) in enumerate(fr):
                col[:a.shape[0], i * W:i * W + a.shape[1]] = a
                emc[:a.shape[0], i * W:i * W + a.shape[1]][e] = a[e]
            Image.fromarray(col).save(f'{out}/{s}_col.png'); Image.fromarray(emc).save(f'{out}/{s}_em.png')
            J['sprites'][s] = dict(png=f'{s}_col.png', em=f'{s}_em.png', w=int(W), h=int(H), frames=len(fr))
            if s in self.over: J['sprites'][s]['over'] = True
            if s in self.clip: J['sprites'][s]['clip'] = [int(v) for v in self.clip[s]]
            if s in self.z: J['sprites'][s]['z'] = int(self.z[s])
        if self.FRONT.any():
            ys, xs = np.nonzero(self.FRONT); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            cut = np.dstack([self.BG[y0:y1, x0:x1], (self.FRONT[y0:y1, x0:x1] * 255).astype(np.uint8)])
            Image.fromarray(cut).save(f'{out}/front.png'); J['front'] = dict(png='front.png', x=int(x0), y=int(y0))
        D = lambda d: dict(s=d[0], f=int(d[1]), x=int(d[2]), y=int(d[3]))
        parts = []
        for v in V:
            P = {}
            if v['name']: P['name'] = v['name']
            P['peek'] = dict(fps=10, frames=[[D(d) for d in fr] for fr in v['peek']], clickable=v['click'], hit=v['hit'])
            if v.get('loop'): P['peek']['loop'] = v['loop']
            ks = v['ks']; c = ks['click']; ox, oy = v['peek'][c][0][2], v['peek'][c][0][3]
            P['startle'] = dict(fps=10, frames=[[dict(s=d[0], f=int(d[1]), x=int(d[2] - ox), y=int(d[3] - oy)) for d in fr]
                                                for fr in v['stl']])
            kp = 'keepsake.png' if not v['name'] else f"keepsake_{v['name']}.png"
            Image.fromarray(ks['img']).save(f'{out}/{kp}')
            P['keepsake'] = dict(id=ks['id'], png=kp, dx=int(ks['x'] - ox), dy=int(ks['y'] - oy))
            parts.append(P)
        if variants: J['variants'] = parts
        else: J.update(parts[0])
        json.dump(J, open(f'{out}/{stem}.glimpse.json', 'w'), indent=1)


def gif(frames, path, k=4, hold_last=0):
    fr = [Image.fromarray(np.kron(f[0], np.ones((k, k, 1), np.uint8))) for f in frames]
    fr[0].save(path, save_all=True, append_images=fr[1:] + [fr[-1]] * hold_last, duration=100, loop=0, optimize=False)


def sheet(frames, path, k=4, cols=8):
    tiles = [np.kron(f[0], np.ones((k, k, 1), np.uint8)) for f in frames]
    pad = np.zeros_like(tiles[0])
    rows = [np.hstack(tiles[i:i + cols] + [pad] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    Image.fromarray(np.vstack(rows)).save(path)
