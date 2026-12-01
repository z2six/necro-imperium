"""Three necromancers drawn to the reference rules (the two Duelyst-style sprites Shingan sent, and the painted
hooded necromancer):
  - game scale (about 70 px tall), no outer outline, the silhouette carried by value against the background;
  - 2-3 tones per material in big solid clusters lit from above, with ragged cluster edges;
  - richness from texture and small details, not from more shading: folds and dyed patches in the cloth, torn strips,
    holes, stitches, rivets, chains, charms, cracks, runes;
  - strong material colours side by side (near-black cloth, teal-grey, plum, violet, bone, silver or olive metal, gold);
  - one big magic effect drawn as a long ramp (cyan soul fire), small bright accents and loose particles.
usage: python scenes/necro3.py <out dir> [name ...]"""
import sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import Sprite, preview
from scenes.necro2d import ragged, skull

PAL = dict(
    cloth=('#050609', '#0b0d13', '#13161e', '#1e222c', '#2c3240'),
    slate=('#060e10', '#0c1a1d', '#152a2d', '#203d40', '#30585a'),
    plum=('#0e0914', '#1a1226', '#291c3a', '#3c2a54', '#54406e'),
    violet=('#1a0626', '#33084a', '#55106e', '#7a1e94', '#9e3ab4'),
    bone=('#3a3432', '#6c625c', '#a69a92', '#d2c8c0', '#f4f0ea'),
    metal=('#1c1c20', '#36332f', '#57524a', '#7e7c6c', '#a8a892'),
    silver=('#14161c', '#2a2e36', '#474d58', '#707884', '#a2aab4', '#dce2e6'),
    leather=('#140c0a', '#28180f', '#3e2618', '#583a24', '#74523a'),
    crimson=('#160307', '#34070f', '#5a0d1a', '#861828', '#b02c38'),
    gold=('#5a3000', '#a86400', '#e8a000', '#ffd000', '#fff56a'),
    wood=('#0c0907', '#1c140e', '#2e2218', '#44342a', '#5c4a3a'),
    void=('#010203', '#040608', '#080b10', '#0e131a'),
    glow_soul=('#05303c', '#0a5c6c', '#0e94a2', '#18c8cc', '#5cf6ea', '#d8fff8'),
)
CL = dict(shade='cluster', dark=0.55, lit=0, jag=0.14, line=False)          # cloth: one shadow cluster
CL2 = dict(CL, deep2=0.82)                                                   # big cloth: two shadow steps
BN = dict(shade='cluster', dark=0.62, hi=0.2, lit=0, jag=0.1, line=False)    # bone and metal: a light cluster on top
FL = dict(shade='flat', line=False)
STYLE = dict(outline=None, inner=False, halo=0.0)


def ring(cx, cy, r, n=20):
    return [(cx + r * np.cos(2 * np.pi * i / n), cy + r * np.sin(2 * np.pi * i / n)) for i in range(n)]


def T(*passes):
    return dict(tex=list(passes))


def folds(sy=6, thr=0.85, seed=None, up=True, down=True):
    d = dict(kind='folds', sx=1, sy=sy, thr=thr, up=up, down=down)
    if seed is not None: d['seed'] = seed
    return d


def patches(r, sy=4, thr=0.9, seed=None):
    d = dict(kind='alt', ramp=r, sx=1.5, sy=sy, thr=thr)
    if seed is not None: d['seed'] = seed
    return d


def _along(pts, step=1.0):
    """points every step px along a polyline"""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = max(1e-6, np.hypot(x1 - x0, y1 - y0)); n = max(1, int(L / step))
        out += [(x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n) for i in range(n)]
    return out + [pts[-1]]


def stitches(S, pts, r, tone, gap=2):
    """a seam of short stitches: every gap-th pixel along a polyline"""
    S.pix(_along(pts)[::gap], r, tone)


def chain(S, pts, r='silver', hi=3, lo=1):
    """a small chain: links alternating light and dark along a polyline"""
    p = _along(pts); S.pix(p[0::2], r, hi); S.pix(p[1::2], r, lo)


def tatters(S, xs, top, length, ramps, seed, lean=0.0, w=(1.6, 3.0), **o):
    """torn strips of cloth hanging from y=top(x) (or a number): narrow tapered pieces with ragged tips, each in its
    own dye (ramps: list of (ramp, tone)), so a cloak is never one flat colour"""
    rng = np.random.default_rng(seed); opts = dict(CL); opts.update(o)
    for x in xs:
        ww = rng.uniform(*w); L = length * rng.uniform(0.6, 1.0); r, t = ramps[rng.integers(len(ramps))]
        y0 = top(x) if callable(top) else top; dx = lean * L
        tip = (x + dx + rng.normal(0, 0.5), y0 + L)
        S.poly([(x - ww / 2, y0), (x + ww / 2, y0), (x + ww * 0.45 + dx * 0.8, y0 + L * 0.78), tip,
                (x - ww * 0.5 + dx * 0.8, y0 + L * 0.72)], r, t, seed=int(rng.integers(1 << 20)), **opts)


def charms(S, pts, seed, r='bone'):
    """little bone charms (teeth, finger bones) hanging on cords"""
    rng = np.random.default_rng(seed)
    for x, y in pts:
        L = int(rng.integers(2, 4))
        S.pix([(x, y + i) for i in range(L)], 'leather', 3)
        S.pix([(x, y + L), (x, y + L + 1)], r, 4); S.pix([(x, y + L + 2)], r, 2)


