"""A reusable Glimpse: a figure in a lit opening (a window, a doorway) peeks out, looks left and right and ducks away;
on a click it startles (a "!" over it), lets its Keepsake fall, and ducks out of sight, leaving the item lying below.

The figure is drawn as pixel art at the backdrop's own density, backlit by the opening: a dark silhouette with a thin rim
of the opening's own light colour and a couple of lit pixels (eyes, a hand) in the room's light. Only the opening's lit
pixels are covered (the figure stands inside it), except rows marked as leaning out over the sill. The item is drawn
in its own colours and falls out of the opening along a short arc to where it lands.

Writes, in the Frostgrave format (MADD 2.7): <stem>.glimpse.json with peek (clickable frames, hit_box), startle and
keepsake, and the strips glimpse_peek_col/em.png, glimpse_startle_col/em.png, glimpse_keepsake.png.
A spec is a dict: see tools/fx/glimpses_ag.py for the four Ashen Hamlet and Greywall Glimpses."""
import os, json, math
import numpy as np
from PIL import Image


def hx(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], np.uint8)


BANG = [".e.", "eEe", "eEe", "eEe", ".e.", "eEe", ".e."]


def rimify(sprite):
    """backlit: a silhouette pixel ('k') with empty space above it or beside it catches the opening's light ('r')"""
    g = [list(r) for r in sprite]; H, W = len(g), len(g[0])
    out = [r[:] for r in g]
    for y in range(H):
        for x in range(W):
            if g[y][x] != 'k': continue
            up = y == 0 or g[y - 1][x] == '.'
            side = (x == 0 or g[y][x - 1] == '.') or (x == W - 1 or g[y][x + 1] == '.')
            if up or (side and y < H * 0.6): out[y][x] = 'r'
    return [''.join(r) for r in out]


