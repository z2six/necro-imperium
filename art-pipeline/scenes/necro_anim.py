"""The Hollow Hood, rigged for animation.

The still in scenes/necro3.py is a list of 2D shapes. Here the same shapes are grouped into parts (cloak, robe, torso,
hood, far arm, forearm and hand, near arm, staff), and each part is drawn through its own transform: a rotation about
its joint, plus the transforms of the parts it hangs from. A frame is the same drawing with different joint values,
redrawn at pixel size, so lines stay clean (nothing is rotated as pixels). Hand-pixelled skulls only move, never
rotate. Flames, eyes and particles are placed at their part's moved position but stay upright.

States, after the developer's spec (docs/notes/ANIMATION_SPEC.md in the NecroImperium folder on the owner's PC): idle, walk, cast (with a hit frame and an
emit point), hurt, death (hold the last frame) and spawn (rising out of a soul portal).

usage: python scenes/necro_anim.py <out dir>"""
import sys, os, math, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from PIL import Image
from pixel.drawn import Sprite, preview
from scenes.necro3 import PAL, CL, CL2, BN, FL, STYLE, T, folds, patches, stitches, chain, tatters, charms, flame, ragged, skull

FW, FH = 94, 88            # drawing size; frames are FW+2 x FH+2 (the renderer pads 1 px)
OX, OY = 15, 2             # the still's coordinates are moved by this much inside the frame
WAIST, CXD = 36, 38        # lanky(): the waist row and centre line of the still


def lanky_fn(cx=CXD, waist=WAIST, stretch=1.15, narrow=0.12, span=20):
    def w(x, y):
        s = 1 - narrow * min(max((y - (waist - 8)) / span, 0), 1)
        return (cx + (x - cx) * s, y if y < waist else waist + (y - waist) * stretch)
    return w


LK = lanky_fn()
GROUND = LK(38, 74)[1] + OY           # the ground line (the hem) in frame pixels
FOOTX = 38 + OX                       # the foot x in frame pixels


# ------------------------------------------------------------ transforms (functions (x, y) -> (x, y))
def R(cx, cy, a):
    c, s = math.cos(a), math.sin(a)
    return lambda x, y: (cx + (x - cx) * c - (y - cy) * s, cy + (x - cx) * s + (y - cy) * c)


def Tr(dx, dy):
    return lambda x, y: (x + dx, y + dy)


def Sway(y0, y1, dx, p=1.5):
    """shear: points move sideways more the lower they hang (a cloak or a hem swinging)"""
    return lambda x, y: (x + dx * min(max((y - y0) / (y1 - y0), 0), 1) ** p, y)


def Wave(y0, y1, amp, ph, wl=18.0):
    """a ripple travelling down hanging cloth: sideways motion that grows toward the hem"""
    def f(x, y):
        u = min(max((y - y0) / (y1 - y0), 0), 1)
        return (x + amp * u ** 1.2 * math.sin(2 * math.pi * (y - y0) / wl - ph), y)
    return f


def comp(*fs):
    def f(x, y):
        for g in fs: x, y = g(x, y)
        return x, y
    return f


P0 = dict(lean=0.0, bx=0.0, by=0.0, breath=0, head=0.0, hx=0.0, hy=0.0, fa1=0.0, fa2=0.0, na1=0.0, na2=0.0, st=0.0,
          cloak=0.0, robe=0.0, hand='palm', fl=1.0, fseed=141, eyes=5, gem=4, crystal=0.0, t=0.0, squash=1.0, spread=0.0,
          plean=0.0, staff=1.0, feet=None, burst=0, sink=0, pseed=0, mist=1.0, wisp=None, staff_skull_down=False, dust=None,
          wave=0.0, wph=0.0, trail=0.0, drop=0.0, tilt=0.0, stfall=None)


STAFF_OVER_SLEEVE = False   # take 1 draws the shaft behind the near sleeve; take 2 sets this


def pose(**kw):
    P = dict(P0); P.update(kw); return P