def fire(S, pts, w, tone_range=(1, 5), d=None, seed=0):
    """an arm or a hand wreathed in soul fire: a thick stroke shaded as a ramp rising toward the last point,
    with flame tongues licking up off it"""
    d = d or (pts[-1][0] - pts[0][0], pts[-1][1] - pts[0][1])
    S.stroke(pts, w, 'glow_soul', 3, shade='grad', gdir=d, grange=tone_range, jag=0.2, nscale=1.0, seed=seed, line=False)
    rng = np.random.default_rng(seed)
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        for t in (0.3, 0.75):
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            ww = (w[0] if isinstance(w, (list, tuple)) else w) * 0.45
            h = 2.5 + rng.random() * 3
            S.poly([(x - ww * 0.6, y - ww * 0.4), (x + rng.normal(0, 1), y - ww - h), (x + ww * 0.6, y - ww * 0.4)], 'glow_soul', 4,
                   shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.15, seed=seed + 7, line=False)


def flame(S, c, rx, ry, seed=0, tones=(2, 5), tongues=3, th=1.0):
    """a ball of soul fire with a few tongues rising off it"""
    rng = np.random.default_rng(seed); x, y = c
    S.ellipse(c, rx, ry, 'glow_soul', 4, shade='grad', gdir=(0.2, -1), grange=tones, jag=0.2, seed=seed, line=False)
    for dx in ((-rx * 0.5, 0.2, rx * 0.55) if tongues == 3 else (-rx * 0.35, rx * 0.4))[:tongues]:
        h = ry * (1.0 + rng.random() * 0.9) * th
        S.poly([(x + dx - 1.2, y - ry * 0.3), (x + dx + rng.normal(0, 0.6), y - ry - h), (x + dx + 1.2, y - ry * 0.3)], 'glow_soul', 4,
               shade='grad', gdir=(0, -1), grange=(tones[0] + 1, tones[1]), jag=0.15, seed=seed + 3, line=False)


def lanky(S, cx, waist, stretch=1.15, narrow=0.15, span=20):
    """make a figure lankier without redrawing it: below the waist everything is stretched down, and from a little
    above the waist it is drawn in toward the centre line (hem, cloak and robes narrower, head and shoulders untouched)"""
    def w(x, y):
        s = 1 - narrow * min(max((y - (waist - 8)) / span, 0), 1)
        return (cx + (x - cx) * s, y if y < waist else waist + (y - waist) * stretch)
    S.warp = w


def gauntlet(S, kind):
    """the Hollow Hood's raised hand, drawn as one solid shape (a palm and the fingers together as a single mass),
    never as separate fingers: 'palm' held up with a soul flame over it, 'claw' bent forward with three short claw
    tips, 'fist' closed and wreathed in soul fire"""
    if kind == 'fist':
        S.limb((54.5, 31.5), (58, 31), 4.4, 4.4, 'silver', 2, **BN)
        S.poly([(57, 28.5), (61, 28.5), (62, 30.5), (61.5, 33.5), (57.5, 34)], 'silver', 2, **BN)
        S.stroke([(58, 29), (61, 29)], 0.8, 'silver', 4, **FL); S.pix([(61, 31), (61, 32.5)], 'silver', 1)
        fire(S, [(56, 31), (59.5, 30), (62, 28)], [4.5, 6, 5], tone_range=(2, 5), seed=140)
        S.poly([(57, 29), (60.5, 29), (61, 32.5), (57.5, 33)], 'silver', 3, **dict(BN, hi=0.4))
        S.pix([(58, 30), (59, 30)], 'silver', 5)
        S.scatter((54, 10, 69, 28), 12, 'glow_soul', (2, 3, 4), seed=46)
        return
    S.limb((54.5, 31.5), (58, 31), 4.2, 4, 'silver', 2, **BN)                   # cuff
    S.pix([(55, 30), (57, 29.5)], 'silver', 5)
    if kind == 'palm':                                                           # a cup: palm, thumb, fingers as one block
        S.poly([(56.5, 30.5), (63.5, 30), (64, 33), (57, 33.8)], 'silver', 2, **BN)          # palm
        flame(S, (60.3, 27.3), 2.4, 3.0, seed=141, tones=(2, 5), tongues=2, th=0.9)     # soul flame sitting in it
        S.pix([(60, 27.5), (60, 28.5)], 'glow_soul', 5)
        S.poly([(56.3, 31.5), (56.5, 28), (58.2, 27.5), (58.8, 31)], 'silver', 3, **BN)       # thumb
        S.poly([(61.6, 31), (61.8, 27.2), (63, 25.8), (64.6, 26.8), (64.6, 32)], 'silver', 3, **BN)   # fingers
        S.pix([(57, 27), (62.5, 25), (64, 25.5)], 'silver', 4)                          # claw tips
        S.pix([(57.5, 33), (62.5, 32.8)], 'silver', 1)
        for c_, r_, t_ in (((65.5, 19), 1.0, 3), ((56, 18.5), 0.9, 3), ((62.5, 16), 0.8, 2)): S.ellipse(c_, r_, r_, 'glow_soul', t_, **FL)
        S.scatter((54, 8, 69, 24), 9, 'glow_soul', (2, 3, 4), seed=46)
    elif kind == 'claw':
        S.poly([(57, 28.5), (61, 28), (62, 30), (61.5, 33.5), (57.5, 33.5)], 'silver', 2, **BN)   # back of the hand
        S.poly([(60.5, 28.5), (63.5, 28.5), (65, 30.5), (64.5, 33.5), (60.5, 33.5)], 'silver', 3, **BN)  # fingers bent forward as one
        S.pix([(59, 28), (62, 28)], 'silver', 5)
        for a_, b_ in (((65, 29.5), (67, 30.5)), ((65, 31.5), (67, 32.5)), ((64.5, 33.3), (66, 34.8))):
            S.stroke([a_, b_], 0.9, 'silver', 1, **FL); S.pix([b_], 'silver', 4)
        for c_, r_, t_ in (((63.5, 22), 1.7, 4), ((67, 25.5), 1.1, 3), ((59.5, 19), 1.0, 3)):
            S.ellipse(c_, r_, r_, 'glow_soul', t_, **FL)
        S.pix([(63, 21.5)], 'glow_soul', 5)
        S.scatter((54, 10, 69, 28), 10, 'glow_soul', (2, 3, 4), seed=46)


