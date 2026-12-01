"""Stylised conversion, v2: per-material palettes, dithered band transitions on large smooth surfaces, selective
outlines, pixel-drawn moon with halo, stars. Each stage can be switched off for comparison."""
import sys
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import numpy as np
from scipy import ndimage as ndi
from pixel.convert import *
from pixel.stylise import add_stars

CFG = dict(exposure=4.0, white=2.5,
           band=True, band_step=0.5, band_dither=True, band_dither_w=0.18,
           albedo_k=3, chroma_sigma=1.5,
           hue=True, hue_amt=1.0, vib=1.25,
           fog=True, fog_col='#6f82a6', air_col='#33425f', valley_z=-15.0, valley_h=35.0, valley_k=0.006, air_k=0.00009,
           palette='material', pal_density=7.0, pal_min=3, pal_max=14, lweight=2.0,
           dither=True, cleanup=True,
           outline=True, outline_k=0.75, outline_rel=0.3, outline_maxd=300,
           moon=True, stars=True, star_density=0.007, horizon_row=150,
           ao=0.0, rim=False, rim_k=1.18,
           fg_dark=None, far_simplify=0, far_d=250.0, halo='dither', star_top=16,
           smooth_classes=(1, 22, 16),
           sky_grade=None,
           fog_group=None,
           dither_mode='bayer', checker_t=0.36, group_k=None, fog_group_exclude=(),
           global_pal=None, cluster=0, cluster_min=5, mat_lines=False, mat_lines_k=0.72, joints_k=None,
           outline_classes=None, albedo_edge_fix=False, albedo_k_map=None)
# smooth_classes: snow, ground, slush = large smooth surfaces that may dither
# sky_grade: (zenith_gain, horizon_gain) darkens the sky towards the top, in linear light
# fog_group: fog fraction above which distant pixels share one atmospheric palette instead of per-material ones
# dither_mode: 'bayer' ordered dither or 'checker' (flat bands with narrow 50% checker transitions)
# group_k: {'fog': 10, 'sky': 8, 'm18': 6} overrides the palette size of a group
# global_pal: N merges every non-emissive palette entry into one shared palette of N colours (fewer colours overall)
# cluster: passes of a same-object majority filter: a pixel takes the colour most of its 3x3 neighbours on the same
#   object share, if at least cluster_min of the 9 agree (clean clusters, fewer stray pixels)
# mat_lines: a darker 1px line where two materials meet on the same object (wall/roof, post/rail)

