"""The crypt grounds as the game shows them: the Frostgrave backdrop, the crypt's shadow and ground glow, the crypt,
the props at the game's own positions (game/src/render/scene.ts, the wide-backdrop branch), the necromancer on his
circle and a few of the legion for scale; the emissive parts glow softly as the game's light layer does.

Used to show the owner props in place (review 20261206-1300: "I have to see them in game"). Not a game build: a
composite from the same files and positions.
usage: python tools/crypt_grounds_scene.py <assets dir> <props dir> <out dir>"""
import sys, os, json
import numpy as np
from PIL import Image, ImageFilter, ImageDraw

BG_L = 260                     # game/src/render/assets.ts BG_MARGIN: world x 0 is backdrop x 260
VIEW = (-262, 236, 258, 480)   # the part of the world shown (the crypt end of the field)
K = 2


def sprite_frame(units, name, row=0, i=0):
    m = json.load(open(f'{units}/{name}_anim.json')); sh = Image.open(f'{units}/{name}_anim.png').convert('RGBA')
    e = Image.open(f'{units}/{name}_anim_e.png').convert('RGB')
    box = (i * m['w'], row * m['h'], (i + 1) * m['w'], (row + 1) * m['h'])
    return sh.crop(box), e.crop(box), m['cx'], m['foot']


class Scene:
    def __init__(self, A, P):
        self.A, self.P = A, P
        self.img = Image.open(f'{A}/bg_frost.png').convert('RGBA')
        self.em = Image.open(f'{A}/bg_frost_e.png').convert('RGB')
        sh = Image.open(f'{A}/bg_frost_cshadow.png').convert('RGBA'); self.img.alpha_composite(sh)
        G = np.array(Image.open(f'{A}/bg_frost_cglow.png').convert('RGBA'), np.float32); gl = G[..., :3] * G[..., 3:] / 255
        a = np.array(self.img, np.float32); a[..., :3] = 255 - (255 - a[..., :3]) * (255 - gl) / 255      # screen, by its alpha
        self.img = Image.fromarray(a.astype(np.uint8))
        self.glow = Image.new('RGB', self.img.size, (0, 0, 0))

    def put(self, im, em, x, y):
        """im at world (x, y) = its top left"""
        X, Y = int(round(x + BG_L)), int(round(y))
        self.img.alpha_composite(im, (X, Y))
        if em is not None:
            g = Image.new('RGB', self.img.size, (0, 0, 0)); g.paste(em.convert('RGB'), (X, Y), im.split()[3])
            self.glow = Image.fromarray(np.maximum(np.array(self.glow), np.array(g)))

    def prop(self, key, x, base):
        im = Image.open(f'{self.P}/{key}.png').convert('RGBA'); em = Image.open(f'{self.P}/{key}_e.png').convert('RGB')
        self.put(im, em, x - im.width / 2, base - im.height); return (x - im.width / 2, base - im.height, im.width, im.height)

    def unit(self, name, x, foot, row=0, i=0, flip=False):
        im, em, cx, ft = sprite_frame(f'{self.A}/units', name, row, i)
        if flip: im, em, cx = im.transpose(Image.FLIP_LEFT_RIGHT), em.transpose(Image.FLIP_LEFT_RIGHT), im.width - 1 - cx
        self.put(im, em, x - cx, foot - ft)

    def crypt(self):
        m = json.load(open(f'{self.A}/crypt.json'))
        self.put(Image.open(f'{self.A}/crypt.png').convert('RGBA'), Image.open(f'{self.A}/crypt_e.png').convert('RGB'), m['x'], m['top'])

    def final(self, mark=None):
        """the frame: the light layer added (the emissive glows, blurred, added), cropped to the view, scaled K;
        mark: (x, y, w, h) world box outlined so the owner finds the prop"""
        g = np.array(self.glow, np.float32)
        b = np.array(self.glow.filter(ImageFilter.GaussianBlur(6)), np.float32) * 1.6 + np.array(self.glow.filter(ImageFilter.GaussianBlur(2)), np.float32) * 0.5
        a = np.array(self.img, np.float32); a[..., :3] = np.minimum(255, a[..., :3] + b * 0.55 + g * 0.15)
        im = Image.fromarray(a.astype(np.uint8)).convert('RGB')
        x0, y0, x1, y1 = VIEW; im = im.crop((x0 + BG_L, y0, x1 + BG_L, y1)).resize(((x1 - x0) * K, (y1 - y0) * K), Image.NEAREST)
        if mark:
            x, y, w, h = mark; d = ImageDraw.Draw(im); X, Y = (x - x0) * K, (y - y0) * K
            d.rectangle([X - 4, Y - 4, X + w * K + 4, Y + h * K + 4], outline=(255, 214, 60), width=2)
        return im


