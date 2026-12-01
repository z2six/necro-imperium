"""Assemble the deliverable images: the final backdrop set, comparison sheets and close-ups.
Reads out/..., writes deliver/final and deliver/comparisons. Run from the repository root after run_all.sh."""
import os, sys, shutil
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image
from tools.sheets import grid, crop, label
from tools.ingame import view
from tools.snowfall import snowfall

OUT, DL = 'out', 'deliver'
FIN, CMP = f'{DL}/final', f'{DL}/comparisons'
for d in (FIN, CMP): os.makedirs(d, exist_ok=True)
REF = os.environ.get('NI3D_REF', 'ref')

def up(path_or_im, k):
    im = Image.open(path_or_im) if isinstance(path_or_im, str) else path_or_im
    im = im.convert('RGB'); return im.resize((im.width * k, im.height * k), Image.NEAREST)

def save(im, name, d=CMP):
    im.save(f'{d}/{name}'); print('wrote', f'{d}/{name}', im.size)

# ------------------------------------------------------------------ A) final backdrop set
src = f'{OUT}/final/final.png'
shutil.copy(src, f'{FIN}/bg_frost3d.png')
shutil.copy(f'{OUT}/final/final_e.png', f'{FIN}/bg_frost3d_e.png')
save(up(src, 4), 'bg_frost3d_x4.png', FIN)
save(up(src, 2), 'bg_frost3d_x2.png', FIN)
view(f'{FIN}/bg_frost3d.png', f'{FIN}/bg_frost3d_e.png', f'{FIN}/ingame_portrait.png', 'portrait')
view(f'{FIN}/bg_frost3d.png', f'{FIN}/bg_frost3d_e.png', f'{FIN}/ingame_landscape.png', 'landscape')

# close-ups at 4x nearest neighbour (boxes in native 520x480 pixels)
BOXES = {'inn': (100, 180, 240, 320), 'tower_chapel': (245, 50, 405, 310), 'gatehouse': (395, 120, 520, 380),
         'stair_brazier': (140, 300, 330, 390), 'sky_mountains': (40, 0, 300, 140), 'bastion_pines': (0, 40, 130, 320)}
cl = []
for nm, box in BOXES.items():
    im = crop(src, box, 4); im.save(f'{FIN}/closeup_{nm}_x4.png'); cl.append((im, f'{nm.replace("_", " ")}  (4x nearest neighbour)'))
save(grid(cl, 2), '06_closeups_x4.png')

# variants (alternative directions) as finished backdrops
VAR = {'dawn': f'{OUT}/dawn2/final.png', 'snowstorm': f'{OUT}/blizzard/bz_final.png',
       'pitched_camera': f'{OUT}/pitched2/final.png', 'double_density_1040x960': f'{OUT}/d2/final.png'}
for nm, p in VAR.items():
    if os.path.exists(p): shutil.copy(p, f'{FIN}/variant_{nm}.png')
if os.path.exists(VAR['snowstorm']):
    snowfall(Image.open(VAR['snowstorm'])).save(f'{FIN}/variant_snowstorm_with_snowfall_preview.png')

# ------------------------------------------------------------------ B) comparisons
# 1. old hand-made backdrop vs new, full scene at 2x
save(grid([(up(f'{REF}/bg_frost.png', 2), 'BEFORE: production bg_frost (hand-made 2D), 2x'),
           (up(src, 2), 'AFTER: 3D scene -> pixel art pipeline, 2x')], 2), '01_old_vs_new.png')
# same region close-up old vs new (the village core)
box = (100, 120, 420, 400)
save(grid([(crop(f'{REF}/bg_frost.png', box, 3), 'BEFORE, village core 3x'), (crop(src, box, 3), 'AFTER, village core 3x')], 2),
     '01b_old_vs_new_closeup.png')

# 2. in-game emulation old vs new
view(f'{REF}/bg_frost.png', f'{REF}/bg_frost_e.png', f'{CMP}/_old_portrait.png', 'portrait')
view(f'{REF}/bg_frost.png', f'{REF}/bg_frost_e.png', f'{CMP}/_old_landscape.png', 'landscape')
po, pn = Image.open(f'{CMP}/_old_portrait.png'), Image.open(f'{FIN}/ingame_portrait.png')
s = 0.5
save(grid([(po.resize((int(po.width * s), int(po.height * s)), Image.LANCZOS), 'BEFORE in game (portrait emulation)'),
           (pn.resize((int(pn.width * s), int(pn.height * s)), Image.LANCZOS), 'AFTER in game (portrait emulation)')], 2),
     '02_ingame_portrait_old_vs_new.png')
lo, ln = Image.open(f'{CMP}/_old_landscape.png'), Image.open(f'{FIN}/ingame_landscape.png')
s = 0.5
save(grid([(lo.resize((int(lo.width * s), int(lo.height * s)), Image.LANCZOS), 'BEFORE in game (landscape emulation)'),
           (ln.resize((int(ln.width * s), int(ln.height * s)), Image.LANCZOS), 'AFTER in game (landscape emulation)')], 1),
     '02b_ingame_landscape_old_vs_new.png')
for f in ('_old_portrait.png', '_old_landscape.png'): os.remove(f'{CMP}/{f}')

# 3. method comparison: same render, different conversions (full + 3x crop)
if not os.path.exists(f'{OUT}/final/naive.png'):
    from pixel import exr
    from pixel.convert import tonemap, box_downsample, point_downsample
    beauty = exr.load(f'{OUT}/fg_final_s4.exr')['combined']
    for nm, fn in (('naive', box_downsample), ('point', point_downsample)):
        a = tonemap(fn(beauty, 4), 4.0, 2.5)
        Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8)).save(f'{OUT}/final/{nm}.png')
