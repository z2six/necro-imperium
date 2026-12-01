"""Unit sprites from 3D renders: a converter made for small characters (pixel/sprite.py is tuned for big props).

  1. Downsample S x S blocks keeping thin parts: a pixel is solid when 40% of its samples are the figure; it takes
     the part (object) with the most samples among those, with glowing parts (eyes, runes) weighted up so they
     survive at 1 px. Only that part's samples are averaged.
  2. Light bands: light = shaded colour / albedo. Each pixel's light is cut into a few bands; the colour is the
     part's albedo recoloured per band in OKLab, shadows shifted cool and lights warm (a hand-made colour ramp).
     'shaded' keeps 4 bands and the albedo's own variation; 'cel' uses 3 bands and one flat albedo per part.
  3. Lines: a 1 px outline outside the silhouette (a dark version of the colour it touches), and an inner line
     where one part passes in front of another (the part behind is darkened one step along the edge).
  4. Glow: emissive pixels keep their bright colour and go to the emissive map.

usage: python pixel/unitsprite.py <exr> <S> <out_prefix> [shaded|cel] [exposure]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from pixel import exr
from pixel.convert import to_oklab, from_oklab, srgb_enc, lum

GLOW_CLASSES = (10, 11, 21, 25)
STYLES = {
    'shaded': dict(cuts=(0.22, 0.42, 0.72, 1.15), levels=(0.5, 0.68, 0.85, 0.98, 1.1), alb_k=3, cool=0.035, warm=0.012,
                   sat=1.15, outline_k=0.3, inner_k=0.72),
    'cel':    dict(cuts=(0.5, 1.3), levels=(0.7, 1.02, 1.16), alb_k=1, cool=0.06, warm=0.02, sat=1.45, outline_k=0.04,
                   inner_k=0.6),
}


def blocks(a, S):
    H, W = a.shape[0] // S, a.shape[1] // S
    a = a[:H * S, :W * S]
    if a.ndim == 2: return a.reshape(H, S, W, S).transpose(0, 2, 1, 3).reshape(H, W, S * S)
    return a.reshape(H, S, W, S, -1).transpose(0, 2, 1, 3, 4).reshape(H, W, S * S, -1)


def downsample(P, S, solid=0.4, glow_w=2.5):
    a = blocks(P['combined'][..., 3], S)
    obj = blocks(P['obj'], S); mat = blocks(P['mat'], S)
    fg = (a > 0.5) & (obj > 0)
    cov = fg.mean(-1)
    w = np.where(fg, 1.0, 0.0) * np.where(np.isin(mat, GLOW_CLASSES), glow_w, 1.0)
    # score every candidate object by its weighted sample count
    cand = np.where(fg, obj, -1)
    score = np.zeros(cand.shape, np.float32)
    for k in range(cand.shape[-1]):
        score[..., k] = ((cand == cand[..., k:k + 1]) * w).sum(-1)
    score[cand < 0] = -1
    win = np.take_along_axis(cand, np.argmax(score, -1)[..., None], -1)[..., 0]
    m = (cand == win[..., None]) & fg
    n = np.maximum(m.sum(-1), 1)
    out = dict(solid=(cov >= solid) & (win > 0), obj=win, cover=cov)
    out['mat'] = np.take_along_axis(mat, np.argmax(m, -1)[..., None], -1)[..., 0]
    for k in ('combined', 'diff_col', 'emit', 'depth', 'normal'):
        b = blocks(np.nan_to_num(P[k], posinf=1e6), S)
        if b.ndim == 4:
            if k == 'combined':   # premultiplied: divide out the alpha
                al = (b[..., 3] * m).sum(-1) / n
                out[k] = (b[..., :3] * m[..., None]).sum(2) / n[..., None] / np.maximum(al, 1e-3)[..., None]
            else: out[k] = (b * m[..., None]).sum(2) / n[..., None]
        else: out[k] = (b * m).sum(-1) / n
    return out


def kmeans1(x, k, it=12):
    """tiny k-means for albedo clusters of one part (rows of OKLab)"""
    if len(x) <= k: return x.copy(), np.arange(len(x))
    c = np.array(sorted(x, key=lambda r: r[0]))[np.linspace(0, len(x) - 1, k).astype(int)]
    for _ in range(it):
        lab = np.argmin(((x[:, None] - c[None]) ** 2).sum(-1), 1)
        for j in range(k):
            if (lab == j).any(): c[j] = x[lab == j].mean(0)
    return c, lab


def convert(src, S, prefix, style='shaded', exposure=1.0):
    st = STYLES[style]; outline_k = st['outline_k']
    D = downsample(exr.load(src), S)
    solid = D['solid']; obj = D['obj']; mat = D['mat']
    H, W = solid.shape
    shaded = D['combined'] * exposure
    alb = np.maximum(D['diff_col'], 1e-4)
    light = lum(shaded) / np.maximum(lum(alb), 1e-3)
    glow = solid & (np.isin(mat, GLOW_CLASSES) | (lum(D['emit']) > 0.05))
    band = np.digitize(light, st['cuts'])
    out = np.zeros((H, W, 3), np.float32)
    # recolour each part: albedo clusters x light bands
    for o in np.unique(obj[solid & ~glow]):
        sel = solid & ~glow & (obj == o)
        lab = to_oklab(srgb_enc(alb[sel]))
        cents, lbl = kmeans1(lab, st['alb_k'])
        base = cents[lbl]
        b = band[sel]; f = np.array(st['levels'])[b]
        L = np.clip(base[:, 0] * f + (f - 1) * 0.06, 0.02, 0.98)
        cool = (1 - np.minimum(f, 1)) * st['cool']; warm = np.maximum(f - 0.95, 0) * st['warm'] * 10
        A = st['sat'] * base[:, 1] * (0.85 + 0.25 * np.minimum(f, 1)) - cool * 0.35 + warm * 0.2
        Bc = st['sat'] * base[:, 2] * (0.85 + 0.25 * np.minimum(f, 1)) - cool + warm
        out[sel] = np.clip(from_oklab(np.stack([L, A, Bc], -1)), 0, 1)
    if glow.any():
        g = srgb_enc(np.clip(shaded[glow] / np.maximum(shaded[glow].max(-1, keepdims=True), 1e-3), 0, 1))
        lab = to_oklab(g); lab[:, 0] = np.clip(lab[:, 0] * 1.05 + 0.05, 0, 0.97); lab[:, 1:] *= 1.15
        out[glow] = np.clip(from_oklab(lab), 0, 1)
    # inner lines: where a nearer part overlaps a farther one, darken the farther pixel
    dep = np.where(solid, D['depth'], 1e9)
    inner = np.zeros_like(solid)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        nd = np.roll(dep, (dy, dx), (0, 1)); no = np.roll(obj, (dy, dx), (0, 1))
        inner |= solid & (nd < dep - 0.12) & (no != obj)
    inner &= ~glow
    if inner.any():
        lab = to_oklab(out[inner]); lab[:, 0] *= st['inner_k']; lab[:, 1:] *= 0.9
        out[inner] = np.clip(from_oklab(lab), 0, 1)
    # outer outline: 1 px outside the silhouette, a deep version of the colour it touches
    pad = 1
    sol = np.pad(solid, pad); col = np.pad(out, ((pad, pad), (pad, pad), (0, 0)))
    ring = np.zeros_like(sol); acc = np.zeros(col.shape, np.float32); cnt = np.zeros(sol.shape, np.float32)
    for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        ns = np.roll(sol, (dy, dx), (0, 1)); nc = np.roll(col, (dy, dx), (0, 1))
        ring |= ~sol & ns; acc += nc * ns[..., None]; cnt += ns
    oc = acc[ring] / np.maximum(cnt[ring], 1)[:, None]
    lab = to_oklab(oc); lab[:, 0] = np.minimum(lab[:, 0] * outline_k, 0.2); lab[:, 1:] *= 0.55
    col[ring] = np.clip(from_oklab(lab), 0, 1)
    alpha = sol | ring
    rgba = np.dstack([(col * 255 + .5).astype(np.uint8), (alpha * 255).astype(np.uint8)])
    rgba[~alpha] = 0
    Image.fromarray(rgba, 'RGBA').save(prefix + '.png')
    e = np.zeros_like(col); gl = np.pad(glow, pad); e[gl] = col[gl]
    Image.fromarray((e * 255 + .5).astype(np.uint8)).save(prefix + '_e.png')
    prev = Image.new('RGBA', (rgba.shape[1], rgba.shape[0]), (58, 62, 72, 255)); prev.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    prev.convert('RGB').resize((rgba.shape[1] * 4, rgba.shape[0] * 4), Image.NEAREST).save(prefix + '_x4.png')
    ys, xs = np.nonzero(alpha)
    return dict(w=int(alpha.shape[1]), h=int(alpha.shape[0]), bbox=[int(xs.min()), int(ys.min()), int(xs.max()), int(ys.max())])


if __name__ == '__main__':
    src, S, prefix = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    style = sys.argv[4] if len(sys.argv) > 4 else 'shaded'; ex = float(sys.argv[5]) if len(sys.argv) > 5 else 1.0
    print(json.dumps(convert(src, S, prefix, style, ex)))
