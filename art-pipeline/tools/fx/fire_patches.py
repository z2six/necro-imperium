"""Frostgrave: flickering light pools and animated flames as pixel-exact patches over the backdrop.

For each torch, brazier and lantern: N frames. In frame f the light burns at m_f x its baked power; the stage is
restyled from its 3D passes with that much more or less of the light's own share (pools.shares), using the stage's own
palettes (stylise_fx, palette lock), so a pool grows and shrinks band by band in the backdrop's colours. Fires also
get a hand-animated flame (anim_fire's flipbook) in place of the baked one, and m_f follows the flame's size.
Writes <out>/<id>_col.png and <id>_em.png (frames side by side, RGBA) and <out>/bg_frost.fire.json.
usage: venv/bin/python tools/fx/fire_patches.py <out dir>"""
import sys, os, json, math, pickle, time
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT); sys.path.insert(0, os.path.join(ROOT, 'tools', 'fx')); sys.path.insert(0, os.path.join(ROOT, 'scenes'))
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import pools, stylise_fx as SF
from anim_fire import fire_heat

OUT = sys.argv[1]; os.makedirs(OUT, exist_ok=True)
FG = os.environ.get('NI3D_FG', os.path.join(ROOT, 'out', 'fgw'))      # the stage's pipeline outputs
D = dict(np.load(f'{FG}/conv/D.npz'))
conv = np.array(Image.open(f'{FG}/conv/final.png').convert('RGB'))
drawn = np.array(Image.open(f'{FG}/drawn/final.png').convert('RGB'))
FXD = os.environ.get('NI3D_FXDATA', os.path.join(ROOT, 'out', 'fx'))   # lights_all.json (tools/fx/dump_lights.py), palette lock
J = json.load(open(os.path.join(FXD, 'lights_all.json')))
LT = {l['name']: l for l in J['lights']}
warm = [l for l in J['lights'] if l['group'] == 'warm']
H, W = D['key'].shape; LEFT = 260            # world x = backdrop x - 260

# id, light, kind, amplitude, frames, fps, flame (w, h) or None, seed
STAGE = os.environ.get('NI3D_STAGE', 'bg_frost')                       # output file stem (bg_frost_1, ...)
OVR = json.loads(os.environ.get('NI3D_OVR', '{}'))                     # the stage's converter overrides (pixel/run.py's JSON)
SPEC = [   # (v2 scene: the gate passage fire and the lantern in front of the left gate torch were removed)
    ('brazier_terrace', 'pt.011', 'fire', 0.32, 12, 10, (3.3, 9.0), 11),
    ('torch_gate_l',    'pt',     'fire', 0.32, 12, 10, (1.3, 6.0), 21),
    ('torch_gate_r',    'pt.001', 'fire', 0.32, 12, 10, (1.2, 6.0), 31),
    ('brazier_gate',    'pt.017', 'fire', 0.32, 12, 10, (3.8, 10.0), 41),
    ('torch_wall_1',    'pt.016', 'fire', 0.32, 12, 10, (1.2, 5.5), 51),
    ('torch_wall_2',    'pt.015', 'fire', 0.32, 12, 10, (1.4, 6.5), 61),
    ('lamp_post_l',     'pt.009', 'lamp', 0.12, 8, 8, None, 71),
    ('lamp_post_r',     'pt.010', 'lamp', 0.12, 8, 8, None, 72),
    ('lamp_post_far',   'pt.013', 'lamp', 0.12, 8, 8, None, 74),
    ('lantern_inn',     'pt.003', 'lamp', 0.12, 8, 8, None, 75),
    ('lantern_tower',   'pt.005', 'lamp', 0.12, 8, 8, None, 76),
    ('lamp_chapel',     'pt.007', 'lamp', 0.12, 8, 8, None, 77),
]
if os.environ.get('NI3D_SPEC'):                                        # other stages: the same list as JSON
    SPEC = [tuple(tuple(v) if isinstance(v, list) else v for v in r) for r in json.load(open(os.environ['NI3D_SPEC']))]
RAMP = np.array([[0, 0, 0], [0xd9, 0x50, 0x2a], [0xff, 0x8a, 0x3a], [0xff, 0xc2, 0x6b], [0xff, 0xfd, 0x8d], [0xff, 0xff, 0xd1]], np.uint8)
TH = [0.12, 0.3, 0.5, 0.7, 0.83]

