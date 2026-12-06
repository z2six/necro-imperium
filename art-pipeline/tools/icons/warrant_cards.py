"""The Death Warrant heroes' card portraits and world-map tokens (owner's picks, review 20261206-1303): cut from each
hero's approved still (no redraw, so they always match the unit), set on a small plate in the hero's own colour.
- portrait: 32x36, head and shoulders on a dark plate with a 1 px iron frame and the hero's colour as a low glow;
- token: 15x15, the head in a round iron-rimmed disc with a crimson warrant rim (the map's hunted mark stays separate).
usage: python tools/icons/warrant_cards.py <stills dir (art-pipeline-3d/heroes/warrant-base)> <out dir>"""
import sys, os
import numpy as np
from PIL import Image

# hero: (still, head centre in the still's pixels (facing left), plate colour)
HEROES = dict(knight=('rev1/knight_A.png', (35, 17), (112, 22, 34)),
              inquisitor=('inquisitor_B.png', (41, 17), (96, 18, 28)),
              hunter=('rev1/hunter_A.png', (39, 14), (92, 60, 34)),
              duellist=('fourth_A.png', (47, 17), (26, 92, 74)))
IRON = ((28, 30, 38), (58, 62, 74), (92, 98, 112))
CRIMSON = ((70, 12, 22), (128, 24, 36))


def plate(w, h, col, round_=False):
    yy, xx = np.mgrid[0:h, 0:w].astype(float)
    cx, cy = (w - 1) / 2, (h - 1) * 0.62
    d = np.sqrt(((xx - cx) / (w / 2)) ** 2 + ((yy - cy) / (h / 2)) ** 2)
    base = np.array((14, 14, 22), float); c = np.array(col, float)
    k = np.clip(1 - d, 0, 1) ** 1.4 * 0.55
    k = np.round(k * 4) / 4                                            # banded, not a smooth gradient: pixel art
    rgb = base * (1 - k[..., None]) + c * k[..., None]
    a = np.full((h, w), 255, np.uint8)
    if round_:
        r = np.sqrt((xx - cx) ** 2 + (yy - (h - 1) / 2) ** 2); a[r > w / 2 - 0.2] = 0
    return np.dstack([rgb.astype(np.uint8), a])


def frame_rect(a):
    h, w = a.shape[:2]
    a[0, :, :3] = IRON[1]; a[-1, :, :3] = IRON[0]; a[:, 0, :3] = IRON[1]; a[:, -1, :3] = IRON[0]
    a[1, 1:-1, :3] = IRON[2]
    for y, x in ((0, 0), (0, w - 1), (h - 1, 0), (h - 1, w - 1)): a[y, x, 3] = 0
    return a


def frame_disc(a):
    h, w = a.shape[:2]; yy, xx = np.mgrid[0:h, 0:w]; c = (w - 1) / 2
    r = np.sqrt((xx - c) ** 2 + (yy - c) ** 2); R = w / 2
    a[(r > R - 1.2) & (r <= R - 0.2), :3] = CRIMSON[1]
    a[(r > R - 1.2) & (r <= R - 0.2) & (yy > c), :3] = CRIMSON[0]
    a[(r > R - 2.2) & (r <= R - 1.2), :3] = IRON[1]
    return a


def cut(still, centre, w, h, dy):
    """the still's pixels in a w x h window, the head at (w/2, dy)"""
    x0, y0 = centre[0] - w // 2, centre[1] - dy
    out = Image.new('RGBA', (w, h)); out.alpha_composite(still, (-x0, -y0)); return out


def make(src, out):
    os.makedirs(out, exist_ok=True)
    for name, (f, c, col) in HEROES.items():
        st = Image.open(os.path.join(src, f)).convert('RGBA')
        p = Image.fromarray(plate(32, 36, col)); p.alpha_composite(cut(st, c, 30, 34, 12), (1, 1))
        p = Image.fromarray(frame_rect(np.array(p))); p.save(f'{out}/warrant_portrait_{name}.png')
        t = Image.fromarray(plate(15, 15, col, round_=True)); body = cut(st, c, 13, 13, 6)
        m = Image.fromarray((np.array(t)[1:14, 1:14, 3] > 0).astype(np.uint8) * 255)
        b = np.array(body); b[..., 3] = np.minimum(b[..., 3], np.array(m)); t.alpha_composite(Image.fromarray(b), (1, 1))
        t = Image.fromarray(frame_disc(np.array(t))); t.save(f'{out}/warrant_token_{name}.png')
        for nm, im in (('portrait', p), ('token', t)):
            im.resize((im.width * 8, im.height * 8), Image.NEAREST).save(f'{out}/warrant_{nm}_{name}_x8.png')
        print('saved', name)


if __name__ == '__main__':
    make(sys.argv[1], sys.argv[2])
