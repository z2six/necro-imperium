"""The stylised conversion with switchable stages, so each stage's contribution can be judged in isolation."""
import sys, os, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import numpy as np
from PIL import Image
from pixel import exr
from pixel.convert import *

DEFAULT = dict(exposure=4.0, white=2.5, band=True, band_step=0.55, albedo_k=3, chroma_sigma=1.5, hue=True, hue_amt=1.0,
               fog=True, palette=64, dither=True, cleanup=True, outline=True, outline_k=0.72, stars=True, spec=True,
               fog_col='#5a6a88', air_col='#2e3c58', exposure_sky=1.0)

def stylise(D, cfg, seed=0):
    c = dict(DEFAULT); c.update(cfg)
    key, mat = D['key'], D['mat']
    sky = key == 0
    A = D['diff_col']
    has_alb = lum(A) > 0.01
    # irradiance from the denoised beauty: (combined - emission) / albedo  (the raw diffuse passes are noisy)
    light = np.maximum(D['combined'] - D['emit'], 0) / np.maximum(A, 1e-3)
    Y = lum(light)
    chroma = light / np.maximum(Y, 1e-6)[..., None]
    if c['chroma_sigma']:
        chroma = region_blur(chroma, key, c['chroma_sigma'])
    if c['band']:
        Yq = band_light(Y, c['band_step'])
    else:
        Yq = Y
    Aq = posterize_albedo(A, mat, c['albedo_k'], seed) if c['albedo_k'] else A
    col = np.where(has_alb[..., None], Aq * Yq[..., None] * chroma + D['emit'], D['combined'])
    if c['fog']:
        col, fog_amt = height_fog(col, D, sky, srgb_dec(hex2rgb(c['fog_col'])) / c['exposure'] * 1.0,
                                  srgb_dec(hex2rgb(c['air_col'])) / c['exposure'] * 1.0)
    else:
        fog_amt = np.zeros(key.shape)
    img = tonemap(col, c['exposure'], c['white'])
    if c['hue']:
        img = hue_shift(img, amount=c['hue_amt'])
    if not c['palette']:
        return img, None, None
    # palette: global k-means, plus the emissive colours guaranteed their own entries
    emis = lum(D['emit']) > 0.05
    pal = build_palette(img[~emis] if emis.any() else img, c['palette'] - 8, seed)
    if emis.any():
        pe = build_palette(img[emis].reshape(-1, 1, 3), 8, seed + 1)
        pal = np.concatenate([pal, pe])
    dmask = (sky | (fog_amt > 0.35)) if c['dither'] else None
    idx = quantize(img, pal, dmask)
    if c['cleanup']:
        idx = orphan_cleanup(idx, keep=emis | sky)
    if c['outline']:
        sil = silhouette_mask(D['depth'], key, 0.12) & ~sky & ~emis & (D['depth'] < 400)
        lab = to_oklab(pal)
        darker = lab.copy(); darker[:, 0] *= c['outline_k']
        dmap = ((lab[None, :, :] * 0 + darker[:, None, :] - lab[None, :, :]) ** 2).sum(-1).argmin(1)
        idx = np.where(sil, dmap[idx], idx)
    return pal[idx], idx, pal

def add_stars(img, sky, seed=0, density=0.006, horizon_row=150):
    rg = np.random.default_rng(seed)
    H, W = sky.shape
    out = img.copy()
    n = int(W * horizon_row * density)
    for _ in range(n):
        y = int(rg.integers(0, horizon_row)); x = int(rg.integers(0, W))
        if not sky[y, x]: continue
        fade = 1 - y / horizon_row
        b = rg.random() * fade
        if b < 0.25: continue
        c = out[y, x] + (np.array([0.55, 0.6, 0.75]) * b)
        out[y, x] = np.clip(c, 0, 1)
        if b > 0.8 and 1 <= y < H - 1 and 1 <= x < W - 1:
            for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0)):
                if sky[y + dy, x + dx]: out[y + dy, x + dx] = np.clip(out[y + dy, x + dx] + 0.12, 0, 1)
    return out
