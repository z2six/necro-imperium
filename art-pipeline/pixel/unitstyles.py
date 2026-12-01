"""Sprite converters for the six unit art directions (renders from scenes/units6.py).

Every direction starts from the same thin-part-preserving downsample as pixel/unitsprite.py, then recolours the
figure in its own way:

  toybox   3 flat tones per part, candy saturation, near-black outline
  gothic   6 deep tones, desaturated toward bone and dried blood, shadows sink to warm black, no outer outline
  snes     4 tones with hue-shifted ramps, whole sprite reduced to 16 colours, checker dither on band edges,
           dark outline
  8bit     rendered at half size: 2 tones, the sprite reduced to 4 colours (3 + 1 glow), outline, then each pixel
           doubled (chunky 2x pixels)
  hd2d     6 tones keeping the material's own variation, soft glow spill around glowing parts, selective outline
           (a dark version of the colour it touches)
  ink      shadow-puppet: the figure in one ink (dark for the undead, pale for the living) with a lighter rim, bone
           masks in the opposite ink, glowing parts and gold accents kept

usage: python pixel/unitstyles.py <exr> <S> <out_prefix> <direction> ['{"ink": "dark"}']"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from pixel import exr
from pixel.convert import to_oklab, from_oklab, srgb_enc, lum
from pixel.unitsprite import downsample, kmeans1, GLOW_CLASSES

B4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]]) / 16.0
STY = {
    'toybox': dict(cuts=(0.42, 1.2), levels=(0.74, 1.0, 1.12), alb_k=1, sat=1.6, cool=0.06, warm=0.02, outline=0.03, inner=0.55),
    'gothic': dict(cuts=(0.1, 0.22, 0.4, 0.65, 1.0), levels=(0.16, 0.3, 0.46, 0.64, 0.82, 1.0), alb_k=3, sat=0.5,
                   cool=-0.03, warm=0.0, outline=None, inner=0.65),
    'snes': dict(cuts=(0.28, 0.6, 1.05), levels=(0.55, 0.77, 0.95, 1.1), alb_k=2, sat=1.3, cool=0.07, warm=0.02,
                 outline=0.06, inner=0.62, colours=16, dither=0.07),
    '8bit': dict(cuts=(0.12,), levels=(0.7, 1.0), alb_k=1, sat=1.35, cool=0.05, warm=0.0, outline=0.0, inner=0.45,
                 colours=9, double=True),
    'hd2d': dict(cuts=(0.15, 0.3, 0.5, 0.78, 1.15), levels=(0.42, 0.56, 0.7, 0.84, 0.97, 1.1), alb_k=4, sat=1.1,
                 cool=0.03, warm=0.015, outline=0.42, inner=0.78, halo=0.38),
    'ink': dict(cuts=(0.85,), levels=(1.0, 1.0), alb_k=1, sat=1.0, cool=0.0, warm=0.0, outline=None, inner=None),
}
INKS = {'dark': ('#161a26', '#3a4866', '#e8e2d2'), 'pale': ('#e6e1d4', '#fbf8f0', '#232838')}   # body, rim, mask
INK_LINE = {'dark': '#6a7ba4', 'pale': '#232838'}   # cut-out line around the silhouette: moonlit for dark ink, ink for pale
INK_KEEP = (29,)            # gold accents survive the ink
INK_MASK = (23, 26)         # bone and skin become the mask ink


def hexf(h): return np.array([int(h[i:i + 2], 16) for i in (1, 3, 5)], np.float32) / 255


def recolour(D, st, exposure=1.0):
    solid = D['solid']; obj = D['obj']; mat = D['mat']
    shaded = D['combined'] * exposure
    alb = np.maximum(D['diff_col'], 1e-4)
    light = lum(shaded) / np.maximum(lum(alb), 1e-3)
    glow = solid & (np.isin(mat, GLOW_CLASSES) | (lum(D['emit']) > 0.05))
    band = np.digitize(light, st['cuts'])
    if st.get('dither'):     # checker between neighbouring bands near each cut
        yy, xx = np.indices(light.shape); chk = ((yy + xx) % 2) == 0
        for c in st['cuts']:
            near = np.abs(light - c) < st['dither'] * c
            band = np.where(near & chk, np.digitize(c + 1e-4, st['cuts']), np.where(near, np.digitize(c - 1e-4, st['cuts']), band))
    out = np.zeros(solid.shape + (3,), np.float32)
    for o in np.unique(obj[solid & ~glow]):
        sel = solid & ~glow & (obj == o)
        lab = to_oklab(srgb_enc(alb[sel]))
        cents, lbl = kmeans1(lab, st['alb_k'])
        base = cents[lbl]
        f = np.array(st['levels'])[band[sel]]
        L = np.clip(base[:, 0] * f + (f - 1) * 0.06, 0.02, 0.98)
        cool = (1 - np.minimum(f, 1)) * st['cool']; warm = np.maximum(f - 0.95, 0) * st['warm'] * 10
        k = st['sat'] * (0.85 + 0.25 * np.minimum(f, 1))
        A = base[:, 1] * k - cool * 0.35 + warm * 0.2
        Bc = base[:, 2] * k - cool + warm
        out[sel] = np.clip(from_oklab(np.stack([L, A, Bc], -1)), 0, 1)
    if glow.any():
        g = srgb_enc(np.clip(shaded[glow] / np.maximum(shaded[glow].max(-1, keepdims=True), 1e-3), 0, 1))
        lab = to_oklab(g); lab[:, 0] = np.clip(lab[:, 0] * 1.05 + 0.05, 0, 0.97); lab[:, 1:] *= 1.15
        out[glow] = np.clip(from_oklab(lab), 0, 1)
    return out, glow, light


def palette_reduce(out, sel, n):
    """k-means the selected pixels to n colours in OKLab (perceptual), in place"""
    if sel.sum() <= n: return
    lab = to_oklab(out[sel])
    c, lbl = kmeans1(lab * np.array([1.6, 1, 1]), n, it=16)
    out[sel] = np.clip(from_oklab(c[lbl] / np.array([1.6, 1, 1])), 0, 1)


def inner_lines(out, D, glow, k):
    solid = D['solid']; obj = D['obj']
    dep = np.where(solid, D['depth'], 1e9); inner = np.zeros_like(solid)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nd = np.roll(dep, (dy, dx), (0, 1)); no = np.roll(obj, (dy, dx), (0, 1))
        inner |= solid & (nd < dep - 0.12) & (no != obj)
    inner &= ~glow
    if inner.any():
        lab = to_oklab(out[inner]); lab[:, 0] *= k; lab[:, 1:] *= 0.9
        out[inner] = np.clip(from_oklab(lab), 0, 1)


def ring(sol, col, k, fixed=None):
    """1 px outline outside the silhouette; colour: a deep version of what it touches (or a fixed colour)"""
    rg = np.zeros_like(sol); acc = np.zeros(col.shape, np.float32); cnt = np.zeros(sol.shape, np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        ns = np.roll(sol, (dy, dx), (0, 1)); nc = np.roll(col, (dy, dx), (0, 1))
        rg |= ~sol & ns; acc += nc * ns[..., None]; cnt += ns
    if fixed is not None:
        col[rg] = fixed
    else:
        oc = acc[rg] / np.maximum(cnt[rg], 1)[:, None]
        lab = to_oklab(oc); lab[:, 0] = np.minimum(lab[:, 0] * k, 0.22); lab[:, 1:] *= 0.55
        col[rg] = np.clip(from_oklab(lab), 0, 1)
    return rg


def convert(src, S, prefix, direction, opts=None):
    opts = opts or {}
    st = dict(STY[direction]); st.update(opts.get('style', {}))
    D = downsample(exr.load(src), S)
    solid = D['solid']; mat = D['mat']
    out, glow, light = recolour(D, st, opts.get('exposure', 1.0))
    if direction == 'ink':
        body, rim, mask = (hexf(h) for h in INKS[opts.get('ink', 'dark')])
        lit = light > np.percentile(light[solid & ~glow], 80) if (solid & ~glow).any() else np.zeros_like(solid)
        keep = np.isin(mat, INK_KEEP); msk = np.isin(mat, INK_MASK) & ~glow
        o2 = np.where(lit[..., None], rim, body) * np.ones_like(out)
        mshade = np.where((light < np.percentile(light[msk], 35))[..., None], mask * 0.82, mask) if msk.any() else mask
        o2 = np.where(msk[..., None], mshade * np.ones_like(out), o2)
        o2 = np.where((keep | glow)[..., None], out, o2)
        out = o2.astype(np.float32)
    if st.get('inner'): inner_lines(out, D, glow, st['inner'])
    if direction == 'hd2d' and glow.any():
        near = np.zeros_like(solid)
        for dy in (-1, 0, 1):
            for dx in (-1, 0, 1): near |= np.roll(glow, (dy, dx), (0, 1))
        spill = near & solid & ~glow
        gc = out[glow].mean(0)
        out[spill] = out[spill] * (1 - st['halo']) + gc * st['halo']
    if st.get('colours'):
        n = st['colours'] - (1 if direction == '8bit' else 0) - (1 if st.get('outline') is not None else 0)
        palette_reduce(out, solid & ~glow, max(2, n - (2 if direction == 'snes' and glow.any() else 0)))
        if glow.any(): palette_reduce(out, glow, 1 if direction == '8bit' else 2)
    pad = 1
    sol = np.pad(solid, pad); col = np.pad(out, ((pad, pad), (pad, pad), (0, 0)))
    if st.get('outline') is not None:
        if direction == 'ink' or direction == '8bit':
            fixed = hexf(INKS['dark'][0]) * 0.6 if direction == '8bit' else None
            rg = ring(sol, col, st['outline'], fixed)
        else:
            rg = ring(sol, col, st['outline'])
    elif direction == 'ink':
        rg = ring(sol, col, 0.0, hexf(INK_LINE[opts.get('ink', 'dark')]))
    else:
        rg = np.zeros_like(sol)
    alpha = sol | rg
    gl = np.pad(glow, pad)
    if st.get('double'):
        col = col.repeat(2, 0).repeat(2, 1); alpha = alpha.repeat(2, 0).repeat(2, 1); gl = gl.repeat(2, 0).repeat(2, 1)
    rgba = np.dstack([(col * 255 + .5).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    rgba[~alpha] = 0
    Image.fromarray(rgba, 'RGBA').save(prefix + '.png')
    e = np.zeros_like(col); e[gl] = col[gl]
    Image.fromarray((e * 255 + .5).astype(np.uint8)).save(prefix + '_e.png')
    prev = Image.new('RGBA', (rgba.shape[1], rgba.shape[0]), (58, 62, 72, 255)); prev.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    prev.convert('RGB').resize((rgba.shape[1] * 4, rgba.shape[0] * 4), Image.NEAREST).save(prefix + '_x4.png')
    ys, xs = np.nonzero(alpha)
    ncol = len(np.unique(rgba[alpha][:, :3], axis=0))
    return dict(w=int(alpha.shape[1]), h=int(alpha.shape[0]), colours=ncol,
                bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])


if __name__ == '__main__':
    src, S, prefix, d = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4]
    opts = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None
    print(json.dumps(convert(src, S, prefix, d, opts)))
