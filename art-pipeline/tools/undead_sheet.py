"""Picking sheets for the undead unit designs: one row per unit with the original (frame 0 of the game atlas) and
designs A, B and C at 4x, feet on one line, plus a stage view of each letter's set on the Frostgrave lane at 2x.
usage: python tools/undead_sheet.py <design dir> <out prefix> <family title> unit [unit ...]"""
import sys, os, json, textwrap
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from tools.unit_sheet import original, depth_scale, FONT, FONTB

BG = (6, 52, 74)
ATLAS = '/home/claude/src015/necro/game/public/assets/atlas'
NAMES = dict(thrall='Skeleton thrall', warrior='Skeleton warrior', archer='Bone archer', spearman='Skeleton spearman',
             boneguard='Boneguard', ghoul='Ghoul', rotting='Rotting corpse', bileghoul='Bile ghoul', hulk='Corpse hulk',
             wisp='Wisp', wraith='Wraith', acolyte='Acolyte', gravepriest='Grave priest')
CAP = dict(
    thrall=[('Scrapper', 'rusted cleaver, plum rag and scarf'),
            ('Shrouded', 'burial shroud, femur raised as a club'),
            ('Gravedigger', 'shovel, broken manacle and chain, head rag')],
    warrior=[('Legionnaire', 'kettle helm, plum skull shield, sword cocked back'),
             ('Fallen knight', 'great helm with soul fire, two-handed longsword, cape'),
             ('Reaver', 'horned helm, fur mantle, axe raised, buckler')],
    archer=[('Longbowman', 'hood, full draw, soul-fire arrowhead, quiver'),
            ('Crossbowman', 'kettle helm, studded brigandine, heavy crossbow'),
            ('Spine bow', 'bow of vertebrae and sinew, burning bone arrow')],
    spearman=[('Pikeman', 'braced low, nasal helm, shield slung on the back'),
              ('Halberdier', 'crested helm, halberd high, crimson pennant'),
              ('Bone lancer', 'mid-lunge, femur spear with a jawbone blade')],
    boneguard=[('Shield wall', 'tower shield with plum skull, great helm, mace'),
               ('Coffin bearer', 'coffin-lid shield with a soul rune, flail'),
               ('Ossuary guard', 'shield of lashed bones and a skull, cleaver')],
    ghoul=[('Grave hound', 'lean and low, spine showing, jaw hanging open'),
           ('Crawler', 'arched back, wet hair, ribs and soul light showing'),
           ('Leashed hunter', 'pouncing, iron collar and broken chain, bone spurs')],
    rotting=[('Shambler', 'arms out, torn peasant shirt, split belly'),
             ('Hanged man', 'violet skin, noose and cut rope, waistcoat'),
             ('Fallen soldier', 'gambeson, spear through the chest, arrows, dragged sword')],
    bileghoul=[('Bloated', 'belly swollen into a glowing bile sac, pustules'),
               ('Spitter', 'reared up, throat sac, bile pouring into a puddle'),
               ('Bile bearer', 'a cracked jar of bile fused to its back, green fumes')],
    hulk=[('Butcher', 'stitched from many bodies, trousers, cleaver'),
          ('Abomination', 'sewn gut, meat-hook hand, chains, a third arm'),
          ('Tombstone brute', 'beast-skull helm, bone armour, a huge gravestone as a shield')],
    wisp=[('Soul flame', 'a teardrop of cyan fire with a calm little face'),
          ('Skull lantern', 'a small skull wreathed in streaming soul fire'),
          ('Lost soul', 'a tiny hooded ghost cupping a soul spark')],
    wraith=[('Reaper', 'tattered hood fading to ghost light, scythe held in front'),
            ('Banshee', 'mid-wail, one heavy lock of hair, gown torn into wisps'),
            ('Lantern bearer', 'stooped and chained, hooked staff with a soul lantern')],
    acolyte=[('Novice', 'plum hooded robe, grimoire, soul flame in the palm'),
             ('Censer bearer', 'skeletal novice swinging a censer of soul smoke'),
             ('Masked cultist', 'bone mask, ritual knife at the side, blood bowl')],
    gravepriest=[('High priest', 'black mitre with a soul gem, silver stole, lantern crook'),
                 ('Bone bishop', 'finger-bone crown, skull rosary, floating lit tome'),
                 ('Bell keeper', 'wide hat over a hood, funeral bell staff, shovel')],
)


def load_atlas():
    return Image.open(ATLAS + '.png').convert('RGBA'), json.load(open(ATLAS + '.json'))


def design(d, unit, letter):
    """a design sprite with its centre x and foot line (lowest opaque row)"""
    im = Image.open(f'{d}/{unit}_{letter}.png').convert('RGBA'); bb = im.getbbox()
    return im.crop(bb), (bb[2] - bb[0]) / 2, bb[3] - bb[1] - 1


