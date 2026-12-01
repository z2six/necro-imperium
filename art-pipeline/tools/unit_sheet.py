"""Comparison sheet for the unit redraw: each original sprite (frame 0 from the game atlas) next to its new versions,
feet on one baseline, at 3x; and an in-stage test with the units on the Frostgrave lane.
usage: python tools/unit_sheet.py <units dir> <out prefix>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont

FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
FONTB = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
ROWS = [('Skeleton warrior', 'warrior', 'warrior'), ('Corpse hulk', 'hulk', 'hulk'), ('Wraith', 'wraith', 'wraith'),
        ('Frost paladin', 'paladin', 'paladin'), ('Holy sister', 'sister', 'sister'), ('Militia recruit', 'recruit', 'recruit')]
COLS = [('chibi', 'A  cute, shaded'), ('cel', 'B  cute, flat'), ('tall', 'C  taller')]


def original(key, atlas, meta):
    m = meta[key]
    return atlas.crop((m['x'], m['y'], m['x'] + m['w'], m['y'] + m['h'])), m['cx'], m['foot']


def new(d, unit, st):
    im = Image.open(f'{d}/{unit}_{st}.png').convert('RGBA'); j = json.load(open(f'{d}/{unit}_{st}.json'))
    return im, j['cx'], j['foot']


def trim(im, cx, foot):
    bb = im.getbbox(); x0, y0, x1, y1 = bb
    return im.crop(bb), cx - x0, foot - y0


def sheet(d, out, K=3):
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    f = ImageFont.truetype(FONT, 18); fb = ImageFont.truetype(FONTB, 20); fs = ImageFont.truetype(FONT, 14)
    cell_w, row_h, lab_w, head_h = 92 * K // 2 + 40, 84 * K // 1 - 30, 190, 70
    rows = [(n, o, u, [(st, None) for st, _ in COLS]) for n, o, u in ROWS]
    ncol = 7
    W = lab_w + cell_w * ncol + 20
    H = head_h + row_h * (len(rows) + 1) + 60
    img = Image.new('RGB', (W, H), (24, 27, 36)); dr = ImageDraw.Draw(img)
    # background: night gradient per row with a ground strip
    for y in range(H):
        t = y / H; dr.line([(0, y), (W, y)], fill=(int(22 + 8 * t), int(26 + 8 * t), int(38 + 10 * t)))
    dr.text((20, 18), 'Unit redraw: originals and three new directions', font=fb, fill=(230, 232, 240))
    heads = ['Original'] + [c[1] for c in COLS]
    for i, h in enumerate(heads):
        dr.text((lab_w + cell_w * i + 12, head_h - 26), h, font=f, fill=(200, 206, 220))
    def put(im, cx, foot, col, row, facing_flip=False):
        im, cx, foot = trim(im, cx, foot)
        im = im.resize((im.width * K, im.height * K), Image.NEAREST)
        base = head_h + row_h * row + row_h - 22
        x = lab_w + cell_w * col + cell_w // 2 - cx * K
        dr.rectangle([lab_w + cell_w * col + 6, base, lab_w + cell_w * (col + 1) - 6, base + 6], fill=(46, 52, 66))
        img.paste(im, (int(x), int(base - foot * K)), im)
    for r, (name, okey, unit, _) in enumerate(rows):
        dr.text((20, head_h + row_h * r + row_h // 2 - 12), name, font=f, fill=(225, 228, 236))
        put(*original(okey, atlas, meta), 0, r)
        for c, (st, _) in enumerate(COLS):
            put(*new(d, unit, st), c + 1, r)
    r = len(rows)
    dr.text((20, head_h + row_h * r + row_h // 2 - 22), 'Necromancer', font=f, fill=(225, 228, 236))
    dr.text((20, head_h + row_h * r + row_h // 2 + 2), '(skins)', font=fs, fill=(170, 176, 190))
    put(*original('necromancer', atlas, meta), 0, r)
    labels = ['A jade', 'B jade', 'C jade', 'D moonlit', 'E moonlit', 'F moonlit']
    for c, (unit, st) in enumerate([('necromancer', 'chibi'), ('necromancer', 'cel'), ('necromancer', 'tall'),
                                    ('necromancer_moon', 'chibi'), ('necromancer_moon', 'cel'), ('necromancer_moon', 'tall')]):
        put(*new(d, unit, st), c + 1, r)
        dr.text((lab_w + cell_w * (c + 1) + 12, head_h + row_h * r + 4), labels[c], font=fs, fill=(170, 176, 190))
    dr.text((20, H - 40), 'Sprites shown at 3x. Undead face right and the living face left, as in the game. '
            'The necromancer row: A-C jade hood, D-F moonlit silver, each as cute shaded / cute flat / taller.',
            font=fs, fill=(160, 166, 180))
    img.save(out + '_sheet.png'); print('saved', out + '_sheet.png', img.size)


def depth_scale(row): return 0.90 + 0.18 * min(max((row - 366) / 94, 0), 1)


def stage(d, out, styles=('chibi', 'cel', 'tall')):
    """the start view of the wide Frostgrave (270 wide) with the new units on the lane, one strip per style, at 2x"""
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA')
    crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    L = 260; x0 = L + 104 - 135
    strips = []
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    for st in ('orig',) + tuple(styles):
        bg = bg0.copy(); bg.alpha_composite(crypt, (L - 140, 170))
        place = [('necromancer', 132, 434), ('warrior', 176, 408), ('wraith', 200, 384), ('hulk', 214, 452),
                 ('warrior', 190, 462), ('paladin', 262, 420), ('sister', 300, 394), ('recruit', 286, 456)]
        for unit, x, foot in sorted(place, key=lambda p: p[2]):
            if st == 'orig':
                im, cx, fy = original(unit, atlas, meta)
            else:
                im, cx, fy = new(d, unit, st)
            k = depth_scale(foot)
            im2 = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
            bg.alpha_composite(im2, (int(round(L + x - cx * k)), int(round(foot - fy * k))))
        strips.append(bg.crop((L - 30, 150, L + 350, 480)))
    sw, sh = strips[0].width * 2, strips[0].height * 2
    img = Image.new('RGB', (sw * 2 + 12, (sh + 40) * 2 + 12), (20, 22, 28)); dr = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 20)
    for i, (s, lab) in enumerate(zip(strips, ['Original', 'A  cute, shaded', 'B  cute, flat colours', 'C  taller, shaded'])):
        x = (i % 2) * (sw + 12); y = (i // 2) * (sh + 52)
        img.paste(s.convert('RGB').resize((sw, sh), Image.NEAREST), (x, y + 40))
        dr.text((x + 10, y + 10), lab, font=f, fill=(220, 224, 234))
    img.save(out + '_stage.png'); print('saved', out + '_stage.png', img.size)


if __name__ == '__main__':
    d, out = sys.argv[1], sys.argv[2]
    sheet(d, out); stage(d, out)
