"""Images for the stage pipeline presentation (docs/presentations/2026-12-stage-pipeline): every step from the 3D
render to the converter's finished backdrop, all at the backdrop's native size (1040x480), from the stage's own
render and its cached passes. Nothing here changes the pipeline: the converter steps are pixel/stylise2.py's 'final'
preset with its stages switched on one at a time (the last one is checked to equal the shipped conversion).
usage: venv/bin/python tools/present/stage_steps.py <render.exr> <conv dir with D.npz and final.png> <out dir>"""
import sys, os
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from pixel import stylise2, exr
from pixel.convert import tonemap

EXR, CONV, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
F = stylise2.PRESETS['final']; EXP, WHITE = F.get('exposure', stylise2.CFG['exposure']), F.get('white', stylise2.CFG['white'])
lum = lambda x: x[..., 0] * 0.2126 + x[..., 1] * 0.7152 + x[..., 2] * 0.0722


def save(a, name):
    a = (np.clip(a, 0, 1) * 255 + .5).astype(np.uint8); Image.fromarray(a).save(f'{OUT}/{name}.png'); print('saved', name)


def box(x, S):
    H, W = x.shape[0] // S, x.shape[1] // S
    return x[:H * S, :W * S].reshape(H, S, W, S, *x.shape[2:]).mean((1, 3))


# ---------------------------------------------------------------- the render itself (smooth, as a renderer shows it)
E = exr.load(EXR); S = E['combined'].shape[1] // 1040
for k, name in (('combined', 'render_all'), ('lg_moon', 'render_moon'), ('lg_sky', 'render_sky'), ('lg_warm', 'render_warm')):
    save(tonemap(box(E[k][..., :3], S), EXP, WHITE), name)
save(box(E['diff_col'], S) ** (1 / 2.2), 'render_albedo')
plain = tonemap(box(E['combined'][..., :3], S), EXP, WHITE); del E

# ---------------------------------------------------------------- into pixels: a plain shrink against the ID-aware one
D = dict(np.load(f'{CONV}/D.npz'))
save(plain, 'shrink_plain')
save(tonemap(D['combined'], EXP, WHITE), 'shrink_id')
A = D['diff_col']; light = np.maximum(D['combined'] - D['emit'], 0) / np.maximum(A, 1e-3)
save(tonemap(np.repeat(lum(light)[..., None], 3, -1) * 0.5, EXP, WHITE), 'split_light')
save(A ** (1 / 2.2), 'split_colour')

# ---------------------------------------------------------------- the converter's stages, switched on one by one
OFF = dict(band=False, albedo_k=0, hue=False, vib=1.0, fog=False, sky_grade=None, palette=False, dither=False, cleanup=False,
           far_simplify=0, fog_group=None, group_k=None, outline=False, rim=False, fg_dark=None, moon=False, stars=False)
STEPS = [('conv_0_faithful', []),
         ('conv_1_band', ['band']),
         ('conv_2_flat_colour', ['albedo_k']),
         ('conv_3_atmosphere', ['fog', 'sky_grade']),
         ('conv_4_colour', ['hue', 'vib']),
         ('conv_5_palettes', ['palette', 'dither', 'cleanup', 'far_simplify', 'fog_group', 'group_k']),
         ('conv_6_outlines', ['outline', 'rim', 'fg_dark']),
         ('conv_7_moon_stars', ['moon', 'stars'])]
cfg = dict(F); cfg.update(OFF)
for name, keys in STEPS:
    for k in keys: cfg[k] = F[k] if k in F else stylise2.CFG[k]
    img, info = stylise2.stylise(D, dict(cfg)); save(img, name)
last = np.array(Image.open(f'{OUT}/conv_7_moon_stars.png').convert('RGB')); ship = np.array(Image.open(f'{CONV}/final.png').convert('RGB'))
print('last step equals the shipped conversion:', bool((last == ship).all()))
