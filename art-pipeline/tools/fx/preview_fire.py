"""Preview: the fire patches playing over the backdrop (random start frames), as a GIF, with a soft additive glow from
the em layer like the game's bloom. usage: preview_fire.py <fire dir> <out.gif> x0,y0,x1,y1 scale seconds [glow]"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FG = os.environ.get('NI3D_FG', os.path.join(ROOT, 'out', 'fgw'))      # the stage's pipeline outputs
d, outp = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3].split(',')); k = int(sys.argv[4]); secs = float(sys.argv[5]); glow = len(sys.argv) > 6 and sys.argv[6] == 'glow'
J = json.load(open(f'{d}/bg_frost.fire.json'))
bg = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB')); bge = np.array(Image.open(f'{FG}/drawn/final_e.png').convert('RGB'))
P = []
rng = np.random.default_rng(3)
for p in J['patches']:
    c = np.array(Image.open(f"{d}/{p['col']}")); e = np.array(Image.open(f"{d}/{p['em']}"))
    P.append((p, c, e, int(rng.integers(p['frames']))))
fps = 20; N = int(secs * fps); frames = []
for i in range(N):
    t = i / fps
    img = bg.copy(); em = bge.copy()
    for p, c, e, off in P:
        f = (int(t * p['fps']) + off) % p['frames']; w = p['w']
        cf = c[:, f * w:(f + 1) * w]; ef = e[:, f * w:(f + 1) * w]
        ys, xs = slice(p['y'], p['y'] + p['h']), slice(p['x'], p['x'] + w)
        a = cf[..., 3:] > 0; img[ys, xs] = np.where(a, cf[..., :3], img[ys, xs])
        a = ef[..., 3:] > 0; em[ys, xs] = np.where(a, ef[..., :3], em[ys, xs])
    out = img.astype(np.float32)
    if glow:
        g = ndi.gaussian_filter(em.astype(np.float32), (4, 4, 0)) * 0.35
        out = np.clip(out + g, 0, 255)
    cr = out[y0:y1, x0:x1].astype(np.uint8)
    frames.append(Image.fromarray(cr).resize(((x1 - x0) * k, (y1 - y0) * k), Image.NEAREST))
frames[0].save(outp, save_all=True, append_images=frames[1:], duration=1000 // fps, loop=0, optimize=False)
print('wrote', outp, len(frames))
