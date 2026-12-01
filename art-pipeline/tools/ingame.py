"""Approximate the game's own presentation of a backdrop (render/scene.ts + render/post.ts of necro 0.15):
portrait 1080x2400 device -> k=4, 270x600 art-pixel view; the sky above the 480-row backdrop is extended with a
gradient of the top rows; units from the game atlas stand on the lane (rows 366-460); post: ambient .6,
emissive *.35, two-scale bloom of (emissive + highlights), drifting fog band at the horizon, frost grade, vignette.
This is an emulation for review, not the game itself."""
import json, sys
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

import os
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REF = os.environ.get('NI3D_REF', os.path.join(ROOT, 'ref')) + '/'
GRADE = dict(lift=np.array([0.02, 0.025, 0.035]), gain=np.array([0.98, 1.0, 1.04]), sat=0.9, fog=np.array([196, 204, 214]) / 255)

def load_atlas():
    return Image.open(REF + 'atlas.png').convert('RGBA'), json.load(open(REF + 'atlas.json'))

def sprite(atlas, meta, name, frame=0):
    m = meta[name]; x = m['x'] + (frame * m['w'] if m.get('frames') else 0)
    return atlas.crop((x, m['y'], x + m['w'], m['y'] + m['h'])), m

def compose_units(bg, units, atlas, meta):
    im = bg.convert('RGBA').copy()
    for name, x, y, flip in sorted(units, key=lambda u: u[2]):
        sp, m = sprite(atlas, meta, name)
        if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
        cx = m['w'] - m['cx'] if flip else m['cx']
        im.alpha_composite(sp, (int(round(x - cx)), int(round(y - m['foot']))))
    return im.convert('RGB')

DEFAULT_UNITS = [('crypt', 84, 452, False), ('necromancer', 112, 440, False),
                 ('boneguard', 170, 398, False), ('warrior', 186, 430, False), ('archer', 150, 418, False),
                 ('thrall', 204, 452, False), ('ghoul', 222, 412, False), ('wraith', 160, 382, False),
                 ('paladin', 300, 420, True), ('shieldman', 318, 444, True), ('pikeman', 334, 396, True),
                 ('templar', 360, 432, True), ('xbow', 392, 410, True), ('wolf', 376, 458, True),
                 ('captain', 420, 440, True), ('recruit', 452, 400, True)]

def post(col, em, camY=0, time=0.0, fogA=0.5, bloomK=0.9, amb=0.6):
    """col/em float arrays 0..1 at view resolution"""
    H, W = col.shape[:2]
    bright = em + np.maximum(col - 0.82, 0) * 1.6
    b1 = np.stack([ndi.gaussian_filter(bright[..., c], 1.6) for c in range(3)], -1)
    b2 = np.stack([ndi.gaussian_filter(bright[..., c], 4.5) for c in range(3)], -1)
    c = col * amb + em * 0.35 + (b1 * 0.9 + b2 * 0.75) * bloomK
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    hz = 330 - camY
    rng = np.random.default_rng(3)
    f1 = ndi.gaussian_filter(rng.random((H // 8 + 2, W // 8 + 2)), 1.2)
    f1 = np.array(Image.fromarray((f1 * 255).astype(np.uint8)).resize((W, H), Image.BILINEAR)) / 255.0
    f1 = (f1 - f1.min()) / (f1.max() - f1.min() + 1e-6)
    band = np.exp(-((yy - hz + 18) / 26) ** 2); mist = np.exp(-((yy - (hz + 120)) / 40) ** 2) * 0.55
    fa = np.clip((band * 0.9 + mist) * (f1 * 1.5 - 0.25), 0, 1) * fogA
    c = c * (1 - fa[..., None]) + GRADE['fog'] * fa[..., None]
    c = c * GRADE['gain'] + GRADE['lift'] * (1 - c)
    l = (c * np.array([0.299, 0.587, 0.114])).sum(-1, keepdims=True); c = l + (c - l) * GRADE['sat']
    q = np.stack([(xx / W - 0.5), (yy / H - 0.5) * 1.15], -1)
    c *= (1 - 0.42 * np.clip(np.sqrt((q ** 2).sum(-1)) * 1.35, 0, 1) ** 2.2)[..., None]
    return np.clip(c, 0, 1)

def view(bg_path, em_path, out_path, mode='portrait', camX=0, units=True, k=4):
    bg = Image.open(bg_path).convert('RGB'); em = Image.open(em_path).convert('RGB')
    atlas, meta = load_atlas()
    if units: bg = compose_units(bg, DEFAULT_UNITS, atlas, meta)
    BW, BH = bg.size
    vw, vh = (270, 600) if mode == 'portrait' else (480, 216)
    camY = BH - vh
    col = np.zeros((vh, vw, 3)); e = np.zeros((vh, vw, 3))
    a = np.asarray(bg, np.float32) / 255; ea = np.asarray(em, np.float32) / 255
    by = -camY; bx = -camX
    ys0, ys1 = max(0, by), min(vh, by + BH)
    col[ys0:ys1] = a[ys0 - by:ys1 - by, -bx:-bx + vw]; e[ys0:ys1] = ea[ys0 - by:ys1 - by, -bx:-bx + vw]
    if by > 0:
        top = a[:4].reshape(-1, 3).mean(0)
        g = np.linspace(0, 1, by + 1)[:, None] * 1.0
        col[:by + 1] = (top * 0.7 * (1 - g) + top * g)[:, None, :]
    out = post(col, e, camY)
    img = Image.fromarray((out * 255 + .5).astype(np.uint8)).resize((vw * k, vh * k), Image.NEAREST)
    img.save(out_path)
    return img

if __name__ == '__main__':
    view(*sys.argv[1:4], mode=sys.argv[4] if len(sys.argv) > 4 else 'portrait', camX=int(sys.argv[5]) if len(sys.argv) > 5 else 0)
