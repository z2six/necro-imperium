"""3D render passes -> pixel art.

The converter works on a render made at S x the native resolution (S = 3 or 4) with every Cycles pass.
Methods, in increasing order of intent:

  naive     - area-average downscale of the beauty pass (what "render small" gives you: soft, anti-aliased mush)
  point     - nearest-neighbour sampling of the beauty pass (crisp but aliased, noisy, broken thin features)
  idmajor   - ID-aware downscale: in each SxS block the object/material that covers the most samples wins the pixel,
              and only that surface's samples are averaged. Edges stay crisp without anti-aliasing blends, thin
              features survive by area, and colours stay pure.
  stylised  - idmajor + light quantisation (shading bands per material), hue-shifted shadows, height fog and
              atmospheric perspective from the position pass, palette reduction with ordered dithering confined
              to smooth gradients, orphan-pixel clean-up, and selective outlines on silhouettes.
"""
import numpy as np
from scipy import ndimage as ndi

# ------------------------------------------------------------------------------------------- colour helpers

def srgb_enc(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, x * 12.92, 1.055 * np.power(x, 1 / 2.4) - 0.055)

def srgb_dec(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.04045, x / 12.92, np.power((x + 0.055) / 1.055, 2.4))

def lum(x):
    return x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722

def tonemap(x, exposure=1.0, white=3.0):
    """extended Reinhard on luminance (keeps hue), then sRGB"""
    x = np.maximum(x * exposure, 0)
    L = lum(x)[..., None] + 1e-6
    Ld = L * (1 + L / white ** 2) / (1 + L)
    return srgb_enc(x * Ld / L)

def to_oklab(rgb_srgb):
    c = srgb_dec(rgb_srgb)
    l = 0.4122214708 * c[..., 0] + 0.5363325363 * c[..., 1] + 0.0514459929 * c[..., 2]
    m = 0.2119034982 * c[..., 0] + 0.6806995451 * c[..., 1] + 0.1073969566 * c[..., 2]
    s = 0.0883024619 * c[..., 0] + 0.2817188376 * c[..., 1] + 0.6299787005 * c[..., 2]
    l, m, s = np.cbrt(l), np.cbrt(m), np.cbrt(s)
    return np.stack([0.2104542553 * l + 0.7936177850 * m - 0.0040720468 * s,
                     1.9779984951 * l - 2.4285922050 * m + 0.4505937099 * s,
                     0.0259040371 * l + 0.7827717662 * m - 0.8086757660 * s], -1)

def from_oklab(lab):
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    l = (L + 0.3963377774 * a + 0.2158037573 * b) ** 3
    m = (L - 0.1055613458 * a - 0.0638541728 * b) ** 3
    s = (L - 0.0894841775 * a - 1.2914855480 * b) ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bb = -0.0041960863 * l - 0.7034186147 * m + 1.7076956670 * s
    return srgb_enc(np.stack([r, g, bb], -1))

def hex2rgb(h):
    h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)], np.float32)

# ------------------------------------------------------------------------------------------- downsampling

def blocks(a, S):
    H, W = a.shape[:2]; h, w = H // S, W // S
    a = a[:h * S, :w * S]
    if a.ndim == 2: return a.reshape(h, S, w, S).transpose(0, 2, 1, 3).reshape(h, w, S * S)
    return a.reshape(h, S, w, S, -1).transpose(0, 2, 1, 3, 4).reshape(h, w, S * S, a.shape[-1])

