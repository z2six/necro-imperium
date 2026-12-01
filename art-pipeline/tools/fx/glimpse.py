"""The Glimpse at Frostgrave's inn door (visuals only): the door opens a crack, the innkeeper in a nightcap leans out
with a chamberstick, looks left and right, and goes back in. On a click while peeking he startles, the candlestick
flies out of his hand, tumbles into the snow and goes out, and the door slams. Drawn as pixel art at the backdrop's own
density (the doorway is 12 x 26 px), in its colours; the interior is dark, so the candle lights his face from below.
usage: venv/bin/python tools/fx/glimpse.py <out dir> [preview]"""
import sys, os, json, math
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FG = os.environ.get('NI3D_FG', os.path.join(ROOT, 'out', 'fgw'))      # the stage's pipeline outputs
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
BG = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB'))
BGE = np.array(Image.open(f'{FG}/drawn/final_e.png').convert('RGB'))
MAT = np.load(f'{FG}/conv/D.npz')['mat']
CX0, CY0, CX1, CY1 = 404, 262, 448, 316           # the patch canvas, backdrop pixels
DX0, DX1, DY0, DY1 = 418, 429, 275, 300            # the door leaf
DOOR = np.zeros(BG.shape[:2], bool); DOOR[DY0:DY1 + 1, DX0:DX1 + 1] = np.isin(MAT[DY0:DY1 + 1, DX0:DX1 + 1], (8, 9))

def hx(h): h = h.lstrip('#'); return [int(h[i:i + 2], 16) for i in (0, 2, 4)]
PAL = {k: hx(v) for k, v in dict(
    k='#2e2230', K='#47303a', L='#6e4438',                 # interior: dark, warm near the candle, glow next to the flame
    W='#f2e4cc', w='#9d8a97', v='#5d4a5c',                 # nightcap: lit brim, shaded crown, edge
    S='#e39a68', s='#a5604c', n='#ffd09a', e='#24161e', E='#fff6ea', m='#4a1e24',   # skin, nose, eye, wide eye, mouth
    G='#b98f78', g='#6c4f56', h='#45323d',                 # nightgown: lit by the candle, shade, dark
    B='#e0a24a', b='#8f5b2a',                              # brass dish
    X='#f7eedb', x='#c9b9a0',                              # wax
    F='#ffffd1', f='#fffd8d', o='#ffc26b', r='#ff8a3a',    # flame
    P='#f2f6ff', p='#c9d6f2', y='#7c7f94', z='#5f6277').items()}
EMIT = set('Ffor')

HEAD = {
 'F': ["..w..",
       ".wWw.",
       "wWWWv",
       "sSSSs",
       "SeSeS",
       "sSnSs",
       ".sSs."],
 'L': ["...wv",
       ".wWWv",
       "wWWWv",
       "SSSs.",
       "eSSs.",
       "nSSs.",
       ".Ss.."],
 'S': ["..W..",
       ".wWw.",
       "wWWWv",
       "sSSSs",
       "SESES",
       "sSmSs",
       ".sSs."],
}
HEAD['D'] = ["..W..",
             ".wWw.",
             "wWWWv",
             "sSSSs",
             "sSSSs",
             "SESES",
             ".sms."]
HEAD['R'] = [r[::-1] for r in HEAD['L']]
# the chamberstick: upright, then the tumble (flame always rises)
STICK = {
 'up':   ["..o..", "..f..", "..F..", "..x..", ".bBBb"],
 'up2':  [".....", "..o..", "..F..", "..x..", ".bBBb"],
 'up3':  [".....", "..f..", "..F..", "..x..", ".bBBb"],
 't1':   ["...o.", "..fF.", "..X..", ".bB..", "bB..."],
 't2':   ["..o..", ".rf..", "XX...", "Bb...", "b...."],
 'side': [".....", "o....", "fXXB.", ".bBb.", "....."],
 'down': [".....", ".bBb.", "..X..", ".....", "....."],
 'lie':  [".....", ".....", "XXxBb", ".bBb.", "....."],
 'lie_o':[".....", "r....", "XXxBb", ".bBb.", "....."],
}


