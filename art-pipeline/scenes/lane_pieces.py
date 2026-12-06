"""The lane's battle pieces, drawn as unit-style pixel art (owner, 6 December: spells and what units create in battle
are never 3D): the Bone Wall's segments, a raised unit's grave mound, and the generic corpse (crypt grounds, review 20261206-1337: "make the corpse in proper unit-style pixel art via our
usual pipeline"). A fallen living foe drawn with the sprite kit (scenes/living.py) at the units' scale, lying where it
fell: face-down, head towards the crypt. Drawn facing right under the living's mirrored light, flipped on render, so
the head ends up on the left like a foe that died walking left.
usage: python scenes/lane_pieces.py <out dir> [corpse_a corpse_b wseg0 wseg1 wseg2 mound]"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import preview
from scenes.living import *
from scenes.living import LPAL
import scenes.undead as UD
from pixel.drawn import Sprite

LPAL['soil'] = ('#0e0b0a', '#211a16', '#352a22', '#4c3d30', '#655342')   # cold dark loam, grave earth

W, H, G = 58, 20, 17          # sprite size; G = the ground row the body rests on (design units)


def blood_pool(S, c, rx, ry, seed=0):
    """old blood soaked into the ground: dark, flat, two tones, ragged edge"""
    S.ellipse(c, rx, ry, 'blood', 1, **dict(FL, jag=0.25), seed=seed)
    S.ellipse((c[0] + rx * 0.15, c[1] - ry * 0.1), rx * 0.55, ry * 0.55, 'blood', 0, **dict(FL, jag=0.2), seed=seed + 1)


def lying_leg(S, hip, kn, an, r, tone, boots='leather', toe=-1):
    """a leg lying on the ground; the boot's sole turned up (toe: -1 = toes dug into the ground)"""
    S.stroke([hip, kn, an], [3.8, 3.2, 2.8], r, tone, **CLH)
    x, y = an
    S.poly([(x + 1.2, y - 1.6), (x - 1.8, y - 1.8), (x - 3.6, y - 0.6 + toe * 0.4), (x - 3.4, y + 1.4), (x + 1.4, y + 1.6)], boots, tone - 1, **dict(MT, hi=0.1))
    S.stroke([(x - 3.6, y - 0.8), (x - 3.4, y + 1.2)], 0.8, boots, max(0, tone - 2), **FL)   # sole edge


def corpse_a():
    """a pressed militiaman fallen on his face: patched wool tunic, linen legs, one arm flung out towards the crypt,
    the other under him; his knitted cap and his pitchfork lie beyond his reach, blood soaked into the ground"""
    S = new(W, H)
    blood_pool(S, (39, G + 0.4), 5.5, 1.3, seed=11)
    # far arm, half under the chest, elbow up
    S.stroke([(33, G - 6.5), (37.5, G - 8.6), (41.5, G - 6.8)], [2.8, 2.4, 2.1], 'linen', 2, **CLH)
    S.ellipse((42, G - 6.6), 1.3, 1.2, 'skin', 3, **SKN)
    # far leg, straight out behind
    lying_leg(S, (21, G - 5.4), (14.5, G - 8.2), (7.0, G - 7.2), 'linen', 2)
    # torso: back up, tunic, belt across the waist
    S.poly([(20, G - 8.6), (27, G - 9.6), (33.5, G - 9.2), (36, G - 7.2), (35.6, G - 3.0), (28, G - 1.6), (19.5, G - 1.8), (17.2, G - 4.6)],
           'wool', 4, seed=3, **CL2, tex=[dict(kind='folds', sx=3, sy=1, thr=0.75, seed=3)])
    S.stroke([(21.5, G - 8.8), (21.0, G - 1.9)], 1.3, 'leather', 2, **FL)
    S.pix([(21.2, G - 5.6)], 'metal', 4)
    S.pix([(27, G - 7), (28, G - 7), (27, G - 6)], 'linen', 3)               # the patch
    # near leg, bent at the knee
    lying_leg(S, (21, G - 3.4), (13.5, G - 2.0), (5.5, G - 2.4), 'linen', 3)
    # head: face in the dirt, the back of the head and an ear showing
    S.ellipse((39.8, G - 4.4), 3.6, 3.3, 'hair', 3, **dict(CL, jag=0.2), seed=6, tex=[dict(kind='folds', sx=1, sy=2, thr=0.8, seed=6)])
    S.ellipse((38.4, G - 2.6), 1.0, 1.1, 'skin', 3, **SKN)                     # the ear
    S.stroke([(36.2, G - 2.2), (37.4, G - 1.0)], 1.6, 'skin', 2, **FL)            # the neck
    # near arm, flung forward past the head, palm down
    S.stroke([(34, G - 3.0), (40.5, G - 1.2), (45.5, G - 1.4)], [3.0, 2.5, 2.2], 'linen', 3, **CLH)
    flesh(S, [(44.0, G - 1.3), (47.5, G - 1.5)], [2.0, 1.8], 3, 'skin', tex=False)
    S.ellipse((48.6, G - 1.5), 1.6, 1.2, 'skin', 4, **SKN)
    # the pitchfork, dropped on the ground beyond his hand
    S.stroke([(26, G + 0.6), (52, G + 0.2)], 1.0, 'wood', 3, **FL)
    S.stroke([(51.5, G - 1.6), (52, G + 1.8)], 1.0, 'metal', 3, **FL)
    for y in (-1.4, 0.2, 1.8): S.stroke([(52, G + y), (56.5, G + y * 0.8)], 0.8, 'metal', 4, **FL)
    # his cap, fallen off behind the head
    S.poly([(44.0, G - 6.8), (44.8, G - 9.4), (47.2, G - 10.0), (48.8, G - 8.2), (48.4, G - 6.6)], 'wool_grey', 3, seed=4, **dict(CL, jag=0.2))
    return S


