"""Convert a transparent multipass render of one object (rendered at S x the sprite size) into a game sprite:
RGBA pixel art with a 1 px dark silhouette outline, plus its emissive map. Same converter as the backdrops
(ID-aware downsample, banded light, per-material palettes, rim light), minus everything atmospheric.

usage: python pixel/sprite.py <exr> <S> <out_prefix> ['<json overrides>'] [hole_class]
writes <out_prefix>.png (RGBA), <out_prefix>_e.png (RGB emissive), <out_prefix>_x4.png (preview on grey)"""
import sys, json
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import numpy as np
from PIL import Image
from pixel import exr, stylise2
from pixel.convert import id_downsample, to_oklab, from_oklab, lum
from pixel.emissive import emissive_map

SPRITE_CFG = dict(stylise2.PRESETS['final'])
SPRITE_CFG.update(fog=False, moon=False, stars=False, sky_grade=None, fg_dark=None, far_simplify=0, fog_group=None,
                  dither=False, pal_density=4.0, pal_max=10, pal_min=3, outline_maxd=1e12, outline_rel=0.25,
                  exposure='auto', halo='rings', vib=1.3)


def silhouette_outline(rgb, alpha, k=0.32, hue_keep=0.6):
    """darken object pixels that touch transparency (4-neighbourhood) to a deep, slightly hue-kept outline colour"""
    a = np.pad(alpha, 1, constant_values=False)
    edge = alpha & ~(a[:-2, 1:-1] & a[2:, 1:-1] & a[1:-1, :-2] & a[1:-1, 2:])
    lab = to_oklab(rgb[edge])
    lab[:, 0] = np.minimum(lab[:, 0] * k, 0.22); lab[:, 1:] *= hue_keep
    out = rgb.copy(); out[edge] = np.clip(from_oklab(lab), 0, 1)
    return out, edge


def convert(src, S, prefix, extra=None, hole_class=None):
    """hole_class: a material class (e.g. mats.CLASS['portal']) whose pixels are cut out of the sprite and written as
    <prefix>_hole.png (white = hole) + <prefix>_hole.json (bbox), for an animated layer drawn behind the sprite"""
    D = id_downsample(exr.load(src), S)
    extra = dict(extra or {}); drop = extra.pop('drop_obj', None)   # drop_obj: an object index to cut away (a holdout)
    cfg = dict(SPRITE_CFG); cfg.update(extra)
    img, info = stylise2.stylise(D, cfg)
    alpha = D['key'] != 0
    if drop is not None: alpha &= D['obj'] != drop
    if hole_class is not None:
        hole = alpha & (D['mat'] == hole_class)
        alpha = alpha & ~hole
        Image.fromarray((hole * 255).astype(np.uint8)).save(prefix + '_hole.png')
        ys, xs = np.nonzero(hole)
        if len(xs):
            json.dump(dict(x=int(xs.min()), y=int(ys.min()), w=int(xs.max() - xs.min() + 1), h=int(ys.max() - ys.min() + 1),
                           px=int(hole.sum())), open(prefix + '_hole.json', 'w'))
    img, edge = silhouette_outline(img, alpha)
    a8 = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
    rgba = np.dstack([a8, (alpha * 255).astype(np.uint8)])
    rgba[~alpha] = 0
    Image.fromarray(rgba, 'RGBA').save(prefix + '.png')
    e = emissive_map(img, D); e[~alpha] = 0
    Image.fromarray((np.clip(e, 0, 1) * 255 + .5).astype(np.uint8)).save(prefix + '_e.png')
    prev = Image.new('RGBA', (rgba.shape[1], rgba.shape[0]), (58, 62, 72, 255))
    prev.alpha_composite(Image.fromarray(rgba, 'RGBA'))
    prev.convert('RGB').resize((rgba.shape[1] * 4, rgba.shape[0] * 4), Image.NEAREST).save(prefix + '_x4.png')
    return rgba, e


if __name__ == '__main__':
    src, S, prefix = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    extra = json.loads(sys.argv[4]) if len(sys.argv) > 4 else None
    hole = int(sys.argv[5]) if len(sys.argv) > 5 else None
    rgba, e = convert(src, S, prefix, extra, hole)
    print('sprite', rgba.shape[1], 'x', rgba.shape[0], 'opaque px', int((rgba[..., 3] > 0).sum()))
