"""Drawn joints: 1 px lines between stones, flagstones and planks, from the 'island' AOV (tools/aov_island.py).
A pixel artist draws masonry as blocks with dark mortar lines; the render only has texture noise there."""
import numpy as np
import OpenEXR
from pixel.convert import blocks

def load_aov(path):
    f = OpenEXR.File(path); out = {}
    for part in f.parts:
        for ch, data in part.channels.items():
            px = np.asarray(data.pixels, np.float32)
            if ch.endswith('island.X') or ch.endswith('island.V'): out['island'] = px
            elif ch.endswith('Object Index.X'): out['obj'] = np.rint(px).astype(np.int64)
            elif ch.endswith('Material Index.X'): out['mat'] = np.rint(px).astype(np.int64)
            elif ch.endswith('Depth.Z'): out['depth'] = px
    return out

def joints(aov_path, S, D, classes=(2, 3, 15), maxd=90.0, thresh=0.18):
    A = load_aov(aov_path)
    isl, obj, mat = A['island'], A['obj'], A['mat']
    J = np.zeros(isl.shape, bool)
    for dy, dx in ((0, 1), (1, 0)):
        a = isl[:isl.shape[0] - dy, :isl.shape[1] - dx]; b = isl[dy:, dx:]
        same = (obj[:obj.shape[0] - dy, :obj.shape[1] - dx] == obj[dy:, dx:]) & (mat[:mat.shape[0] - dy, :mat.shape[1] - dx] == mat[dy:, dx:])
        J[:isl.shape[0] - dy, :isl.shape[1] - dx] |= (np.abs(a - b) > 1e-4) & same
    J &= np.isin(mat, classes)
    key = obj * 4096 + mat
    kb = blocks(key, S); jb = blocks(J.astype(np.float32), S)
    win = D['key'].astype(np.int64)
    frac = (jb * (kb == win[..., None])).sum(-1) / (S * S)
    return (frac > thresh) & (D['depth'] < maxd)