def corpse_b():
    """a Frostgrave footman fallen on his side, his livery-blue tabard over mail, the kettle hat knocked forward over his
    face, one knee drawn up; his broken spear lies under him"""
    S = new(W, H)
    blood_pool(S, (33, G + 0.3), 6.5, 1.3, seed=21)
    # far leg, knee drawn up behind the near one
    lying_leg(S, (22, G - 6.2), (15.0, G - 9.4), (9.0, G - 6.4), 'wool_grey', 2, toe=1)
    # torso on its side: mail shirt, the tabard over it, belt
    S.poly([(21.0, G - 9.0), (29, G - 10.0), (35.0, G - 9.4), (37.0, G - 6.8), (36.4, G - 2.6), (28, G - 1.4), (20.6, G - 1.8), (18.8, G - 5.0)],
           'steel', 2, seed=5, **MT, tex=[dict(kind='speck', scale=1.0, thr=0.6, seed=5)])
    S.poly([(22.0, G - 8.4), (31.0, G - 9.2), (34.6, G - 7.8), (34.0, G - 2.6), (27.0, G - 1.8), (21.6, G - 2.2)],
           'frost', 3, seed=9, **CL2, tex=[dict(kind='folds', sx=3, sy=1, thr=0.75, seed=9)])
    S.stroke([(23.4, G - 8.6), (23.0, G - 2.0)], 1.3, 'leather', 2, **FL)
    S.pix([(23.2, G - 5.4)], 'metal', 4)
    # near leg, straight out
    lying_leg(S, (22, G - 3.2), (14.0, G - 2.2), (6.0, G - 2.6), 'wool_grey', 4, toe=1)
    # head, the hat tipped forward over the face
    S.ellipse((40.6, G - 4.0), 3.2, 3.0, 'skin', 3, **SKN)
    S.ellipse((39.4, G - 6.0), 3.0, 2.2, 'hair', 2, **dict(CL, jag=0.2), seed=8)
    kettle_hat(S, (42.6, G - 4.6), 'steel', 3, rust=0.4, brim=6.0, seed=8)
    # near arm thrown out in front, mailed, the hand open
    S.stroke([(35.0, G - 2.6), (40.0, G - 0.6), (46.4, G - 0.8)], [3.0, 2.6, 2.2], 'steel', 3, **MT)
    S.ellipse((47.8, G - 0.9), 1.5, 1.2, 'leather', 3, **dict(MT, hi=0.1))
    # the broken spear in front of him on the ground, its head beyond his hand
    S.stroke([(12, G + 1.2), (50, G + 0.6)], 1.0, 'wood', 3, **FL)
    spearhead(S, (55.5, G + 0.5), 0.0, L=5, w=2.2, r='steel', tone=4)
    return S


# ------------------------------------------------------------------ the Bone Wall (spell): three segment kinds
# The game stacks 8 segments down the lane's depth (kind i % 3, feet at Y0 + 4 + 13 i, x +-2) and raises each from the
# ground by showing its top part; damaged segments tilt and darken (render/scene.ts). Legion colours: bone, sinew,
# rusted iron, soul-cyan eyes. Drawn facing right under the legion's light, not flipped.
def _soul_eyes(S, c):
    S.pix([c, (c[0] + 2, c[1])], 'glow_soul', 5)


def wseg_0():
    """femurs driven into the ground as a palisade, lashed with sinew, one skull spiked on the tallest"""
    S = UD.new(28, 40)
    for x, top, lean, tone in ((5, 16, -0.5, 2), (11, 12, 0.3, 3), (17, 9, -0.2, 3), (23, 15, 0.6, 2)):
        UD.bone(S, (x + lean * 2, 39.5), (x - lean, top), w=3.2, tone=tone, knob=1.9)
        S.ellipse((x - lean - 0.9, top - 0.6), 1.3, 1.3, 'bone', tone + 1, **UD.BONE)        # the double knob of a femur head
    S.stroke([(2, 25), (26, 23.5)], 1.2, 'sinew', 1, **FL); S.stroke([(2, 31), (26, 30)], 1.2, 'sinew', 1, **FL)
    UD.bone(S, (1, 35), (27, 20), w=2.2, tone=3, knob=1.2)                                   # a cross brace
    UD.skull_r(S, (16.6, 5.2), 8, tone=4)
    return S