class Rig:
    """the joints of the Hollow Hood for one pose: each part's transform, from the still's coordinates to frame pixels"""
    def __init__(self, P):
        self.P = P
        root = comp(R(38, 74, P['lean']), Tr(P['bx'], P['by']))
        upper = comp(Tr(0, P['breath']), root)
        self.root, self.upper = root, upper
        self.head = comp(R(39.5, 23, P['head']), Tr(P['hx'], P['hy']), upper)
        self.farm = comp(R(45, 24, P['fa1']), upper)
        self.fore = comp(R(50, 31, P['fa2']), R(45, 24, P['fa1']), upper)
        self.narm = comp(R(31, 25, P['na1']), upper)
        self.nfore = comp(R(27, 33, P['na2']), R(31, 25, P['na1']), upper)
        hx, hy = self.nfore(23, 40.5)
        self.staff = comp(R(23, 40.5, P['st']), Tr(hx - 23, hy - 40.5)) if P['stfall'] is None else (lambda x, y: (x, y))
        self.cloak = comp(Sway(20, 76, P['cloak']), Wave(24, 76, P['wave'], P['wph']), root)
        self.robe = comp(Sway(36, 74, P['robe']), Wave(40, 74, P['wave'] * 0.7, P['wph'] + 0.9), root)

    def post(self, x, y, part=None):
        """the still's lanky stretch, the move into the frame, then whole-figure effects about the foot: sinking
        into the ground, a forward lean, and the squash and spread of a body collapsing into its robes"""
        P = self.P
        x, y = LK(x, y); x, y = x + OX, y + OY
        if P['squash'] != 1 or P['spread']:
            h = GROUND - y
            y = GROUND - h * P['squash']
            x = FOOTX + (x - FOOTX) * (1 + P['spread'] * max(0.0, 1 - max(h, 0) / 80))
        if P['plean']: x, y = R(FOOTX, GROUND, P['plean'])(x, y)
        if P['stfall'] is not None and part == 'staff':      # take 2's death: the dropped staff topples about its foot
            px, py = LK(23, 74); return R(px + OX, py + OY, P['stfall'])(x, y)
        if P['tilt']: x, y = R(FOOTX, GROUND - 20, P['tilt'])(x, y)   # take 2's death: the empty robes fall rigidly
        return x, y + P['sink'] + P['drop']

    REF = dict(cloak=(36, 50), robe=(39, 56), root=(38, 60), upper=(39, 30), head=(39, 15), farm=(47, 27), fore=(55, 31),
               narm=(29, 29), nfore=(25, 38), staff=(22, 40))

    def use(self, S, part):
        """draw the next shapes through this part's transform; their texture noise moves with the part"""
        f = getattr(self, part); S.warp = lambda x, y: self.post(*f(x, y), part=part)
        rx, ry = self.REF[part]; x1, y1 = self.post(*f(rx, ry), part=part); x0, y0 = NEUTRAL.post(*getattr(NEUTRAL, part)(rx, ry))
        S.noff = (int(round(x1 - x0)), int(round(y1 - y0)))

    def at(self, part, x, y):
        """where a point of a part lands, in the still's coordinates (so it can be drawn upright with 'flat')"""
        f = getattr(self, part); return f(x, y)

    def flat(self, S, part=None):
        S.warp = lambda x, y: self.post(x, y, part=part); S.noff = (0, 0)


NEUTRAL = Rig(dict(P0))


def drift(S, rg, region, n, tones, seed, t, vy=6.0, r='glow_soul'):
    """loose particles rising through a region; t in [0, 1) loops"""
    rng = np.random.default_rng(seed); x0, y0, x1, y1 = region; pts = {}
    for _ in range(n):
        x, y = rng.uniform(x0, x1), rng.uniform(y0, y1); tn = tones[rng.integers(len(tones))]
        y = y0 + ((y - y0 - vy * t * (y1 - y0) / 6) % (y1 - y0))
        x += math.sin(t * 2 * math.pi + rng.uniform(0, 6)) * 0.8
        pts.setdefault(tn, []).append((x, y))
    for tn, p in pts.items(): S.pix(p, r, tn, outline=False)


def hand(S, rg, P):
    """the far gauntlet, drawn as one solid shape: 'palm' (a cup holding the soul flame), 'push' (the palm turned
    forward to throw), 'open' (empty, limp)"""
    kind, fl = P['hand'], P['fl']
    rg.use(S, 'fore')
    S.limb((54.5, 31.5), (58, 31), 4.2, 4, 'silver', 2, **BN)                    # cuff
    S.pix([(55, 30), (57, 29.5)], 'silver', 5)
    if kind == 'palm':
        S.poly([(56.5, 30.5), (63.5, 30), (64, 33), (57, 33.8)], 'silver', 2, **BN)
        if fl > 0:
            cx, cy = rg.at('fore', 60.3, 29.5); rg.flat(S)
            flame(S, (cx, cy - 2.2 * fl), 2.4 * min(fl, 1.4), 3.0 * fl, seed=P['fseed'], tones=(2, 5), tongues=2, th=0.9)
            S.pix([(cx - 0.3, cy - 2.2 * fl), (cx - 0.3, cy - 1.2 * fl)], 'glow_soul', 5)
            rg.use(S, 'fore')
        S.poly([(56.3, 31.5), (56.5, 28), (58.2, 27.5), (58.8, 31)], 'silver', 3, **BN)
        S.poly([(61.6, 31), (61.8, 27.2), (63, 25.8), (64.6, 26.8), (64.6, 32)], 'silver', 3, **BN)
        S.pix([(57, 27), (62.5, 25), (64, 25.5)], 'silver', 4)
        S.pix([(57.5, 33), (62.5, 32.8)], 'silver', 1)
    elif kind == 'push':                    # palm forward: a mitten standing up, the thumb on top
        S.poly([(57, 28), (61.5, 27.5), (62.5, 29.5), (62, 34), (57.5, 34.5)], 'silver', 2, **BN)
        S.poly([(60.5, 26), (63, 25.5), (64, 27.5), (64, 34.5), (61, 35)], 'silver', 3, **BN)
        S.poly([(58, 28.3), (59, 25.8), (60.6, 26.2), (60.2, 28.6)], 'silver', 3, **BN)
        S.pix([(63.5, 25), (64.2, 26)], 'silver', 4); S.pix([(61, 34), (58, 34)], 'silver', 1)
    elif kind == 'open':                    # empty and limp: the fingers hang as one block
        S.poly([(56.5, 29.5), (62, 29.5), (63, 31.5), (62, 34), (57, 34)], 'silver', 2, **BN)
        S.poly([(60.5, 32), (63.5, 32), (64, 35.5), (61, 36)], 'silver', 3, **BN)
        S.pix([(63.5, 35.5)], 'silver', 4)


