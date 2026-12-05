"""Frostgrave particle emitters (Main Dev's format) and the snow-glint mask.
All positions are backdrop pixels of the 1040x480 image (world x = x - 260). Particles are 1-pixel art: draw them at
whole pixels, no smoothing; a colour ramp is a list of [t (0..1 of life), '#rrggbb', alpha] steps, not a gradient.
usage: venv/bin/python tools/fx/particles.py <out dir>"""
import sys, os, json
import numpy as np
from PIL import Image
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FG = os.environ.get('NI3D_FG', os.path.join(ROOT, 'out', 'fgw'))      # the stage's pipeline outputs
D = dict(np.load(f'{FG}/conv/D.npz'))
lum = lambda x: x[..., 0] * .2126 + x[..., 1] * .7152 + x[..., 2] * .0722

EMBER = [[0.0, '#fffd8d', 1.0], [0.2, '#ffc26b', 1.0], [0.5, '#ff8a3a', 1.0], [0.8, '#d9502a', 0.8], [0.95, '#7a2a1a', 0.5]]
SMOKE = [[0.0, '#2c3044', 0.0], [0.1, '#3a3f55', 0.45], [0.6, '#454b63', 0.3], [1.0, '#4f5670', 0.0]]
CHIMNEY = [[0.0, '#9aa7c6', 0.0], [0.08, '#9aa7c6', 0.55], [0.5, '#7d8aab', 0.35], [1.0, '#6b7896', 0.0]]
# fires: id, flame tip (x, y), foot row (for sorting with units), brazier?
FIRES = [('brazier_terrace', (552, 345), 362, True), ('torch_gate_l', (704, 329), 362, False),
         ('torch_gate_r', (771, 329), 362, False), ('brazier_gate', (846, 349), 366, True),
         ('torch_wall_1', (898, 323), 360, False), ('torch_wall_2', (992, 370), 400, False)]
STAGE = os.environ.get('NI3D_STAGE', 'bg_frost')
if os.environ.get('NI3D_PFIRES'):              # other stages: [[id, [tip x, tip y], foot row, brazier?], ...]
    FIRES = [(f[0], tuple(f[1]), f[2], f[3]) for f in json.load(open(os.environ['NI3D_PFIRES']))]
E_ = []
for fid, (x, y), foot, big in FIRES:
    E_.append(dict(id=f'embers_{fid}', kind='ember', x=x - (2 if big else 1), y=y - 2, w=5 if big else 3, h=2,
                   rate=4.0 if big else 1.6, life=[0.9, 1.8], vx=[-4, 4], vy=[-26, -15], gravity=6, sway=[1.5, 1.6],
                   ramp=EMBER, size=1, em=1.0, sort_y=foot))
    if big:
        E_.append(dict(id=f'smoke_{fid}', kind='smoke', x=x - 2, y=y - 4, w=5, h=2, rate=2.5, life=[2.5, 3.6], vx=[-1, 4],
                       vy=[-12, -7], gravity=-0.5, sway=[1.0, 0.5], ramp=SMOKE, size=[1, 3], em=0.0, sort_y=foot))
if STAGE == 'bg_frost': E_.append(dict(id='smoke_inn_chimney', kind='smoke', x=454, y=172, w=5, h=2, rate=1.8, life=[4.0, 6.0], vx=[1, 5],
               vy=[-9, -5], gravity=-0.3, sway=[1.5, 0.4], ramp=CHIMNEY, size=[2, 5], em=0.0, sort_y=0,
               note='moonlit chimney smoke drifting right; behind everything in the lane'))
E_.append(dict(id='snow_far', kind='snow', x=0, y=-12, w=1040, h=10, rate=40, life=[14, 22], vx=[-3, 5], vy=[14, 22],
               gravity=0, sway=[2.0, 0.6], ramp=[[0.0, '#c9d6f2', 0.55], [0.9, '#c9d6f2', 0.55], [1.0, '#c9d6f2', 0.0]],
               size=1, em=0.0, sort_y=0, note='behind the units; dies at the bottom of the screen'))
E_.append(dict(id='snow_near', kind='snow', x=0, y=-12, w=1040, h=10, rate=12, life=[9, 14], vx=[-5, 8], vy=[30, 45],
               gravity=0, sway=[3.0, 0.8], ramp=[[0.0, '#eef3ff', 0.9], [0.9, '#eef3ff', 0.9], [1.0, '#eef3ff', 0.0]],
               size=[1, 2], em=0.0, sort_y=480, note='in front of the units; size 2 means a 2x2 flake'))
# glints: moonlit snow that faces up, lighter tones, not warm-lit
drawn = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB')); conv = np.array(Image.open(f'{FG}/conv/final.png').convert('RGB'))
mat, dep = D['mat'], D['depth']; m = lum(D['lg_moon']); w_ = lum(D['lg_warm']); nz = D['normal'][..., 2]
snow = (mat == 1) & (drawn == conv).all(-1) & (dep < 120)
g = np.zeros(snow.shape, bool) if not snow.any() else snow & (m > np.percentile(m[snow], 70)) & (nz > 0.4) & (m > 0.6 * w_)
L = drawn.astype(float).mean(-1)
if snow.any(): g &= L > np.percentile(L[snow], 55)
Image.fromarray((g * 255).astype(np.uint8)).save(f'{OUT}/{STAGE}_glints.png')
E_.append(dict(id='snow_glints', kind='glint', mask=f'{STAGE}_glints.png', rate=7, life=[0.35, 0.7],
               ramp=[[0.0, '#ffffff', 0.0], [0.3, '#f4f8ff', 1.0], [0.6, '#dbe6ff', 0.7], [1.0, '#dbe6ff', 0.0]],
               size=1, cross=0.2, em=0.6, sort_y=0,
               note='spawn on a random white pixel of the mask, no motion; cross: share drawn as a 3x3 plus at the peak'))
json.dump(dict(note='Particle emitters. x, y, w, h: spawn box in backdrop pixels (1040x480). rate per second, '
                    'life seconds, vx/vy px per second, gravity px/s^2 (+ is down), sway [amplitude px, Hz] side to side. '
                    'size: px, or [start, end] px over the life. ramp: steps [t, colour, alpha]. em: how much it feeds '
                    'the bloom. sort_y: the row it sorts at against units (0 behind all, 480 in front of all).',
               emitters=E_), open(f'{OUT}/{STAGE}.particles.json', 'w'), indent=1)
print(len(E_), 'emitters; glint px', int(g.sum()))