# ---------------------------------------------------------------- 2: the hollow hood, after the painted reference
def hollow_hood(hand='palm'):
    S = Sprite(70, 84, PAL, light=(-0.35, -1.0)); lanky(S, 38, 36, narrow=0.12)
    S.scatter((4, 60, 66, 76), 10, 'glow_soul', (0, 1), seed=40)
    # the cloak behind: black with teal-grey dye, trailing back to the left, a plum lining, torn and holed
    cl = S.poly([(33, 19), (28, 27), (26, 44), (22, 60), (16, 73)] + ragged((16, 74), (56, 73), 8, 4, 4) +
                [(54, 62), (51, 46), (49, 30), (47, 21)], 'cloth', 2, **CL2,
                **T(folds(7, 0.75, seed=41), patches('slate', 5, 0.85, seed=42)))
    for h in ([(20, 66), (22, 63), (22.5, 68)], [(18.5, 70.5), (20, 69), (20.5, 72)]): S.cut(cl, h)
    S.poly([(28, 29), (26, 45), (22.5, 60), (17.5, 72), (20.5, 71.5), (24.5, 60), (28, 46), (30, 32)], 'plum', 2, **CL, **T(folds(4, 0.9, seed=39)))
    tatters(S, [17, 20, 23, 52.5, 55], lambda x: 66 - (x < 30) * (26 - x) * 0.3, 9,
            [('cloth', 2), ('slate', 2), ('plum', 2), ('cloth', 3)], seed=43, lean=-0.12)
    # far arm: a slim torn sleeve, a black gauntlet held open with long claws
    S.limb((45, 24), (50, 31), 5.5, 5, 'cloth', 2, **CL, **T(folds(3, 0.9, seed=45)))
    S.limb((50, 31), (55, 31.5), 5, 4.5, 'cloth', 2, **CL)
    S.poly([(46.5, 30), (55, 32.5), (53.5, 35.5), (52, 34.5), (51, 39), (49.5, 35.5), (48, 37.5), (47, 33.5)], 'slate', 2, **CL)
    gauntlet(S, hand)
    # robes: a narrow plum inner robe with a teal-grey strip, black front panels torn at the hem
    S.poly([(35, 38), (44, 38), (46.5, 56)] + ragged((48, 73), (32, 73), 3, 3, 47) + [(33, 56)], 'plum', 3, **CL,
           **T(folds(6, 0.75, seed=48)))
    S.poly([(41, 39), (43, 39), (45.5, 72), (42, 73)], 'slate', 3, **CL, **T(folds(5, 0.9, seed=49, up=False)))
    S.poly([(30.5, 37), (35.5, 38.5), (34, 56), (32, 73)] + ragged((32, 73), (24, 73), 2, 3, 50) + [(27, 56)], 'cloth', 3, **CL,
           **T(folds(6, 0.8, seed=51), patches('slate', 4, 1.1, seed=52)))
    S.poly([(43.5, 38), (47, 37), (50, 56), (54, 72)] + ragged((54, 72), (45, 72), 2, 3, 53) + [(45, 56)], 'cloth', 2, **CL,
           **T(folds(6, 0.8, seed=54)))
    tatters(S, [26, 29.5, 46.5, 50], lambda x: 63, 9, [('cloth', 2), ('plum', 2), ('slate', 2)], seed=55)
    stitches(S, [(31, 39), (28.5, 55)], 'slate', 3, 3)
    # belt: a narrow waist, a skull buckle, a chain with a silver token, bone charms
    S.poly([(33.5, 35.5), (45, 35), (45, 38.5), (33.5, 39.5)], 'leather', 2, **CL)
    S.stroke([(34, 37), (44.5, 36.4)], 0.8, 'silver', 3, **FL)
    S.pix([(35, 37), (44, 36)], 'silver', 5)
    skull(S, (39.5, 37.5), 5, r='bone', tone=4)
    chain(S, [(44, 39), (45.5, 43), (47, 46)]); S.poly([(46, 46), (48.5, 46), (48.5, 49), (47, 50), (46, 49)], 'silver', 3, **BN)
    S.pix([(47, 47)], 'glow_soul', 4)
    charms(S, [(35, 39.5), (37, 39.5), (42.5, 39)], seed=56)
    # chest: a silver gorget tapering to the waist, a soul gem glowing in the collar
    S.poly([(32.5, 22), (45.5, 22), (46.5, 28), (44, 35.5), (35, 36), (32.5, 28)], 'silver', 2, **BN)
    for y in (27, 31): S.stroke([(33.5, y), (39, y + 1.6), (45, y)], 0.8, 'silver', 1, **FL)
    S.pix([(34, 24), (44, 24), (35, 33), (43, 33)], 'silver', 5)
    S.poly([(39, 24.5), (41.3, 27.5), (39, 31), (36.7, 27.5)], 'glow_soul', 4, shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.05, line=False)
    S.pix([(38.5, 26.5)], 'glow_soul', 5)
    S.pix([(36, 28), (42, 28), (39, 33)], 'glow_soul', 2)
    # far pauldron
    S.poly([(41.5, 19), (47, 18), (51, 22.5), (49, 27.5), (42.5, 27)], 'silver', 2, **BN)
    S.poly([(46.5, 19), (49.5, 12.5), (49, 20)], 'bone', 3, **BN)
    skull(S, (46.5, 22.5), 5, r='bone', tone=3)
    # the hood: deep, a teal-grey lining, the face a void with two soul-lit eyes
    S.poly([(37.5, 2), (33, 6.5), (31.5, 13), (32, 20), (34.5, 23.5), (44, 24), (46.5, 19), (46.5, 12), (43.5, 5.5)], 'cloth', 3, **CL2,
           **T(folds(4, 0.95, seed=57)))
    S.poly([(38.5, 9.5), (44.5, 11), (46, 16), (44.5, 21.5), (39.5, 23), (37, 17)], 'slate', 3, **CL)
    S.poly([(39.5, 11.5), (44, 12.5), (45, 16.5), (44, 21), (40.5, 22.4), (38.6, 17)], 'void', 1, **FL)
    S.poly([(38, 8.5), (44, 9.5), (46.2, 13), (44, 11.8), (39, 11), (37.6, 13.5)], 'cloth', 4, **FL)
    S.pix([(40, 15), (41, 15), (43, 15), (44, 15)], 'glow_soul', 5); S.pix([(41, 16), (44, 16)], 'glow_soul', 3)
    S.pix([(41, 17), (44, 17), (42, 19)], 'glow_soul', 1)
    stitches(S, [(33.5, 8), (32.5, 14), (32.5, 20)], 'slate', 3, 3)
    # the staff: gnarled, bound in leather, a skull under a silver crescent, a crystal on a chain
    S.stroke([(23, 77), (22, 60), (23, 42), (21.5, 24), (22.5, 15)], [2.4, 2.4, 2.2, 2.2, 2], 'wood', 3, **CL)
    for y in (28, 50, 64):
        S.stroke([(21, y), (24, y + 1)], 1.6, 'leather', 3, **FL); S.pix([(22, y + 1)], 'leather', 1)
    S.pix([(21, 33), (24, 56), (21, 69)], 'wood', 4)
    S.poly([(23, 14), (16, 12.5), (11.5, 9), (10, 4), (11.5, -0.5), (13, 0.5), (12.5, 4.5), (15, 8.5), (20, 10), (25, 9.5)], 'silver', 4, **BN)
    S.pix([(11, 0), (11, 1)], 'silver', 5)
    chain(S, [(15, 9), (15, 13)])
    S.poly([(15, 13), (17, 16), (15, 21), (13, 16)], 'glow_soul', 4, shade='grad', gdir=(0, -1), grange=(2, 5), jag=0.1, seed=58, line=False)
    S.pix([(15, 15)], 'glow_soul', 5)
    skull(S, (22.5, 12.5), 7, r='bone', tone=4)
    S.poly([(25, 10), (28, 7), (26, 11.5)], 'silver', 3, **FL); S.poly([(19.5, 16), (17.5, 18), (20.5, 17)], 'silver', 2, **FL)
    # near arm to the staff, its torn sleeve hanging
    S.limb((31, 25), (27, 33), 6, 5.5, 'cloth', 3, **CL, **T(folds(3, 0.9, seed=59)))
    S.poly([(21, 33), (28.5, 33), (29.5, 40), (28, 45), (26.5, 42), (25, 47), (23.5, 42), (21.5, 45), (20.5, 40)], 'cloth', 2, **CL,
           **T(patches('slate', 3, 0.7, seed=60)))
    S.ellipse((23, 40.5), 2.4, 2.5, 'silver', 3, **BN)
    S.pix([(22, 39), (24, 42)], 'silver', 5)
    # near pauldron: silver plates set with skulls and bone spikes
    S.poly([(23.5, 23), (28.5, 17.5), (36.5, 18), (37.5, 24.5), (32.5, 29.5), (24, 28.5)], 'silver', 3, **BN)
    S.stroke([(24.5, 27), (29.5, 28.5), (36, 25.5)], 0.8, 'silver', 1, **FL)
    for a_, b_ in (((25, 20), (21, 13)), ((30, 18), (29, 10)), ((35, 19), (38, 12.5))):
        S.poly([(a_[0] - 1.5, a_[1] + 1), b_, (a_[0] + 1.5, a_[1] + 1)], 'bone', 3, **BN)
    skull(S, (27.5, 23.5), 7, r='bone', tone=4); skull(S, (33.5, 23.5), 6, r='bone', tone=3)
    S.pix([(24.5, 27.5), (37, 24)], 'silver', 5)
    S.scatter((8, 66, 66, 77), 14, 'glow_soul', (1, 2, 3), seed=61)
    return S