M = [(f'{OUT}/final/naive.png', 'a) naive: box downsample of the beauty'),
     (f'{OUT}/final/point.png', 'b) point sample of the beauty'),
     (f'{OUT}/final/faithful.png', 'c) ID-aware downsample, no stylisation'),
     (f'{OUT}/final/graded.png', 'd) + light banding and grading'),
     (f'{OUT}/final/painted.png', 'e) + per-material palettes'),
     (f'{OUT}/final/pixel.png', 'f) strict low-colour pixel preset'),
     (src, 'g) FINAL: + outlines, rim light, fog, far-field cleanup')]
M = [m for m in M if os.path.exists(m[0])]
save(grid([(Image.open(p), c) for p, c in M], 4), '03_methods_full.png')
mbox = (120, 240, 330, 400)
save(grid([(crop(p, mbox, 3), c) for p, c in M], 4), '03b_methods_closeup_x3.png')

# 4. refinement progress
P = [(f'{OUT}/prev_level44.png', '1) first full scene render (raw Cycles preview)'),
     (f'{OUT}/conv1/v3d_full_pal.png', '2) first conversion (global stylise v1)'),
     (f'{OUT}/conv3/c_painted.png', '3) converter v2, before review'),
     (f'{OUT}/it1/final.png', '4) after review fixes (stair, lane, halo, outlines)'),
     (src, '5) FINAL: valley + sky fixed, sky grade, 128 spp')]
P = [p for p in P if os.path.exists(p[0])]
save(grid([(Image.open(p).convert('RGB').resize((520, 480), Image.LANCZOS) if Image.open(p).size != (520, 480) else Image.open(p), c)
           for p, c in P], 3), '04_progress.png')

# 5. alternative directions
D = [(src, 'NIGHT (final)'), (f'{OUT}/dawn2/final.png', 'DAWN'), (f'{OUT}/blizzard/bz_final.png', 'SNOWSTORM (overcast + haze)'),
     (f'{OUT}/pitched2/final.png', 'PITCHED CAMERA (HD-2D diorama)'),
     (f'{OUT}/eevee_toon_native.png', 'EEVEE IN-SHADER CEL SHADING (no converter)'),
     (f'{OUT}/d2/final.png', 'DOUBLE PIXEL DENSITY 1040x960 (shown at half size)')]
D = [d for d in D if os.path.exists(d[0])]
ims = []
for p, c in D:
    im = Image.open(p).convert('RGB')
    if im.size != (520, 480): im = im.resize((520, 480), Image.LANCZOS if im.width > 520 else Image.NEAREST)
    ims.append((im, c))
save(grid(ims, 3, k=1), '05_directions.png')
save(grid(ims, 3, k=2), '05_directions_x2.png')
# density close-up: same region at 1x density x4 vs 2x density x2
dbox = (250, 230, 400, 330)
if os.path.exists(f'{OUT}/d2/final.png'):
    save(grid([(crop(src, dbox, 4), 'native density 520x480, 4x'),
               (crop(f'{OUT}/d2/final.png', tuple(v * 2 for v in dbox), 2), 'double density 1040x960, 2x')], 2),
         '05b_density_closeup.png')
if os.path.exists(f'{OUT}/eevee_toon_v1_native.png'):
    save(grid([(up(f'{OUT}/eevee_toon_v1_native.png', 1), 'Eevee cel v1: hue interpolation turned warm light green, dark stone crushed'),
               (up(f'{OUT}/eevee_toon_native.png', 1), 'Eevee cel v2: RGB shadow tint, exposure baked before quantising')], 2), '05c_eevee_v1_vs_v2.png')
print('sheets done')

# ------------------------------------------------------------------ artifact page assets (native size, scaled by CSS)
PG = 'page/img'; os.makedirs(PG, exist_ok=True)
def cp(src_, name):
    if os.path.exists(src_): Image.open(src_).convert('RGB').save(f'{PG}/{name}.png')
cp(src, 'final'); cp(f'{REF}/bg_frost.png', 'old')
view(f'{FIN}/bg_frost3d.png', f'{FIN}/bg_frost3d_e.png', f'{PG}/ig_new.png', 'portrait', k=1)
view(f'{REF}/bg_frost.png', f'{REF}/bg_frost_e.png', f'{PG}/ig_old.png', 'portrait', k=1)
PAGE_BOXES = {'c_inn': (95, 192, 235, 302), 'c_tower': (250, 192, 390, 302), 'c_gate': (380, 250, 520, 360),
              'c_stair': (165, 290, 305, 400), 'c_sky': (50, 10, 190, 120), 'c_pines': (0, 120, 140, 230)}
for nm, box in PAGE_BOXES.items(): Image.open(src).convert('RGB').crop(box).save(f'{PG}/{nm}.png')
for nm in ('naive', 'point', 'faithful', 'graded', 'painted', 'pixel'): cp(f'{OUT}/final/{nm}.png', f'm_{nm}')
cp(src, 'm_final')
cp(f'{OUT}/dawn2/final.png', 'd_dawn'); cp(f'{FIN}/variant_snowstorm_with_snowfall_preview.png', 'd_storm')
cp(f'{OUT}/pitched2/final.png', 'd_pitched'); cp(f'{OUT}/d2/final.png', 'd_hd'); cp(f'{OUT}/eevee_toon_native.png', 'd_eevee')
for i, (p, _) in enumerate(P[:4]): Image.open(p).convert('RGB').resize((520, 480), Image.LANCZOS).save(f'{PG}/p{i + 1}.png')
print('page assets done')
