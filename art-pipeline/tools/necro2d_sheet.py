"""Sheet for the drawn necromancers: the original next to each new version at 3x, and each one standing in the
Frostgrave start view among the original units (2x).
usage: python tools/necro2d_sheet.py <dir> <out prefix>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tools.unit_sheet import original, depth_scale, FONT, FONTB

ITEMS = [('A_original_plus', 'A  Original, grown up', 'same design, 7 heads tall, cleaner shapes'),
         ('B_soulbinder', 'B  Duelyst-like hero', 'angular, sel-out line, jade rim light'),
         ('B2_soulbinder_x1.5', 'B2  same, Duelyst scale', 'B drawn at 1.5x the resolution'),
         ('C_ink_walker', 'C  Ink, but a person', 'striding, hands and legs, skull mask'),
         ('D_16bit', 'D  16-bit classic', 'black outline, 4.5 heads, grimoire'),
         ('E_pale_bishop', 'E  Gothic, drawn', 'hard light, no outline, crimson and gold'),
         ('F_plague_doctor', 'F  Limited palette', 'dithered shading, plague doctor'),
         ('G_woodcut_hermit', 'G  Woodcut print', 'parchment and ink, hatched shadows'),
         ('H_bone_knight', 'H  Original world, armoured', "A's palette, bone armour")]


def load(d, n):
    im = Image.open(f'{d}/{n}.png').convert('RGBA'); a = np.array(im)[..., 3] > 0
    ys, xs = np.nonzero(a); foot = ys.max()
    low = xs[ys >= foot - 5]; cx = int(round((low.min() + low.max()) / 2))
    return im, cx, foot


def sheet(d, out, K=3):
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    tiles = [(original('necromancer', atlas, meta), 'Original (in game)', 'for comparison')] + \
            [(load(d, n), t, c) for n, t, c in ITEMS]
    f = ImageFont.truetype(FONTB, 17); fs = ImageFont.truetype(FONT, 13); fb = ImageFont.truetype(FONTB, 22)
    cols = 5; cw = 330; rh = 440
    W = cw * cols + 20; H = 70 + rh * 2 + 30
    img = Image.new('RGB', (W, H)); dr = ImageDraw.Draw(img)
    for y in range(H):
        t = y / H; dr.line([(0, y), (W, y)], fill=(int(22 + 8 * t), int(26 + 8 * t), int(38 + 10 * t)))
    dr.text((20, 16), 'Necromancer, drawn in 2D: no 3D render anywhere in these', font=fb, fill=(232, 234, 242))
    for i, ((im, cx, foot), t, c) in enumerate(tiles):
        r, col = divmod(i, cols); x0 = 10 + col * cw; base = 70 + r * rh + rh - 70
        bb = im.getbbox(); im2 = im.crop(bb); cx -= bb[0]; foot -= bb[1]
        im2 = im2.resize((im2.width * K, im2.height * K), Image.NEAREST)
        dr.rectangle([x0 + 10, base, x0 + cw - 10, base + 5], fill=(46, 52, 66))
        img.paste(im2, (int(x0 + cw // 2 - cx * K), int(base - foot * K)), im2)
        dr.text((x0 + 14, base + 14), t, font=f, fill=(222, 226, 236)); dr.text((x0 + 14, base + 36), c, font=fs, fill=(160, 168, 184))
    img.save(out + '_sheet.png'); print('saved', out + '_sheet.png', img.size)


def stage(d, out):
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA')
    crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260
    place = [('necromancer', 150, 440), ('warrior', 196, 412), ('wraith', 222, 392), ('hulk', 236, 456), ('paladin', 300, 424), ('sister', 330, 400)]
    panels = []
    for n, t, _ in [('orig', 'Original', '')] + ITEMS:
        bg = bg0.copy(); bg.alpha_composite(crypt, (L - 140, 170))
        for unit, x, foot in sorted(place, key=lambda p: p[2]):
            if unit == 'necromancer' and n != 'orig': im, cx, fy = load(d, n)
            else: im, cx, fy = original(unit, atlas, meta)
            k = depth_scale(foot); im2 = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
            bg.alpha_composite(im2, (int(round(L + x - cx * k)), int(round(foot - fy * k))))
        panels.append((bg.crop((L + 60, 300, L + 360, 476)), t))
    sw, sh = panels[0][0].width * 2, panels[0][0].height * 2; cols = 2
    rows = (len(panels) + cols - 1) // cols
    img = Image.new('RGB', (sw * cols + 12, (sh + 40) * rows), (20, 22, 28)); dr = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 20)
    for i, (p, t) in enumerate(panels):
        x = (i % cols) * (sw + 12); y = (i // cols) * (sh + 40)
        img.paste(p.convert('RGB').resize((sw, sh), Image.NEAREST), (x, y + 36)); dr.text((x + 10, y + 8), t, font=f, fill=(220, 224, 234))
    img.save(out + '_stage.png'); print('saved', out + '_stage.png', img.size)


if __name__ == '__main__':
    sheet(sys.argv[1], sys.argv[2]); stage(sys.argv[1], sys.argv[2])