def burst(S, rg, P):
    """the soul bolt leaving the palm on the hit frame: a white-hot core, a cyan star and a short streak"""
    b = P['burst']
    if not b: return
    cx, cy = rg.at('fore', 66.5, 30.5); rg.flat(S)
    if b == 1:
        S.ellipse((cx + 1.5, cy), 4.2, 3.4, 'glow_soul', 3, shade='grad', gdir=(1, 0), grange=(2, 4), jag=0.2, seed=150, line=False)
        S.stroke([(cx - 1, cy), (cx + 9, cy)], [1.6, 0.6], 'glow_soul', 4, **FL)
        for a_ in (-0.9, 0.9, -2.2, 2.2):
            S.stroke([(cx + 1.5, cy), (cx + 1.5 + math.cos(a_) * 5.5, cy + math.sin(a_) * 5)], [1.2, 0.4], 'glow_soul', 4, **FL)
        S.ellipse((cx + 1.5, cy), 2, 1.7, 'glow_soul', 5, **FL)
    elif b == 2:                            # dispersing
        S.ellipse((cx + 2.5, cy), 2.4, 2, 'glow_soul', 2, shade='grad', gdir=(1, 0), grange=(1, 3), jag=0.3, seed=151, line=False)
        S.scatter((cx - 2, cy - 6, cx + 10, cy + 6), 12, 'glow_soul', (2, 3, 4), seed=152)


def draw_staff(S, rg, P):
    """the staff: shaft, wraps, crescent, the hanging crystal, the skull"""
    rg.use(S, 'staff')
    S.stroke([(23, 77), (22, 60), (23, 42), (21.5, 24), (22.5, 15)], [2.4, 2.4, 2.2, 2.2, 2], 'wood', 3, **CL)
    for y in (28, 50, 64):
        S.stroke([(21, y), (24, y + 1)], 1.6, 'leather', 3, **FL); S.pix([(22, y + 1)], 'leather', 1)
    S.pix([(21, 33), (24, 56), (21, 69)], 'wood', 4)
    S.poly([(23, 14), (16, 12.5), (11.5, 9), (10, 4), (11.5, -0.5), (13, 0.5), (12.5, 4.5), (15, 8.5), (20, 10), (25, 9.5)], 'silver', 4, **BN)
    S.pix([(11, 0), (11, 1)], 'silver', 5)
    # the crystal hangs straight down from the crescent, swinging a little
    ax, ay = rg.at('staff', 15, 9); rg.flat(S, 'staff'); c = P['crystal']
    chain(S, [(ax, ay), (ax + c * 0.5, ay + 4)])
    S.poly([(ax + c, ay + 4), (ax + c + 2, ay + 7), (ax + c, ay + 12), (ax + c - 2, ay + 7)], 'glow_soul', 4, shade='grad', gdir=(0, -1),
           grange=(2, 5), jag=0.1, seed=58, line=False)
    S.pix([(ax + c, ay + 6)], 'glow_soul', 5)
    rg.use(S, 'staff')
    skull(S, (22.5, 12.5), 7, r='bone', tone=4)
    S.poly([(25, 10), (28, 7), (26, 11.5)], 'silver', 3, **FL); S.poly([(19.5, 16), (17.5, 18), (20.5, 17)], 'silver', 2, **FL)


