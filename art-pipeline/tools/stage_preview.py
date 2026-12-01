"""Preview a finished stage the way the game will put it together: backdrop, the crypt's shadow and glow layers, the
portal, the crypt sprite, units on the lane, and the FX moon glow; the whole wide stage at 1x and the opening view
(camera on the necromancer) at 2x.
usage: stage_preview.py <backdrop.png> <moon.json> <crypt dir> <shadow dir> <out prefix> [left margin 260]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from tools.ingame import load_atlas
from tools.crypt_in_scene_sheet import put

BOX_X, BOX_TOP = -64, 170


def compose(bgp, moonp, cdir, sdir, L):
    bg = Image.open(bgp).convert('RGBA')
    if sdir:
        bg.alpha_composite(Image.open(f'{sdir}/crypt_shadow.png'))
        g = np.asarray(Image.open(f'{sdir}/crypt_glow.png').convert('RGBA'), np.float32) / 255
        b = np.asarray(bg, np.float32) / 255
        b[..., :3] = 1 - (1 - b[..., :3]) * (1 - g[..., :3] * g[..., 3:4] * 0.8)
        bg = Image.fromarray((b * 255 + .5).astype(np.uint8))
    bx, bt = BOX_X, BOX_TOP
    if os.path.exists(f'{cdir}/crypt.json'):
        cj = json.load(open(f'{cdir}/crypt.json')); bx, bt = cj['x'], cj['top']
    pj = json.load(open(f'{cdir}/portal.json')); pw, ph = pj['w'], pj['h']
    pf = Image.open(f'{cdir}/portal.png').convert('RGBA').crop((0, 0, pw, ph))
    bg.alpha_composite(pf, (L + bx + pj['x'], bt + pj['y']))
    bg.alpha_composite(Image.open(f'{cdir}/crypt.png').convert('RGBA'), (L + bx, bt))
    atlas, meta = load_atlas()
    units = [('thrall', 53.9 + 4, 416.9), ('necromancer', 132, 434), ('boneguard', 180, 410), ('archer', 168, 450),
             ('warrior', 204, 434), ('thrall', 222, 462), ('boneguard', 238, 398), ('wraith', 250, 380),
             ('paladin', 420, 420), ('shieldman', 438, 444), ('pikeman', 454, 396), ('templar', 480, 432), ('xbow', 512, 410),
             ('captain', 540, 440), ('recruit', 560, 400)]
    for nm, x, f in sorted(units, key=lambda u: u[2]):
        if nm in meta: put(bg, atlas, meta, nm, L + x, f)        # the atlas already stores enemies facing left
    img = np.asarray(bg.convert('RGB'), np.float32)
    mj = json.load(open(moonp)); cx, cy, r = mj['x'], mj['y'], mj['r']
    yy, xx = np.mgrid[0:img.shape[0], 0:img.shape[1]].astype(np.float32); d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
    g = np.exp(-((d - r) / (r * 1.6)).clip(0) ** 2) * 0.55 + np.exp(-(d - r).clip(0) / (r * 4.5)) * 0.35
    img = np.clip(img + g[..., None] * np.array([0.72, 0.80, 1.0]) * 255 * 0.45, 0, 255)
    return Image.fromarray(img.astype(np.uint8))


if __name__ == '__main__':
    bgp, moonp, cdir, sdir, out = sys.argv[1:6]; L = int(sys.argv[6]) if len(sys.argv) > 6 else 260
    im = compose(bgp, moonp, cdir, sdir if sdir != '-' else None, L)
    im.save(f'{out}_wide.png')
    x0 = L + 104 - 135
    im.crop((x0, 0, x0 + 270, 480)).resize((540, 960), Image.NEAREST).save(f'{out}_start_view.png')
    print('saved', out)