class Glimpse:
    def __init__(self, bg_png, em_png, spec):
        self.S = spec
        spec['poses'] = {k: rimify(v) for k, v in spec['poses'].items()}
        self.BG = np.array(Image.open(bg_png).convert('RGB')); self.BGE = np.array(Image.open(em_png).convert('RGB'))
        x0, y0, x1, y1 = spec['opening']                                  # the lit opening's bounding box
        L = self.BG.astype(np.float32).mean(-1)
        self.OPEN = np.zeros(L.shape, bool)
        litm = np.zeros(L.shape, bool); litm[y0:y1, x0:x1] = L[y0:y1, x0:x1] > spec.get('lit', 110)
        self.OPEN[y0:y1, x0:x1] = True                                    # the whole opening: the figure stands in it
        lit = self.BG[litm].astype(np.float32)
        glow = lit.mean(0)
        self.PAL = {'k': hx(spec.get('dark', '#1c1418')), 'K': hx(spec.get('dark2', '#2e2228')),
                    'r': np.clip(glow * 0.78, 0, 255).astype(np.uint8), 'R': np.clip(glow * 1.0, 0, 255).astype(np.uint8),
                    'e': hx('#24161e'), 'E': hx('#fff6ea')}
        for k, v in spec.get('pal', {}).items(): self.PAL[k] = hx(v)
        self.EMIT = set(spec.get('emit', ''))
        cx0, cy0, cx1, cy1 = spec['canvas']
        self.C = (cx0, cy0, cx1, cy1)

    # ---------------------------------------------------------------- drawing
    def put(self, img, em, sprite, x, y, clip=None, out_rows=0):
        """clip: draw only on opening pixels, except the sprite's last out_rows rows... (None: draw anywhere)"""
        cx0, cy0, cx1, cy1 = self.C
        for j, row in enumerate(sprite):
            for i, ch in enumerate(row):
                if ch == '.': continue
                X, Y = x + i, y + j
                if not (cx0 <= X < cx1 and cy0 <= Y < cy1): continue
                if clip is not None and not clip[Y, X]: continue
                img[Y, X] = self.PAL[ch]
                em[Y, X] = self.PAL[ch] if ch in self.EMIT else (0, 0, 0)

    def figure_clip(self, lean):
        """the opening, plus `lean` rows of the sill under it (a figure leaning out over the sill)"""
        m = self.OPEN.copy()
        if lean:
            ys, xs = np.nonzero(self.OPEN); yb = ys.max()
            for d in range(1, lean + 1):
                m[yb + d, xs.min():xs.max() + 1] = True
        return m

    def frame(self, fig=None, fx=0, fy=0, item=None, ix=0, iy=0, extra=(), lean=0, item_clip=False):
        img = self.BG.copy(); em = self.BGE.copy()
        if fig is not None:
            self.put(img, em, fig, fx, fy, clip=self.figure_clip(lean))
        if item is not None:
            self.put(img, em, item, ix, iy, clip=self.figure_clip(lean) if item_clip else None)
        for spr, x, y in extra: self.put(img, em, spr, x, y)
        cx0, cy0, cx1, cy1 = self.C
        return img[cy0:cy1, cx0:cx1], em[cy0:cy1, cx0:cx1]

    # ---------------------------------------------------------------- the two animations
    def build(self):
        S = self.S; P = S['poses']; ax, ay = S['anchor']              # the figure's top-left when fully in view
        hold = S['hold']                                                # where the held item sits, relative to the anchor
        lean = S.get('lean', 0)
        peek, click = [], []
        def add(pose, dy, look_dx=0, held=True, clickable=False, n=1, it=None):
            for _ in range(n):
                spr = P[pose]
                itm = S['items'][it or 'held'] if held else None
                peek.append(self.frame(spr, ax + look_dx, ay + dy, itm, ax + look_dx + hold[0], ay + dy + hold[1], lean=lean,
                                       item_clip=True))
                click.append(clickable)
        rise = S.get('rise', 6)
        for d in (rise, rise * 2 // 3, rise // 3): add('front', d, held=False)
        add('front', 1, clickable=True, n=2)
        seq = S.get('look', [('left', -1, 7), ('front', 0, 3), ('right', 1, 7), ('front', 0, 3)])
        for pose, dx, n in seq: add(pose, 0, dx, clickable=True, n=n)
        add('front', 1, clickable=True)
        for d in (rise // 3, rise * 2 // 3, rise): add('front', d, held=False)
        for _ in range(2): peek.append(self.frame()); click.append(False)
        CLICK = [i for i, c in enumerate(click) if c]

        # startle: jolt with a "!", the item falls along its arc, the figure ducks; the item lies where it lands
        st = []
        bx, by = ax + S['bang'][0], ay + S['bang'][1]
        path = S['fall']                                                # [(x, y, item pose), ...] after release
        land = path[-1]
        jolt = [('startle', -1), ('startle', -1), ('startle', 0)]
        for i, (pose, dy) in enumerate(jolt):
            ex = [(BANG, bx, by - 1 + dy)]
            if i == 0: it = (S['items']['held'], ax + hold[0], ay + hold[1] - 1)
            else: x_, y_, ip = path[i - 1]; it = (S['items'][ip], x_, y_)
            st.append(self.frame(P[pose], ax, ay + dy, it[0], it[1], it[2], extra=ex, lean=lean))
        k = 2
        duck = [0, 0, rise // 3, rise * 2 // 3, rise, rise + 3]
        for j in range(max(len(path) - 2, 0) + 6):
            x_, y_, ip = path[min(k, len(path) - 1)]; k += 1
            dy = duck[min(j, len(duck) - 1)]
            ex = [(BANG, bx, by)] if j < 3 else []
            fig = P['down'] if dy < rise else None
            st.append(self.frame(fig, ax, ay + dy, S['items'][ip], x_, y_, extra=ex, lean=lean))
        for _ in range(4): st.append(self.frame(None, 0, 0, S['items'][land[2]], land[0], land[1]))
        return peek, CLICK, st, land

    def write(self, out, stem):
        os.makedirs(out, exist_ok=True)
        peek, CLICK, st, land = self.build()
        cx0, cy0, cx1, cy1 = self.C
        base = self.BG[cy0:cy1, cx0:cx1]; basee = self.BGE[cy0:cy1, cx0:cx1]

        def strip(frames, name):
            cols = [f[0] for f in frames]; ems = [f[1] for f in frames]
            a = np.zeros(base.shape[:2], bool); ae = np.zeros(base.shape[:2], bool)
            for c in cols: a |= (c != base).any(-1)
            for e in ems: ae |= (e != basee).any(-1)
            ys, xs = np.nonzero(a | ae); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
            def save(fr, al, suf):
                Image.fromarray(np.hstack([np.dstack([f[y0:y1, x0:x1], (al[y0:y1, x0:x1] * 255).astype(np.uint8)]) for f in fr])).save(f'{out}/{name}_{suf}.png')
            save(cols, a, 'col'); save(ems, ae, 'em')
            return dict(x=int(cx0 + x0), y=int(cy0 + y0), w=int(x1 - x0), h=int(y1 - y0), frames=len(frames), fps=10,
                        col=f'{name}_col.png', em=f'{name}_em.png')
        J = dict(note=self.S['note'], peek=strip(peek, 'glimpse_peek'), startle=strip(st, 'glimpse_startle'))
        J['peek']['clickable'] = CLICK
        J['peek']['hit_box'] = self.S['hit_box']
        spr = self.S['items'][land[2]]
        ks = np.zeros((len(spr), len(spr[0]), 4), np.uint8)
        for j, row in enumerate(spr):
            for i, ch in enumerate(row):
                if ch != '.': ks[j, i, :3] = self.PAL[ch]; ks[j, i, 3] = 255
        yy, xx = np.nonzero(ks[..., 3]); Image.fromarray(ks[yy.min():yy.max() + 1, xx.min():xx.max() + 1]).save(f'{out}/glimpse_keepsake.png')
        J['keepsake'] = dict(id=self.S['keepsake'], png='glimpse_keepsake.png', x=int(land[0] + xx.min()), y=int(land[1] + yy.min()))
        json.dump(J, open(f'{out}/{stem}.glimpse.json', 'w'), indent=1)
        return peek, CLICK, st


def sheet(frames, path, k=6, cols=8):
    tiles = [np.kron(f[0], np.ones((k, k, 1), np.uint8)) for f in frames]
    pad = np.zeros_like(tiles[0])
    rows = [np.hstack(tiles[i:i + cols] + [pad] * (cols - len(tiles[i:i + cols]))) for i in range(0, len(tiles), cols)]
    Image.fromarray(np.vstack(rows)).save(path)


def gif(frames, path, k=6, extra_hold=0):
    fr = [Image.fromarray(np.kron(f[0], np.ones((k, k, 1), np.uint8))) for f in frames]
    fr[0].save(path, save_all=True, append_images=fr[1:] + [fr[-1]] * extra_hold, duration=100, loop=0)