def figure(S, rg, P):
    """the Hollow Hood, part by part (back to front), each part through its joint"""
    t = P['t']
    # the cloak behind
    rg.use(S, 'cloak')
    cl = S.poly([(33, 19), (28, 27), (26, 44), (22, 60), (16, 73)] + ragged((16, 74), (56, 73), 8, 4, 4) +
                [(54, 62), (51, 46), (49, 30), (47, 21)], 'cloth', 2, **CL2,
                **T(folds(7, 0.75, seed=41), patches('slate', 5, 0.85, seed=42)))
    for h in ([(20, 66), (22, 63), (22.5, 68)], [(18.5, 70.5), (20, 69), (20.5, 72)]): S.cut(cl, h)
    S.poly([(28, 29), (26, 45), (22.5, 60), (17.5, 72), (20.5, 71.5), (24.5, 60), (28, 46), (30, 32)], 'plum', 2, **CL, **T(folds(4, 0.9, seed=39)))
    tatters(S, [17, 20, 23, 52.5, 55], lambda x: 66 - (x < 30) * (26 - x) * 0.3, 9,
            [('cloth', 2), ('slate', 2), ('plum', 2), ('cloth', 3)], seed=43, lean=-0.12)
    # far arm: sleeve, forearm, the torn hanging cuff, the gauntlet
    rg.use(S, 'farm')
    S.limb((45, 24), (50, 31), 5.5, 5, 'cloth', 2, **CL, **T(folds(3, 0.9, seed=45)))
    rg.use(S, 'fore')
    S.limb((50, 31), (55, 31.5), 5, 4.5, 'cloth', 2, **CL)
    S.poly([(46.5, 30), (55, 32.5), (53.5, 35.5), (52, 34.5), (51, 39), (49.5, 35.5), (48, 37.5), (47, 33.5)], 'slate', 2, **CL)
    hand(S, rg, P)
    # robes
    rg.use(S, 'robe')
    S.poly([(35, 38), (44, 38), (46.5, 56)] + ragged((48, 73), (32, 73), 3, 3, 47) + [(33, 56)], 'plum', 3, **CL,
           **T(folds(6, 0.75, seed=48)))
    S.poly([(41, 39), (43, 39), (45.5, 72), (42, 73)], 'slate', 3, **CL, **T(folds(5, 0.9, seed=49, up=False)))
    S.poly([(30.5, 37), (35.5, 38.5), (34, 56), (32, 73)] + ragged((32, 73), (24, 73), 2, 3, 50) + [(27, 56)], 'cloth', 3, **CL,
           **T(folds(6, 0.8, seed=51), patches('slate', 4, 1.1, seed=52)))
    S.poly([(43.5, 38), (47, 37), (50, 56), (54, 72)] + ragged((54, 72), (45, 72), 2, 3, 53) + [(45, 56)], 'cloth', 2, **CL,
           **T(folds(6, 0.8, seed=54)))
    tatters(S, [26, 29.5, 46.5, 50], lambda x: 63, 9, [('cloth', 2), ('plum', 2), ('slate', 2)], seed=55)
    stitches(S, [(31, 39), (28.5, 55)], 'slate', 3, 3)
    # feet, when walking: boot toes stepping out from under the hem
    if P['feet']:
        rg.use(S, 'root')
        for (fx, lift) in P['feet']:
            S.poly([(fx - 2, 74.2 - lift), (fx + 2.5, 74.2 - lift), (fx + 4.2, 75.6 - lift), (fx + 4.2, 76.8 - lift), (fx - 2, 76.8 - lift)],
                   'leather', 2, **CL)
            S.pix([(fx + 3, 75.4 - lift)], 'leather', 4)
    # belt
    rg.use(S, 'upper')
    S.poly([(33.5, 35.5), (45, 35), (45, 38.5), (33.5, 39.5)], 'leather', 2, **CL)
    S.stroke([(34, 37), (44.5, 36.4)], 0.8, 'silver', 3, **FL)
    S.pix([(35, 37), (44, 36)], 'silver', 5)
    skull(S, (39.5, 37.5), 5, r='bone', tone=4)
    sw = P['robe'] * 0.6
    chain(S, [(44, 39), (45.5 + sw * 0.5, 43), (47 + sw, 46)])
    S.poly([(46 + sw, 46), (48.5 + sw, 46), (48.5 + sw, 49), (47 + sw, 50), (46 + sw, 49)], 'silver', 3, **BN)
    S.pix([(47 + sw, 47)], 'glow_soul', 4)
    charms(S, [(35, 39.5), (37, 39.5), (42.5, 39)], seed=56)
    # chest: gorget and soul gem
    S.poly([(32.5, 22), (45.5, 22), (46.5, 28), (44, 35.5), (35, 36), (32.5, 28)], 'silver', 2, **BN)
    for y in (27, 31): S.stroke([(33.5, y), (39, y + 1.6), (45, y)], 0.8, 'silver', 1, **FL)
    S.pix([(34, 24), (44, 24), (35, 33), (43, 33)], 'silver', 5)
    g = P['gem']
    if g > 0:
        S.poly([(39, 24.5), (41.3, 27.5), (39, 31), (36.7, 27.5)], 'glow_soul', g, shade='grad', gdir=(0, -1),
               grange=(max(0, g - 1), min(5, g + 1)), jag=0.05, line=False)
        S.pix([(38.5, 26.5)], 'glow_soul', min(5, g + 1))
        if g >= 3: S.pix([(36, 28), (42, 28), (39, 33)], 'glow_soul', 2)
    else:
        S.poly([(39, 24.5), (41.3, 27.5), (39, 31), (36.7, 27.5)], 'slate', 1, **FL)
    # far pauldron
    S.poly([(41.5, 19), (47, 18), (51, 22.5), (49, 27.5), (42.5, 27)], 'silver', 2, **BN)
    S.poly([(46.5, 19), (49.5, 12.5), (49, 20)], 'bone', 3, **BN)
    skull(S, (46.5, 22.5), 5, r='bone', tone=3)
    # the hood
    rg.use(S, 'head')
    S.poly([(37.5, 2), (33, 6.5), (31.5, 13), (32, 20), (34.5, 23.5), (44, 24), (46.5, 19), (46.5, 12), (43.5, 5.5)], 'cloth', 3, **CL2,
           **T(folds(4, 0.95, seed=57)))
    S.poly([(38.5, 9.5), (44.5, 11), (46, 16), (44.5, 21.5), (39.5, 23), (37, 17)], 'slate', 3, **CL)
    S.poly([(39.5, 11.5), (44, 12.5), (45, 16.5), (44, 21), (40.5, 22.4), (38.6, 17)], 'void', 1, **FL)
    S.poly([(38, 8.5), (44, 9.5), (46.2, 13), (44, 11.8), (39, 11), (37.6, 13.5)], 'cloth', 4, **FL)
    e = P['eyes']
    if e > 0:
        S.pix([(40, 15), (41, 15), (43, 15), (44, 15)], 'glow_soul', e); S.pix([(41, 16), (44, 16)], 'glow_soul', max(0, e - 2))
        if e >= 4: S.pix([(41, 17), (44, 17), (42, 19)], 'glow_soul', 1)
        if e > 5: S.pix([(39, 15), (45, 15), (42, 14)], 'glow_soul', 4)
    stitches(S, [(33.5, 8), (32.5, 14), (32.5, 20)], 'slate', 3, 3)
    # the staff, carried by the near hand
    if P['staff'] > 0:
        draw_staff(S, rg, P)
    # near arm
    rg.use(S, 'narm')
    S.limb((31, 25), (27, 33), 6, 5.5, 'cloth', 3, **CL, **T(folds(3, 0.9, seed=59)))
    rg.use(S, 'nfore')
    S.poly([(21, 33), (28.5, 33), (29.5, 40), (28, 45), (26.5, 42), (25, 47), (23.5, 42), (21.5, 45), (20.5, 40)], 'cloth', 2, **CL,
           **T(patches('slate', 3, 0.7, seed=60)))
    if STAFF_OVER_SLEEVE and P['staff'] > 0:          # take 2: the shaft runs into the fist over the sleeve, so it reads as held
        rg.use(S, 'staff')
        S.stroke([(22.1, 29.5), (22.6, 36), (23, 42.5)], [2.2, 2.2, 2.2], 'wood', 3, **CL)
        S.pix([(21.6, 33)], 'wood', 4)
        rg.use(S, 'nfore')
    S.ellipse((23, 40.5), 2.4, 2.5, 'silver', 3, **BN)
    S.pix([(22, 39), (24, 42)], 'silver', 5)
    # near pauldron
    rg.use(S, 'upper')
    S.poly([(23.5, 23), (28.5, 17.5), (36.5, 18), (37.5, 24.5), (32.5, 29.5), (24, 28.5)], 'silver', 3, **BN)
    S.stroke([(24.5, 27), (29.5, 28.5), (36, 25.5)], 0.8, 'silver', 1, **FL)
    for a_, b_ in (((25, 20), (21, 13)), ((30, 18), (29, 10)), ((35, 19), (38, 12.5))):
        S.poly([(a_[0] - 1.5, a_[1] + 1), b_, (a_[0] + 1.5, a_[1] + 1)], 'bone', 3, **BN)
    skull(S, (27.5, 23.5), 7, r='bone', tone=4); skull(S, (33.5, 23.5), 6, r='bone', tone=3)
    S.pix([(24.5, 27.5), (37, 24)], 'silver', 5)


