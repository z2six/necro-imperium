"""Side-by-side of the two option-5 crypt versions in the game frame: backdrop + portal frame + crypt sprite + units.
Writes <out>_flat.png (no post, 2x) and <out>_ingame.png (the game's post emulated: bloom, fog band, grade, vignette).
Usage: crypt_option5_sheet.py <out prefix> <label>|<bg.png>|<sprite dir> ..."""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from tools.ingame import load_atlas, post
from tools.crypt_in_scene_sheet import put

BOX_X, BOX_TOP = -64, 170          # where the sprite box sits in the 520x480 backdrop
DOOR = (53.9, 416.9); STEP = (118.1, 428.3)   # option 5: door foot and step front, px
VIEW = 270


def layer(bg_path, sdir, frame=0):
    bg = Image.open(bg_path).convert('RGBA'); em = Image.open(bg_path.replace('.png', '_e.png')).convert('RGBA')
    sp = Image.open(f'{sdir}/crypt.png').convert('RGBA'); se = Image.open(f'{sdir}/crypt_e.png').convert('RGB')
    pj = json.load(open(f'{sdir}/portal.json')); pw, ph = pj['w'], pj['h']
    pf = Image.open(f'{sdir}/portal.png').convert('RGBA').crop((frame * pw, 0, frame * pw + pw, ph))
    pe = Image.open(f'{sdir}/portal_e.png').convert('RGB').crop((frame * pw, 0, frame * pw + pw, ph))
    ox, oy = BOX_X + pj['x'], BOX_TOP + pj['y']
    bg.alpha_composite(pf, (ox, oy)) if ox >= 0 else bg.alpha_composite(pf.crop((-ox, 0, pw, ph)), (0, oy))
    em.paste(pe, (ox, oy), pf)
    c = sp.crop((-BOX_X, 0, sp.width, sp.height)); bg.alpha_composite(c, (0, BOX_TOP))
    se_rgba = se.convert('RGBA'); se_rgba.putalpha(sp.getchannel('A'))
    em.paste(Image.new('RGB', c.size, 0), (0, BOX_TOP), c.getchannel('A'))
    em.alpha_composite(se_rgba.crop((-BOX_X, 0, sp.width, sp.height)), (0, BOX_TOP))
    atlas, meta = load_atlas()
    dx, db = DOOR; sx, sr = STEP
    units = [('thrall', dx + 4, db), ('necromancer', sx + 14, sr + 6), ('boneguard', sx + 62, sr - 18),
             ('archer', sx + 50, sr + 22), ('warrior', sx + 86, sr + 6), ('thrall', sx + 104, sr + 34), ('boneguard', sx + 120, sr - 30)]
    for nm, x, f in sorted(units, key=lambda u: u[2]): put(bg, atlas, meta, nm, x, f)
    return bg.convert('RGB'), em.convert('RGB')


def ingame(col, em, k=2):
    vw, vh = VIEW, 600; camY = 480 - vh
    a = np.asarray(col, np.float32)[:, :vw] / 255; e = np.asarray(em, np.float32)[:, :vw] / 255
    c = np.zeros((vh, vw, 3)); ee = np.zeros((vh, vw, 3)); by = -camY
    c[by:] = a; ee[by:] = e
    top = a[:4].reshape(-1, 3).mean(0); g = np.linspace(0, 1, by + 1)[:, None]
    c[:by + 1] = (top * 0.7 * (1 - g) + top * g)[:, None, :]
    out = post(c, ee, camY)
    return Image.fromarray((out * 255 + .5).astype(np.uint8)).resize((vw * k, vh * k), Image.NEAREST)


if __name__ == '__main__':
    out = sys.argv[1]; items = [a.split('|') for a in sys.argv[2:]]
    F = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
    for kind in ('flat', 'ingame'):
        tiles = []
        for label, bgp, sdir in items:
            col, em = layer(bgp, sdir)
            t = col.crop((0, 0, VIEW, 480)).resize((VIEW * 2, 960), Image.NEAREST) if kind == 'flat' else ingame(col, em)
            tiles.append((label, t))
        pad, th = 16, 40; W = tiles[0][1].width; H = tiles[0][1].height
        sheet = Image.new('RGB', (pad + len(tiles) * (W + pad), pad + th + H + pad), (26, 27, 34)); d = ImageDraw.Draw(sheet)
        for i, (label, t) in enumerate(tiles):
            x = pad + i * (W + pad); d.text((x, pad), label, fill=(235, 235, 245), font=F); sheet.paste(t, (x, pad + th))
        sheet.save(f'{out}_{kind}.png'); print('saved', f'{out}_{kind}.png', sheet.size)
