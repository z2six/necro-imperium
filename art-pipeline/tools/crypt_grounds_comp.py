"""The crypt end of Frostgrave (backdrop, crypt shadow and glow, crypt sprite) with crypt grounds layers on top.
usage: python tools/crypt_grounds_comp.py <layers dir> <out.png> <crop x0,y0,x1,y1> [id,id,... | all] [scale]
       python tools/crypt_grounds_comp.py --bg <out.png> <crop>   (background only, for the Review Desk scene)"""
import sys, os, json
import numpy as np
from PIL import Image

FG = r'C:/Programming/NecroImperium/art-pipeline-3d/frostgrave-wide-v2'


def background():
    bg = Image.open(os.path.join(FG, 'bg_frost.png')).convert('RGBA')
    bg.alpha_composite(Image.open(os.path.join(FG, 'crypt_shadow.png')).convert('RGBA'))
    g = np.asarray(Image.open(os.path.join(FG, 'crypt_glow.png')).convert('RGBA')).astype(np.float32)
    b = np.asarray(bg).astype(np.float32)
    b[..., :3] = np.clip(b[..., :3] + g[..., :3] * (g[..., 3:] / 255), 0, 255)       # glow: add
    bg = Image.fromarray(b.astype(np.uint8), 'RGBA')
    bg.alpha_composite(Image.open(os.path.join(FG, 'crypt', 'crypt.png')).convert('RGBA'), (120, 170))
    return bg


def compose(ld, ids, bg=None):
    bg = bg or background()
    L = json.load(open(os.path.join(ld, 'layers.json')))
    ids = list(L) if ids == ['all'] else ids
    for pid in sorted(ids, key=lambda k: (L[k]['kind'] == 'lane', L[k]['y'] + L[k]['h'])):
        im = Image.open(os.path.join(ld, pid + '.png')).convert('RGBA')
        x, y = L[pid]['x'], L[pid]['y']
        if x < 0: im = im.crop((-x, 0, im.width, im.height)); x = 0
        bg.alpha_composite(im, (x, y))
    return bg


if __name__ == '__main__':
    if sys.argv[1] == '--bg':
        c = [int(v) for v in sys.argv[3].split(',')]; background().crop(c).save(sys.argv[2]); sys.exit()
    ld, out, crop = sys.argv[1], sys.argv[2], [int(v) for v in sys.argv[3].split(',')]
    ids = sys.argv[4].split(',') if len(sys.argv) > 4 else ['all']; sc = int(sys.argv[5]) if len(sys.argv) > 5 else 2
    im = compose(ld, ids).crop(crop); im.resize((im.width * sc, im.height * sc), Image.NEAREST).save(out)
