"""Sheet for the necromancers drawn to the reference rules: the original for comparison, the three current designs at
3x, the previous (wider) versions and Shingan's two pixel references at the same 3x, and each necromancer standing in
the Frostgrave start view among the original units (2x).
usage: python tools/necro3_sheet.py <necro3 dir> <previous round dir> <out prefix>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tools.unit_sheet import original, depth_scale, FONT, FONTB
from tools.necro2d_sheet import load

BG = (6, 52, 74)
ITEMS = [('N2_hollow_hood', '2  Hollow Hood, slimmer', 'after your painted reference'),
         ('N3_grave_warden', '3  Grave Warden, slimmer', 'bone crown, soul lantern, grimoire'),
         ('N4_deathcaller', '4  Deathcaller (new)', 'ram skull, spine staff, raises a soul')]
BEFORE = [('N2_hollow_hood', '2 before'), ('N3_grave_warden', '3 before')]


def sheet(d3, d2, out, K=3):
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    tiles = [(original('necromancer', atlas, meta), 'Original (in game)', 'for comparison')] + \
            [(load(d3, n), t, c) for n, t, c in ITEMS]
    gif = Image.open('/tmp/ref/gif_native.png').convert('RGB')
    jpg = Image.open('/mnt/user-data/uploads/997351cb-image.jpg').convert('RGB')
    jpg = jpg.resize((jpg.width // 2, jpg.height // 2), Image.NEAREST).crop((40, 60, 260, 250))
    f = ImageFont.truetype(FONTB, 17); fs = ImageFont.truetype(FONT, 13); fb = ImageFont.truetype(FONTB, 22)
    cw = 300; rh = 350; W = cw * 5 + 20; H = 64 + rh + 40 + 290
    img = Image.new('RGB', (W, H), (18, 22, 30)); dr = ImageDraw.Draw(img)
    dr.text((20, 16), 'Necromancer: 2 and 3 slimmed down, 4 is new (no outline, solid shadows, texture and small details)',
            font=fb, fill=(232, 234, 242))
    for i, ((im, cx, foot), t, c) in enumerate(tiles):
        x0 = 10 + i * cw; y0 = 60
        dr.rectangle([x0 + 6, y0, x0 + cw - 6, y0 + rh - 72], fill=BG)
        base = y0 + rh - 90
        bb = im.getbbox(); im2 = im.crop(bb); cx -= bb[0]; foot -= bb[1]
        im2 = im2.resize((im2.width * K, im2.height * K), Image.NEAREST)
        img.paste(im2, (int(x0 + cw // 2 - cx * K), int(base - foot * K)), im2)
        dr.text((x0 + 12, y0 + rh - 64), t, font=f, fill=(222, 226, 236)); dr.text((x0 + 12, y0 + rh - 40), c, font=fs, fill=(160, 168, 184))
    y1 = 64 + rh + 10; x = 20
    dr.text((20, y1), 'Last round, before slimming (3x)', font=f, fill=(200, 206, 220))
    for n, t in BEFORE:
        im = Image.open(f'{d2}/{n}.png').convert('RGBA'); im = im.crop(im.getbbox())
        im = im.resize((im.width * K, im.height * K), Image.NEAREST)
        dr.rectangle([x, y1 + 30, x + im.width + 10, y1 + 30 + im.height + 10], fill=BG); img.paste(im, (x + 5, y1 + 35), im); x += im.width + 24
    x += 30
    dr.text((x, y1), 'Your two references, at the same 3x', font=f, fill=(200, 206, 220))
    g3 = gif.resize((gif.width * K, gif.height * K), Image.NEAREST)
    img.paste(g3, (x, y1 + 30)); img.paste(jpg, (x + 20 + g3.width, y1 + 30))
    img.save(out + '_sheet.png'); print('saved', out + '_sheet.png', img.size)


def stage(d3, d2, out):
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA')
    crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260
    place = [('necromancer', 150, 440), ('warrior', 196, 412), ('wraith', 222, 392), ('hulk', 236, 456), ('paladin', 300, 424), ('sister', 330, 400)]
    panels = []
    for src, n, t in [(None, 'orig', 'Original')] + [(d3, n, t) for n, t, _ in ITEMS]:
        bg = bg0.copy(); bg.alpha_composite(crypt, (L - 140, 170))
        for unit, x, foot in sorted(place, key=lambda p: p[2]):
            if unit == 'necromancer' and src: im, cx, fy = load(src, n)
            else: im, cx, fy = original(unit, atlas, meta)
            k = depth_scale(foot); im2 = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
            bg.alpha_composite(im2, (int(round(L + x - cx * k)), int(round(foot - fy * k))))
        panels.append((bg.crop((L + 60, 280, L + 360, 476)), t))
    sw, sh = panels[0][0].width * 2, panels[0][0].height * 2; cols = 2
    rows = (len(panels) + cols - 1) // cols
    img = Image.new('RGB', (sw * cols + 12, (sh + 40) * rows), (20, 22, 28)); dr = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 20)
    for i, (p, t) in enumerate(panels):
        x = (i % cols) * (sw + 12); y = (i // cols) * (sh + 40)
        img.paste(p.convert('RGB').resize((sw, sh), Image.NEAREST), (x, y + 36)); dr.text((x + 10, y + 8), t, font=f, fill=(220, 224, 234))
    img.save(out + '_stage.png'); print('saved', out + '_stage.png', img.size)


if __name__ == '__main__':
    sheet(*sys.argv[1:4]); stage(*sys.argv[1:4])


def handfix(new, old, out):
    """the Hollow Hood before and after the hand fix: whole sprite at 3x and 1x, and the hand close up at 10x"""
    from pixel.drawn import preview
    a = Image.open(old).convert('RGBA'); b = Image.open(new).convert('RGBA')
    f = ImageFont.truetype(FONTB, 18); fs = ImageFont.truetype(FONT, 14)
    img = Image.new('RGB', (1260, 560), (18, 22, 30)); dr = ImageDraw.Draw(img)
    dr.text((20, 14), 'Hollow Hood: the open hand redrawn as one solid shape, no separate fingers', font=f, fill=(232, 234, 242))
    x = 20
    for im, t in ((a, 'Before (3x)'), (b, 'After (3x)')):
        p = preview(im, 3, BG); img.paste(p, (x, 50)); dr.text((x, 50 + p.height + 8), t, font=fs, fill=(200, 206, 220)); x += p.width + 20
    p = preview(b, 1, BG); img.paste(p, (x, 50)); dr.text((x, 50 + p.height + 8), 'After (1x)', font=fs, fill=(200, 206, 220)); x += p.width + 30
    for im, t in ((a, 'Before (10x)'), (b, 'After (10x)')):
        p = preview(im.crop((48, 10, 70, 40)), 10, BG); img.paste(p, (x, 50)); dr.text((x, 50 + p.height + 8), t, font=fs, fill=(200, 206, 220))
        x += p.width + 20
    img = img.crop((0, 0, x, 390)); img.save(out + '_hand_fix.png'); print('saved', out + '_hand_fix.png', img.size)