def wseg_1():
    """a great ribcage rising out of the ground like an arch, a stack of skulls wedged inside it"""
    S = UD.new(28, 45)
    S.stroke([(14, 44.5), (14, 8)], 3.0, 'bone', 2, **UD.BONE)                               # the spine at the back
    for k in range(7): S.ellipse((14, 10 + k * 5), 2.2, 1.4, 'bone', 3, **UD.BONE)            # its knobs
    for k, y in enumerate((12, 17, 22, 27, 32)):
        sp = 9.5 + k * 0.8
        S.stroke([(14, y), (14 - sp * 0.8, y + 2.5), (14 - sp, y + 8 - k * 0.4)], [2.0, 1.8, 1.4], 'bone', 4 if k % 2 == 0 else 3, **UD.BONE)
        S.stroke([(14, y), (14 + sp * 0.8, y + 2.5), (14 + sp, y + 8 - k * 0.4)], [2.0, 1.8, 1.4], 'bone', 3 if k % 2 == 0 else 2, **UD.BONE)
    UD.skull_r(S, (13, 39.5), 8, tone=3, eye=None)
    UD.skull_r(S, (16, 33.5), 6, tone=4)
    UD.skull_r(S, (14, 5), 8, tone=4)
    return S


def wseg_2():
    """the tallest: a column of stacked skulls and vertebrae bound to two crossed shinbones, a ragged soul-lit skull
    crowning it"""
    S = UD.new(28, 52)
    UD.bone(S, (3, 51), (24, 22), w=2.6, tone=2, knob=1.5)
    UD.bone(S, (25, 51), (4, 24), w=2.6, tone=3, knob=1.5)
    for k in range(6):                                                                       # skulls stacked, alternating
        y = 47 - k * 6.2
        UD.skull_r(S, (14 + (1 if k % 2 else -1), y), 8 if k % 3 == 0 else 6, tone=3 + (k % 2), eye=None if k % 2 else 'glow_soul')
    S.stroke([(6, 30), (22, 28.5)], 1.2, 'sinew', 1, **FL); S.stroke([(6, 41), (22, 40)], 1.2, 'sinew', 1, **FL)
    UD.skull_r(S, (14, 7), 8, tone=5)
    UD.eye_trail(S, (17, 7), d=(-1, -0.5), L=6)
    return S


# ------------------------------------------------------------------ the grave mound (a raised unit's spawn)
def mound():
    """churned grave earth heaped where a raised unit clawed its way out: dark loam in clods, a stone, a broken bone"""
    S = Sprite(32, 15, LPAL, light=UD.LIGHT)
    S.poly([(1, 14.6), (4, 10.4), (9, 7.2), (15, 5.6), (21, 6.4), (27, 9.0), (31, 14.6)], 'soil', 2, seed=31,
           **dict(CL, jag=0.25), tex=[dict(kind='mottle', scale=1.0, thr=0.7), dict(kind='speck', scale=1.0, thr=0.55, seed=31)])
    for c, rx, ry, tn in (((9, 9.4), 2.6, 1.8, 3), ((16, 7.0), 3.0, 1.8, 4), ((22, 8.4), 2.4, 1.6, 3), ((26, 11.6), 2.2, 1.5, 2),
                          ((5, 12.2), 2.0, 1.4, 2), ((13, 11.0), 2.2, 1.4, 3), ((19, 11.6), 2.6, 1.5, 2)):
        S.ellipse(c, rx, ry, 'soil', tn, **dict(CL, jag=0.3), seed=int(c[0] * 7))              # clods
    S.ellipse((19.5, 6.2), 1.8, 1.3, 'slate', 3, **MT)                                          # a stone
    UD.bone(S, (6.5, 8.6), (11, 6.4), w=1.5, tone=4, knob=0.9)                                   # a broken bone
    S.poly([(13.5, 13.0), (17.5, 12.2), (19.5, 14.6), (12.0, 14.6)], 'soil', 0, **FL)           # the hole it left
    return S


DESIGNS = dict(corpse_a=corpse_a, corpse_b=corpse_b)
LEGION = dict(wseg0=wseg_0, wseg1=wseg_1, wseg2=wseg_2, mound=mound)   # not flipped


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    keys = sys.argv[2:] or list(DESIGNS) + list(LEGION)
    for key in keys:
        if key in DESIGNS: img, em = render(DESIGNS[key]())
        else: img, em = LEGION[key]().render(**STYLE)
        img.save(os.path.join(out, f'{key}.png')); em.save(os.path.join(out, f'{key}_e.png'))
        preview(img, 8).save(os.path.join(out, f'{key}_x8.png'))
        print(key, img.size)