def put(img, em, sprite, x, y):
    for j, row in enumerate(sprite):
        for i, ch in enumerate(row):
            if ch == '.': continue
            X, Y = x + i, y + j
            if CX0 <= X < CX1 and CY0 <= Y < CY1:
                img[Y, X] = PAL[ch]
                if em is not None: em[Y, X] = PAL[ch] if ch in EMIT else (0, 0, 0)


def door_open(img, gap):
    """the leaf hinged on its left jamb swings in: its face narrows to the left, the dark room shows to the right"""
    if gap <= 0: return
    for y in range(DY0, DY1 + 1):
        xs = np.nonzero(DOOR[y])[0]
        if not len(xs): continue
        xl, xr = xs.min(), xs.max(); wd = xr - xl + 1
        vis = max(0, wd - gap)
        src = BG[y, xl:xr + 1].copy()
        row = np.zeros((wd, 3), np.uint8); row[:] = PAL['k']
        if vis > 0:
            idx = np.minimum((np.arange(vis) * wd / vis).astype(int), wd - 1)
            leaf = (src[idx].astype(np.float32) * (1.0 - 0.3 * gap / 12)).astype(np.uint8)    # turning away from the light
            row[:vis] = leaf
            row[vis - 1] = (src[idx[-1]] * 0.55).astype(np.uint8)            # the leaf's edge
        img[y, xl:xr + 1] = row


def glow(img, fx, fy, inside):
    """warm the dark room next to the flame (1 px L, 2 px K)"""
    for Y in range(fy - 3, fy + 4):
        for X in range(fx - 3, fx + 4):
            if not (DOOR[Y, X] and inside(X, Y)): continue
            d = max(abs(X - fx), abs(Y - fy))
            c = tuple(img[Y, X])
            if c == tuple(PAL['k']) and d <= 2: img[Y, X] = PAL['K']


def body(img, hx_, hy, lean=0):
    """shoulders and the lit front of the nightgown, fading into the dark below"""
    for j, row in enumerate(["...gGg...", ".hgGGGgh.", ".hggGggh.", "..hgggh..", "..hhhhh..", "...hhh..."]):
        for i, ch in enumerate(row):
            if ch == '.': continue
            X, Y = hx_ - 2 + i + lean, hy + 7 + j
            if DOOR[Y, X] and tuple(img[Y, X]) in (tuple(PAL['k']), tuple(PAL['K']), tuple(PAL['L'])): img[Y, X] = PAL[ch]


def frame(gap=0, head=None, hx_=0, hy=0, stick=None, sx=0, sy=0, hand=True, extra=()):
    img = BG.copy(); em = BGE.copy()
    door_open(img, gap)
    inside = lambda X, Y: True
    if head:
        body(img, hx_, hy)
    if stick:
        fl = STICK[stick]
        fy_ = [j for j, r in enumerate(fl) if 'F' in r or 'f' in r]
        if fy_ and gap > 0:
            fxs = [i for i, ch in enumerate(fl[fy_[0]]) if ch in 'Ff']
            glow(img, sx + fxs[0], sy + fy_[0], inside)
    if head:
        put(img, em, HEAD[head], hx_, hy)
    if stick:
        put(img, em, STICK[stick], sx, sy)
        if hand and head: put(img, em, ["S.S"], sx + 1, sy + 5)
    if head is None and stick is None: pass
    for spr, x, y in extra: put(img, em, spr, x, y)
    return img[CY0:CY1, CX0:CX1], em[CY0:CY1, CX0:CX1]


# ------------------------------------------------------------------ the peek (10 fps)
HX, HY = 424, 280                      # head top-left when leaning out
SX, SY = 423, 287                      # chamberstick top-left when held
peek = []
def add(n, **kw):
    for i in range(n): peek.append(frame(**kw) + (kw,))