def frame(P):
    """one frame: back particles, the figure, the soul flame and bolt, front particles; returns (RGBA, emissive)"""
    S = Sprite(FW, FH, PAL, light=(-0.35, -1.0)); rg = Rig(P); t = P['t']
    rg.flat(S)
    if P['mist'] > 0:
        drift(S, rg, (8, 62, 64, 76), int(10 * P['mist']), (0, 1), 40 + P['pseed'], t, vy=3)
    figure(S, rg, P)
    burst(S, rg, P)
    rg.flat(S)
    if P['hand'] == 'palm' and P['fl'] > 0:
        cx, cy = rg.at('fore', 60.3, 26)
        drift(S, rg, (cx - 7, cy - 14, cx + 8, cy - 2), int(8 * min(P['fl'], 1.6)), (2, 3, 4), 46 + P['pseed'], t, vy=8)
    if P['mist'] > 0:
        drift(S, rg, (8, 66, 66, 77), int(12 * P['mist']), (1, 2, 3), 61 + P['pseed'], t, vy=4)
    if P['dust'] is not None:              # the staff crumbling into soul dust where it fell
        d = Rig(P['dust'])
        pts = [d.staff(23 + (22.5 - 23) * u, 77 + (12 - 77) * u) for u in np.linspace(0, 1, 26)]
        rng = np.random.default_rng(170)
        for tn, rr in ((1, 'wood'), (2, 'glow_soul'), (3, 'glow_soul'), (4, 'glow_soul')):
            q = [(pts[j][0] + rng.normal(0, 1.2), pts[j][1] + rng.normal(0, 1.2) - rng.uniform(0, 3)) for j in rng.integers(0, 26, 9)]
            S.pix(q, rr, tn, outline=False)
    if P['trail'] > 0:                     # soul mist streaming back off the hem while he glides
        rng = np.random.default_rng(300); pts = {}
        for _ in range(int(16 * P['trail'])):
            x0, y0 = rng.uniform(14, 50), rng.uniform(66, 76); tn = int(rng.integers(1, 4)); sp = rng.uniform(10, 22)
            x = x0 - ((sp * t + rng.uniform(0, 30)) % 30); y = y0 - 2 * ((t + rng.uniform(0, 1)) % 1)
            pts.setdefault(tn, []).append((x, y))
            if tn >= 2: pts[tn].append((x + 1, y))
        for tn, q in pts.items(): S.pix(q, 'glow_soul', tn, outline=False)
    if P['wisp'] is not None:              # the soul leaving the body after death: rises and fades (not squashed)
        S.warp = lambda x, y: (LK(x, y)[0] + OX, LK(x, y)[1] + OY); S.noff = (0, 0)
        k = P['wisp']; wx, wy = 40, 50 - 40 * k
        S.ellipse((wx, wy), 2.2 * (1 - 0.4 * k), 2.8 * (1 - 0.4 * k), 'glow_soul', 4, shade='grad', gdir=(0, -1),
                  grange=(max(1, 3 - int(3 * k)), max(2, 5 - int(3 * k))), jag=0.2, seed=160, line=False)
        S.stroke([(wx, wy + 2), (wx - 1, wy + 6), (wx + 0.5, wy + 10)], [1.6, 1, 0.5], 'glow_soul', 2, **FL)
        S.scatter((wx - 5, wy - 4, wx + 5, wy + 12), 6, 'glow_soul', (1, 2, 3), seed=161)
    if P['staff_skull_down']:
        skull(S, (21, 72.5), 7, r='bone', tone=3)
    return S.render(**STYLE)


# ------------------------------------------------------------ the states
def s(x): return math.sin(2 * math.pi * x)