# the grounds as scene.ts lays them out on a wide backdrop (big): [key, world x, base y]
FRONT = dict(brazier=[('brazier', 26, 474), ('brazier', 88, 474)], banner=[('banner', 132, 452)], palisade=[('palisade', -126, 478)],
             bones=[('bones', -84, 476), ('bones', -104, 472), ('bones', -64, 479)], well=[('well', -34, 477)],
             stone0=[('stone0', 76, 450)], stone1=[('stone1', 132, 452), ('stone1', 120, 438)], stone2=[('stone2', 90, 438)])
BACK = dict(chapel=[('chapel', -214, 416)], reliq=[('reliq', -176, 424)], throne=[('throne', -238, 432)],
            graves=[('grave%d' % (i % 3), -250 + (i % 4) * 26 + (13 if i >= 4 else 0), 446 + (20 if i >= 4 else 0) + (i % 2) * 3) for i in range(8)])
GRAVES_WITH_MAUSOLEUM = 4   # the mausoleum's proposed spot is where the second row of graves would be
CROWN = (-10, 251)
# the new buildings have no place in the game yet: proposed spots on the hill west of the crypt
NEW = dict(plaguelab=('plaguelab', -150, 420), mausoleum=('mausoleum', -200, 474), catadoor=('catadoor', -92, 462), catadoor_open=('catadoor_open', -92, 462))


def build(A, P, show, mark=None, chapel='chapel', door='catadoor', sub=None):
    """show: the set of prop groups on; mark: the group outlined. Returns the frame"""
    S = Scene(A, P); boxes = {}; sub = sub or {}
    base_prop = S.prop; S.prop = lambda k, x, y: base_prop(sub.get(k, k), x, y)     # an upgrade stage in its building's place
    for g, lst in BACK.items():
        if g in show:
            if g == 'graves' and 'mausoleum' in show: lst = lst[:GRAVES_WITH_MAUSOLEUM]
            for k, x, y in lst: boxes.setdefault(g, S.prop(chapel if k == 'chapel' else k, x, y))
    if 'plaguelab' in show: k, x, y = NEW['plaguelab']; boxes['plaguelab'] = S.prop(k, x, y)
    S.crypt()
    if 'mausoleum' in show: k, x, y = NEW['mausoleum']; boxes['mausoleum'] = S.prop(k, x, y)
    if 'skullcrown' in show: boxes['skullcrown'] = S.prop('skullcrown', *CROWN)
    if 'catadoor' in show: k, x, y = NEW[door]; boxes['catadoor'] = S.prop(k, x, y)
    S.put(Image.open(f'{P}/circle.png').convert('RGBA'), Image.open(f'{P}/circle_e.png').convert('RGB'), 104 - 28, 452 - 8)
    for g, lst in FRONT.items():
        if g in show:
            for k, x, y in lst: b = S.prop(k, x, y); boxes.setdefault(g, b)
    if 'mound' in show: boxes['mound'] = S.prop('mound', 200, 452)
    if 'wseg' in show:
        for i, x in enumerate((176, 186, 196)): b = S.prop('wseg%d' % i, x, 440 + i * 8); boxes.setdefault('wseg', b)
    if 'corpse' in show: boxes['corpse'] = S.prop('corpse', 236, 446)
    S.unit('necromancer', 104, 454) if os.path.exists(f'{A}/units/necromancer_anim.json') else None
    if os.path.exists(f'{A}/necromancer_anim.json'):
        im, em, cx, ft = sprite_frame(A, 'necromancer'); S.put(im, em, 104 - cx, 454 - ft)
    for name, x, y in (('legionnaire', 160, 420), ('grave_hound', 150, 456)):
        if os.path.exists(f'{A}/units/{name}_anim.json'): S.unit(name, x, y)
    return S.final(boxes.get(mark) if mark else None), boxes


if __name__ == '__main__':
    A, P, out = sys.argv[1:4]; os.makedirs(out, exist_ok=True)
    allg = set(FRONT) | set(BACK) | {'skullcrown', 'plaguelab', 'mausoleum', 'catadoor', 'mound', 'wseg', 'corpse'}
    im, _ = build(A, P, allg); im.save(f'{out}/grounds_all.png')
    im, _ = build(A, P, set()); im.save(f'{out}/grounds_none.png')
    print('ok')
