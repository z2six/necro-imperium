"""Preview of Frostgrave's live layers as the game would draw them: backdrop, fire pools and flames, the Glimpse, the
particle emitters (a small simulator that follows bg_frost.particles.json), and a soft bloom from the emissive layer.
usage: preview_all.py <fx dir> <out.mp4> x0,y0,x1,y1 scale seconds [glimpse_plan]
glimpse_plan: 'peek@1.0,startle@6.0+14' = play peek at 1 s; play peek at 6 s and click on its frame 14"""
import sys, os, json, math, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FG = os.environ.get('NI3D_FG', os.path.join(ROOT, 'out', 'fgw'))      # the stage's pipeline outputs
fx, outp = sys.argv[1], sys.argv[2]
x0, y0, x1, y1 = map(int, sys.argv[3].split(',')); K = int(sys.argv[4]); secs = float(sys.argv[5])
plan = sys.argv[6] if len(sys.argv) > 6 else 'peek@1.0,startle@6.0+14'
FPS = 20
bg = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB')).astype(np.float32)
bge = np.array(Image.open(f'{FG}/drawn/final_e.png').convert('RGB')).astype(np.float32)
hx = lambda h: np.array([int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)], np.float32)

def load_strip(d, p):
    return np.array(Image.open(f"{d}/{p['col']}")), np.array(Image.open(f"{d}/{p['em']}"))
FJ = json.load(open(f'{fx}/fire/bg_frost.fire.json'))
rng = np.random.default_rng(5)
fires = [(p, *load_strip(f'{fx}/fire', p), int(rng.integers(p['frames']))) for p in FJ['patches']]
GJ = json.load(open(f'{fx}/glimpse/bg_frost.glimpse.json'))
G = {k: (GJ[k], *load_strip(f'{fx}/glimpse', GJ[k])) for k in ('peek', 'startle')}
PJ = json.load(open(f'{fx}/particles/bg_frost.particles.json'))
glmask = np.array(Image.open(f'{fx}/particles/bg_frost_glints.png')) > 0
gly, glx = np.nonzero(glmask)

def blit(img, em, p, c, e, f):
    w = p['w']; cf = c[:, f * w:(f + 1) * w]; ef = e[:, f * w:(f + 1) * w]
    ys, xs = slice(p['y'], p['y'] + p['h']), slice(p['x'], p['x'] + w)
    a = cf[..., 3:] > 0; img[ys, xs] = np.where(a, cf[..., :3], img[ys, xs])
    a = ef[..., 3:] > 0; em[ys, xs] = np.where(a, ef[..., :3], em[ys, xs])

# the glimpse timeline: list of (start time, strip, first frame, last frame)
tl = []
for item in plan.split(','):
    kind, rest = item.split('@')
    if kind == 'peek':
        tl.append((float(rest), 'peek', 0, G['peek'][0]['frames']))
    else:
        t, clk = rest.split('+'); t = float(t); clk = int(clk)
        tl.append((t, 'peek', 0, clk + 1)); tl.append((t + (clk + 1) / 10, 'startle', 0, G['startle'][0]['frames']))
hold_startle_after = max([s + (b - a) / 10 for s, k, a, b in tl if k == 'startle'] or [1e9])

def ramp_at(r, u):
    c, a = r[0][1], r[0][2]
    for t, cc, aa in r:
        if u >= t: c, a = cc, aa
    return hx(c), a

parts = []   # [emitter, x, y, vx, vy, age, life, phase]
def spawn(E, dt):
    n = rng.poisson(E['rate'] * dt)
    for _ in range(n):
        life = rng.uniform(*E['life'])
        if E['kind'] == 'glint':
            i = rng.integers(len(gly)); parts.append([E, float(glx[i]), float(gly[i]), 0, 0, 0, life, 0, rng.random() < E.get('cross', 0)])
        else:
            parts.append([E, E['x'] + rng.uniform(0, E['w']), E['y'] + rng.uniform(0, E['h']), rng.uniform(*E['vx']),
                          rng.uniform(*E['vy']), 0, life, rng.uniform(0, 2 * math.pi), False])
# warm up the particles (snow already falling)
dt = 1 / FPS
for i in range(int(20 * FPS)):
    for E in PJ['emitters']: spawn(E, dt)
    for p in parts:
        E = p[0]; p[5] += dt; p[4] += E.get('gravity', 0) * dt; p[1] += p[3] * dt; p[2] += p[4] * dt
    parts = [p for p in parts if p[5] < p[6] and p[2] < 490]

proc = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{(x1 - x0) * K}x{(y1 - y0) * K}',
                         '-r', str(FPS), '-i', '-', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '16', '-preset', 'slow', outp], stdin=subprocess.PIPE)
for i in range(int(secs * FPS)):
    t = i / FPS
    img = bg.copy(); em = bge.copy()
    for p, c, e, off in fires:
        blit(img, em, p, c, e, (int(t * p['fps']) + off) % p['frames'])
    for s, k, a, b in tl:
        f = a + int((t - s) * 10)
        if s <= t and f < b: blit(img, em, G[k][0], G[k][1], G[k][2], f)
    if t >= hold_startle_after:
        blit(img, em, G['startle'][0], G['startle'][1], G['startle'][2], G['startle'][0]['frames'] - 1)
    for E in PJ['emitters']: spawn(E, dt)
    layer_front = []
    for p in parts:
        E = p[0]; p[5] += dt
        if E['kind'] != 'glint':
            p[4] += E.get('gravity', 0) * dt; p[1] += p[3] * dt; p[2] += p[4] * dt
    parts = [p for p in parts if p[5] < p[6] and -20 < p[2] < 490]
    for p in parts:
        E = p[0]; u = p[5] / p[6]
        col, al = ramp_at(E['ramp'], u)
        sw = E.get('sway', [0, 0]); X = p[1] + sw[0] * math.sin(2 * math.pi * sw[1] * p[5] + p[7]); Y = p[2]
        sz = E['size']; s_ = sz if not isinstance(sz, list) else sz[0] + (sz[1] - sz[0]) * u
        s_ = max(1, int(round(s_)))
        xi, yi = int(round(X)), int(round(Y))
        pts = [(xi + a, yi + b) for a in range(s_) for b in range(s_)]
        if E['kind'] == 'glint' and p[8] and 0.25 < u < 0.55: pts += [(xi - 1, yi), (xi + 1, yi), (xi, yi - 1), (xi, yi + 1)]
        for X_, Y_ in pts:
            if 0 <= X_ < 1040 and 0 <= Y_ < 480:
                img[Y_, X_] = img[Y_, X_] * (1 - al) + col * al
                if E.get('em', 0): em[Y_, X_] = np.maximum(em[Y_, X_], col * E['em'] * al)
    g = ndi.gaussian_filter(em, (5, 5, 0)) * 0.42 + ndi.gaussian_filter(em, (1.5, 1.5, 0)) * 0.12
    out = np.clip(img + g, 0, 255)[y0:y1, x0:x1].astype(np.uint8)
    out = np.repeat(np.repeat(out, K, 0), K, 1)
    proc.stdin.write(out.tobytes())
proc.stdin.close(); proc.wait()
print('wrote', outp)