add(3, gap=1)                                                   # the latch, a crack of dark
add(2, gap=3)
add(1, gap=5)
add(2, gap=6, stick='up', sx=SX + 1, sy=SY + 1, head=None)       # the candle first
add(1, gap=6, head='F', hx_=HX + 1, hy=HY + 1, stick='up2', sx=SX + 1, sy=SY + 1)
seq = [('L', -1, 0)] * 7 + [('F', 0, 0)] * 2 + [('R', 1, 0)] * 7 + [('L', -1, 0)] * 3 + [('F', 0, 0)] * 3
for k, (hd, dx, dy) in enumerate(seq):
    st = ('up', 'up', 'up3', 'up', 'up2', 'up3')[k % 6]
    peek.append(frame(gap=6, head=hd, hx_=HX + dx, hy=HY + dy, stick=st, sx=SX + dx, sy=SY) + (dict(look=hd),))
add(1, gap=6, head='F', hx_=HX + 1, hy=HY + 1, stick='up2', sx=SX + 1, sy=SY + 1)
add(1, gap=6, stick='up', sx=SX + 1, sy=SY + 2)
add(1, gap=5)
add(1, gap=3)
add(2, gap=1)
add(1, gap=0)
CLICK = [i for i, f in enumerate(peek) if f[2].get('look') or f[2].get('head')]

# ------------------------------------------------------------------ the startle (10 fps)
# click -> he jolts, wide-eyed, a small "!" pops above him and the chamberstick slips out of his hand; it drops
# straight onto the doorstep and rolls onto its side; he stares down at it for a beat, then backs in and shuts the door.
# The flame sputters out and the chamberstick stays on the step (the keepsake).
BANG = [".e.", "eEe", "eEe", "eEe", ".e.", "eEe", ".e."]
st = []
BX = HX + 1                                                  # the "!" sits centred over his head
hand = lambda dy=0: (["S.S"], SX + 1, SY + 4 + dy)
LX, LY = SX, 299                                             # where the chamberstick comes to rest on the doorstep
fall = [('up', SX, SY - 1), ('up', SX, SY + 1), ('t1', SX, SY + 3), ('t1', SX + 1, SY + 6), ('side', SX + 1, SY + 9),
        ('lie_o', LX, LY)]
for i, (spr, x, y) in enumerate(fall):
    ex = [(BANG, BX, HY - 10 if i == 0 else HY - 9)]
    ex.append(hand(-1 if i == 0 else 0))
    if i == 5: ex += [(["p...p"], LX - 1, LY + 1), (["P"], LX + 5, LY + 2)]            # a puff of snow off the step
    hd = 'S' if i < 5 else 'D'
    st.append(frame(gap=6, head=hd, hx_=HX, hy=HY - 1 if i < 2 else HY, stick=spr, sx=x, sy=y, hand=False, extra=ex))
for i in range(4):                                           # frozen, staring down at it; the flame sputters
    ex = [(BANG, BX, HY - 9)]
    ex.append(hand(0))                                       # the empty hand stays up where the stick was
    if i == 0: ex += [(["p.p"], LX, LY + 1)]
    st.append(frame(gap=6, head='D', hx_=HX, hy=HY, stick='lie_o' if i % 2 == 0 else 'lie', sx=LX, sy=LY, hand=False, extra=ex))
# (no smoke wisp: at one pixel it read as a speck on the door, not as smoke)
# backs in (up and away from the gap), then the door shuts and shakes snow off the lintel
st.append(frame(gap=6, head='F', hx_=HX + 1, hy=HY - 1, stick='lie', sx=LX, sy=LY, hand=False))
st.append(frame(gap=4, stick='lie', sx=LX, sy=LY))
st.append(frame(gap=2, stick='lie', sx=LX, sy=LY))
st.append(frame(gap=0, stick='lie', sx=LX, sy=LY, extra=[(["P"], 427, 272), (["p"], 423, 273)]))   # the wisp is gone once shut
st.append(frame(gap=0, stick='lie', sx=LX, sy=LY, extra=[(["P"], 427, 274), (["p"], 423, 276)]))
st.append(frame(gap=0, stick='lie', sx=LX, sy=LY, extra=[(["p"], 427, 277)]))
for i in range(4): st.append(frame(gap=0, stick='lie', sx=LX, sy=LY))