def sheet(d, out, title, units, K=4, base=None):
    pick = base
    atlas, meta = load_atlas()
    f = ImageFont.truetype(FONTB, 17); fs = ImageFont.truetype(FONT, 13); fb = ImageFont.truetype(FONTB, 22); fu = ImageFont.truetype(FONTB, 19)
    rows = []
    for u in units:
        o = original(u, atlas, meta); ob = o[0].getbbox()
        cells = [(o[0].crop(ob), o[1] - ob[0], o[2] - ob[1], 'Original', 'in game now')]
        for i, L in enumerate('ABC'):
            im, cx, foot = design(d, u, L); t, s = CAP.get(u, [('', '')] * 3)[i]
            cells.append((im, cx, foot, f'{L}  {t}' + ('  (base)' if pick == L else ''), s))
        rows.append((u, cells))
    cw = max(max(c[0].width for c in cells) for _, cells in rows) * K + 40; cw = max(cw, 250)
    rh = [max(c[0].height for c in cells) * K + 106 for _, cells in rows]
    W = 20 + cw * 4 + 10; H = 64 + sum(rh) + 34 * len(rows) + 10
    img = Image.new('RGB', (W, H), (18, 22, 30)); dr = ImageDraw.Draw(img)
    dr.text((20, 16), title, font=fb, fill=(232, 234, 242))
    y = 60
    for (u, cells), h in zip(rows, rh):
        dr.text((20, y + 4), NAMES.get(u, u), font=fu, fill=(236, 214, 160)); y += 32
        for i, (im, cx, foot, t, s) in enumerate(cells):
            x0 = 14 + i * cw
            dr.rectangle([x0 + 6, y, x0 + cw - 6, y + h - 78], fill=BG if i else (30, 40, 52),
                         outline=(214, 180, 96) if pick and i == 1 + 'ABC'.index(pick) else None, width=3)
            base = y + h - 94
            big = im.resize((im.width * K, im.height * K), Image.NEAREST)
            img.paste(big, (int(x0 + cw / 2 - cx * K), int(base - foot * K)), big)
            dr.text((x0 + 10, y + h - 72), t, font=f, fill=(222, 226, 236))
            for j, line in enumerate(textwrap.wrap(s, 32)[:2]):
                dr.text((x0 + 10, y + h - 49 + j * 17), line, font=fs, fill=(160, 168, 184))
        y += h
    img.save(out + '_sheet.png'); print('saved', out + '_sheet.png', img.size)


def stage(d, out, units, necro='/mnt/project-files/art-pipeline-3d/necro-3/sprites/N2_hollow_hood.png'):
    """each letter's set standing on the Frostgrave lane beside the necromancer, at in-game scale, shown at 2x"""
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA')
    crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas, meta = load_atlas(); L = 260
    nim = Image.open(necro).convert('RGBA'); nb = nim.getbbox(); nim = nim.crop(nb)
    necro_s = (nim.resize((round(nim.width * 0.78), round(nim.height * 0.78)), Image.NEAREST), None)
    n = len(units); xs = [176 + i * (150 / max(n - 1, 1)) for i in range(n)]; feet = [418 + (i % 2) * 24 for i in range(n)]
    panels = []
    for L_ in ('orig', 'A', 'B', 'C'):
        bg = bg0.copy(); bg.alpha_composite(crypt, (L - 140, 170))
        items = [('necro', 136, 440)] + list(zip(units, xs, feet))
        for unit, x, foot in sorted(items, key=lambda p: p[2]):
            if unit == 'necro':
                im = necro_s[0]; cx, fy = im.width / 2, im.height - 1; k = 1.0
            elif L_ == 'orig':
                im, cx, fy = original(unit, atlas, meta); k = depth_scale(foot)
            else:
                im, cx, fy = design(d, unit, L_); k = depth_scale(foot)
            im2 = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
            bg.alpha_composite(im2, (int(round(L + x - cx * k)), int(round(foot - fy * k))))
        panels.append((bg.crop((L + 90, 330, L + 370, 470)), 'Original units' if L_ == 'orig' else f'All {L_} designs'))
    sw, sh = panels[0][0].width * 2, panels[0][0].height * 2
    img = Image.new('RGB', (sw * 2 + 12, (sh + 40) * 2), (20, 22, 28)); dr = ImageDraw.Draw(img); f = ImageFont.truetype(FONT, 20)
    for i, (p, t) in enumerate(panels):
        x = (i % 2) * (sw + 12); y = (i // 2) * (sh + 40)
        img.paste(p.convert('RGB').resize((sw, sh), Image.NEAREST), (x, y + 36)); dr.text((x + 10, y + 8), t, font=f, fill=(220, 224, 234))
    img.save(out + '_stage.png'); print('saved', out + '_stage.png', img.size)


if __name__ == '__main__':
    base = None
    if '--base' in sys.argv: k = sys.argv.index('--base'); base = sys.argv[k + 1]; del sys.argv[k:k + 2]
    d, out, title = sys.argv[1:4]; units = sys.argv[4:]
    sheet(d, out, title, units, base=base); stage(d, out, units)
