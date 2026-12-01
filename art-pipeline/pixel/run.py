"""Convert a multipass EXR with a named preset (or several). Saves native PNG, x4 nearest, the emissive map and
the downsampled pass cache (D.npz) for fast re-styling."""
import sys, os, time, json
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import numpy as np
from PIL import Image
from pixel import exr, stylise2
from pixel.convert import id_downsample
from pixel.emissive import emissive_map

def load_D(src, S, cache=None):
    if cache and os.path.exists(cache) and os.path.getmtime(cache) > os.path.getmtime(src):
        return dict(np.load(cache))
    D = id_downsample(exr.load(src), S)
    if cache: np.savez_compressed(cache, **D)
    return D

def convert(src, S, outdir, presets, extra=None, tag=''):
    os.makedirs(outdir, exist_ok=True)
    D = load_D(src, S, os.path.join(outdir, 'D.npz'))
    extra = dict(extra or {})
    aov = extra.pop('aov', None)
    if aov:
        from pixel.joints import joints
        D['joints'] = joints(aov, S, D)
    res = {}
    for p in presets:
        cfg = dict(stylise2.PRESETS[p]); cfg.update(extra or {})
        img, info = stylise2.stylise(D, cfg)
        a = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
        name = f'{tag}{p}'
        Image.fromarray(a).save(f'{outdir}/{name}.png')
        Image.fromarray(a).resize((a.shape[1] * 4, a.shape[0] * 4), Image.NEAREST).save(f'{outdir}/{name}_x4.png')
        e = emissive_map(a.astype(np.float32) / 255, D)
        Image.fromarray((np.clip(e, 0, 1) * 255).astype(np.uint8)).save(f'{outdir}/{name}_e.png')
        res[p] = a
    return D, res

if __name__ == '__main__':
    src, S, outdir = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    presets = sys.argv[4].split(',')
    extra = json.loads(sys.argv[5]) if len(sys.argv) > 5 else None
    tag = sys.argv[6] if len(sys.argv) > 6 else ''
    t = time.time(); convert(src, S, outdir, presets, extra, tag); print('done', round(time.time() - t, 1))