t0 = time.time()
names = [s[1] for s in SPEC]
S = pools.shares(D, warm, names, maxd={s[1]: (9.0 if s[2] == 'fire' else 5.0) for s in SPEC})
frac = np.stack([S[n]['frac'] for n in names], 0)
own = frac.argmax(0); fmax = frac.max(0)
print('shares', round(time.time() - t0, 1), flush=True)
LK, AQP = os.path.join(FXD, 'pal_lock.pkl'), os.path.join(FXD, 'aq_lock.npy')
if not (os.path.exists(LK) and os.path.exists(AQP)):
    # the stage's own palettes and posterized albedo, from one full restyle (it reproduces conv/final.png exactly)
    cf = dict(SF.PRESETS['final']); cf.update(OVR); cf['_pals'] = {}; cf['_aq'] = None
    img, _ = SF.stylise(D, cf)
    assert ((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8) == conv).all(), 'restyle does not reproduce the backdrop'
    pickle.dump(dict(cf['_pals']), open(LK, 'wb')); np.save(AQP, cf['_aq'])
lock = pickle.load(open(LK, 'rb'))
AQ = np.load(AQP)
mat = D['mat']; emis = pools.lum(D['emit']) > 0.02


def fixture_mask(L, cls):
    """the baked flame (11) or lantern glass (21) pixels of this light: the component nearest to it"""
    x, y = L['px']; X, Y = int(round(x)), int(round(y))
    m = np.zeros(mat.shape, bool); ys_, xs_ = slice(max(0, Y - 14), Y + 10), slice(max(0, X - 10), min(W, X + 10))
    m[ys_, xs_] = mat[ys_, xs_] == cls
    lab, nl = ndi.label(m)
    if not nl: return m
    ys, xs = np.nonzero(m); d = (ys - y) ** 2 + (xs - x) ** 2
    return lab == lab[ys[d.argmin()], xs[d.argmin()]]


def flame_tones(cw, ch, p0, w, h, t, seed):
    out = np.zeros((ch, cw), np.int8)
    X, Y = np.meshgrid(np.arange(cw) + 0.5, np.arange(ch) + 0.5)
    AL = -(Y - p0[1]); LAT = X - p0[0]
    heat = fire_heat(AL, LAT, t, w, h, seed, body=0.4, n=5, embers=0)
    for j, v in enumerate(TH): out[heat > v] = j + 1
    rng = np.random.default_rng(seed + 7)
    for j in range(2):                                                       # an ember or two lifting off the tip
        a = (t * 2 + j / 2 + rng.random() * 0.1) % 1.0
        if a > 0.8: continue
        ex = p0[0] + (rng.random() - 0.5) * 1.4 * w + 0.5 * math.sin(2 * math.pi * (a + j * 0.3))
        ey = p0[1] - h * (0.7 + 0.8 * a)
        X0, Y0 = int(math.floor(ex)), int(math.floor(ey))
        if 0 <= X0 < cw and 0 <= Y0 < ch and out[Y0, X0] == 0: out[Y0, X0] = 2 if a < 0.4 else 1
    return out


