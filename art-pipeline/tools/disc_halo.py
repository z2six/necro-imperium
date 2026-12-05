"""Paint a stepped halo (corona) round a stage's sun, moon or eclipse disc, on sky pixels only, in the backdrop and its
emissive map. The owner asked for a visible glow on every disc (review 20261205-1505), not only the game's live one.
usage: disc_halo.py <drawn dir> <conv dir> <colour #rrggbb> <width px> <strength 0..1> <bands> [x,y,r]
  reads <drawn dir>/moon.json for the disc unless x,y,r is given; rewrites final.png and final_e.png in place and
  records the halo in moon.json"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from tools import hybrid as HY

dd_, cd, col, cw, cs, nb = sys.argv[1:7]
cw, cs, nb = float(cw), float(cs), int(nb)
mj = json.load(open(f'{dd_}/moon.json'))
cx, cy, r = map(float, sys.argv[7].split(',')) if len(sys.argv) > 7 else (mj['x'], mj['y'], mj['r'])
sc = HY.Scene(cd, 'final')
img = np.array(Image.open(f'{dd_}/final.png').convert('RGB')).astype(np.float32)
em = np.array(Image.open(f'{dd_}/final_e.png').convert('RGB')).astype(np.float32)
H, W = img.shape[:2]
yy, xx = np.mgrid[0:H, 0:W]; d = np.sqrt((xx - cx + .5) ** 2 + (yy - cy + .5) ** 2)
gc = np.array([int(col[i:i + 2], 16) for i in (1, 3, 5)], np.float32)
sky = sc.sky | sc.moon
r0 = r + 1.2
for k in range(nb):
    band = sky & (d >= r0 + cw * k / nb) & (d < r0 + cw * (k + 1) / nb)
    a = cs * (1 - k / nb)
    img[band] = img[band] * (1 - a) + gc * a
    em[band] = np.maximum(em[band], gc * a * 0.7)
Image.fromarray(np.clip(img, 0, 255).astype(np.uint8)).save(f'{dd_}/final.png')
Image.fromarray(np.clip(em, 0, 255).astype(np.uint8)).save(f'{dd_}/final_e.png')
mj['halo'] = dict(colour=col, width=cw, strength=cs, bands=nb)
json.dump(mj, open(f'{dd_}/moon.json', 'w'), indent=1)
print('halo', round(cx, 1), round(cy, 1), round(r, 1), int(sum(((d >= r0) & (d < r0 + cw) & sky).ravel())), 'px')