def id_downsample(P, S, keys=('combined', 'diff_col', 'diff_dir', 'diff_ind', 'gloss_dir', 'gloss_ind', 'emit', 'ao',
                               'lg_moon', 'lg_sky', 'lg_warm', 'normal', 'pos', 'depth', 'mist')):
    """majority vote on (object, material) per block, ties to the nearest sample; average only the winners"""
    key = P['obj'].astype(np.int64) * 4096 + P['mat']
    kb = blocks(key, S)
    depth = np.where(np.isfinite(P['depth']), P['depth'], 1e9)
    db = blocks(np.minimum(depth, 1e6), S)
    counts = (kb[..., :, None] == kb[..., None, :]).sum(-1).astype(np.float32)
    score = counts - (db / (db.max() + 1)) * 0.5
    win = np.argmax(score, -1)
    wkey = np.take_along_axis(kb, win[..., None], -1)[..., 0]
    m = (kb == wkey[..., None]).astype(np.float32)
    n = m.sum(-1, keepdims=True)
    out = {'key': wkey, 'obj': wkey // 4096, 'mat': wkey % 4096, 'cover': (n[..., 0] / (S * S))}
    for k in keys:
        if k not in P: continue
        a = P[k]
        if a.ndim == 3 and a.shape[-1] == 4: a = a[..., :3]
        b = blocks(np.nan_to_num(a, posinf=1e6), S)
        if b.ndim == 4: out[k] = (b * m[..., None]).sum(2) / n
        else: out[k] = (b * m).sum(-1) / n[..., 0]
    return out

def box_downsample(a, S):
    b = blocks(a, S); return b.mean(2)

def point_downsample(a, S):
    o = S // 2; return a[o::S, o::S]

# ------------------------------------------------------------------------------------------- palette

def kmeans_lab(lab_pixels, weights, k, iters=24, seed=0, init=None):
    rng = np.random.default_rng(seed)
    X = lab_pixels; w = weights / weights.sum()
    if init is None:
        C = [X[rng.choice(len(X), p=w)]]
        for _ in range(1, k):
            d = np.min(((X[:, None, :] - np.array(C)[None]) ** 2).sum(-1), 1)
            p = d * w
            if not np.isfinite(p.sum()) or p.sum() <= 0: C.append(X[rng.integers(len(X))]); continue
            p /= p.sum()
            C.append(X[rng.choice(len(X), p=p)])
        C = np.array(C)
    else:
        C = init.copy()
    for _ in range(iters):
        d = ((X[:, None, :] - C[None]) ** 2).sum(-1)
        a = d.argmin(1)
        for j in range(len(C)):
            sel = a == j
            if sel.any(): C[j] = (X[sel] * weights[sel, None]).sum(0) / weights[sel].sum()
    return C

def build_palette(img_srgb, k=40, seed=0, lweight=1.6):
    """k-means in OKLab on the unique colours of the image (lightness weighted up, so value steps survive)"""
    q = np.round(img_srgb.reshape(-1, 3) * 63).astype(np.int32)
    uq, cnt = np.unique(q, axis=0, return_counts=True)
    lab = to_oklab(uq / 63.0)
    lab_w = lab * np.array([lweight, 1, 1])
    C = kmeans_lab(lab_w, np.sqrt(cnt).astype(np.float64), k, seed=seed)
    C = C / np.array([lweight, 1, 1])
    order = np.argsort(C[:, 0])
    return np.clip(from_oklab(C[order]), 0, 1)

def nearest_index(img_srgb, pal, lweight=1.6):
    a = to_oklab(img_srgb) * np.array([lweight, 1, 1]); p = to_oklab(pal) * np.array([lweight, 1, 1])
    d = ((a[..., None, :] - p[None, None]) ** 2).sum(-1)
    return d.argmin(-1), d

BAYER4 = np.array([[0, 8, 2, 10], [12, 4, 14, 6], [3, 11, 1, 9], [15, 7, 13, 5]], np.float32) / 16 + 1 / 32

def quantize(img_srgb, pal, dither_mask=None, lweight=1.6, strength=1.0, mode='bayer', checker_t=0.36):
    """nearest palette colour; inside dither_mask dither between the two nearest colours:
    mode 'bayer' = ordered 4x4 dither over the whole gradient, 'checker' = crisp flat bands with a narrow 50%
    checkerboard only where a pixel sits near the midpoint of two colours (the hand-made sky-band look)"""
    idx, d = nearest_index(img_srgb, pal, lweight)
    if dither_mask is not None and dither_mask.any():
        o = np.argsort(d, -1)
        i1, i2 = o[..., 0], o[..., 1]
        d1 = np.take_along_axis(d, i1[..., None], -1)[..., 0]; d2 = np.take_along_axis(d, i2[..., None], -1)[..., 0]
        t = np.sqrt(d1) / (np.sqrt(d1) + np.sqrt(d2) + 1e-9)      # 0 = at colour 1, 0.5 = halfway
        H, W = idx.shape
        if mode == 'checker':
            yy, xx = np.mgrid[0:H, 0:W]
            use2 = (t > checker_t) & ((yy + xx) % 2 == 0) & dither_mask
        else:
            th = np.tile(BAYER4, (H // 4 + 1, W // 4 + 1))[:H, :W]
            use2 = (t * strength > th * 0.5 + 0.25 * 0) & (t > 0.2) & dither_mask
        idx = np.where(use2, i2, i1)
    return idx

# ------------------------------------------------------------------------------------------- clean-up & lines

def orphan_cleanup(idx, keep, iters=1):
    """replace pixels that match none of their 4 neighbours (and sit inside one surface) by the neighbour majority"""
    H, W = idx.shape
    for _ in range(iters):
        p = np.pad(idx, 1, mode='edge')
        nb = np.stack([p[:-2, 1:-1], p[2:, 1:-1], p[1:-1, :-2], p[1:-1, 2:]], -1)
        lonely = (nb != idx[..., None]).all(-1) & ~keep
        # majority among 8 neighbours
        nb8 = np.stack([p[:-2, :-2], p[:-2, 1:-1], p[:-2, 2:], p[1:-1, :-2], p[1:-1, 2:], p[2:, :-2], p[2:, 1:-1], p[2:, 2:]], -1)
        cnt = (nb8[..., :, None] == nb8[..., None, :]).sum(-1)
        maj = np.take_along_axis(nb8, cnt.argmax(-1)[..., None], -1)[..., 0]
        idx = np.where(lonely, maj, idx)
    return idx

def silhouette_mask(depth, key, rel=0.08):
    """pixels on the near side of a depth discontinuity against a different surface (object silhouettes)"""
    p = np.pad(depth, 1, mode='edge'); k = np.pad(key, 1, mode='edge')
    m = np.zeros(depth.shape, bool)
    for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
        nd = p[1 + dy:1 + dy + depth.shape[0], 1 + dx:1 + dx + depth.shape[1]]
        nk = k[1 + dy:1 + dy + depth.shape[0], 1 + dx:1 + dx + depth.shape[1]]
        m |= (nd > depth * (1 + rel)) & (nk != key)
    return m

# ------------------------------------------------------------------------------------------- stylised pipeline

def region_blur(a, key, sigma):
    """gaussian blur that does not bleed across surfaces (normalised convolution per key region)"""
    out = np.zeros_like(a)
    for k in np.unique(key):
        m = (key == k).astype(np.float32)
        if m.sum() < 2: out[key == k] = a[key == k]; continue
        w = ndi.gaussian_filter(m, sigma)
        if a.ndim == 3:
            b = np.stack([ndi.gaussian_filter(a[..., c] * m, sigma) for c in range(a.shape[-1])], -1) / (w[..., None] + 1e-6)
        else:
            b = ndi.gaussian_filter(a * m, sigma) / (w + 1e-6)
        out[key == k] = b[key == k]
    return out

def posterize_albedo(A, mat, k_per=3, seed=0):
    """per material class: snap albedo to k representative tones (clusters, not noise)"""
    out = A.copy()
    for mid in np.unique(mat):
        sel = mat == mid
        if sel.sum() < 8: continue
        X = to_oklab(srgb_enc(A[sel]))
        k = min(k_per + (1 if X[:, 0].std() > 0.12 else 0), max(1, sel.sum() // 20))
        C = kmeans_lab(X * np.array([2, 1, 1]), np.ones(len(X)), k, iters=12, seed=seed) / np.array([2, 1, 1])
        lab = to_oklab(srgb_enc(A[sel]))
        a = ((lab[:, None, :] - C[None]) ** 2 * np.array([2, 1, 1])).sum(-1).argmin(1)
        out[sel] = srgb_dec(np.clip(from_oklab(C[a]), 0, 1))
    return out

def band_light(Y, step=0.5, offset=0.0, soft=0.0):
    """quantise irradiance in stops (log2) - each band is a flat shade, the way a pixel artist shades a form"""
    lg = np.log2(np.maximum(Y, 1e-5)) / step + offset
    return 2 ** ((np.round(lg) - offset) * step)

def hue_shift(rgb_srgb, shadow=(0.010, -0.030), light=(-0.002, 0.012), pivot=0.55, amount=1.0):
    """OKLab hue shift: shadows drift toward blue-violet, lights toward a pale warm"""
    lab = to_oklab(rgb_srgb)
    L = lab[..., 0]
    ds = np.clip((pivot - L) / pivot, 0, 1) ** 1.5 * amount
    dl = np.clip((L - pivot) / (1 - pivot), 0, 1) * amount
    lab[..., 1] += shadow[0] * ds + light[0] * dl
    lab[..., 2] += shadow[1] * ds + light[1] * dl
    return np.clip(from_oklab(lab), 0, 1)

def height_fog(col_lin, D, sky_key, fog_col, air_col, valley_z=-10.0, valley_h=30.0, valley_k=0.004, air_k=0.00011, air_pow=1.0):
    """atmospheric perspective (distance) + valley mist (low altitude), from the position and depth passes"""
    dist = np.minimum(D['depth'], 30000)
    z = D['pos'][..., 2]
    air = 1 - np.exp(-(dist * air_k) ** air_pow)
    valley = (1 - np.exp(-dist * valley_k)) * np.exp(-np.clip(z - valley_z, 0, None) / valley_h)
    f_air = np.where(sky_key, 0, air)[..., None]
    f_val = np.where(sky_key, 0, np.clip(valley, 0, 1))[..., None]
    out = col_lin * (1 - f_air) + air_col * f_air
    out = out * (1 - f_val) + fog_col * f_val
    return out, np.clip(f_air[..., 0] + f_val[..., 0], 0, 1)

def vibrance(rgb_srgb, amount=1.2, mid=0.55, width=0.45):
    """raise OKLab chroma, most in the mid-tones (renders come out greyer than painted pixel art)"""
    lab = to_oklab(rgb_srgb)
    w = np.clip(1 - np.abs(lab[..., 0] - mid) / width, 0, 1)
    k = 1 + (amount - 1) * w
    lab[..., 1] *= k; lab[..., 2] *= k
    return np.clip(from_oklab(lab), 0, 1)