def idle(n=6):
    """breathing: the shoulders and hood settle a pixel and rise; the cloak and hem sway; the flame and the crystal
    flicker and swing; the eyes dim for a moment"""
    out = []
    for i in range(n):
        t = i / n
        out.append(pose(t=t, breath=1 if i in (2, 3, 4) else 0, cloak=0.9 * s(t), robe=0.5 * s(t - 0.1),
                        fl=1.0 + 0.12 * s(2 * t), fseed=141 + i, crystal=0.8 * s(t + 0.25), eyes=4 if i == 4 else 5,
                        head=0.02 * s(t), gem=4 if i % 3 else 5, pseed=0))
    return out


def walk(n=6):
    """levitating: he glides forward a few pixels off the ground, bobbing slowly; the cloak and robe stream back with
    a ripple running down them, the tatters trail, soul mist streams off the hem; the staff is carried, not planted"""
    out = []
    for i in range(n):
        t = i / n; ph = s(t)
        out.append(pose(t=t, lean=0.05, by=-3 - 1.0 * (1 + s(t)) / 2 * 2, cloak=-3.2 + 1.0 * ph, robe=-2.2 + 0.6 * s(t - 0.15),
                        wave=1.8, wph=2 * math.pi * t, st=0.10 + 0.03 * ph, na1=0.05, na2=0.05 + 0.03 * ph,
                        fa1=-0.08 + 0.04 * ph, fa2=0.04, fl=1.0 + 0.1 * s(2 * t), fseed=150 + i, crystal=-1.6 + 0.4 * ph,
                        head=0.03 + 0.015 * s(t + 0.2), mist=0.5, trail=1.0, pseed=0))
    return out


def cast(n=6):
    """gather (the arm draws back and up, the flame swells), throw (the arm drives forward, palm out), release on
    frame 3 (the bolt leaves the palm), follow-through, recover"""
    return [
        pose(t=0.0, lean=-0.03, fa1=-0.85, fa2=-0.35, fl=1.3, fseed=170, cloak=0.8, gem=5, crystal=0.5, head=-0.04),
        pose(t=0.2, lean=-0.05, fa1=-1.45, fa2=-0.15, fl=1.65, fseed=171, cloak=1.4, gem=5, crystal=1.0, head=-0.06, eyes=6),
        pose(t=0.4, lean=0.02, fa1=-1.3, fa2=0.55, hand='push', fl=0, cloak=-0.6, robe=-0.6, gem=5, crystal=0.4, head=0.02, eyes=6),
        pose(t=0.6, lean=0.06, by=0, fa1=-0.98, fa2=0.95, hand='push', fl=0, burst=1, cloak=-2.2, robe=-1.4, gem=5,
             crystal=-0.8, head=0.05, eyes=6),
        pose(t=0.8, lean=0.04, fa1=-0.92, fa2=0.85, hand='push', fl=0, burst=2, cloak=-1.6, robe=-0.9, gem=4, crystal=-1.2, head=0.04),
        pose(t=0.95, lean=0.015, fa1=-0.45, fa2=0.4, hand='palm', fl=0.55, fseed=175, cloak=-0.6, robe=-0.3, crystal=-0.6),
    ]


HURT = [  # (pose, flash, tint, outer glow, ghost offset, shard spread)
    (dict(t=0.0, lean=-0.09, head=-0.16, fa1=-0.4, fa2=-0.35, fl=0.4, fseed=180, cloak=2.4, robe=1.2, eyes=6, crystal=1.8, gem=5), 0.6, 0.0, 1, -4, 0.35),
    (dict(t=0.25, lean=-0.07, head=-0.12, fa1=-0.3, fa2=-0.25, fl=0.5, fseed=181, cloak=1.8, robe=0.9, eyes=6, crystal=1.4, gem=5), 0.0, 0.55, 1, -3, 0.7),
    (dict(t=0.5, lean=-0.04, head=-0.06, fa1=-0.15, fa2=-0.12, fl=0.75, fseed=182, cloak=1.0, robe=0.5, eyes=5, crystal=0.8), 0.0, 0.25, 0.6, -1, 1.0),
    (dict(t=0.75, lean=-0.015, head=-0.02, fa1=-0.05, fa2=-0.04, fl=0.95, fseed=183, cloak=0.4, robe=0.2, eyes=5, crystal=0.3), 0.0, 0.08, 0.0, 0, 0.0),
]


def hurt():
    return [pose(**h[0]) for h in HURT]


def spectral(img, em, flash=0.0, tint=0.0, glow=0.0, ghost=0):
    """the spawn's soul-light look, for a hit: the body flashes pale cyan, or is soaked in cyan; a cyan glow line
    runs round the outside of the silhouette; a dithered spectral after-image is knocked out of him (ghost px)"""
    import scipy.ndimage as ndi
    a = np.array(img).astype(np.float32); e = np.array(em).astype(np.float32)
    al = a[..., 3] > 0
    lab, n = ndi.label(al); sizes = ndi.sum(al, lab, range(1, n + 1))
    al = np.isin(lab, 1 + np.nonzero(sizes >= 12)[0])          # the body only: loose particles take no glow
    PALE = np.array([216, 255, 248], np.float32)
    if ghost:
        g = np.roll(al, ghost, 1) & ~al
        yy, xx = np.indices(al.shape); g &= (yy + xx) % 2 == 0
        a[g] = np.append(CYAN_D, 255); e[g] = CYAN_D * 0.8
    if flash > 0:
        lum = a[..., :3].mean(-1, keepdims=True) / 255
        col = CYAN_D * (1 - lum) + PALE * lum
        a[al, :3] = a[al, :3] * (1 - flash) + col[al] * flash; e[al, :3] = np.maximum(e[al, :3], col[al] * flash * 0.8)
    if tint > 0:
        a[al, :3] = a[al, :3] * (1 - tint) + CYAN_D * tint; e[al, :3] = np.maximum(e[al, :3], CYAN_D * tint)
    if glow > 0:
        ring = (np.roll(al, 1, 0) | np.roll(al, -1, 0) | np.roll(al, 1, 1) | np.roll(al, -1, 1)) & ~al
        c = CYAN * glow + CYAN_D * (1 - glow)
        a[ring] = np.append(c, 255); e[ring] = c
    a[a[..., 3] == 0] = 0; e[a[..., 3] == 0] = 0
    return Image.fromarray(a.astype(np.uint8), 'RGBA'), Image.fromarray(e.astype(np.uint8))


