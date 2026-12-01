"""Stills for the 'Frostgrave comes alive' page: gate before/after, startle key frames, brazier pool levels."""
import json, sys, numpy as np
from PIL import Image
OUT = sys.argv[1]
old = np.array(Image.open('out/fgw/drawn/final.png').convert('RGB'))
bg = np.array(Image.open('out/fgw2/drawn/final.png').convert('RGB'))
def over(img, strip, p, f):
    fr = strip[:, f * p['w']:(f + 1) * p['w']].astype(np.float32); a = fr[..., 3:] / 255
    r = img[p['y']:p['y'] + p['h'], p['x']:p['x'] + p['w']].astype(np.float32)
    img[p['y']:p['y'] + p['h'], p['x']:p['x'] + p['w']] = (r * (1 - a) + fr[..., :3] * a + .5).astype(np.uint8)
def up(a, k): return np.kron(a, np.ones((k, k, 1), np.uint8))
GAP = lambda h, w=8: np.full((h, w, 3), (13, 19, 34), np.uint8)
# 1. gate before / after, 4x (backdrop only, no live layers, so the change is easy to see)
x0, y0, x1, y1 = 676, 296, 780, 380
a, b = up(old[y0:y1, x0:x1], 4), up(bg[y0:y1, x0:x1], 4)
Image.fromarray(np.hstack([a, GAP(a.shape[0]), b])).save(f'{OUT}/gate_fix.png')
# 2. startle key frames, 8x, over the new backdrop
G = json.load(open('out/fx2/glimpse/bg_frost.glimpse.json')); st = G['startle']
S = np.array(Image.open('out/fx2/glimpse/' + st['col']).convert('RGBA'))
keys = [0, 3, 5, 9, 11, 13]
tiles = []
for f in keys:
    im = bg.copy(); over(im, S, st, f); tiles.append(up(im[266:306, 413:435], 8))
row = []
for t in tiles: row += [t, GAP(t.shape[0])]
Image.fromarray(np.hstack(row[:-1])).save(f'{OUT}/startle.png')
# 3. terrace brazier pool: weakest, middle, strongest frame, 4x
F = json.load(open('out/fx2/fire/bg_frost.fire.json'))
p = [q for q in F['patches'] if q['id'] == 'brazier_terrace'][0]
C = np.array(Image.open('out/fx2/fire/' + p['col']).convert('RGBA'))
lv = np.array(p['levels']); fs = [int(lv.argmin()), int(np.abs(lv - 1).argmin()), int(lv.argmax())]
tiles = []
for f in fs:
    im = bg.copy(); over(im, C, p, f); tiles.append(up(im[300:374, 512:592], 4))
Image.fromarray(np.hstack([tiles[0], GAP(296), tiles[1], GAP(296), tiles[2]])).save(f'{OUT}/pool.png')
print('pool levels', [round(float(lv[f]), 2) for f in fs], 'startle frames', keys)
