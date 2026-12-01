"""contact sheet for living-enemy designs: zoomed A/B per enemy, and an in-scene strip on bg_frost beside undead
usage: sheet.py <design dir> <bg_frost.png> <units dir> <out.png> [zoom] [units...]"""
import sys, os
import numpy as np
from PIL import Image, ImageDraw, ImageFont

d, bgp, ud, outp = sys.argv[1:5]
Z = int(sys.argv[5]) if len(sys.argv) > 5 else 5
units = sys.argv[6:] or ['recruit', 'torchbearer', 'warden', 'ranger', 'sister', 'paladin']
try: F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
except Exception: F = ImageFont.load_default()
BG = (38, 42, 54)

def bbox(im):
    a = np.array(im)[..., 3]; ys, xs = np.nonzero(a); return xs.min(), ys.min(), xs.max() + 1, ys.max() + 1

def foot_of(im):
    """foot = the lowest opaque row; cx = mean x of the lowest 3 rows"""
    a = np.array(im)[..., 3] > 0; ys, xs = np.nonzero(a); fy = ys.max(); sel = ys >= fy - 2
    return int(round(xs[sel].mean())), fy

# ---- zoomed designs
cells = []
for u in units:
    for v in 'AB':
        p = f'{d}/{u}_{v}.png'
        if os.path.exists(p): cells.append((u, v, Image.open(p).convert('RGBA')))
cw = max(c[2].width for c in cells) * Z + 20; ch = max(c[2].height for c in cells) * Z + 40
cols = len(units)
top = Image.new('RGB', (cw * cols, ch * 2), BG); g = ImageDraw.Draw(top)
for i, u in enumerate(units):
    for j, v in enumerate('AB'):
        m = [c for c in cells if c[0] == u and c[1] == v]
        if not m: continue
        im = m[0][2]; big = im.resize((im.width * Z, im.height * Z), Image.NEAREST)
        x = i * cw + (cw - big.width) // 2; y = j * ch + 30 + (ch - 40 - big.height)
        top.paste(big, (x, y), big); g.text((i * cw + 8, j * ch + 6), f'{u} {v}', fill=(220, 220, 230), font=F)

# ---- in-scene strip, 1:1 then scaled 3x
bg = Image.open(bgp).convert('RGBA'); FOOT = 452
und = []
for n in ['fallen_soldier', 'crossbowman', 'halberdier', 'fallen_knight']:
    p = f'{ud}/{n}_anim.png'
    if not os.path.exists(p): continue
    import json; J = json.load(open(f'{ud}/{n}_anim.json')) if os.path.exists(f'{ud}/{n}_anim.json') else None
    sh = Image.open(p).convert('RGBA')
    if J: fr = sh.crop((0, 0, J['w'], J['h'])); und.append((fr, J['cx'], J['foot']))
    else:
        w = sh.height // 5 * 0 or None
x = 14; strip = bg.copy()
for fr, cx, fy in und:
    strip.alpha_composite(fr, (x - cx + 16, FOOT - fy)); x += 34
x += 30
for u in units:
    for v in 'AB':
        m = [c for c in cells if c[0] == u and c[1] == v]
        if not m: continue
        im = m[0][2]; cx, fy = foot_of(im); x0, y0, x1, y1 = bbox(im)
        strip.alpha_composite(im, (x + (cx - x0) - cx + 0, FOOT - fy)); x += (x1 - x0) + 6
    x += 8
W = min(bg.width, x + 10)
crop = strip.crop((0, FOOT - 80, W, FOOT + 14)).convert('RGB'); S3 = 3
crop = crop.resize((crop.width * S3, crop.height * S3), Image.NEAREST)
out = Image.new('RGB', (max(top.width, crop.width), top.height + crop.height + 30), BG)
out.paste(top, (0, 0)); out.paste(crop, (0, top.height + 30))
ImageDraw.Draw(out).text((8, top.height + 6), 'in scene on bg_frost, 3x: undead (facing right) | the living (facing left)', fill=(220, 220, 230), font=F)
out.save(outp); print(out.size)
