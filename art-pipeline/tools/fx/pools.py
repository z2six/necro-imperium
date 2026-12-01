"""Flickering light pools for a stage, from its 3D render passes.

The render already holds every warm light's contribution in one light-group pass (lg_warm: real Cycles light with
shadows and bounce). Each flickering light's share of it is split off by its unshadowed analytic weight
(power * cos / d^2, area lights with their facing lobe), so a pixel lit by two lamps is shared between them and a
pixel a lamp cannot see is not given to it (lg_warm is already ~0 there).
"""
import json, math
import numpy as np
from scipy import ndimage as ndi


def lum(x): return x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722


def analytic(D, L):
    pos, nrm = D['pos'], D['normal']
    nrm = nrm / np.maximum(np.linalg.norm(nrm, axis=-1, keepdims=True), 1e-6)
    v = np.array(L['pos'])[None, None] - pos
    d = np.linalg.norm(v, axis=-1); l = v / np.maximum(d[..., None], 1e-6)
    ndl = np.clip((nrm * l).sum(-1), 0, 1)
    E = L['energy'] * ndl / np.maximum(d, 0.25) ** 2
    if L['type'] == 'AREA':
        E *= np.clip(-(l * np.array(L['fwd'])[None, None]).sum(-1), 0, 1)       # one-sided, cosine lobe
    E[~np.isfinite(E)] = 0
    return E.astype(np.float32)


def region_smooth(a, key, sigma):
    """blur inside each object only (lg_warm grain), normalised so edges keep their value"""
    out = np.zeros_like(a)
    w = np.zeros(key.shape, np.float32)
    for k in np.unique(key):
        if k == 0: continue
        m = (key == k).astype(np.float32)
        if m.sum() < 4: continue
        wk = ndi.gaussian_filter(m, sigma)
        for c in range(a.shape[-1]):
            out[..., c] += np.where(key == k, ndi.gaussian_filter(a[..., c] * m, sigma) / np.maximum(wk, 1e-4), 0)
    return out


def shares(D, lights, flick, smooth=1.0, maxd=None):
    """per flickering light: its share of lg_warm (H x W x 3, radiance incl. albedo) and its fraction of all light.
    Emissive pixels (flames, windows, the moon) are left out; maxd: {name: metres} reach of each light."""
    key = D['key']
    emis = lum(D['emit']) > 0.02
    Es = {L['name']: analytic(D, L) for L in lights}
    tot = sum(Es.values()) + 1e-9
    warm = np.maximum(D['lg_warm'], 0)
    if smooth: warm = region_smooth(warm, key, smooth)
    allY = np.maximum(lum(np.maximum(D['combined'] - D['emit'], 0)), 1e-6)
    out = {}
    for n in flick:
        w = Es[n] / tot
        c = warm * w[..., None]
        c[(key == 0) | emis] = 0
        if maxd:
            L = [l for l in lights if l['name'] == n][0]
            far = np.linalg.norm(D['pos'] - np.array(L['pos'])[None, None], axis=-1) > maxd[n]
            c[far] = 0
        out[n] = dict(contrib=c, frac=np.clip(lum(c) / allY, 0, 1), weight=w)
    return out