def _bayer(H, W):
    return np.tile(BAYER4, (H // 4 + 1, W // 4 + 1))[:H, :W]

def stylise(D, cfg=None, seed=0):
    c = dict(CFG); c.update(cfg or {})
    key, mat = D['key'], D['mat']
    if c['exposure'] == 'auto':
        Lc = lum(D['combined'])[key != 0]
        c['exposure'] = float(0.75 / max(np.percentile(Lc, 97), 1e-4))
    H, W = key.shape
    sky = key == 0
    moon = mat == 20
    emis = (lum(D['emit']) > 0.05) & ~moon & ~sky   # sky: the pixel filter bleeds moon emission into it
    A = D['diff_col']; has_alb = lum(A) > 0.01
    if c.get('albedo_edge_fix'): has_alb &= ~sky       # sky pixels pick up a trace of albedo from the ridge beside them
    light = np.maximum(D['combined'] - D['emit'], 0) / np.maximum(A, 1e-3)
    Y = lum(light)
    chroma = light / np.maximum(Y, 1e-6)[..., None]
    if c['chroma_sigma']: chroma = region_blur(chroma, key, c['chroma_sigma'])
    if c['ao']: Y = Y * np.clip(lum(D['ao']), 0.05, 1) ** c['ao']
    # large smooth regions: snow fields etc. (connected areas of a smooth class bigger than a threshold)
    smooth = np.isin(mat, c['smooth_classes'])
    lab_, n_ = ndi.label(smooth)
    if n_:
        sizes = ndi.sum(np.ones_like(mat), lab_, index=np.arange(1, n_ + 1))
        big = np.zeros(n_ + 1, bool); big[1:] = sizes > 300
        smooth = big[lab_]
    if c['band']:
        lg = np.log2(np.maximum(Y, 1e-5)) / c['band_step']
        base = np.floor(lg); frac = lg - base
        q = np.where(frac > 0.5, base + 1, base)
        if c['band_dither']:
            # near a band edge, choose the band by an ordered threshold -> 2px checker transitions on smooth fields
            w = c['band_dither_w']
            t = _bayer(H, W)
            near = np.abs(frac - 0.5) < w
            dq = np.where(((frac - 0.5 + w) / (2 * w)) > t, base + 1, base)
            q = np.where(near & smooth, dq, q)
        Yq = 2 ** (q * c['band_step'])
    else:
        Yq = Y
    if c.get('albedo_edge_fix'):
        # silhouette pixels: the render's pixel filter mixed the background into their albedo, so they come out far
        # darker than the rest of their material; give them the material's median albedo before posterizing
        A = A.copy()
        la = lum(A)
        kp = np.pad(key, 1, mode='edge')
        edge = np.zeros(key.shape, bool)
        for dy, dx in ((0, 1), (2, 1), (1, 0), (1, 2)):
            edge |= kp[dy:dy + key.shape[0], dx:dx + key.shape[1]] != key
        for m_ in np.unique(mat):
            sel = (mat == m_) & has_alb
            if sel.sum() < 8: continue
            med = np.median(A[sel], 0); lm = lum(med[None])[0]
            bad = sel & (la < 0.55 * lm) & edge      # only on silhouettes: in-shader snow/rock contrast is real
            A[bad] = med
            if bad.any():
                # and borrow the light of the nearest sound pixel of the same material (theirs is mixed with the sky)
                src_ = sel & ~bad
                if src_.any():
                    _, (iy, ix) = ndi.distance_transform_edt(~src_, return_indices=True)
                    Yq = np.where(bad, Yq[iy, ix], Yq); chroma = np.where(bad[..., None], chroma[iy, ix], chroma)
    Aq = posterize_albedo(A, mat, c['albedo_k'], seed) if c['albedo_k'] else A
    if c.get('albedo_k_map'):
        # natural materials keep more albedo tones (rock vs snow on the peaks, light vs dark needles)
        Aq = Aq.copy()
        for cls, kk_ in c['albedo_k_map'].items():
            sel = mat == cls
            if sel.sum() >= 8:
                Aq[sel] = posterize_albedo(A[sel][None], mat[sel][None], kk_, seed)[0]
    col = np.where(has_alb[..., None], Aq * Yq[..., None] * chroma + D['emit'], D['combined'])
    fog_amt = np.zeros((H, W))
    if c['fog']:
        col, fog_amt = height_fog(col, D, sky, srgb_dec(hex2rgb(c['fog_col'])) / c['exposure'],
                                  srgb_dec(hex2rgb(c['air_col'])) / c['exposure'], valley_z=c['valley_z'],
                                  valley_h=c['valley_h'], valley_k=c['valley_k'], air_k=c['air_k'])
    if c['sky_grade']:
        g0, g1 = c['sky_grade']
        rows = np.arange(H, dtype=np.float32)
        t = np.clip(rows / (c['horizon_row'] * H / 480.0 * 1.25), 0, 1) ** 0.8
        g = (g0 + (g1 - g0) * t)[:, None, None]
        col = np.where((sky & ~moon)[..., None], col * g, col)
    if c['fg_dark']:
        r0, r1, k = c['fg_dark']; s_ = H / 480.0
        rows = np.arange(H, dtype=np.float32)
        f = 1 - (1 - k) * np.clip((rows - r0 * s_) / ((r1 - r0) * s_), 0, 1) ** 1.3
        col = col * f[:, None, None]
    img = tonemap(col, c['exposure'], c['white'])
    if c['hue']: img = hue_shift(img, amount=c['hue_amt'])
    if c['vib'] and c['vib'] != 1: img = vibrance(img, c['vib'])
    if c['moon']: img = draw_moon(img, moon, sky, seed, rings=(c['halo'] == 'rings'))
    if not c['palette']:
        return img, {}
    # --- palette per material class (keeps every material's identity; clusters, not noise)
    dmask_sky = sky | (fog_amt > 0.45)
    out_idx = np.zeros((H, W), np.int32); palette = []
    groups = {}
    far_fog = (fog_amt > c['fog_group']) & ~sky & ~emis & ~moon if c['fog_group'] else np.zeros_like(sky)
    if c['fog_group_exclude']: far_fog &= ~np.isin(mat, c['fog_group_exclude'])
    for m in np.unique(mat):
        sel = (mat == m) & ~emis & ~sky & ~far_fog
        if sel.any(): groups[f'm{m}'] = sel
    if far_fog.any(): groups['fog'] = far_fog
    if sky.any(): groups['sky'] = sky
    if emis.any(): groups['emis'] = emis
    for gname, sel in groups.items():
        px = img[sel]
        n = len(px)
        k = int(np.clip(np.sqrt(n) / c['pal_density'], c['pal_min'], c['pal_max']))
        if gname == 'sky': k = max(k, 10)
        if c['group_k'] and gname in c['group_k']: k = c['group_k'][gname]
        pal = build_palette(px.reshape(-1, 1, 3), k, seed, c['lweight'])
        sub = img.copy()
        dm = None
        if c['dither']:
            dm = (dmask_sky | smooth) & sel if gname != 'emis' else None
        idx = quantize(sub, pal, dm, c['lweight'], mode=c['dither_mode'], checker_t=c['checker_t'])
        out_idx[sel] = idx[sel] + len(palette)
        palette.extend(list(pal))
    palette = np.array(palette)
    if c['global_pal']:
        # one shared palette: k-means over the used entries (weighted by use), emissive entries keep their own colours
        cnt = np.bincount(out_idx.ravel(), minlength=len(palette)).astype(np.float64)
        emis_ids = np.unique(out_idx[emis]) if emis.any() else np.array([], int)
        use = (cnt > 0); use[emis_ids] = False
        ids = np.nonzero(use)[0]
        if len(ids) > c['global_pal']:
            lab = to_oklab(palette[ids]) * np.array([c['lweight'], 1, 1])
            C = kmeans_lab(lab, np.sqrt(cnt[ids]), c['global_pal'], seed=seed)
            newc = np.clip(from_oklab(C / np.array([c['lweight'], 1, 1])), 0, 1)
            # every non-emissive entry (used or not: the outline step may pick an unused one) snaps to the shared set
            allid = np.setdiff1d(np.arange(len(palette)), emis_ids)
            laba = to_oklab(palette[allid]) * np.array([c['lweight'], 1, 1])
            a = ((laba[:, None, :] - C[None]) ** 2).sum(-1).argmin(1)
            palette = palette.copy(); palette[allid] = newc[a]
            # entries that now share a colour share an index too, so the clean-up sees one cluster
            q = np.round(palette * 255).astype(np.int32); key_ = q[:, 0] * 65536 + q[:, 1] * 256 + q[:, 2]
            _, first = np.unique(key_, return_index=True); rep_ = np.zeros(len(palette), int)
            for i, k_ in enumerate(key_): rep_[i] = first[np.searchsorted(np.unique(key_), k_)]
            rep_[emis_ids] = emis_ids
            out_idx = rep_[out_idx]
    if c['cluster']:
        keep = emis | sky | moon
        kk = D['key']
        for _ in range(c['cluster']):
            p_ = np.pad(out_idx, 1, mode='edge'); pk = np.pad(kk, 1, mode='edge')
            nb = np.stack([p_[dy:dy + H, dx:dx + W] for dy in range(3) for dx in range(3)], -1)
            nk = np.stack([pk[dy:dy + H, dx:dx + W] for dy in range(3) for dx in range(3)], -1)
            nb = np.where(nk == kk[..., None], nb, -1)                  # only neighbours on the same object vote
            cnt_ = (nb[..., :, None] == nb[..., None, :]).sum(-1) * (nb >= 0)
            best = cnt_.argmax(-1)
            mode_ = np.take_along_axis(nb, best[..., None], -1)[..., 0]
            strong = np.take_along_axis(cnt_, best[..., None], -1)[..., 0] >= c['cluster_min']
            out_idx = np.where(strong & ~keep & (mode_ >= 0), mode_, out_idx)
    if c['cleanup']:
        out_idx = orphan_cleanup(out_idx, keep=emis | sky | moon)
    if c['far_simplify']:
        far = (D['depth'] > c['far_d']) & ~sky & ~moon
        for _ in range(c['far_simplify']):
            p_ = np.pad(out_idx, 1, mode='edge')
            nb = np.stack([p_[dy:dy + H, dx:dx + W] for dy in range(3) for dx in range(3)], -1)
            cnt = (nb[..., :, None] == nb[..., None, :]).sum(-1)
            mode_ = np.take_along_axis(nb, cnt.argmax(-1)[..., None], -1)[..., 0]
            out_idx = np.where(far, mode_, out_idx)
    if c['outline']:
        sil = silhouette_mask(D['depth'], key, c['outline_rel']) & ~sky & ~emis & ~moon & (D['depth'] < c['outline_maxd'])
        if c['outline_classes']: sil &= np.isin(mat, c['outline_classes'])
        lab = to_oklab(palette)
        # darker entry of the same group: search the whole palette for the closest colour to L*k with same a,b
        target = lab.copy(); target[:, 0] *= c['outline_k']
        dmap = ((target[:, None, :] - lab[None, :, :]) ** 2 * np.array([2, 1, 1])).sum(-1).argmin(1)
        out_idx = np.where(sil, dmap[out_idx], out_idx)
    if c['joints_k'] and 'joints' in D:
        # drawn joints between stones / flagstones (pixel/joints.py): one darker step
        jm = D['joints'].astype(bool) & ~sky & ~emis & ~moon
        lab = to_oklab(palette)
        target = lab.copy(); target[:, 0] *= c['joints_k']
        jmap = ((target[:, None, :] - lab[None, :, :]) ** 2 * np.array([2, 1, 1])).sum(-1).argmin(1)
        out_idx = np.where(jm, jmap[out_idx], out_idx)
    if c['mat_lines']:
        # where two materials meet on one object: the lower / right pixel of the seam gets a darker step
        mt = mat; kk = D['key']
        up = np.vstack([mt[:1], mt[:-1]]); lf = np.hstack([mt[:, :1], mt[:, :-1]])
        upk = np.vstack([kk[:1], kk[:-1]]); lfk = np.hstack([kk[:, :1], kk[:, :-1]])
        seam = (((up != mt) & (upk == kk)) | ((lf != mt) & (lfk == kk))) & ~sky & ~emis & ~moon & (D['depth'] < c['outline_maxd'])
        lab = to_oklab(palette)
        target = lab.copy(); target[:, 0] *= c['mat_lines_k']
        dmap = ((target[:, None, :] - lab[None, :, :]) ** 2 * np.array([2, 1, 1])).sum(-1).argmin(1)
        out_idx = np.where(seam, dmap[out_idx], out_idx)
    if c['rim']:
        # top-edge highlight: a surface whose upper neighbour is much farther (or sky) and that faces up gets one
        # step lighter - the crisp snow-cap line a pixel artist draws along roofs, walls and branches
        dep = D['depth']; up = np.vstack([dep[:1] * 0 + 1e10, dep[:-1]])
        top = (up > dep * 1.3) & ~sky & ~emis & ~moon & (D['normal'][..., 2] > 0.35) & (dep < 400)
        lab = to_oklab(palette)
        target = lab.copy(); target[:, 0] = np.minimum(target[:, 0] * c['rim_k'], 0.97)
        lmap = ((target[:, None, :] - lab[None, :, :]) ** 2 * np.array([2, 1, 1])).sum(-1).argmin(1)
        out_idx = np.where(top, lmap[out_idx], out_idx)
    res = palette[out_idx]
    if c['stars']:
        smask = sky & ~moon_halo_mask(moon, 14); smask[:int(c['star_top'] * H / 480)] = False
        res = add_stars(res, smask, seed, c['star_density'], int(c['horizon_row'] * H / 480))
    return res, dict(idx=out_idx, palette=palette, fog=fog_amt, smooth=smooth, emis=emis)

def moon_halo_mask(moon, r):
    if not moon.any(): return np.zeros_like(moon)
    return ndi.binary_dilation(moon, iterations=r)

def draw_moon(img, moon, sky, seed=0, rings=False):
    """repaint the moon as a shaded pixel disc with maria, and a dithered halo on the surrounding sky"""
    if not moon.any(): return img
    out = img.copy()
    ys, xs = np.nonzero(moon); cy, cx = ys.mean(), xs.mean(); r = np.sqrt(moon.sum() / np.pi)
    H, W = moon.shape
    Yy, Xx = np.mgrid[0:H, 0:W]
    d = np.sqrt((Yy - cy) ** 2 + (Xx - cx) ** 2)
    rg = np.random.default_rng(seed)
    base = np.array([0.93, 0.95, 0.98]); dark = np.array([0.74, 0.78, 0.86])
    # maria: a few soft blobs
    mar = np.zeros((H, W))
    for _ in range(5):
        a = rg.uniform(0, 2 * np.pi); rr = rg.uniform(0, r * 0.55)
        my, mx = cy + np.sin(a) * rr, cx + np.cos(a) * rr
        mar += np.exp(-((Yy - my) ** 2 + (Xx - mx) ** 2) / (2 * (r * rg.uniform(0.15, 0.3)) ** 2))
    disc = d <= r
    m = np.clip(mar, 0, 1)
    col = base * (1 - m[..., None] * 0.6) + dark * (m[..., None] * 0.6)
    # terminator-free full moon, slight limb darkening
    col = col * (1 - 0.12 * (d / r) ** 4)[..., None]
    q = np.round(np.clip(m, 0, 1) * 2) / 2
    col = base * (1 - q[..., None] * 0.55) + dark * (q[..., None] * 0.55)
    col = np.where((d > r - 1.0)[..., None], col * 0.93, col)
    out = np.where(disc[..., None] & (moon | sky)[..., None], col, out)
    if rings:
        # halo as flat concentric rings (no dither): each ring one step lighter than the sky beyond it
        for r0, amt in ((r * 4.2, 0.022), (r * 2.9, 0.035), (r * 1.85, 0.05)):
            ring = sky & ~disc & (d < r0)
            out = np.where(ring[..., None], np.clip(out + np.array([0.55, 0.62, 0.78]) * amt, 0, 1), out)
        return out
    # halo: two dithered rings brightening the sky
    t = _bayer(H, W)
    for k, (r0, amt, dens) in enumerate(((r * 1.9, 0.10, 0.85), (r * 3.0, 0.06, 0.5), (r * 4.4, 0.035, 0.3))):
        ring = sky & ~disc & (d < r0)
        lift = np.array([0.55, 0.62, 0.78]) * amt
        pick = ring & (t < dens * np.clip(1.4 - d / r0, 0, 1) + 0.0)
        out = np.where(pick[..., None], np.clip(out + lift, 0, 1), out)
    return out

# presets compared in the study
PRESETS = {
    'faithful': dict(band=False, albedo_k=0, hue=False, vib=1.0, palette=False, outline=False, cleanup=False, moon=True),
    'graded':   dict(band=False, albedo_k=0, palette=False, outline=False, cleanup=False),
    'painted':  dict(band=True, band_step=0.38, band_dither=False, albedo_k=4, palette='material', pal_density=5.0, pal_max=18,
                     dither=True, smooth_classes=(), outline=True, outline_rel=0.4),
    'final':    dict(band=True, band_step=0.38, band_dither=False, albedo_k=4, palette='material', pal_density=5.0, pal_max=18,
                     dither=True, smooth_classes=(), outline=True, outline_rel=0.4, outline_k=0.62, rim=True,
                     fg_dark=(428, 480, 0.42), far_simplify=2, halo='rings',
                     fog_col='#64769c', valley_z=-20.0, valley_h=42.0, valley_k=0.01, sky_grade=(0.22, 0.65), fog_group=0.35,
                     dither_mode='checker', group_k={'fog': 8}, fog_group_exclude=(18,)),
    'painted2': dict(band=True, band_step=0.38, band_dither=False, albedo_k=4, palette='material', pal_density=5.0, pal_max=18,
                     dither=True, smooth_classes=(), outline=True, outline_rel=0.4, ao=0.5, rim=True),
    'pixel':    dict(band=True, band_step=0.5, band_dither=True, albedo_k=3, palette='material', pal_density=7.0, pal_max=14,
                     outline=True),
}
# look options shown on Frostgrave (tools/pixel_options.py): C 'drawn' and D 'cel' build on 'final'.
# Joints need the island AOV: pass {"aov": "<island exr>"} as an extra to pixel/run.py.
ARCH_CLASSES = (2, 3, 4, 5, 6, 7, 8, 9, 15)
_CLEAN = dict(albedo_k=1, pal_max=10, cluster=2, albedo_edge_fix=True, albedo_k_map={12: 3, 13: 3, 14: 4, 18: 4})
PRESETS['clean'] = dict(PRESETS['final'], **_CLEAN)
PRESETS['drawn'] = dict(PRESETS['clean'], joints_k=0.7, mat_lines=True, mat_lines_k=0.75, outline_classes=ARCH_CLASSES,
                        outline_rel=0.15, outline_k=0.55)
PRESETS['cel'] = dict(PRESETS['drawn'], band_step=1.0, smooth_classes=(1, 22, 16), band_dither=True, rim_k=1.25,
                      hue_amt=1.6, vib=1.4)
