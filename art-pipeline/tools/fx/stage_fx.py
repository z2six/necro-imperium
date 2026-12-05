"""Live layers for an Ashen or Greywall stage, from its pipeline outputs (conv, drawn) and its dumped lights.
Every visible warm light becomes a patch: a fire (a baked flame fixture, mat 11) gets a hand-animated flame and a
flickering pool; a lantern (glass, mat 21) breathes; a light with no fixture is a pool only. Lights further than
FAR_D are skipped (far camp fires and city windows stay baked). Seats (flames_still's format) add hand-drawn flame
patches, for fires that are not a fixture (the burning barn). Particles: embers and smoke at each fire, plus the
region's ambient drift (ash for Ashen and Greywall, spores for the bog) in place of Frostgrave's snow.
usage: stage_fx.py <stage dir> <stem> <region: ash|bog|eclipse|none> (eclipse: light rain; none: embers only) '<converter overrides json>' [seats.json marks.json]
  <stage dir> holds conv/, drawn/ and fxd/lights_all.json (tools/fx/dump_lights.py); writes <stage dir>/fx/"""
import sys, os, json, subprocess
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, HERE)
FAR_D = 120.0

AMBIENT = {
    'ash': [dict(id='ash_far', kind='ash', x=0, y=-12, w=1040, h=10, rate=14, life=[16, 24], vx=[2, 8], vy=[8, 14], gravity=0,
                 sway=[2.5, 0.4], ramp=[[0.0, '#8a7a72', 0.5], [0.9, '#8a7a72', 0.5], [1.0, '#8a7a72', 0.0]], size=1, em=0.0,
                 sort_y=0, note='grey ash drifting down behind the units'),
            dict(id='ash_near', kind='ash', x=0, y=-12, w=1040, h=10, rate=4, life=[10, 15], vx=[4, 12], vy=[16, 26], gravity=0,
                 sway=[3.0, 0.6], ramp=[[0.0, '#b0a096', 0.8], [0.9, '#b0a096', 0.8], [1.0, '#b0a096', 0.0]], size=[1, 2],
                 em=0.0, sort_y=480, note='a few larger flakes in front of the units')],
    'bog': [dict(id='spores', kind='mote', x=0, y=200, w=1040, h=170, rate=3, life=[4, 7], vx=[-3, 3], vy=[-4, -1], gravity=0,
                 sway=[2.0, 0.3], ramp=[[0.0, '#c8e0a0', 0.0], [0.3, '#d8f0a8', 0.9], [0.7, '#b8d890', 0.7], [1.0, '#b8d890', 0.0]],
                 size=1, em=0.8, sort_y=0, note='pale green motes over the reeds and water, softly glowing')],
}
# Greywall: a light rain, not ash (owner, review 20261205-1742: "no need for the snow particles here, but let's do a bit
# of rain (not too much)"). streak: the drop is drawn as a line this many px long, back along its velocity.
AMBIENT['eclipse'] = [dict(id='rain_far', kind='rain', x=-40, y=-12, w=1120, h=10, rate=55, life=[1.6, 2.0], vx=[-40, -30],
                           vy=[250, 290], gravity=0, sway=[0, 0], streak=5, size=1,
                           ramp=[[0.0, '#b8a0a8', 0.5], [0.95, '#b8a0a8', 0.5], [1.0, '#8a6a74', 0.0]], em=0.0, sort_y=0,
                           note='thin, sparse drops behind the units; a 5 px streak slanting left'),
                      dict(id='rain_near', kind='rain', x=-40, y=-12, w=1120, h=10, rate=14, life=[1.2, 1.5], vx=[-55, -45],
                           vy=[360, 400], gravity=0, sway=[0, 0], streak=8, size=1,
                           ramp=[[0.0, '#dcccd0', 0.7], [0.95, '#dcccd0', 0.7], [1.0, '#b49aa2', 0.0]], em=0.0, sort_y=480,
                           note='a few longer drops in front of the units')]
AMBIENT['none'] = []      # the chapel: no ambient drift (owner, review 20261205-1742)


def comp(mat, x, y, cls):
    X, Y = int(round(x)), int(round(y)); H, W = mat.shape
    m = np.zeros(mat.shape, bool); ys_, xs_ = slice(max(0, Y - 14), Y + 10), slice(max(0, X - 10), min(W, X + 10))
    m[ys_, xs_] = mat[ys_, xs_] == cls
    if not m.any(): return None
    lab, _ = ndi.label(m); yy, xx = np.nonzero(m); k = ((yy - y) ** 2 + (xx - x) ** 2).argmin()
    cy, cx = np.nonzero(lab == lab[yy[k], xx[k]]); return cx.min(), cy.min(), cx.max() + 1, cy.max() + 1


