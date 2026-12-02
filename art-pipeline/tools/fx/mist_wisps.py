"""Drifting mist wisps for a stage with a mist bank (first used on the Frostgrave gorge bridge, bg_frost_1).

Pixel-art wisp sprites (long, thin, ragged banks in two or three tones of the stage's own mist colours, with an
ordered-dither fringe instead of soft alpha) and a mask of where mist lives (low in the gorge, beyond the lane). The
game drifts each wisp slowly sideways across its band, wrapping, drawn only on white mask pixels, right after the
backdrop and fire patches (sort_y 0: behind everything in the lane).
usage: venv/bin/python tools/fx/mist_wisps.py <out dir>
env: NI3D_FG (stage outputs: conv/D.npz, drawn/final.png), NI3D_STAGE (file stem), NI3D_MIST '{"y_min": 100, "z_max": -12}'"""
import sys, os, json
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FG = os.environ['NI3D_FG']; STAGE = os.environ.get('NI3D_STAGE', 'bg_stage')
P = dict(y_min=100.0, z_max=-12.0); P.update(json.loads(os.environ.get('NI3D_MIST', '{}')))
D = dict(np.load(f'{FG}/conv/D.npz')); img = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB'))
pos, mat = D['pos'], D['mat']
H, W = mat.shape

# where mist lives: the gorge low and far, plus a few rows of fade above it (the mask's grey = how much shows)
core = (pos[..., 1] > P['y_min']) & (pos[..., 2] < P['z_max'])
emis = (D['emit'].sum(-1) > 0.05)
core &= ~emis                                   # never over the frozen falls' glow or a lit door
up = np.zeros_like(core, float); up[core] = 1.0
for k in range(1, 9):                           # fade upward over 8 rows, only above mist pixels
    sh = np.zeros_like(core); sh[:-k] = core[k:]
    up = np.maximum(up, np.where(sh & ~emis & (pos[..., 1] > P['y_min']), 1 - k / 9, 0))
mask = (up * 255).astype(np.uint8)
Image.fromarray(mask).save(f'{OUT}/{STAGE}_mist_mask.png')
ys, xs = np.nonzero(core)
box = [int(xs.min()), int(ys.min()), int(xs.max()) + 1, int(ys.max()) + 1]

# tones: the backdrop's own mist colour and two lighter steps toward the moonlight
cols, n = np.unique(img[core].reshape(-1, 3), axis=0, return_counts=True)
base = cols[n.argmax()].astype(float)
moon = np.array([0xc9, 0xd6, 0xf2], float)
TONES = ['#%02x%02x%02x' % tuple(int(round(v)) for v in base + (moon - base) * t) for t in (0.18, 0.36, 0.55)]
B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0


def wisp(w, h, seed):
    """a ragged horizontal bank: a few overlapping stretched blobs, thresholded to 3 tones; dithered fringe"""
    rng = np.random.default_rng(seed)
    Y, X = np.mgrid[0:h, 0:w].astype(float)
    f = np.zeros((h, w))
    for _ in range(5):
        cx = rng.uniform(0.2, 0.8) * w; cy = rng.uniform(0.35, 0.65) * h
        rx = rng.uniform(0.18, 0.35) * w; ry = rng.uniform(0.25, 0.45) * h
        f = np.maximum(f, np.exp(-(((X - cx) / rx) ** 2 + ((Y - cy) / ry) ** 2)))
    noise = ndi.gaussian_filter(rng.random((h, w)), (0.8, 3.0))
    f = f * (0.75 + 0.5 * (noise - noise.mean()) / max(noise.std() * 3, 1e-6))
    f = ndi.gaussian_filter(f, (0.5, 1.5))
    f /= f.max()
    th = B4[Y.astype(int) % 4, X.astype(int) % 4]
    rgba = np.zeros((h, w, 4), np.uint8)
    for j, (lo, c) in enumerate(zip((0.22, 0.5, 0.78), TONES)):
        on = f > lo + 0.14 * (th - 0.5) if j == 0 else f > lo
        rgb = [int(c[i:i + 2], 16) for i in (1, 3, 5)]
        rgba[on] = rgb + [255]
    return rgba


sprites = []
for i, (w, h) in enumerate([(72, 12), (56, 10), (96, 14), (44, 8), (80, 11)]):
    a = wisp(w, h, 300 + i)
    a = a[:, (a[..., 3] > 0).any(0)]; a = a[(a[..., 3] > 0).any(1)]
    nm = f'{STAGE}_wisp_{i}.png'; Image.fromarray(a).save(f'{OUT}/{nm}')
    sprites.append(dict(file=nm, w=int(a.shape[1]), h=int(a.shape[0])))

y0, y1 = box[1], box[3]
bands = [   # rows from the top of the mist down; slower and denser low down
    dict(y=[y0 + int(0.15 * (y1 - y0)), y0 + int(0.45 * (y1 - y0))], count=2, speed=[2.0, 3.5], alpha=0.55),
    dict(y=[y0 + int(0.45 * (y1 - y0)), y0 + int(0.75 * (y1 - y0))], count=3, speed=[1.2, 2.5], alpha=0.7),
    dict(y=[y0 + int(0.70 * (y1 - y0)), y1 - 4], count=3, speed=[0.8, 1.8], alpha=0.8),
]
json.dump(dict(note='Slowly drifting mist wisps. Draw each wisp sprite (whole pixels, no smoothing) at alpha x mask '
                    '(mask grey 0..255 = 0..1, in backdrop pixels 1040x480), right after the backdrop and fire patches, '
                    'behind everything in the lane. Each band holds count wisps (random sprite, random row in y, random '
                    'start x within box), drifting at speed px/s (half of them leftward), wrapping from one side of box '
                    'to the other; fade each in and out over 2 s at the wrap so none pops. Move in whole pixels.',
               box=box, mask=f'{STAGE}_mist_mask.png', sprites=sprites, bands=bands, tones=TONES, sort_y=0),
          open(f'{OUT}/{STAGE}.mist.json', 'w'), indent=1)
print('mist box', box, 'tones', TONES, 'mask px', int(core.sum()))