def shards(spread, seed=190):
    """soul shards knocked out of his chest, flying back (away from the blow) and up"""
    S = Sprite(FW, FH, PAL); rg = Rig(pose())
    if spread <= 0: return S.render(**STYLE)
    rg.flat(S); cx, cy = 39, 28; rng = np.random.default_rng(seed)
    for i in range(9):
        a = rng.uniform(math.pi * 0.6, math.pi * 1.45); d = (10 + rng.uniform(0, 16)) * spread; L = 2.5 + 3 * (1 - spread * 0.6)
        x, y = cx + math.cos(a) * d, cy + math.sin(a) * d * 0.8
        tn = 5 if spread < 0.5 else 4 if spread < 0.9 else 3
        S.stroke([(x, y), (x - math.cos(a) * L, y - math.sin(a) * L * 0.8)], [1.8, 0.7], 'glow_soul', tn, **FL)
        S.pix([(x, y)], 'glow_soul', 5)
    return S.render(**STYLE)


def hurt_frames():
    out = []
    for i, (pz, flash, tint, glow, ghost, spread) in enumerate(HURT):
        img, em = spectral(*frame(pose(**pz)), flash, tint, glow, ghost)
        si, se = shards(spread, 190)
        img.alpha_composite(si); em = Image.fromarray(np.maximum(np.array(em), np.array(se)))
        out.append((img, em))
    return out


D3 = pose(t=0.3, plean=0.12, squash=0.70, spread=0.2, head=0.35, fa1=0.55, fa2=0.5, hand='open', fl=0, st=-0.75, na1=0.35)


def death():
    """struck (arm flung up, flame blown out), staggers, the knees go, the body folds into its robes, the soul
    leaves as a wisp, and a heap of cloth and the staff's skull stay (hold the last frame)"""
    return [
        pose(t=0.0, lean=-0.10, head=-0.18, fa1=-1.3, fa2=-0.6, hand='open', fl=0, cloak=2.4, robe=1.2, eyes=6, gem=5, crystal=2.0),
        pose(t=0.1, lean=-0.06, squash=0.95, head=-0.05, fa1=-0.6, fa2=-0.2, hand='open', fl=0, st=-0.15, cloak=1.4, robe=0.6, eyes=5, gem=4, crystal=1.0),
        pose(t=0.2, plean=0.06, squash=0.84, spread=0.1, head=0.25, fa1=0.35, fa2=0.4, hand='open', fl=0, st=-0.35, na1=0.2, cloak=0.3,
             eyes=4, gem=3, crystal=-0.5),
        pose(t=0.3, plean=0.12, squash=0.70, spread=0.2, head=0.35, fa1=0.55, fa2=0.5, hand='open', fl=0, st=-0.75, na1=0.35, staff=1, cloak=-0.5,
             eyes=3, gem=2, mist=0.6),
        pose(t=0.4, plean=0.15, squash=0.55, spread=0.32, head=0.4, fa1=0.7, fa2=0.5, hand='open', fl=0, staff=0, na1=0.45, cloak=-0.8,
             eyes=2, gem=1, mist=0.5, wisp=0.0, staff_skull_down=True, dust=D3),
        pose(t=0.5, plean=0.15, squash=0.43, spread=0.42, head=0.45, fa1=0.75, fa2=0.5, hand='open', fl=0, staff=0, na1=0.5, cloak=-0.8,
             eyes=0, gem=0, mist=0.4, wisp=0.35, staff_skull_down=True),
        pose(t=0.6, plean=0.15, squash=0.35, spread=0.5, head=0.45, fa1=0.75, fa2=0.5, hand='open', fl=0, staff=0, na1=0.5, cloak=-0.8,
             eyes=0, gem=0, mist=0.3, wisp=0.7, staff_skull_down=True),
        pose(t=0.7, plean=0.15, squash=0.33, spread=0.52, head=0.45, fa1=0.75, fa2=0.5, hand='open', fl=0, staff=0, na1=0.5, cloak=-0.8,
             eyes=0, gem=0, mist=0.0, staff_skull_down=True),
    ]