def plan(sd):
    J = json.load(open(f'{sd}/fxd/lights_all.json')); D = np.load(f'{sd}/conv/D.npz'); mat = D['mat']; H, W = mat.shape
    spec, pf = [], []
    for i, l in enumerate(J['lights']):
        x, y = l['px']
        if l['group'] != 'warm' or l['type'] != 'POINT' or not (0 <= x < W and 0 <= y < H) or not (0 < l['depth'] < FAR_D): continue
        f = comp(mat, x, y, 11); g = comp(mat, x, y, 21)
        sid = f"l{i:02d}"
        if f:
            fw, fh = int(f[2] - f[0]), int(f[3] - f[1])
            if fw * fh <= 2: fw, fh = 2, 3
            w, h = round(max(1.2, fw * 0.5), 1), round(max(5.0, fh * 1.4), 1)
            spec.append([f'fire_{sid}', l['name'], 'fire', 0.3, 12, 10, [w, h], 11 + 10 * i])
            pf.append([f'fire_{sid}', [int((f[0] + f[2]) / 2), int(f[3] - h)], int(f[3] + 2), bool(fw >= 5)])
        elif g:
            spec.append([f'lamp_{sid}', l['name'], 'lamp', 0.12, 8, 8, None, 11 + 10 * i])
        else:
            spec.append([f'pool_{sid}', l['name'], 'pool', 0.2, 12, 10, None, 11 + 10 * i])
    return spec, pf


def seat_patches(sd, stem, seats, marks, NF=12, fps=10):
    """the seats' hand-drawn flames as one patch per seat (frames side by side), over the drawn backdrop"""
    from flame_overlay import flames, RAMP
    bg = np.array(Image.open(f'{sd}/drawn/final.png').convert('RGB')); H, W = bg.shape[:2]
    mk = json.load(open(marks)); out = []
    for i, (l, r, n, w, h) in enumerate(seats):
        (x0, y0), (x1, y1) = mk[l], mk[r]
        tns = [flames(W, H, (x0, y0, x1, y1), int(n), float(w), float(h), f / NF, 7 + 31 * i) for f in range(NF)]
        on = np.zeros((H, W), bool)
        for t in tns: on |= t > 0
        yy, xx = np.nonzero(on)
        if not len(yy): continue
        bx0, by0, bx1, by1 = xx.min(), yy.min(), xx.max() + 1, yy.max() + 1
        col, em = [], []
        for t in tns:
            c = np.zeros((by1 - by0, bx1 - bx0, 4), np.uint8); tt = t[by0:by1, bx0:bx1]; o = tt > 0
            c[o, :3] = RAMP[tt[o]]; c[o, 3] = 255; col.append(c); em.append(c.copy())
        sid = f'flames_{l.split()[0]}'
        Image.fromarray(np.hstack(col)).save(f'{sd}/fx/fire/{sid}_col.png'); Image.fromarray(np.hstack(em)).save(f'{sd}/fx/fire/{sid}_em.png')
        out.append(dict(id=sid, kind='flame', x=int(bx0), y=int(by0), w=int(bx1 - bx0), h=int(by1 - by0), frames=NF, fps=fps,
                        col=f'{sid}_col.png', em=f'{sid}_em.png', levels=[1.0] * NF, light=None, opaque_px=int(on.sum())))
    return out


if __name__ == '__main__':
    sd, stem, region, ovr = sys.argv[1:5]
    sd = os.path.abspath(sd); os.makedirs(f'{sd}/fx/fire', exist_ok=True); os.makedirs(f'{sd}/fx/particles', exist_ok=True)
    spec, pf = plan(sd)
    json.dump(spec, open(f'{sd}/fxd/spec.json', 'w'), indent=1); json.dump(pf, open(f'{sd}/fxd/pfires.json', 'w'))
    print(len(spec), 'patches planned:', ' '.join(s[0] for s in spec), flush=True)
    env = dict(os.environ, NI3D_FG=sd, NI3D_FXDATA=f'{sd}/fxd', NI3D_STAGE=stem, NI3D_OVR=ovr,
               NI3D_SPEC=f'{sd}/fxd/spec.json', NI3D_PFIRES=f'{sd}/fxd/pfires.json')
    py = sys.executable
    subprocess.run([py, os.path.join(HERE, 'fire_patches.py'), f'{sd}/fx/fire'], env=env, check=True)
    if len(sys.argv) > 6:
        fj = f'{sd}/fx/fire/{stem}.fire.json'; FJ = json.load(open(fj))
        FJ['patches'] += seat_patches(sd, stem, json.load(open(sys.argv[5])), sys.argv[6]); json.dump(FJ, open(fj, 'w'), indent=1)
    subprocess.run([py, os.path.join(HERE, 'particles.py'), f'{sd}/fx/particles'], env=env, check=True)
    pj = f'{sd}/fx/particles/{stem}.particles.json'; P = json.load(open(pj))
    P['emitters'] = [e for e in P['emitters'] if e['kind'] not in ('snow', 'glint')] + AMBIENT[region]
    json.dump(P, open(pj, 'w'), indent=1)
    g = f'{sd}/fx/particles/{stem}_glints.png'
    if os.path.exists(g): os.remove(g)                     # our own scratch output: no snow, no glints here
    print('particles', [e['id'] for e in P['emitters']])
