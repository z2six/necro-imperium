"""Pixel-art look options on one scene: the same render and passes, converted several ways, side by side and in the
game's framing with the crypt and units. Usage: pixel_options.py <exr> <S> <outdir> [bg name]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from pixel import stylise2
from pixel.run import load_D
from pixel.emissive import emissive_map
from tools.crypt_ingame import compose

FINAL = dict(stylise2.PRESETS['final'])

def opt(**kw):
    c = dict(FINAL); c.update(kw); return c

# A: today.  B: clean clusters.  C: B + drawn stonework.  D: C + cel shading.  E: D with 2x2 pixels.
ARCH = (2, 3, 4, 5, 6, 7, 8, 9, 15)      # stone, dark stone, plaster, timber, slate, shingle, wood, iron, paving
CLEAN = dict(albedo_k=1, pal_max=10, cluster=2, albedo_edge_fix=True, albedo_k_map={12: 3, 13: 3, 14: 4, 18: 4})
DRAWN = dict(CLEAN, joints_k=0.7, mat_lines=True, mat_lines_k=0.75, outline_classes=ARCH, outline_rel=0.15, outline_k=0.55)
CEL = dict(DRAWN, band_step=1.0, smooth_classes=(1, 22, 16), band_dither=True, rim_k=1.25, hue_amt=1.6, vib=1.4)
OPTIONS = [
    ('A', 'Now', 'the current pipeline', opt(), 1),
    ('B', 'Clean clusters', 'one flat colour per material, fewer shades, stray pixels merged', opt(**CLEAN), 1),
    ('C', 'Drawn stonework', 'B, plus 1px joints between stones and flagstones, seams and outlines on buildings', opt(**DRAWN), 1),
    ('D', 'Cel shading', 'C, with light in hard steps, warmer lights and cooler shadows, dithered steps on the snow', opt(**CEL), 1),
    ('E', 'Chunky pixels', 'B with cel shading, drawn at half resolution: every pixel is 2x2 (joints left out)',
     opt(**dict(CEL, joints_k=None, mat_lines=False, star_density=0.012)), 2),
]


def run(src, S, out, aov=None):
    from pixel.joints import joints
    os.makedirs(out, exist_ok=True)
    D1 = load_D(src, S, os.path.join(out, f'D{S}.npz'))
    if aov: D1['joints'] = joints(aov, S, D1)
    D2 = None
    res = []
    for key, name, desc, cfg, k in OPTIONS:
        if k == 1:
            D = D1
        else:
            if D2 is None:
                D2 = load_D(src, S * k, os.path.join(out, f'D{S * k}.npz'))
                if aov: D2['joints'] = joints(aov, S * k, D2, thresh=0.1)
            D = D2
        img, info = stylise2.stylise(D, cfg)
        a = (np.clip(img, 0, 1) * 255 + .5).astype(np.uint8)
        e = (np.clip(emissive_map(a.astype(np.float32) / 255, D), 0, 1) * 255).astype(np.uint8)
        im = Image.fromarray(a); em = Image.fromarray(e)
        if k > 1:
            im = im.resize((im.width * k, im.height * k), Image.NEAREST); em = em.resize((em.width * k, em.height * k), Image.NEAREST)
        im.save(f'{out}/{key}.png'); em.save(f'{out}/{key}_e.png')
        ncol = len(np.unique(np.asarray(im).reshape(-1, 3), axis=0))
        res.append((key, name, desc, im, ncol))
        print(key, name, 'colours', ncol)
    return res


def sheets(res, out, crypt):
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 17)
    # 1) whole frames, 1x, in a row of two lines
    W, H = 520, 480; pad = 14; th = 76
    cols = 3; rows = (len(res) + cols - 1) // cols
    sheet = Image.new('RGB', (cols * (W + pad) + pad, rows * (H + th + pad) + pad), (26, 27, 34)); d = ImageDraw.Draw(sheet)
    for i, (key, name, desc, im, ncol) in enumerate(res):
        x = pad + (i % cols) * (W + pad); y = pad + (i // cols) * (H + th + pad)
        d.text((x, y), f'{key}. {name}  ({ncol} colours)', fill=(235, 235, 245), font=F)
        import textwrap
        for j, line in enumerate(textwrap.wrap(desc, 58)[:2]):
            d.text((x, y + 30 + j * 20), line, fill=(165, 170, 185), font=f)
        sheet.paste(im.convert('RGB'), (x, y + th))
    sheet.save(f'{out}/options_full.png')
    # 2) close-ups at 3x of the same window: the centre of the scene (buildings) and the lane with the crypt and units
    tiles = []
    for key, name, desc, im, ncol in res:
        p = f'{out}/{key}.png'
        g = compose(p, crypt).crop((0, 200, 250, 480)).resize((750, 840), Image.NEAREST)
        c2 = im.convert('RGB').crop((220, 120, 470, 400)).resize((750, 840), Image.NEAREST)
        t = Image.new('RGB', (1500 + 10, 840 + 44), (26, 27, 34)); dd = ImageDraw.Draw(t)
        dd.text((8, 8), f'{key}. {name}', fill=(235, 235, 245), font=F)
        t.paste(g, (0, 44)); t.paste(c2, (760, 44)); tiles.append(t)
        t.save(f'{out}/closeup_{key}.png')


if __name__ == '__main__':
    src, S, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
    aov = sys.argv[4] if len(sys.argv) > 4 else None
    crypt = '/mnt/project-files/art-pipeline-3d/crypt/crypt.png'
    res = run(src, S, out, aov)
    sheets(res, out, crypt)
