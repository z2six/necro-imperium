"""The chamberstick Keepsake sprite (MADD 2.7b): the innkeeper's brass chamberstick, upright, seen a little from above,
in the Glimpse's palette (glimpse.py: brass B/b, wax X/x, flame F/f/o/r). Shapes are filled back to front at 1x, lit
from the upper left, then given a dark outline.
usage: venv/bin/python tools/keepsakes/chamberstick.py <out_dir>   -> chamberstick.png (lit), chamberstick_out.png (snuffed)"""
import sys, os
import numpy as np
from PIL import Image

def hx(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)] + [255], np.uint8)
C = {k: hx(v) for k, v in dict(
    H='#fff0b8', h='#ffd27a', B='#e0a24a', m='#b87a36', b='#8f5b2a', c='#5e3a22', d='#2e1c16',
    W='#fffaf0', X='#f7eedb', x='#c9b9a0', z='#9a8878',
    F='#ffffd1', f='#fffd8d', o='#ffc26b', r='#ff8a3a', k='#3a2a26', s='#7a7080').items()}
Wd, Hd = 24, 24
CX = 10.0                                   # the dish's and candle's axis


def sprite(lit=True):
    a = np.zeros((Hd, Wd, 4), np.uint8)
    Y, X = np.mgrid[0:Hd, 0:Wd] + 0.5
    def fill(mask, key): a[mask] = C[key]
    # the finger ring on the right, behind the dish's rim
    ring = ((X - 19.3) / 3.0) ** 2 + ((Y - 17.2) / 2.5) ** 2
    fill((ring < 1.0) & (ring > 0.28), 'm'); fill((ring < 1.0) & (ring > 0.28) & (Y < 16.6), 'B'); fill((ring < 0.55) & (ring > 0.28) & (Y < 16.2) & (X < 20), 'h')
    # the dish: a foot wall under an elliptical rim, the bowl inside it
    e = lambda cy, rx, ry: ((X - CX) / rx) ** 2 + ((Y - cy) / ry) ** 2
    wall = (np.abs(X - CX) < 8.3) & (Y > 17.0) & (Y < 19.6 - 0.6 * ((X - CX) / 8.3) ** 2 * 3)
    fill(wall | (e(19.0, 7.2, 1.6) < 1), 'b'); fill((wall | (e(19.0, 7.2, 1.6) < 1)) & (X < CX - 1), 'm')
    fill(wall & (X < CX - 5), 'B')
    fill(e(17.0, 8.6, 2.7) < 1, 'B')                                   # rim top
    fill((e(17.0, 8.6, 2.7) < 1) & (X > CX + 3), 'm')
    fill((e(17.0, 8.6, 2.7) < 1) & (Y < 15.2) & (X < CX - 1), 'h')
    bowl = e(16.8, 7.0, 1.8) < 1
    fill(bowl, 'b'); fill(bowl & (Y > 16.4), 'm'); fill(bowl & (Y > 17.2) & (X < CX - 2), 'B'); fill(bowl & (Y < 15.6), 'c')
    # the socket (a short collar) and the candle in it
    sock = (np.abs(X - CX) < 3.0) & (Y > 13.0) & (Y < 17.0) | (e(17.0, 3.0, 0.9) < 1)
    fill(sock, 'B'); fill(sock & (X > CX + 1.0), 'm'); fill(sock & (X < CX - 1.6), 'h'); fill(sock & (Y < 14.0), 'H')
    cand = (np.abs(X - CX) < 2.0) & (Y > 5.0) & (Y < 13.5)
    fill(cand, 'X'); fill(cand & (X < CX - 1), 'W'); fill(cand & (X > CX + 1), 'x'); fill(cand & (X > CX + 1) & (Y > 10), 'z')
    fill((np.abs(X - (CX - 2.5)) < 0.6) & (Y > 8) & (Y < 11), 'X')    # a run of wax down the left side
    fill((np.abs(X - CX) < 1.1) & (np.abs(Y - 5.4) < 0.5), 'W')         # the candle's top, melted a little hollow
    # outline every empty pixel touching the body (4-neighbourhood); the flame or smoke goes on after, unoutlined
    on = a[..., 3] > 0
    nb = np.zeros_like(on)
    nb[1:] |= on[:-1]; nb[:-1] |= on[1:]; nb[:, 1:] |= on[:, :-1]; nb[:, :-1] |= on[:, 1:]
    a[nb & ~on] = C['d']
    # the wick, the flame (or a thread of smoke)
    if lit:
        for (px, py, k) in [(9, 0, 'o'), (8, 1, 'o'), (9, 1, 'f'), (10, 1, 'o'), (8, 2, 'f'), (9, 2, 'F'), (10, 2, 'f'), (8, 3, 'r'), (9, 3, 'F'), (10, 3, 'r')]:
            a[py, px] = C[k]
        a[4, 9] = C['k']
    else:
        for (px, py) in [(9, 4), (9, 3), (10, 2), (10, 1), (9, 0)]: a[py, px] = C['k' if py >= 3 else 's']
    ys, xs = np.nonzero(a[..., 3]); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


if __name__ == '__main__':
    o = sys.argv[1]; os.makedirs(o, exist_ok=True)
    for lit, n in ((True, 'chamberstick'), (False, 'chamberstick_out')):
        s = sprite(lit); Image.fromarray(s).save(f'{o}/{n}.png'); print(n, s.shape[1], 'x', s.shape[0])
