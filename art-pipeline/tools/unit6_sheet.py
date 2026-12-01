"""Comparison sheet for the six art directions: each unit's original sprite (frame 0 from the game atlas) next to its
six new designs, feet on one baseline, at 3x; and stage tests on the Frostgrave start view, one panel per direction.
usage: python tools/unit6_sheet.py <units6 dir> <out prefix>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from tools.unit_sheet import original, trim, depth_scale, FONT, FONTB

DIRS = [('toybox', 'A  Toybox'), ('gothic', 'B  Grim gothic'), ('snes', 'C  16-bit JRPG'), ('8bit', 'D  Chunky 8-bit'),
        ('hd2d', 'E  HD-2D painted'), ('ink', 'F  Ink')]
ROWS = [('Skeleton warrior', 'warrior', ['horned toy viking', 'hooded grave knight', 'skeleton buccaneer', 'striped-rib skeleton', 'legionary', 'skeleton ronin']),
        ('Corpse hulk', 'hulk', ['patchwork teddy ogre', 'sack-hood horror', 'flat-head brute', 'block brute', 'bloated butcher', 'anchor-dragger']),
        ('Wraith', 'wraith', ['bedsheet ghost', 'veiled mourner', 'hooded reaper', 'hood and scythe', 'spectral knight', 'ink tendrils']),
        ('Frost paladin', 'paladin', ['bucket-helm knight', 'haloed zealot', 'winged-helm hero', 'tower-shield knight', 'frost-enamel knight', 'pale knight']),
        ('Holy sister', 'sister', ['lantern nun', 'blind penitent', 'white mage', 'haloed nun', 'habit, book, lantern', 'pale haloed nun']),
        ('Militia recruit', 'recruit', ['pot-helmet kid', 'torch-bearer', 'village spearman', 'straw-hat peasant', 'gambeson levy', 'pale lantern-bearer']),
        ('Necromancer', 'necromancer', ['floppy-hood wizard', 'lich-priest', 'dark mage', 'hooded mage', 'bone-mantle lord', 'skull-mask shade'])]


def new(d, unit, st):
    im = Image.open(f'{d}/{unit}_{st}.png').convert('RGBA'); j = json.load(open(f'{d}/{unit}_{st}.json'))
    return im, j['cx'], j['foot']


def sheet(d, out, K=3):
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    f = ImageFont.truetype(FONT, 18); fb = ImageFont.truetype(FONTB, 22); fs = ImageFont.truetype(FONT, 12)
    cell_w, row_h, lab_w, head_h = 172, 214, 170, 84
    W = lab_w + cell_w * 7 + 16; H = head_h + row_h * len(ROWS) + 46
    img = Image.new('RGB', (W, H)); dr = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H; dr.line([(0, y), (W, y)], fill=(int(22 + 8 * t), int(26 + 8 * t), int(38 + 10 * t)))
    dr.text((20, 16), 'Units in six art directions: a new design per direction, the original on the left', font=fb, fill=(232, 234, 242))
    for i, h in enumerate(['Original'] + [h for _, h in DIRS]):
        dr.text((lab_w + cell_w * i + 10, head_h - 28), h, font=f, fill=(206, 212, 226))
    def put(im, cx, foot, col, row, cap=None):
        im, cx, foot = trim(im, cx, foot)
        im = im.resize((im.width * K, im.height * K), Image.NEAREST)
        base = head_h + row_h * row + row_h - 34
        x0 = lab_w + cell_w * col
        dr.rectangle([x0 + 6, base, x0 + cell_w - 6, base + 5], fill=(46, 52, 66))
        x = min(max(x0 + cell_w // 2 - cx * K, x0 + 2), x0 + cell_w - im.width - 2) if im.width < cell_w - 4 else x0 + (cell_w - im.width) // 2
        img.paste(im, (int(x), int(base - foot * K)), im)
        if cap: dr.text((x0 + 10, base + 10), cap, font=fs, fill=(160, 168, 184))
    for r, (name, unit, caps) in enumerate(ROWS):
        dr.text((20, head_h + row_h * r + row_h // 2 - 20), name, font=f, fill=(226, 229, 238))
        if unit == 'necromancer': dr.text((20, head_h + row_h * r + row_h // 2 + 4), '(hero skins)', font=fs, fill=(170, 176, 190))
        put(*original(unit, atlas, meta), 0, r)
        for c, (st, _) in enumerate(DIRS):
            put(*new(d, unit, st), c + 1, r, caps[c])
    dr.text((20, H - 32), 'Sprites at 3x. Undead and the necromancer face right, the living face left, as in the game. '
            'Every sprite also has an emissive map (_e) for the glow pass.', font=fs, fill=(160, 166, 180))
    img.save(out + '_sheet.png'); print('saved', out + '_sheet.png', img.size)


def stage(d, out):
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA')
    crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260; strips = []
    place = [('necromancer', 132, 434), ('warrior', 176, 408), ('wraith', 200, 384), ('hulk', 214, 452),
             ('warrior', 190, 462), ('paladin', 262, 420), ('sister', 300, 394), ('recruit', 286, 456)]
    for st in ['orig'] + [s for s, _ in DIRS]:
        bg = bg0.copy(); bg.alpha_composite(crypt, (L - 140, 170))
        for unit, x, foot in sorted(place, key=lambda p: p[2]):
            im, cx, fy = original(unit, atlas, meta) if st == 'orig' else new(d, unit, st)
            k = depth_scale(foot)
            im2 = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
            bg.alpha_composite(im2, (int(round(L + x - cx * k)), int(round(foot - fy * k))))
        strips.append(bg.crop((L - 30, 170, L + 350, 480)))
    sw, sh = strips[0].width * 2, strips[0].height * 2
    cols = 2; rows = 4
    img = Image.new('RGB', (sw * cols + 12 * (cols - 1), (sh + 44) * rows), (20, 22, 28)); dr = ImageDraw.Draw(img)
    f = ImageFont.truetype(FONT, 22)
    labels = ['Original'] + [h for _, h in DIRS]
    for i, (s, lab) in enumerate(zip(strips, labels)):
        x = (i % cols) * (sw + 12); y = (i // cols) * (sh + 44)
        img.paste(s.convert('RGB').resize((sw, sh), Image.NEAREST), (x, y + 40))
        dr.text((x + 10, y + 10), lab, font=f, fill=(220, 224, 234))
    i = len(strips); x = (i % cols) * (sw + 12); y = (i // cols) * (sh + 44)
    fs = ImageFont.truetype(FONT, 18)
    for k, line in enumerate(['Each panel: the start view of the wide Frostgrave', 'with one direction in place of every unit,',
                              'at 2x, depth-scaled as the game does.', '', 'Pick a direction per unit or one for all;',
                              'directions can also be mixed into hero skins.']):
        dr.text((x + 20, y + 60 + k * 30), line, font=fs, fill=(190, 196, 210))
    img.save(out + '_stage.png'); print('saved', out + '_stage.png', img.size)


if __name__ == '__main__':
    d, out = sys.argv[1], sys.argv[2]
    sheet(d, out); stage(d, out)