def write(frames, name):
    base = BG[CY0:CY1, CX0:CX1]; basee = BGE[CY0:CY1, CX0:CX1]
    cols = [f[0] for f in frames]; ems = [f[1] for f in frames]
    a = np.zeros(base.shape[:2], bool); ae = np.zeros(base.shape[:2], bool)
    for c in cols: a |= (c != base).any(-1)
    for e in ems: ae |= (e != basee).any(-1)
    ys, xs = np.nonzero(a | ae); x0, y0, x1, y1 = xs.min(), ys.min(), xs.max() + 1, ys.max() + 1
    def strip(fr, al):
        return Image.fromarray(np.hstack([np.dstack([f[y0:y1, x0:x1], (al[y0:y1, x0:x1] * 255).astype(np.uint8)]) for f in fr]))
    strip(cols, a).save(f'{OUT}/{name}_col.png'); strip(ems, ae).save(f'{OUT}/{name}_em.png')
    return dict(x=int(CX0 + x0), y=int(CY0 + y0), w=int(x1 - x0), h=int(y1 - y0), frames=len(frames), fps=10,
                col=f'{name}_col.png', em=f'{name}_em.png')

J = dict(note='The Glimpse at the inn door, visuals only. x, y: top-left of the patch in backdrop pixels (1040x480). '
              'Strips hold the frames side by side, col over the backdrop and em over the emissive map, normal alpha. '
              'Play peek now and then (every 40-90 s, say). A click on a clickable frame of peek jumps to startle frame 0. '
              'startle (2 s): he jolts and a small "!" shows above him for about a second; the chamberstick slips from his hand, '
              'drops onto the doorstep (lands on frame 5) and sputters out while he stares down at it; then he backs in and '
              'shuts the door (frame 13), shaking a little snow off the lintel. '
              'startle ends with the door shut and the chamberstick lying in the snow: hold its last frame (or draw keepsake '
              'at its x, y) until the keepsake is collected, then clear it.',
         peek=write([f[:2] for f in peek], 'glimpse_peek'), startle=write(st, 'glimpse_startle'))
J['peek']['clickable'] = CLICK
J['peek']['hit_box'] = [HX - 3, HY - 2, 12, 16]
J['door'] = [DX0, DY0, DX1 - DX0 + 1, DY1 - DY0 + 1]
# the keepsake: the stick lying in the snow, as its own sprite
ks = np.zeros((5, 5, 4), np.uint8)
for j, row in enumerate(STICK['lie']):
    for i, ch in enumerate(row):
        if ch != '.': ks[j, i, :3] = PAL[ch]; ks[j, i, 3] = 255
yy, xx = np.nonzero(ks[..., 3]); Image.fromarray(ks[yy.min():yy.max() + 1, xx.min():xx.max() + 1]).save(f'{OUT}/glimpse_keepsake.png')
J['keepsake'] = dict(png='glimpse_keepsake.png', x=int(LX + xx.min()), y=int(LY + yy.min()))
json.dump(J, open(f'{OUT}/bg_frost.glimpse.json', 'w'), indent=1)
print(json.dumps({k: (v if k != 'note' else '...') for k, v in J.items()}))
if len(sys.argv) > 2:
    def sheet(fr, path, cols_=8, k=8):
        tiles = [np.kron(f[0][8:52, 8:44], np.ones((k, k, 1), np.uint8)) for f in fr]
        rows = [np.hstack(tiles[i:i + cols_] + [np.zeros_like(tiles[0])] * (cols_ - len(tiles[i:i + cols_]))) for i in range(0, len(tiles), cols_)]
        Image.fromarray(np.vstack(rows)).save(path)
    sheet([f[:2] for f in peek][::2], sys.argv[2] + '_peek.png'); sheet(st, sys.argv[2] + '_startle.png')
