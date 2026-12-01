"""Contact sheet for tools/crypt_in_scene.py: each variant at game size (the left 270 px of the 520x480 backdrop),
with the necromancer at the foot of the steps, a skeleton in the doorway and a few units on the lane, all scaled for
depth like the game (90% at the back of the lane, 108% at the front). Shown at 2x.
Usage: crypt_in_scene_sheet.py <dir> <out.png> <name:label> ..."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image, ImageDraw, ImageFont
from tools.ingame import load_atlas, sprite

VIEW = 270; K = 2


def depth_scale(row):
    return 0.90 + 0.18 * min(1.0, max(0.0, (row - 366) / (460 - 366)))


def put(im, atlas, meta, name, x, foot, flip=False):
    sp, m = sprite(atlas, meta, name); k = depth_scale(foot)
    sp = sp.resize((round(sp.width * k), round(sp.height * k)), Image.NEAREST)
    if flip: sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    cx = (m['w'] - m['cx'] if flip else m['cx']) * k
    im.alpha_composite(sp, (int(round(x - cx)), int(round(foot - m['foot'] * k))))
    return round(m['foot'] * k)


def tile(d, name):
    info = json.load(open(f'{d}/{name}.json'))
    im = Image.open(f'{d}/{name}.png').convert('RGBA')
    S = im.height // 480
    im = im.reduce(S).crop((0, 0, VIEW, 480))
    atlas, meta = load_atlas()
    dx, dtop, _, dbot = info['door']; sx, srow = info['step_front']
    units = [('thrall', dx + 4, dbot), ('necromancer', sx + 14, srow + 6),
             ('boneguard', sx + 62, srow - 18), ('archer', sx + 50, srow + 22), ('warrior', sx + 86, srow + 6),
             ('thrall', sx + 104, srow + 34), ('boneguard', sx + 120, srow - 30)]
    hn = 0
    for nm, x, f in sorted(units, key=lambda u: u[2]):
        h = put(im, atlas, meta, nm, x, f)
        if nm == 'necromancer': hn = h
    return im.convert('RGB'), info, hn


if __name__ == '__main__':
    d, out = sys.argv[1], sys.argv[2]
    items = [a.split(':', 1) for a in sys.argv[3:]]
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 18)
    cols = 3; rows = (len(items) + cols - 1) // cols; pad = 16; th = 64; W = VIEW * K; H = 480 * K
    sheet = Image.new('RGB', (pad + cols * (W + pad), pad + rows * (H + th + pad)), (26, 27, 34)); dr = ImageDraw.Draw(sheet)
    for i, (name, label) in enumerate(items):
        im, info, hn = tile(d, name)
        x = pad + (i % cols) * (W + pad); y = pad + (i // cols) * (H + th + pad)
        door = info['door'][3] - info['door'][1]
        dr.text((x, y), label, fill=(235, 235, 245), font=F)
        dr.text((x, y + 30), f"size {info['size']}  ·  door {door:.0f} px tall  ·  main guy {hn} px", fill=(165, 170, 185), font=f)
        sheet.paste(im.resize((W, H), Image.NEAREST), (x, y + th))
    sheet.save(out); print('saved', out, sheet.size)
