"""The Death Warrant heroes' world-map tokens, rev 1402. The owner rejected the first tokens (15x15, cut from the unit
sprite: "icons are too small to see the unit ... make icons bigger, render them smaller (up to developer to decide) and
come with more unique icons, not just reusing same sprite. icon should be based on each hero's concept").
So each token is its own drawing, 32x32 (the game may draw it at 16-32 px): the hero's head big enough to read, each
with the thing that says who they are behind it, in a disc of the hero's colour with the crimson warrant rim:
- knight: the armet and its crimson plume, the poleaxe's head rising behind
- inquisitor: the blank iron mask in the crimson hood, the red-hot sun of the branding iron blazing behind
- hunter: the battered hat over the scarf, two silver hand axes crossed behind
- duellist: the cavalier hat and its white feather, rapier and parrying dagger crossed behind
Drawn with the unit kit (scenes/living_designs_warrant.py) at k=2, facing left like the units.
usage: python tools/icons/warrant_tokens.py <out dir>"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import numpy as np
from PIL import Image
from scenes import living_designs_warrant as D
from scenes.living import *
from scenes.living import LPAL, LIGHT_L, STYLE
from pixel.drawn import Sprite
from tools.icons.warrant_cards import plate, frame_disc, IRON, CRIMSON

N = 32; K = 1.6; U = N / K                # 20 design units across


def sprite(): return Sprite(U, U, LPAL, light=LIGHT_L, k=K)


def shoulders(S, ramp, tone, trim=None, seed=0):
    S.poly([(2.0, 20.5), (3.2, 16.4), (6.6, 14.6), (13.6, 14.6), (17.0, 16.2), (18.4, 20.5)], ramp, tone, seed=seed, **CL2)
    if trim: S.stroke([(7.2, 14.8), (10.0, 17.0), (12.8, 14.8)], 0.9, trim, 3, **FL)


def knight():
    S = sprite(); c = (7.8, 11.0)
    D.poleaxe(S, (2.6, 21.0), (15.6, 2.6))
    shoulders(S, 'crimson', 3, seed=11); D.pauldron(S, (14.6, 16.2), 'steel', 3, s=1.0, seed=12)
    D.armet(S, c, 'steel', 3, seed=705); D.plume(S, (c[0] - 1.2, c[1] - 6.0), 'plume', 3, n=4, sweep=1.8, seed=706)
    return S


def inquisitor():
    S = sprite(); c = (7.8, 11.2)
    t = (15.4, 4.8)                                                       # the brand's sun, blazing behind the hood
    for k in range(8):
        a = k * math.pi / 4 + 0.2; S.stroke([(t[0] + math.cos(a) * 1.8, t[1] + math.sin(a) * 1.8), (t[0] + math.cos(a) * 3.4, t[1] + math.sin(a) * 3.4)], 0.8, 'glow_fire', 3 + k % 2, **FL)
    S.ellipse(t, 1.9, 1.9, 'glow_fire', 4, **GLOW((0, -1), (3, 5))); S.pix([t], 'glow_fire', 5)
    S.stroke([(t[0] - 1.0, t[1] + 1.6), (t[0] - 4.0, t[1] + 7.0)], 0.9, 'iron', 3, **FL)
    shoulders(S, 'crimson', 2, seed=21)
    x, y = c
    hood_up(S, c, 'crimson', 3, seed=734, peak=(-2.6, -6.0))
    S.poly([(x + 0.4, y - 2.6), (x + 4.2, y - 2.4), (x + 4.6, y + 1.0), (x + 3.6, y + 4.0), (x + 0.6, y + 3.6)], 'steel', 3, **MT)
    S.stroke([(x + 2.0, y - 0.8), (x + 4.4, y - 0.8)], 0.9, 'void', 1, **FL)
    return S


def hunter():
    S = sprite(); c = (8.0, 11.8)
    D.hand_axe(S, (4.0, 19.6), -1.0, L=12); D.hand_axe(S, (17.0, 19.0), -1.95, L=13)
    shoulders(S, 'leather', 2, seed=31); D.stakes(S, (6.4, 15.6), (13.4, 19.6), n=3)
    x, y = c; face(S, c, 'skin', 3, seed=744, mouth=False)
    S.poly([(x - 2.6, y + 0.8), (x + 4.8, y + 0.4), (x + 4.6, y + 4.4), (x + 2.0, y + 6.4), (x - 2.4, y + 6.0)], 'crimson', 2, seed=745, **FL)   # the scarf wrapped to the chin
    S.stroke([(x - 1.6, y + 3.0), (x + 4.2, y + 2.6)], 0.6, 'crimson', 1, **FL); S.stroke([(x - 1.0, y + 5.0), (x + 2.6, y + 4.8)], 0.6, 'crimson', 1, **FL)   # its folds
    kettle_hat(S, (x, y - 1.2), 'leather', 3, brim=6.0, seed=746)          # set a little higher than on the unit: the eye shows
    return S


def duellist():
    S = sprite(); c = (8.0, 11.8)
    D.rapier(S, (3.0, 19.4), -0.9, L=20); D.dagger(S, (16.2, 19.0), -2.3, L=9)
    shoulders(S, 'teal', 3, trim='gold', seed=41)
    S.poly([(7.2, 14.6), (12.8, 14.4), (10.2, 16.8)], 'white', 4, **FL)
    face(S, c, 'skin', 3, seed=763, age=0.0); hair_cap(S, c, 'hair', 2, seed=764, long=3.0); D.cavalier(S, c, seed=765)
    return S


HEROES = dict(knight=(knight, (112, 22, 34)), inquisitor=(inquisitor, (96, 18, 28)), hunter=(hunter, (92, 60, 34)), duellist=(duellist, (26, 92, 74)))


def make(out):
    os.makedirs(out, exist_ok=True)
    for name, (fn, col) in HEROES.items():
        img, em = render(fn()); o = (img.width - N) // 2                  # (the render keeps a 1 px margin)
        img, em = img.crop((o, o, o + N, o + N)), em.crop((o, o, o + N, o + N))
        t = Image.fromarray(plate(N, N, col, round_=True))
        yy, xx = np.mgrid[0:N, 0:N]; c = (N - 1) / 2; inside = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) <= N / 2 - 2.2
        b = np.array(img); b[..., 3] = np.where(inside, b[..., 3], 0); t.alpha_composite(Image.fromarray(b))
        t = Image.fromarray(frame_disc(np.array(t)))
        e = np.array(em.convert('RGB')); e[~inside] = 0
        t.save(f'{out}/warrant_token_{name}.png'); Image.fromarray(e).save(f'{out}/warrant_token_{name}_e.png')
        t.resize((N * 8, N * 8), Image.NEAREST).save(f'{out}/warrant_token_{name}_x8.png')
        print('saved', name)


if __name__ == '__main__':
    make(sys.argv[1])