# ---------------------------------------------------------------- 3: the grave warden, a lantern of souls and a grimoire
def grave_warden():
    S = Sprite(72, 86, PAL, light=(-0.35, -1.0)); lanky(S, 39, 37, narrow=0.12)
    S.scatter((50, 2, 71, 30), 12, 'glow_soul', (1, 2, 3), seed=70)
    # the cloak behind: black, teal-grey dye, folds, hanging close and torn at the foot
    ck = S.poly([(31, 21), (27, 28), (25, 45), (21, 62), (16, 74)] + ragged((16, 75), (56, 73), 8, 4, 71) +
                [(54, 60), (51, 45), (49, 30), (47, 22)], 'cloth', 2, **CL2, **T(folds(7, 0.75, seed=72), patches('slate', 5, 0.8, seed=73)))
    S.cut(ck, [(20, 67), (22, 64), (22.5, 69)])
    tatters(S, [17, 20, 23, 52, 55], lambda x: 67, 8, [('cloth', 2), ('slate', 2), ('plum', 2)], seed=74, lean=-0.08)
    # the lantern staff, a crook with a brass cage of soul fire hanging from it
    S.stroke([(56.5, 78), (55.5, 50), (55, 24), (54.5, 8), (55.5, 4), (59, 2.5), (62, 4), (62.5, 6.5)], [2.2, 2.2, 2, 2, 1.8, 1.6, 1.4, 1.2],
             'wood', 3, **CL)
    for y in (46, 62): S.stroke([(54, y), (57, y + 0.8)], 1.4, 'leather', 3, **FL)
    chain(S, [(62.5, 7), (62.5, 10)], 'gold', 3, 1)
    S.poly([(59.5, 10.5), (65.5, 10.5), (66.5, 12), (66, 19), (64, 21), (61, 21), (59, 19), (58.5, 12)], 'void', 2, **FL)
    flame(S, (62.5, 16.5), 2.4, 3.2, seed=75, tones=(2, 5), tongues=2, th=0.45)
    S.pix([(62.5, 16), (62.5, 17)], 'glow_soul', 5)
    for x, t in ((59, 2), (61.5, 1), (64, 1), (66, 0)): S.pix([(x, y) for y in range(12, 20)], 'gold', t)
    S.stroke([(58.5, 11), (66.5, 11)], 1.2, 'gold', 2, **FL); S.stroke([(59, 20), (66, 20)], 1.2, 'gold', 1, **FL)
    S.poly([(60.5, 10), (62.5, 8.5), (64.5, 10)], 'gold', 2, **FL)
    S.pix([(59.5, 11), (60.5, 11)], 'gold', 4); S.pix([(62.5, 21.5)], 'gold', 1)
    # inner robe in the split, and the forward leg: a strapped boot, a bone knee guard
    S.poly([(36, 40), (44, 40), (47, 72), (34, 72)], 'plum', 2, **CL, **T(folds(5, 0.8, seed=76)))
    S.limb((43, 48), (45, 60), 5, 4.5, 'cloth', 2, **CL); S.limb((45, 60), (46, 70), 4.5, 4, 'leather', 2, **CL)
    for y in (63, 66, 69): S.stroke([(43.5, y), (48, y + 0.6)], 0.8, 'leather', 4, **FL)
    S.ellipse((44.5, 59.5), 2.3, 2, 'bone', 3, **BN)
    S.poly([(42, 69), (48, 69), (52.5, 73), (52.5, 75), (41, 75)], 'leather', 3, **CL)
    S.pix([(50.5, 73), (48.5, 72)], 'leather', 4)
    # front panels of the robe, torn at the hem
    S.poly([(31, 38), (37, 39.5), (39.5, 56), (38, 74)] + ragged((38, 74), (25, 74), 3, 3, 77) + [(27.5, 56)], 'cloth', 3, **CL,
           **T(folds(6, 0.75, seed=78), patches('plum', 4, 1.0, seed=79)))
    S.poly([(45.5, 39), (48.5, 38), (51, 56), (53.5, 71)] + ragged((53.5, 71), (48.5, 71), 2, 3, 80) + [(48, 56)], 'cloth', 2, **CL,
           **T(folds(6, 0.8, seed=81)))
    S.stroke([(37, 41), (39.5, 56), (37.8, 73)], 0.9, 'plum', 4, **FL)
    tatters(S, [27, 30.5, 34], lambda x: 68, 8, [('cloth', 2), ('slate', 2), ('plum', 2)], seed=82)
    # belt: leather, a skull, two pouches, bone charms
    S.poly([(32.5, 36.5), (46.5, 36), (46.5, 39.5), (32.5, 40)], 'leather', 2, **CL)
    S.pix([(33.5, 38), (45.5, 37.5)], 'gold', 3)
    S.poly([(45, 38.5), (48.5, 38.5), (48.5, 43), (45.5, 43)], 'leather', 2, **BN); S.pix([(47, 39.5)], 'gold', 4)
    skull(S, (39.5, 38), 5, r='bone', tone=4)
    charms(S, [(35, 40), (37, 40), (43.5, 39.5)], seed=83)
    # chest: a breastplate of ribs over black, narrow at the waist
    S.poly([(31, 22), (47, 21), (48, 28.5), (45.5, 37), (34, 37.5), (31.5, 29)], 'cloth', 2, **CL)
    S.poly([(34, 24), (44.5, 23.5), (45.5, 30.5), (43, 36), (36, 36), (33.5, 30.5)], 'bone', 3, **BN)
    for y in (27, 30, 33): S.stroke([(34.5, y), (38.5, y + 1.1)], 1, 'void', 1, **FL); S.stroke([(40.5, y + 1.1), (44.5, y)], 1, 'void', 1, **FL)
    S.stroke([(39.5, 24), (39.5, 36)], 1.2, 'bone', 4, **FL)
    S.pix([(36, 25), (43, 25)], 'bone', 4); S.pix([(35, 31), (43, 35)], 'bone', 1)
    # far arm to the staff, bone fingers round the haft
    S.limb((46.5, 24), (51, 30), 5.5, 5, 'cloth', 2, **CL, **T(folds(3, 0.9, seed=84)))
    S.limb((51, 30), (54, 33.5), 5, 4.5, 'cloth', 2, **CL)
    S.poly([(48.5, 30.5), (55, 33), (54, 36.5), (52.5, 35.5), (51.5, 39.5), (50, 36.5)], 'plum', 2, **CL)
    for y in (31.5, 33, 34.5): S.stroke([(53.5, y), (57, y)], 1, 'bone', 3, **FL)
    S.pix([(56.5, 31), (56.5, 33)], 'bone', 4)
    # mantle: plum, a ragged edge, a silver clasp
    S.poly([(25, 26), (28.5, 19), (37, 18), (38, 24), (35, 30)] + ragged((35, 31), (24.5, 32), 3, 3, 85), 'plum', 3, **CL2,
           **T(folds(3, 0.8, seed=86), patches('slate', 2, 1.0, seed=87)))
    S.poly([(41, 18), (47, 18.5), (51, 23.5), (51, 29)] + ragged((51, 29), (43, 28.5), 3, 3, 88) + [(42, 24)], 'plum', 2, **CL2,
           **T(folds(3, 0.8, seed=89)))
    S.ellipse((39, 22), 1.6, 1.4, 'silver', 4, **BN)
    charms(S, [(27, 31.5), (31, 32.5), (48, 29.5)], seed=90)
    # near arm, both hands on an open grimoire, runes rising off its pages
    S.limb((28.5, 25), (25.5, 33), 5.5, 5, 'cloth', 3, **CL, **T(folds(3, 0.9, seed=91)))
    S.limb((25.5, 33), (29.5, 37.5), 4.5, 4.5, 'cloth', 3, **CL)
    S.poly([(20, 37), (26.5, 35.5), (33, 36.5), (33.5, 40), (26.5, 39.5), (20.5, 41)], 'leather', 2, **CL)
    S.poly([(21, 36.5), (26.5, 34.5), (26.5, 38.5), (21.5, 39.5)], 'bone', 3, **FL)
    S.poly([(26.5, 34.5), (32.5, 35.5), (32.5, 38.8), (26.5, 38.5)], 'bone', 4, **FL)
    S.pix([(26.5, 35), (26.5, 36), (26.5, 37), (26.5, 38)], 'bone', 1)
    S.pix([(22, 37), (23, 38), (25, 36), (28, 36), (30, 37), (29, 38), (31, 36)], 'glow_soul', 2)
    S.pix([(24, 37), (28.5, 37.5)], 'glow_soul', 4)
    for c_, r_, t_ in (((27, 31), 1.2, 4), ((24, 28), 0.9, 3), ((28.5, 26.5), 0.8, 3), ((25.5, 23.5), 0.7, 2)):
        S.ellipse(c_, r_, r_, 'glow_soul', t_, **FL)
    S.ellipse((30.5, 39.5), 2, 1.8, 'bone', 3, **BN); S.pix([(31, 40)], 'bone', 1)
    # head: hood with a teal-grey lining, a skull face in its shadow, a crown of bone spikes
    S.poly([(36.5, 4), (32, 8), (30.5, 14), (32, 21), (36.5, 24), (44.5, 23.5), (47, 18), (46.5, 11), (42.5, 5.5)], 'cloth', 3, **CL2,
           **T(folds(4, 0.9, seed=92)))
    S.poly([(37, 10), (44, 10.5), (46, 15), (44.5, 21.5), (39, 23), (36.5, 17)], 'slate', 3, **CL)
    S.poly([(37.5, 11), (44.5, 11.5), (46, 16), (43.5, 22.5), (39, 23), (37, 17)], 'void', 2, **FL)
    S.tpl(['..4443..',
           '.444433.',
           '44vv3vv2',
           '4vev3ve2',
           '3vvv3vv2',
           '.333v32.',
           '..3vv2..',
           '.43432..',
           '.3v3v2..',
           '..322...'], (37.5, 12), {'4': ('bone', 3), '3': ('bone', 2), '2': ('bone', 1), 'v': ('void', 0), 'e': ('glow_soul', 5)})
    S.poly([(37, 10.5), (44.5, 11), (46, 13.5), (37, 13)], 'cloth', 2, **FL)
    for (bx, by), (tx, ty), w in (((33.5, 7), (31.5, 1), 1.8), ((37, 4.5), (36.5, -1), 2.0), ((40.5, 4.5), (41.5, -0.5), 2.0),
                                  ((43.5, 6.5), (46, 1.5), 1.8), ((46, 9.5), (49.5, 6), 1.5)):
        S.poly([(bx - w / 2, by + 1), (tx, ty), (bx + w / 2, by + 1)], 'bone', 3, **BN)
    S.stroke([(32, 8.5), (36.5, 5.5), (42, 5.5), (46.5, 10)], 1.4, 'bone', 2, **FL)
    S.pix([(36.5, 5), (41, 5)], 'glow_soul', 4)
    S.scatter((14, 70, 60, 78), 12, 'glow_soul', (1, 2, 3), seed=93)
    return S


