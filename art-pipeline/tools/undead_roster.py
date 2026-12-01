"""One roster sheet of every undead unit: the base (A) and both variants (B, C), all at the same scale with their
feet on one line, grouped by family (skeletons, flesh, spirits and casters).
usage: python tools/undead_roster.py <sprite dir> <out.png> [scale]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from tools.unit_sheet import FONT, FONTB
from tools.undead_sheet import NAMES, CAP

FAM = [('Skeletons', ['thrall', 'warrior', 'archer', 'spearman', 'boneguard']),
       ('Flesh', ['ghoul', 'rotting', 'bileghoul', 'hulk']),
       ('Spirits and casters', ['wisp', 'wraith', 'acolyte', 'gravepriest'])]
BG, CELL, CELL_A, GOLD = (16, 20, 28), (8, 46, 66), (10, 58, 80), (226, 184, 92)


def main(d, out, K=3):
    spr = {}
    for _, units in FAM:
        for u in units:
            for L in 'ABC':
                im = Image.open(f'{d}/{u}_{L}.png').convert('RGBA'); spr[u, L] = im.crop(im.getbbox())
    fT = ImageFont.truetype(FONTB, 30); fF = ImageFont.truetype(FONTB, 22); fU = ImageFont.truetype(FONTB, 17)
    fN = ImageFont.truetype(FONTB, 14); fs = ImageFont.truetype(FONT, 12)
    cw = max(im.width for im in spr.values()) * K + 16                          # one cell width for every sprite
    pad, lab, gap = 12, 44, 16
    def row_h(u): return max(spr[u, L].height for L in 'ABC') * K + 16
    col_w = 3 * cw + 2 * 8
    fam_h = [sum(26 + row_h(u) + lab + gap for u in units) for _, units in FAM]
    W = 3 * col_w + 4 * 30; H = 130 + max(fam_h) + 70
    img = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(img)
    dr.text((30, 22), 'The undead legion: 13 units, base and two variants each', font=fT, fill=(236, 238, 244))
    dr.text((30, 62), f'All at {K}x, the same scale, feet on one line, so sizes compare. A (gold frame) is the base unit; '
                      'B and C are the upgrade variants for the future upgrade path or talent tree. All face right.',
            font=ImageFont.truetype(FONT, 15), fill=(168, 176, 192))
    for c, (fam, units) in enumerate(FAM):
        x0 = 30 + c * (col_w + 30); y = 104
        dr.text((x0, y), fam, font=fF, fill=GOLD); y += 36
        for u in units:
            dr.text((x0, y), NAMES[u], font=fU, fill=(226, 230, 238)); y += 26
            rh = row_h(u)
            for j, L in enumerate('ABC'):
                x = x0 + j * (cw + 8); im = spr[u, L]
                dr.rectangle([x, y, x + cw - 1, y + rh - 1], fill=CELL_A if L == 'A' else CELL)
                big = im.resize((im.width * K, im.height * K), Image.NEAREST)
                img.paste(big, (x + (cw - big.width) // 2, y + rh - 8 - big.height), big)
                if L == 'A': dr.rectangle([x, y, x + cw - 1, y + rh - 1], outline=GOLD, width=3)
                name, _ = CAP[u][j]
                dr.text((x + 2, y + rh + 5), f'{L}  {name}' + ('  (base)' if L == 'A' else ''), font=fN,
                        fill=GOLD if L == 'A' else (214, 220, 230))
            y += rh + lab + gap - 26 + 26
    img.save(out); print('saved', out, img.size)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], int(sys.argv[3]) if len(sys.argv) > 3 else 3)