def sheet_preview(frames, k=3, bg=(6, 52, 74), cols=None):
    cols = cols or len(frames); w, h = frames[0].size
    rows = (len(frames) + cols - 1) // cols
    out = Image.new('RGB', (cols * w * k, rows * h * k), bg)
    for i, f in enumerate(frames):
        out.paste(preview(f, k, bg), ((i % cols) * w * k, (i // cols) * h * k))
    return out


# ------------------------------------------------------------ spawn: rising out of a soul portal
CYAN = np.array([92, 246, 234], np.float32); CYAN_D = np.array([14, 148, 162], np.float32)


def portal(r, flames=0, seed=0):
    """the portal on the ground at the foot: back half (void and the far rim) and front half (the near rim, flames)"""
    ry = max(1.0, r * 0.3); cx, cy = FOOTX, GROUND
    B = Sprite(FW, FH, PAL); F = Sprite(FW, FH, PAL)
    if r <= 0: return B.render(**STYLE), F.render(**STYLE)
    B.ellipse((cx, cy), r, ry, 'glow_soul', 1, **FL)
    if r > 3: B.ellipse((cx, cy + 0.3), r - 1.6, max(0.6, ry - 0.9), 'void', 1, **FL)
    ring_f = F.ellipse((cx, cy), r, ry, 'glow_soul', 3, shade='grad', gdir=(0, 1), grange=(2, 4), jag=0.2, seed=seed, line=False)
    if r > 3: F.cut(ring_f, [(cx - r - 2, cy - ry - 2), (cx + r + 2, cy - ry - 2), (cx + r + 2, cy + 0.2), (cx - r - 2, cy + 0.2)])
    rng = np.random.default_rng(seed)
    for i in range(flames):
        a = rng.uniform(0.15, 0.85) * math.pi; x = cx + math.cos(a) * r * 0.95; y = cy + math.sin(a) * ry * 0.9
        h = rng.uniform(3, 7) * (0.6 + 0.4 * math.sin(a))
        F.poly([(x - 1.3, y), (x + rng.normal(0, 0.6), y - h), (x + 1.3, y)], 'glow_soul', 3, shade='grad', gdir=(0, -1), grange=(2, 5),
               jag=0.15, seed=seed + i, line=False)
    return B.render(**STYLE), F.render(**STYLE)


def emerge(P, tint=0.0, rim=0.0):
    """the figure risen P['sink'] px short of standing: everything below the ground line is inside the portal (cut),
    the part nearest the portal is soaked in soul light (tint) and the silhouette edge lit cyan (rim)"""
    img, em = frame(P)
    a = np.array(img).astype(np.float32); e = np.array(em).astype(np.float32)
    g = int(round(GROUND)) + 1 + 1                       # +1: the renderer's pad
    a[g + 1:, :, 3] = 0
    if tint > 0 or rim > 0:
        al = a[..., 3] > 0; yy = np.indices(al.shape)[0]
        k = tint * np.clip(1 - (g - yy) / 26.0, 0, 1)[..., None] * al[..., None]
        a[..., :3] = a[..., :3] * (1 - k) + CYAN_D * k; e[..., :3] = np.maximum(e[..., :3], CYAN_D * k)
        if rim > 0:
            edge = al & ~(np.roll(al, 1, 0) & np.roll(al, 1, 1) & np.roll(al, -1, 1))
            a[edge, :3] = a[edge, :3] * (1 - rim) + CYAN * rim; e[edge, :3] = np.maximum(e[edge, :3], CYAN * rim)
    a[a[..., 3] == 0] = 0; e[a[..., 3] == 0] = 0
    return Image.fromarray(a.astype(np.uint8), 'RGBA'), Image.fromarray(e.astype(np.uint8))


def spawn():
    """the portal opens, the staff's crescent breaks the surface, the hood, the shoulders, the body rise through
    it soaked in soul light, he stands, the light drains off him, the eyes flare, the portal closes"""
    rising = dict(head=0.12, fa1=-0.35, fa2=-0.3, fl=0.8, cloak=-1.0, robe=-0.5, crystal=-1.0)
    steps = [  # (portal radius, flames, sink, tint, rim, pose overrides)
        (3, 0, None, 0, 0, {}), (8, 2, None, 0, 0, {}), (13, 4, 66, 0.9, 0.9, rising), (15, 6, 50, 0.8, 0.9, rising),
        (15, 6, 34, 0.7, 0.8, rising), (15, 6, 19, 0.6, 0.7, dict(rising, head=0.08)), (14, 5, 7, 0.5, 0.6, dict(rising, head=0.04)),
        (12, 4, 0, 0.3, 0.45, dict(head=0.0, eyes=6, cloak=0.8, fl=1.2)), (8, 2, 0, 0.1, 0.2, dict(eyes=6, cloak=0.4, fl=1.1)),
        (4, 0, 0, 0, 0, dict(fl=1.0))]
    out = []
    for i, (r, fls, sink, tint, rim, ov) in enumerate(steps):
        B, F = portal(r, fls, seed=200 + i)
        img = Image.new('RGBA', B[0].size, (0, 0, 0, 0)); em = Image.new('RGB', B[0].size, (0, 0, 0))
        img.alpha_composite(B[0]); em = Image.fromarray(np.maximum(np.array(em), np.array(B[1])))
        if sink is not None:
            fi, fe = emerge(pose(t=i / 10, sink=sink, mist=0, pseed=i, **ov), tint, rim)
            img.alpha_composite(fi); em = Image.fromarray(np.maximum(np.array(em), np.array(fe)))
        img.alpha_composite(F[0]); em = Image.fromarray(np.maximum(np.array(em), np.array(F[1])))
        # sparks rising out of the portal
        Sp = Sprite(FW, FH, PAL)
        if r > 2:
            drift(Sp, None, (FOOTX - r, GROUND - 30 - r, FOOTX + r, GROUND - 1), 6 + r, (2, 3, 4), 210, i / 10, vy=10)
        si, se = Sp.render(**STYLE); img.alpha_composite(si); em = Image.fromarray(np.maximum(np.array(em), np.array(se)))
        out.append((img, em))
    return out