# ---------------------------------------------------------------- 4: the deathcaller, raising a soul out of the ground
def deathcaller():
    S = Sprite(72, 86, PAL, light=(-0.35, -1.0)); lanky(S, 36, 37, narrow=0.12)
    # soul mist on the ground where the dead are called up
    S.ellipse((58, 75.5), 7.5, 1.6, 'glow_soul', 1, **FL); S.ellipse((58, 75.5), 4, 1, 'glow_soul', 2, **FL)
    S.scatter((46, 66, 70, 77), 14, 'glow_soul', (1, 2, 3), seed=100)
    # the cloak behind: black with teal-grey dye, a crimson lining, trailing back to the left
    ck = S.poly([(31, 20), (26, 28), (23, 45), (19, 60), (13, 74)] + ragged((13, 75), (50, 73), 8, 4, 101) +
                [(48, 60), (46, 44), (44, 30), (42, 21)], 'cloth', 2, **CL2, **T(folds(7, 0.75, seed=102), patches('slate', 5, 0.85, seed=103)))
    S.cut(ck, [(17, 67), (19, 64), (19.5, 69)])
    S.poly([(26, 29), (23.5, 45), (20, 60), (14.5, 72.5), (17.5, 72), (22, 60), (25.5, 46), (28, 32)], 'crimson', 2, **CL, **T(folds(4, 0.9, seed=104)))
    tatters(S, [14, 17, 20, 46, 49], lambda x: 67, 8, [('cloth', 2), ('slate', 2), ('crimson', 1)], seed=105, lean=-0.1)
    # the spine staff: a column of vertebrae, a bone ring at the top holding a soul orb
    S.stroke([(20, 78), (19.5, 40), (19.5, 12)], 1.6, 'bone', 1, **FL)
    for i, y in enumerate(np.arange(14, 77, 3.2)):
        S.ellipse((19.75, y), 1.9 - 0.15 * (y > 60), 0.95, 'bone', 3 if i % 4 else 2, **BN)
    rg = S.ellipse((19.5, 7), 5.2, 5.2, 'bone', 3, **BN); S.cut(rg, ring(19.5, 7, 3.3))
    for a_, b_ in (((16, 2.5), (14.5, 0)), ((23, 2.5), (24.5, 0)), ((24.5, 7), (27, 6.5))):
        S.poly([(a_[0] - 0.9, a_[1] + 0.8), b_, (a_[0] + 0.9, a_[1] + 0.8)], 'bone', 3, **FL)
    S.ellipse((19.5, 7), 2.6, 2.6, 'glow_soul', 4, shade='grad', gdir=(0.3, -1), grange=(3, 5), jag=0.1, seed=106, line=False)
    S.pix([(19, 6)], 'glow_soul', 5)
    S.stroke([(16, 11.5), (15, 15), (16, 18)], 1, 'crimson', 3, **FL); S.stroke([(17.5, 12), (17.5, 16.5)], 1, 'crimson', 2, **FL)
    # inner robe in the split, the forward leg bound in grave wraps, a bare bone foot
    S.poly([(32, 38), (41, 38), (44, 72), (30, 72)], 'slate', 2, **CL, **T(folds(5, 0.8, seed=107)))
    S.limb((40, 47), (42, 60), 5, 4.5, 'cloth', 2, **CL); S.limb((42, 60), (43, 70), 4.2, 3.6, 'bone', 2, **CL)
    for y in (60.5, 63.5, 66.5, 69): S.stroke([(40.5, y + 1), (45, y)], 0.9, 'bone', 3, **FL)
    S.poly([(41, 70), (45.5, 70), (49, 73), (49, 74.8), (40.5, 74.8)], 'bone', 3, **BN)
    S.pix([(45, 74), (47, 74)], 'void', 1); S.pix([(48, 73)], 'bone', 4)
    # front panels of the robe
    S.poly([(28, 37), (33.5, 38.5), (35, 56), (33, 74)] + ragged((33, 74), (21, 74), 3, 3, 108) + [(24, 56)], 'cloth', 3, **CL,
           **T(folds(6, 0.75, seed=109), patches('slate', 4, 1.0, seed=110)))
    S.poly([(41.5, 38), (45, 37), (47, 56), (49, 71)] + ragged((49, 71), (44, 71), 2, 3, 111) + [(43.5, 56)], 'cloth', 2, **CL,
           **T(folds(6, 0.8, seed=112)))
    tatters(S, [23, 26.5, 30], lambda x: 68, 8, [('cloth', 2), ('slate', 2), ('crimson', 1)], seed=113)
    # torso wound in grave wraps, a narrow belt, a coffin token on a chain
    S.poly([(29, 21), (43, 20.5), (44, 28), (42, 36.5), (31, 37), (29, 28)], 'cloth', 2, **CL)
    for (a_, b_) in (((29.5, 24.5), (43.5, 29.5)), ((29.5, 28.5), (43, 33.5)), ((30, 32.5), (42, 36.5))):
        S.stroke([a_, b_], 1.6, 'bone', 2, **FL)
        S.stroke([(a_[0], a_[1] - 0.5), (b_[0], b_[1] - 0.5)], 0.6, 'bone', 3, **FL)
    S.pix([(33, 26), (38, 31), (35, 34)], 'bone', 1)
    S.poly([(30, 36), (43, 35.5), (43, 38.5), (30, 39)], 'leather', 2, **CL)
    S.ellipse((36.5, 37.3), 1.5, 1.3, 'silver', 4, **BN); S.pix([(36.5, 37.3)], 'crimson', 3)
    chain(S, [(42, 38.5), (43.5, 42), (44.5, 44.5)])
    S.tpl(['.33.', '3442', '3442', '.32.', '.2..'], (43, 44.5), {'4': ('silver', 4), '3': ('silver', 3), '2': ('silver', 1)})
    charms(S, [(31.5, 39), (33.5, 39)], seed=114)
    # crimson stole: over both shoulders, two long ends down the front with bone runes and gold tassels
    for pts, tn in (([(32.5, 21), (32, 36), (31, 51)], 3), ([(40, 21), (40.5, 35), (41.5, 49)], 2)):
        S.stroke(pts, 2.8, 'crimson', tn, **CL)
        x0, y0 = pts[0]; x1, y1 = pts[-1]
        for t in np.linspace(0.15, 0.85, 5):
            S.pix([(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t)], 'bone', 3)
        S.pix([(x1, y1 + 1.5), (x1 - 0.8, y1 + 2.5), (x1 + 0.8, y1 + 2.5)], 'gold', 2); S.pix([(x1, y1 + 1.5)], 'gold', 4)
    # far arm reaching out, palm down over the rising soul
    S.limb((42.5, 23), (49, 30), 5, 4.5, 'cloth', 2, **CL, **T(folds(3, 0.9, seed=115)))
    S.limb((49, 30), (54.5, 35.5), 4.5, 4, 'cloth', 2, **CL)
    S.stroke([(52.5, 34.5), (54.5, 32.5)], 1.6, 'crimson', 3, **FL)
    S.ellipse((56.5, 37), 2, 1.7, 'bone', 3, **BN)
    for x0, x1 in ((54.8, 54.5), (56.2, 56.3), (57.6, 58.2), (58.6, 59.8)):
        S.stroke([(x0, 38), (x1, 41.5)], 0.9, 'bone', 3, **FL); S.pix([(x1, 41.5)], 'bone', 4)
    # the soul being called up: a spectral skull on a stream of soul fire, its tail fading into the mist
    S.stroke([(57.5, 71), (59, 66), (57, 60), (58, 54)], [1.2, 2.6, 3.6, 4.4], 'glow_soul', 2, shade='grad', gdir=(0, -1),
             grange=(1, 3), jag=0.2, seed=116, line=False)
    S.stroke([(57.5, 48), (57, 45), (57.5, 42.5)], [1.8, 1.2, 0.8], 'glow_soul', 3, shade='grad', gdir=(0, -1), grange=(3, 5), jag=0.1,
             seed=117, line=False)
    S.tpl(['..4443..',
           '.444443.',
           '44443332',
           '4vv43vv2',
           '4vv43vv2',
           '.333v32.',
           '..3vv2..',
           '..3332..'], (54, 48), {'4': ('glow_soul', 5), '3': ('glow_soul', 4), '2': ('glow_soul', 3), 'v': ('glow_soul', 0)})
    S.scatter((50, 38, 66, 64), 14, 'glow_soul', (2, 3, 4), seed=118)
    # near pauldron: stacked bone scales; the far shoulder under the stole
    S.poly([(40, 19), (45, 19), (47.5, 24), (44, 25.5), (41, 23)], 'crimson', 3, **CL)
    for c_, rx, ry in (((24.5, 27.5), 3.4, 2.2), ((25.5, 24.5), 4, 2.6), ((27, 21.5), 4.5, 3)):
        S.ellipse((c_[0] + 0.3, c_[1] + 0.8), rx, ry, 'bone', 0, **FL)
        S.ellipse(c_, rx, ry, 'bone', 3, **dict(BN, dark=0.5, hi=0.25))
    S.poly([(25.5, 19.5), (24, 15.5), (27.5, 19)], 'bone', 3, **FL)
    S.pix([(29, 21), (28, 24.5), (26.5, 27.5)], 'bone', 1)
    # near arm down to the staff, bone fingers round it
    S.limb((27.5, 25.5), (24.5, 33), 5, 4.5, 'cloth', 3, **CL, **T(folds(3, 0.9, seed=119)))
    S.limb((24.5, 33), (21.5, 38), 4.5, 4, 'cloth', 3, **CL)
    S.poly([(23, 33), (27, 34), (26.5, 39), (25, 37.5), (24, 41), (22.5, 38)], 'cloth', 2, **CL)
    S.stroke([(21.5, 35.5), (24.5, 37)], 1.4, 'crimson', 3, **FL)
    for y in (38, 39.5, 41): S.stroke([(18, y), (21.5, y)], 1, 'bone', 3, **FL)
    S.pix([(18, 38), (18, 40)], 'bone', 4)
    # head: a hood with a teal-grey lining and a void face, a ram skull worn over it, horns curling down
    S.poly([(35.5, 4), (31, 8.5), (29.5, 14), (31, 20.5), (35, 23.5), (42.5, 23), (45, 18), (44.5, 11), (41, 5.5)], 'cloth', 3, **CL2,
           **T(folds(4, 0.9, seed=120)))
    S.poly([(36, 10), (42.5, 10.5), (44, 15.5), (42.5, 21), (37.5, 22.5), (35, 16.5)], 'slate', 3, **CL)
    S.poly([(36.8, 11.5), (42, 12), (43.2, 16), (42, 20.5), (38, 21.8), (36.2, 16.5)], 'void', 1, **FL)
    S.pix([(37.5, 15), (38.5, 15), (40.5, 15), (41.5, 15)], 'glow_soul', 5); S.pix([(38.5, 16), (41.5, 16)], 'glow_soul', 3)
    S.pix([(38.5, 17), (41.5, 17)], 'glow_soul', 1)
    S.stroke([(34.5, 6.5), (31, 4.5), (28.5, 7), (28.5, 11), (30.5, 12.8), (32.3, 11.5)], [2.8, 2.6, 2.4, 2, 1.4, 0.9], 'bone', 2, **BN)
    S.pix([(30.5, 5), (28.5, 8), (29, 10.5)], 'bone', 1)
    S.stroke([(42.5, 6), (45.5, 5), (47.5, 8), (47, 11.5), (45.3, 12.3)], [2.6, 2.4, 2, 1.4, 0.9], 'bone', 2, **BN)
    S.pix([(46.5, 6), (47.5, 9.5)], 'bone', 1)
    S.poly([(34, 9.5), (34.5, 5.5), (38.5, 3.5), (42.5, 4.5), (44, 8.5), (42.5, 10.5), (35.5, 10.8)], 'bone', 3, **BN)
    S.pix([(36, 7), (37, 7), (40, 7), (41, 7), (37, 8), (40, 8)], 'void', 0)
    S.pix([(38.5, 9), (38.5, 10)], 'bone', 2); S.pix([(36, 5), (40, 4.5)], 'bone', 4)
    return S


DESIGNS = {'N2_hollow_hood': hollow_hood, 'N3_grave_warden': grave_warden, 'N4_deathcaller': deathcaller}


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for n in sys.argv[2:] or list(DESIGNS):
        img, emit = DESIGNS[n]().render(**STYLE)
        img.save(f'{out}/{n}.png'); emit.save(f'{out}/{n}_e.png'); preview(img, 6, (6, 52, 74)).save(f'{out}/{n}_x6.png')
        print(n, img.size)
