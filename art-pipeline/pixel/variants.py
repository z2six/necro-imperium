"""Produce comparable pixel-art conversions of one render (all from the same EXR)."""
import sys, os, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import numpy as np
from PIL import Image
from pixel import exr
from pixel.convert import *

def save(img, path, up=None):
    a = (np.clip(img, 0, 1) * 255 + 0.5).astype(np.uint8)
    Image.fromarray(a).save(path)
    if up:
        Image.fromarray(a).resize((a.shape[1] * up, a.shape[0] * up), Image.NEAREST).save(path.replace('.png', f'_x{up}.png'))

def run(src, S, outdir, exposure=4.0, white=2.5):
    os.makedirs(outdir, exist_ok=True)
    P = exr.load(src)
    beauty = P['combined'][..., :3]
    # naive + point (reference methods)
    save(tonemap(box_downsample(beauty, S), exposure, white), f'{outdir}/v0_naive.png', 4)
    save(tonemap(point_downsample(beauty, S), exposure, white), f'{outdir}/v1_point.png', 4)
    D = id_downsample(P, S)
    idm = tonemap(D['combined'], exposure, white)
    save(idm, f'{outdir}/v2_idmajor.png', 4)
    pal = build_palette(idm, 40)
    save(pal[quantize(idm, pal)], f'{outdir}/v2b_idmajor_pal40.png', 4)
    return P, D

if __name__ == '__main__':
    t = time.time()
    run(sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4]) if len(sys.argv) > 4 else 4.0)
    print('done', round(time.time() - t, 1))