meta = []
for sid, ln, kind, amp, NF, fps, flame, seed in SPEC:
    t1 = time.time()
    L = LT[ln]; i = names.index(ln)
    terr = (own == i) & (fmax > 0.03)
    fix = fixture_mask(L, 11 if kind == 'fire' else 21) if kind != 'pool' else np.zeros(mat.shape, bool)   # pool: a light with no visible fixture
    ys, xs = np.nonzero(terr | fix)
    if not len(ys): print(sid, 'owns no visible pixels, skipped', flush=True); continue
    x0 = max(0, (xs.min() - 16) // 4 * 4); x1 = min(W, (xs.max() + 17 + 3) // 4 * 4)
    Dc = SF.crop(D, x0, x1); cw = x1 - x0
    cfg = dict(SF.PRESETS['final']); cfg.update(OVR); cfg['pal_lock'] = lock; cfg['aq_lock'] = AQ[:, x0:x1]
    base_c = conv[:, x0:x1]; ok = (conv[:, x0:x1] == drawn[:, x0:x1]).all(-1)
    T = terr[:, x0:x1]; FX = fix[:, x0:x1]
    contrib = S[ln]['contrib'][:, x0:x1]
    # flame frames first: their size drives the light level
    tones = []; area = []
    if flame:
        fy, fx = np.nonzero(FX)
        p0 = ((fx.min() + fx.max() + 1) / 2, fy.max() + 1.0)
        for f in range(NF):
            tn = flame_tones(cw, H, p0, flame[0], flame[1], f / NF, seed)
            tones.append(tn); area.append(float((tn >= 2).sum() + 0.5 * (tn == 1).sum()))
        a = np.array(area); z = (a - a.mean()) / max(a.std(), 1e-6)
        rng = np.random.default_rng(seed)
        ph = rng.random(2) * 2 * math.pi
        wave = np.array([0.6 * math.sin(2 * math.pi * f / NF + ph[0]) + 0.4 * math.sin(2 * math.pi * 3 * f / NF + ph[1]) for f in range(NF)])
        s = np.clip(0.6 * z / 1.5 + 0.5 * wave, -1, 1)
    else:
        rng = np.random.default_rng(seed); ph = rng.random(3) * 2 * math.pi
        s = np.array([0.55 * math.sin(2 * math.pi * f / NF + ph[0]) + 0.3 * math.sin(2 * math.pi * 2 * f / NF + ph[1])
                      + 0.15 * math.sin(2 * math.pi * 3 * f / NF + ph[2]) for f in range(NF)])
        s = s / max(1e-6, np.abs(s).max())
    m = 1 + amp * s
    outs = []
    for f in range(NF):
        Dv = dict(Dc); Dv['combined'] = Dc['combined'] + (m[f] - 1) * contrib
        if kind in ('lamp', 'pool'):                                          # the lantern glass breathes with it
            g = 1 + (m[f] - 1) * 1.5
            Dv['combined'] = np.where(FX[..., None], Dv['combined'] * g, Dv['combined'])
            Dv['emit'] = np.where(FX[..., None], Dc['emit'] * g, Dc['emit'])
        img, _ = SF.stylise(Dv, cfg)
        outs.append((np.clip(img, 0, 1) * 255 + .5).astype(np.uint8))
    chg = np.zeros((H, cw), bool)
    for o in outs: chg |= (o != base_c).any(-1)
    chg &= (T | FX) & ok
    col = [np.where(chg[..., None], o, drawn[:, x0:x1]) for o in outs]
    emL = np.array(Image.open(f'{FG}/drawn/final_e.png').convert('RGB'))[:, x0:x1]
    em = [emL.copy() for _ in range(NF)]
    emA = np.zeros((H, cw), bool)
    if flame:
        # the baked flame: fill with the surface behind (nearest pixel that is neither flame nor fixture)
        hole = FX
        _, (iy, ix) = ndi.distance_transform_edt(hole, return_indices=True)
        newU = np.zeros((H, cw), bool)
        for f in range(NF):
            c = col[f]; c[hole] = c[iy[hole], ix[hole]]
            tn = tones[f]; on = tn > 0
            c[on] = RAMP[tn[on]]
            e = em[f]; e[hole] = 0; e[on] = RAMP[tn[on]]
            newU |= on
        chg |= hole | newU; emA = hole | newU
    if kind in ('lamp', 'pool'):
        emA = FX.copy()
        for f in range(NF): em[f][FX] = col[f][FX]
    yy, xx = np.nonzero(chg | emA)
    if not len(yy): print(sid, 'no visible change, skipped', flush=True); continue
    bx0, by0, bx1, by1 = xx.min(), yy.min(), xx.max() + 1, yy.max() + 1
    def strip(frames, alpha):
        fr = [np.dstack([fm[by0:by1, bx0:bx1], (alpha[by0:by1, bx0:bx1] * 255).astype(np.uint8)]) for fm in frames]
        return Image.fromarray(np.hstack(fr))
    strip(col, chg).save(f'{OUT}/{sid}_col.png')
    strip(em, emA).save(f'{OUT}/{sid}_em.png')
    meta.append(dict(id=sid, kind=kind, x=int(x0 + bx0), y=int(by0), w=int(bx1 - bx0), h=int(by1 - by0), frames=NF, fps=fps,
                     col=f'{sid}_col.png', em=f'{sid}_em.png', levels=[round(float(v), 3) for v in m],
                     light=[round(L['px'][0] - LEFT, 1), round(L['px'][1], 1)], opaque_px=int(chg.sum())))
    print(sid, 'strip', x0, x1, 'patch', meta[-1]['x'], meta[-1]['y'], meta[-1]['w'], meta[-1]['h'], 'opaque', int(chg.sum()),
          'levels', round(float(m.min()), 2), round(float(m.max()), 2), 'secs', round(time.time() - t1, 1), flush=True)
json.dump(dict(note='Animated light pools and flames. x, y: top-left of the patch in backdrop pixels (1040x480, not world). '
                    'Each PNG holds the frames side by side (frame width w). col goes over the backdrop, em over the emissive map, '
                    'both normal alpha. levels: the light\'s power in each frame relative to the baked backdrop; scale the '
                    'light\'s live glow by it. light: the light\'s lights.json position (world x, y). Start each at a random '
                    'frame; a random hold of 0-2 frames now and then keeps neighbours from syncing.', patches=meta),
          open(f'{OUT}/{STAGE}.fire.json', 'w'), indent=1)
print('total', round(time.time() - t0, 1))
