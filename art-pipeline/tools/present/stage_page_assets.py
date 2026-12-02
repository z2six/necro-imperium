"""Writes the images of the stage presentation (docs/presentations/2026-12-stage-pipeline/img) from out/present,
the game captures and the fx previews. Smooth renders and pre-palette steps go to JPEG q95 4:4:4; pixel art to PNG.
usage: stage_page_assets.py <page dir> <capture dir> [crypt screenshot]   (capture dir: tools/present/game_capture.mjs output)"""
import sys, os, shutil
import numpy as np
from PIL import Image
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
page, cap = sys.argv[1], sys.argv[2]
crypt_shot = sys.argv[3] if len(sys.argv) > 3 else f'{cap}/crypt_final.png'   # the game panned to the crypt
P = f'{R}/out/present'; img = f'{page}/img'; os.makedirs(img, exist_ok=True)
def jpg(src, name, k=1.0):
    a = np.asarray(Image.open(src).convert('RGB')).astype(np.float32) * k
    Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).save(f'{img}/{name}.jpg', quality=95, subsampling=0, optimize=True)
def png(src, name):
    Image.open(src).convert('RGB').save(f'{img}/{name}.png', optimize=True)
jpg(f'{P}/clay.png', 's01_clay'); jpg(f'{P}/materials.png', 's02_materials')
moon = np.asarray(Image.open(f'{P}/steps/render_moon.png').convert('RGB')).astype(np.float32)
jpg(f'{P}/steps/render_moon.png', 's03_moon', 4.0)                  # shown 4x brighter, said so on the page
for i, (s, n) in enumerate([('render_sky', 'sky'), ('render_warm', 'fire'), ('render_all', 'all'), ('shrink_id', 'idshrink'),
                            ('split_light', 'light'), ('split_colour', 'colour'), ('conv_0_faithful', 'faithful'), ('conv_1_band', 'band'),
                            ('conv_2_flat_colour', 'flat'), ('conv_3_atmosphere', 'atmos'), ('conv_4_colour', 'grade')]):
    jpg(f'{P}/steps/{s}.png', f's{i + 4:02d}_{n}')
for i, (s, n) in enumerate([('steps/conv_5_palettes', 'palettes'), ('steps/conv_6_outlines', 'outlines'), ('steps/conv_7_moon_stars', 'moon_stars'),
                            ('layers/drawn', 'farfield'), ('layers/gatefix', 'gate'), ('layers/emissive', 'emissive'), ('layers/crypt', 'crypt'),
                            ('layers/glows', 'glow')]):
    png(f'{P}/{s}.png', f's{i + 15:02d}_{n}')
# one game frame, layer by layer: a 2x crop of the 275x610 frame (y 250..570, below the HUD buttons) at the gate; the final is the screenshot (3x) resized
Y0, Y1 = 250, 570
for k in ('sc', 'lc', 'ec'):
    im = Image.open(f'{cap}/gate_{k}.png').convert('RGB').crop((0, Y0, 275, Y1))
    im.resize((550, 2 * (Y1 - Y0)), Image.NEAREST).save(f'{img}/f_{k}.png', optimize=True)
fin = Image.open(f'{cap}/gate_final.png').convert('RGB').crop((0, Y0 * 3, 824, Y1 * 3))
fin.resize((550, 2 * (Y1 - Y0)), Image.LANCZOS).save(f'{img}/f_final.jpg', quality=93, subsampling=0)
# in-game screenshots, the dev strip at the bottom cut away, half size
for src, n in ((f'{cap}/start_final.png', 'game_inn'), (f'{cap}/gate_final.png', 'game_gate'), (crypt_shot, 'game_crypt')):
    Image.open(src).convert('RGB').crop((0, 0, 824, 1752)).resize((412, 876), Image.LANCZOS).save(f'{img}/{n}.jpg', quality=92, subsampling=0)
print('ok')
