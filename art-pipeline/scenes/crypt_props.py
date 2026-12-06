"""The crypt's grounds redrawn to sit beside the rendered crypt: its indigo slate, its teal roofs, its jade soul light.

Each prop keeps its old sprite key and size (notes/ENTITIES.md section 6), so the game swaps it in place: drawn in code
on the pixel kit (pixel/drawn.py) like the units, lit from the upper left like the crypt, the front facing the viewer
and a narrow side face on the right in shadow. What glows is drawn on glow ramps and goes to the emissive sheet.
usage: python scenes/crypt_props.py <out dir> [key ...]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image
from pixel.drawn import Sprite
from scenes.necro3 import FL, CL, BN
from scenes.undead import PAL as NPAL, BNS, MT

PAL = dict(NPAL)
PAL.update(
    stone=('#040419', '#111a35', '#20294a', '#2c3260', '#3f5483', '#5883a2'),     # the crypt's slate, sampled from crypt.png
    roof=('#04121a', '#113b46', '#193047', '#25415b', '#336e85'),                  # its teal roof
    glow_jade=('#034f4d', '#26596c', '#34858a', '#64d5c9', '#68ffeb', '#ecfff7'),  # its windows
    iron=('#06070c', '#141822', '#262c3a', '#3c4456', '#58627a'),
    bone=('#2a2422', '#4e4642', '#7a7068', '#a69a8e', '#cfc5b8', '#f2ece2'),
    soil=('#07070c', '#121220', '#1e1d2e', '#2c2a3e', '#3c3a52'),
)
ST = dict(shade='cluster', dark=0.6, hi=0.22, lit=0, jag=0.12, line=False)        # dressed stone: a lit edge, a shadow side
RUF = dict(ST, jag=0.3)                                                           # rough stone
STYLE = dict(outline=None, inner=True, halo=0.0)


CANVAS = None   # (W, H) while an upgrade stage is drawn: the base design sits bottom-centre on the bigger canvas


def new(w, h):
    if CANVAS is None: return Sprite(w, h, PAL, light=(-0.75, -1.0))
    W, H = CANVAS; dx, dy = (W - w) / 2, H - h
    S = Sprite(W, H, PAL, light=(-0.75, -1.0)); S.warp = lambda x, y: (x + dx, y + dy); return S


def block(S, x0, y0, x1, y1, d, r='stone', tone=3, top=True, **o):
    """a stone block: its front (x0..x1, y0..y1) lit, a side face d px deep on the right in shadow, its top lighter"""
    S.poly([(x1, y0), (x1 + d, y0 - d * 0.5), (x1 + d, y1 - d * 0.5), (x1, y1)], r, tone - 2, **FL)
    if top: S.poly([(x0, y0), (x0 + d, y0 - d * 0.5), (x1 + d, y0 - d * 0.5), (x1, y0)], r, tone + 1, **FL)
    return S.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], r, tone, **dict(ST, **o))


def jade_flame(S, c, h=8, w=4.0, seed=0):
    """a soul fire: a jade flame, white at its heart, tongues licking up"""
    x, y = c
    S.poly([(x - w, y), (x - w * 0.7, y - h * 0.45), (x - w * 0.2, y - h * 0.7), (x + 0.2, y - h), (x + w * 0.4, y - h * 0.62),
            (x + w * 0.8, y - h * 0.4), (x + w, y)], 'glow_jade', 3, **FL)
    S.poly([(x - w * 0.55, y), (x - w * 0.3, y - h * 0.45), (x + 0.1, y - h * 0.68), (x + w * 0.45, y - h * 0.35), (x + w * 0.6, y)], 'glow_jade', 4, **FL)
    S.poly([(x - w * 0.25, y), (x, y - h * 0.35), (x + w * 0.3, y)], 'glow_jade', 5, **FL)
    S.pix([(x - w * 0.6, y - h * 1.05), (x + w * 0.5, y - h * 1.2)], 'glow_jade', 3)


def rune(S, c, k=0, tone=4):
    """a small carved rune glowing jade (k picks one of four)"""
    x, y = c
    P = [[(0, -1.5), (0, 1.5), (1, 0.5)], [(-1, -1.5), (0, 0), (1, -1.5), (0, 0), (0, 1.5)], [(-1, -1), (1, 1), (0, 0), (1, -1), (-1, 1)],
         [(0, -1.5), (-1, 0), (1, 0), (0, 1.5)]][k % 4]
    S.stroke([(x + a, y + b) for a, b in P], 0.7, 'glow_jade', tone, **FL)


def skull(S, c, s=1.0, r='bone', tone=3, eyes='glow_jade'):
    """a small skull facing us: cranium, cheekbones, jaw, two eye holes (lit jade if eyes)"""
    x, y = c
    S.ellipse((x, y - 0.6 * s), 2.6 * s, 2.3 * s, r, tone, **BNS)
    S.poly([(x - 1.8 * s, y + 0.6 * s), (x + 1.8 * s, y + 0.6 * s), (x + 1.3 * s, y + 2.4 * s), (x - 1.3 * s, y + 2.4 * s)], r, tone - 1, **FL)
    for dx in (-1.0, 1.0):
        S.pix([(x + dx * s - 0.2, y + 0.1 * s)], eyes or 'void', 4 if eyes else 0)
    S.pix([(x, y + 1.2 * s)], 'void', 1)


# ================================================================ the props
def brazier():
    """jade brazier (Crypt Heart 3+): an iron bowl on a stone pillar, soul fire burning in it. 14x26"""
    S = new(14, 26)
    block(S, 4.5, 15, 9.5, 25.5, 1.5)                                         # the pillar
    S.stroke([(4.5, 16.5), (9.5, 16.5)], 0.7, 'stone', 4, **FL)
    block(S, 3.5, 23.5, 10.5, 26, 1.5, tone=2)                                # its foot
    rune(S, (7, 20.5), 0, 3)
    S.poly([(1.5, 10.5), (12.5, 10.5), (11, 14.5), (3, 14.5)], 'iron', 3, **MT)   # the bowl
    S.stroke([(1, 10.5), (13, 10.5)], 1.0, 'iron', 4, **FL)
    for x in (2.6, 11.4): S.pix([(x, 9.6)], 'iron', 4)                        # its lugs
    jade_flame(S, (7, 10.2), h=9.5, w=4.6)
    return S


def banner():
    """crypt banner (Crypt Heart 6+): a black banner on an iron pole, a jade skull on it, its tail torn. 16x50"""
    S = new(16, 50)
    S.stroke([(3, 2), (3, 50)], 1.4, 'iron', 3, **MT)                          # the pole
    S.ellipse((3, 2), 1.2, 1.2, 'iron', 4, **MT)
    S.stroke([(2.4, 5.5), (14.5, 5.5)], 1.0, 'iron', 3, **FL)                  # the crossbar
    S.poly([(3.6, 6), (14.5, 6), (14.5, 30), (12, 33), (11, 30), (9, 35), (7, 31), (5.5, 34), (3.6, 30)], 'cloth', 3, **CL)
    S.stroke([(3.8, 7), (14.2, 7)], 0.8, 'plum', 3, **FL)                      # a plum hem
    S.stroke([(13.8, 8), (13.8, 29)], 0.6, 'cloth', 1, **FL)
    skull(S, (9, 16), 1.15, eyes='glow_jade')
    S.stroke([(6, 21.5), (12, 25.5)], 0.7, 'bone', 3, **FL); S.stroke([(12, 21.5), (6, 25.5)], 0.7, 'bone', 3, **FL)   # crossed bones
    return S


def palisade():
    """bone palisade (Crypt Heart 15+): long bones and stakes lashed together with sinew, skulls spiked on top. 60x46"""
    S = new(60, 46)
    rng = np.random.default_rng(3)
    xs = np.arange(4, 58, 5.2)
    for i, x in enumerate(xs):                                                  # the stakes, back to front
        top = 9 + (i % 3) * 3 + rng.uniform(-1.5, 1.5); lean = rng.uniform(-0.8, 0.8)
        S.stroke([(x + lean, top), (x, 45.5)], 3.2, 'wood' if i % 2 else 'bone', 2 if i % 2 else 3, **BN)
        S.poly([(x + lean - 1.6, top + 1), (x + lean, top - 3), (x + lean + 1.6, top + 1)], 'wood' if i % 2 else 'bone', 3, **FL)
    for y in (22, 36):                                                          # the sinew lashings
        S.stroke([(1.5, y), (58.5, y - 1.5)], 1.3, 'sinew' if 'sinew' in PAL else 'crimson', 2, **FL)
        for x in xs[::2]: S.stroke([(x - 1.6, y - 1.2), (x + 1.6, y + 0.8)], 0.7, 'crimson', 3, **FL)
    for x in xs[1::3]:                                                          # skulls on the tallest
        skull(S, (x, 8), 1.0, eyes='glow_jade')
    for x, y in ((14, 30), (40, 28)): S.stroke([(x - 4, y), (x + 4, y + 2.5)], 1.2, 'bone', 4, **FL)   # bones across
    return S


def well():
    """soul well: a round stone well-head, jade light welling up out of it, a bone winch over it. 30x28"""
    S = new(30, 28)
    S.stroke([(4, 3.5), (4, 17)], 2.0, 'bone', 3, **BN); S.stroke([(26, 3.5), (26, 17)], 2.0, 'bone', 2, **BN)   # the posts: two long bones
    for x in (4, 26): S.ellipse((x, 3.6), 1.5, 1.2, 'bone', 4, **BNS)
    S.stroke([(3, 4.5), (27, 4.5)], 1.6, 'bone', 4, **BN)                       # the winch: a long bone
    S.ellipse((15, 4.5), 2.0, 2.0, 'bone', 3, **BNS)
    S.stroke([(15, 6), (15, 13)], 0.5, 'iron', 2, **FL)                         # the chain
    S.ellipse((15, 16), 11, 3.4, 'glow_jade', 2, **FL)                          # the light inside
    S.ellipse((15, 16), 7, 2.0, 'glow_jade', 4, **FL)
    S.pix([(13, 10), (17, 8), (15, 12), (11, 13), (19, 12)], 'glow_jade', 4)    # motes rising
    W = S.poly([(3, 16), (27, 16), (27, 26), (24, 27.5), (6, 27.5), (3, 26)], 'stone', 3, **ST)   # the well-head's front
    S.stroke([(3, 16), (8, 18.2), (15, 18.8), (22, 18.2), (27, 16)], 1.2, 'stone', 4, **FL)          # its rim
    for x in (8, 15, 22): S.stroke([(x, 19.5), (x, 27)], 0.5, 'stone', 1, **FL)                       # the joints
    S.stroke([(3.5, 22.5), (26.5, 22.5)], 0.5, 'stone', 1, **FL)
    rune(S, (11.5, 22.8), 1, 3); rune(S, (18.5, 22.8), 3, 3)
    return S


def chapel(level5=False):
    """library of ash: a small chapel of the crypt's slate under a teal roof, a jade window; at level 5 a bell tower.
    30x48 (level 5: 30x62)"""
    H = 62 if level5 else 48; S = new(30, H); b = H - 0.5
    if level5:
        block(S, 16, 8, 24, 44, 2)                                              # the tower, rising behind the nave
        S.poly([(15, 8.5), (20, -0.5), (26, 7.5)], 'roof', 3, **ST)
        S.stroke([(20, -0.5), (20, 1.5)], 0.6, 'iron', 4, **FL)
        S.poly([(18.5, 13), (21.5, 13), (21.5, 18), (18.5, 18)], 'glow_jade', 3, **FL); S.pix([(20, 13)], 'glow_jade', 5)
    t = H - 32
    block(S, 3, t + 10, 25, b, 3)                                               # the nave
    S.poly([(1.5, t + 11), (14, t - 1), (26.5, t + 11)], 'roof', 3, **ST)       # the gable and roof
    S.poly([(26.5, t + 11), (14, t - 1), (17, t - 2.5), (29.5, t + 9.5)], 'roof', 1, **FL)
    S.stroke([(1.5, t + 11), (14, t - 1), (26.5, t + 11)], 0.8, 'roof', 4, **FL)
    S.poly([(10, t + 16), (14, t + 12.5), (18, t + 16), (18, t + 26), (10, t + 26)], 'glow_jade', 3, **FL)   # the window
    S.stroke([(14, t + 13), (14, t + 26)], 0.6, 'stone', 1, **FL); S.stroke([(10, t + 20), (18, t + 20)], 0.6, 'stone', 1, **FL)
    S.pix([(12, t + 15.5), (16, t + 18)], 'glow_jade', 5)
    S.poly([(11, b), (11, b - 6), (14, b - 8.5), (17, b - 6), (17, b)], 'void', 1, **FL)   # the door
    for y in (t + 14, t + 22, t + 28): S.stroke([(3.5, y), (9.5, y)], 0.5, 'stone', 2, **FL); S.stroke([(18.5, y + 2), (24.5, y + 2)], 0.5, 'stone', 2, **FL)
    S.scatter((4, t + 4, 25, t + 10), 4, 'bone', (2, 3), seed=7)               # ash drifting off the roof
    return S


def throne():
    """throne of night: a high-backed throne of black slate, skulls on its finials, a jade cushion. 30x44"""
    S = new(30, 44)
    block(S, 6, 2, 22, 32, 3, tone=2)                                           # the high back
    S.poly([(6, 2), (14, -2), (22, 2)], 'stone', 2, **ST)
    for x in (6.5, 21.5): skull(S, (x, 2.5), 0.9)
    S.poly([(9, 7), (19, 7), (19, 27), (9, 27)], 'violet', 1, **CL)             # its inlay
    rune(S, (14, 13), 2, 4); rune(S, (14, 20), 0, 3)
    block(S, 3, 27, 25, 36, 3)                                                  # the seat
    S.poly([(5, 26.5), (23, 26.5), (22, 28.5), (6, 28.5)], 'glow_jade', 2, **FL)   # the cushion's glow
    for x0 in (2, 22): block(S, x0, 22, x0 + 4, 36, 1.5, tone=3)                # the arms
    block(S, 2, 36, 27, 43.5, 3, tone=2)                                        # the dais
    S.stroke([(2, 39.5), (27, 39.5)], 0.5, 'stone', 1, **FL)
    return S


def reliquary():
    """reliquary: a slate shrine with a pointed roof, a relic glowing amber behind its grille. 26x34"""
    S = new(26, 34)
    block(S, 4, 12, 20, 33.5, 3)
    S.poly([(2.5, 13), (12, 2), (21.5, 13)], 'roof', 3, **ST); S.stroke([(2.5, 13), (12, 2), (21.5, 13)], 0.8, 'roof', 4, **FL)
    S.stroke([(12, 2), (12, -0.5)], 0.7, 'iron', 4, **FL)
    S.poly([(7.5, 18), (12, 14.5), (16.5, 18), (16.5, 28), (7.5, 28)], 'void', 1, **FL)    # the niche
    S.ellipse((12, 22.5), 2.6, 3.2, 'glow_ember', 4, **FL); S.pix([(12, 21.5)], 'glow_ember', 5)   # the relic
    for x in (9.5, 12, 14.5): S.stroke([(x, 16.5), (x, 28)], 0.5, 'iron', 3, **FL)          # the grille
    S.stroke([(7.5, 22.5), (16.5, 22.5)], 0.5, 'iron', 3, **FL)
    block(S, 3, 29, 21, 33.5, 2, tone=2)
    return S


def wall_seg(i):
    """bone wall spell segment: a rampart of bones risen from the ground, bound with soul light. 16x28/31/34"""
    H = (28, 31, 34)[i]; S = new(16, H)
    rng = np.random.default_rng(10 + i)
    for k, x in enumerate((2.5, 6, 9.5, 13)):
        top = 3 + rng.uniform(0, 4) + (k % 2) * 2
        S.stroke([(x + rng.uniform(-0.6, 0.6), top), (x, H - 0.5)], 3.0, 'bone', 3 + (k % 2), **BN)
        S.ellipse((x, top), 1.9, 1.5, 'bone', 4, **BNS)
    for y in (H * 0.4, H * 0.72): S.stroke([(0.5, y), (15.5, y - 1)], 0.8, 'glow_jade', 3, **FL)   # the soul bands
    skull(S, (8, H * 0.24), 1.0)
    return S


def stone(i):
    """standing stone (the circle at 5+ and 10+): a rough monolith with a jade rune. 10x18/22/26"""
    H = (18, 22, 26)[i]; S = new(10, H); r = np.random.default_rng(20 + i)
    w0 = 7.5
    S.poly([(1.5, H - 0.5), (1.5 + r.uniform(0, 1), 4), (4, 1 + r.uniform(0, 1.5)), (7, 2.5 + r.uniform(0, 1)), (8.5, H - 0.5)], 'stone', 3, **RUF)
    S.poly([(7, 2.5), (9, 4), (9.3, H - 1), (8.5, H - 0.5)], 'stone', 1, **FL)
    rune(S, (5, H * 0.42), i + 1, 4); rune(S, (5, H * 0.68), i + 2, 3)
    S.stroke([(1, H - 0.8), (9.3, H - 0.8)], 0.8, 'soil', 2, **FL)
    return S


def skullcrown():
    """skull crown on the crypt (Crypt Heart 20): a crown of black iron spikes on the roof ridge, skulls set in it, jade
    eyes. 34x22"""
    S = new(34, 22)
    S.poly([(1, 21.5), (33, 21.5), (31, 15), (3, 15)], 'iron', 2, **MT)          # the band
    for i, x in enumerate(np.linspace(3, 31, 7)):
        h = 13 if i % 3 == 0 else 8
        S.poly([(x - 2, 15.5), (x, 15.5 - h), (x + 2, 15.5)], 'iron', 4, **MT)   # spikes
        S.stroke([(x - 0.4, 15 - h * 0.2), (x - 0.1, 16 - h)], 0.5, 'silver', 4, **FL)
    for x in (9.5, 17, 24.5): skull(S, (x, 17.5), 1.1)
    S.stroke([(1.5, 20), (32.5, 20)], 0.6, 'glow_jade', 3, **FL)
    return S


def grave(i):
    """grave (the graveyard): three headstones, each its own shape, weathered slate. 16x20"""
    S = new(16, 20)
    S.ellipse((8, 19), 7.5, 1.6, 'soil', 2, **FL)
    if i == 0:                                                                  # a round-topped stone
        S.poly([(3, 19), (3, 7), (5, 4), (8, 3), (11, 4), (13, 7), (13, 19)], 'stone', 3, **ST)
        S.poly([(13, 7), (14.5, 7.8), (14.5, 18.6), (13, 19)], 'stone', 1, **FL)
        S.stroke([(8, 7), (8, 13)], 0.8, 'stone', 1, **FL); S.stroke([(6, 9), (10, 9)], 0.8, 'stone', 1, **FL)
    elif i == 1:                                                                # a cross
        S.stroke([(8, 2.5), (8, 19)], 3.0, 'stone', 3, **ST); S.stroke([(3.5, 7), (12.5, 7)], 2.6, 'stone', 3, **ST)
        S.pix([(9.4, 9), (9.4, 13)], 'stone', 1)
    else:                                                                       # a tilted, cracked slab
        S.poly([(3.5, 19), (2.5, 9), (11, 6), (13.5, 18.5)], 'stone', 3, **ST)
        S.stroke([(6, 8.5), (7.5, 12), (6.5, 15)], 0.5, 'stone', 1, **FL)
        S.pix([(10, 10), (10.5, 12)], 'glow_jade', 2)
    return S


def circle():
    """summoning circle under the necromancer: a ring of jade light on the ground with runes around it. 56x16"""
    S = new(56, 16)
    ring = lambda rx, ry, n=48: [(28 + rx * math.cos(2 * math.pi * k / n), 8 + ry * math.sin(2 * math.pi * k / n)) for k in range(n + 1)]
    S.stroke(ring(26.5, 7.0), 1.0, 'glow_jade', 3, **FL)
    S.stroke(ring(19.5, 4.6), 0.8, 'glow_jade', 3, **FL)
    for k in range(8):                                                          # runes between the rings
        a = k / 8 * 2 * math.pi; x, y = 28 + 23 * math.cos(a), 8 + 5.8 * math.sin(a)
        S.pix([(x, y), (x + 0.8, y - 0.6)], 'glow_jade', 4)
    for k in range(5):                                                          # the star inside
        a = -math.pi / 2 + k * 4 * math.pi / 5; b = a + 4 * math.pi / 5
        S.stroke([(28 + 18.5 * math.cos(a), 8 + 4.3 * math.sin(a)), (28 + 18.5 * math.cos(b), 8 + 4.3 * math.sin(b))], 0.6, 'glow_jade', 2, **FL)
    return S


def corpse():
    """a fallen villager on his back, the colour gone from him: grey skin, a dull red tunic, an arm flung up. 26x10"""
    S = new(26, 10)
    S.ellipse((13, 9), 12, 1.2, 'soil', 1, **FL)
    S.stroke([(2.5, 8.2), (9, 7.6)], 2.0, 'cloth', 3, **FL); S.stroke([(3, 6.6), (9, 6.4)], 1.8, 'cloth', 4, **FL)   # the legs
    S.pix([(2, 8.4), (2.4, 6.6)], 'leather', 2)                                 # boots
    S.poly([(8.5, 9), (8.5, 5), (17.5, 4.6), (18.5, 9)], 'crimson', 2, **CL)    # the tunic
    S.stroke([(9, 6.6), (18, 6.4)], 0.6, 'leather', 2, **FL)                    # its belt
    S.ellipse((21.2, 6.6), 2.4, 2.2, 'flesh', 4, **BNS)                         # the head
    S.pix([(22.2, 6.2)], 'void', 1)
    S.stroke([(13, 5), (15.5, 2.4)], 1.2, 'crimson', 2, **FL); S.ellipse((16, 2.1), 0.9, 0.8, 'flesh', 4, **FL)   # an arm up
    return S


def bones():
    """bone pile: a skull and long bones in a heap. 18x8"""
    S = new(18, 8)
    S.ellipse((9, 7), 8, 1, 'soil', 1, **FL)
    S.stroke([(1.5, 6.5), (11, 4.5)], 1.4, 'bone', 3, **BN); S.stroke([(6, 7), (16.5, 5.5)], 1.4, 'bone', 4, **BN)
    for p in ((1.5, 6.5), (11, 4.5), (6, 7), (16.5, 5.5)): S.ellipse(p, 1.0, 0.9, 'bone', 4, **BNS)
    skull(S, (9, 4), 0.85, eyes=None)
    return S


def mound():
    """grave mound summons rise from: fresh dark earth, a glint of jade in it. 18x6"""
    S = new(18, 6)
    S.poly([(0.5, 5.8), (3, 3), (7, 1.2), (12, 1.4), (15.5, 3), (17.5, 5.8)], 'soil', 3, **ST)
    S.pix([(6, 3), (11, 2.6), (13.5, 4)], 'soil', 4); S.pix([(9, 3.5)], 'glow_jade', 3)
    return S


# ================================================================ new buildings (ALPHA_SYSTEMS row 13, UNLOCK_PLAN days 1, 4, 7)
def plague_lab():
    """Plague Lab (day 4): a squat slate workshop under a teal roof, a crooked chimney leaking bile smoke, a bile-lit
    window, glass vats and a still beside it. 34x50"""
    S = new(34, 50)
    S.stroke([(23, 9), (22.5, 18)], 3.2, 'stone', 2, **ST)                     # the chimney
    S.poly([(20.8, 9.5), (25.2, 9.5), (25, 7.5), (21, 7.5)], 'stone', 4, **FL)
    for i, (x, y, r) in enumerate(((23.5, 5.6, 1.4), (25.2, 3.0, 1.8), (23.2, 0.9, 1.3))):     # bile smoke
        S.ellipse((x, y), r, r * 0.8, 'glow_bile', 2 + (i == 0), **FL)
    block(S, 3, 22, 25, 49.5, 3)                                              # the workshop
    S.poly([(1.5, 23), (13, 12), (24.5, 23)], 'roof', 3, **ST); S.stroke([(1.5, 23), (13, 12), (24.5, 23)], 0.8, 'roof', 4, **FL)
    S.poly([(24.5, 23), (13, 12), (16, 10.5), (27.5, 21.5)], 'roof', 1, **FL)
    S.poly([(6, 28), (12, 28), (12, 35), (6, 35)], 'glow_bile', 3, **FL)      # the window, lit sickly green
    S.stroke([(9, 28), (9, 35)], 0.6, 'stone', 1, **FL); S.pix([(7, 29), (10.5, 31)], 'glow_bile', 5)
    S.poly([(15, 49.5), (15, 38), (21, 38), (21, 49.5)], 'wood', 2, **CL)     # the door, hatched with iron
    for y in (40.5, 45): S.stroke([(15, y), (21, y)], 0.6, 'iron', 3, **FL)
    S.stroke([(26, 37), (32, 37)], 1.0, 'wood', 3, **FL)                      # a shelf outside, on two stakes
    for x in (26.5, 31.5): S.stroke([(x, 37), (x, 49.5)], 0.9, 'wood', 2, **FL)
    for x, h, c in ((27.6, 5, 3), (30.4, 4, 4)):                              # glass vats on it, bile inside
        S.poly([(x - 1.2, 36.4), (x - 1.2, 36.4 - h), (x + 1.2, 36.4 - h), (x + 1.2, 36.4)], 'glow_bile', c, **FL)
        S.stroke([(x - 1.4, 36.2 - h), (x + 1.4, 36.2 - h)], 0.5, 'silver', 4, **FL)
    S.ellipse((29, 47.5), 2.6, 2.2, 'iron', 3, **MT)                          # a still, its coil
    S.stroke([(29, 45.5), (31.5, 43.5), (33, 45)], 0.6, 'metal', 4, **FL)
    S.pix([(5, 47), (8, 48.2)], 'glow_bile', 2)                               # spilt bile
    return S


def mausoleum():
    """Mausoleum (day 7): a columned tomb of pale grave-stone with a stepped roof, the house of the raised champions:
    banners of the beaten hung between the columns, a jade light inside the bronze door. 40x52"""
    S = new(40, 52)
    S.poly([(4, 16), (20, 4), (36, 16)], 'stone', 4, **ST)                    # the pediment
    S.poly([(8, 14.5), (20, 6.8), (32, 14.5)], 'stone', 3, **FL)
    skull(S, (20, 11.5), 1.0)
    S.stroke([(3, 16.5), (37, 16.5)], 1.6, 'stone', 5, **FL)                 # the cornice
    block(S, 4, 17.5, 36, 45, 2.5, tone=2, top=False)                         # the cella behind the columns
    S.poly([(16, 45), (16, 28), (20, 24.5), (24, 28), (24, 45)], 'gold', 0, **FL)   # the bronze door
    S.poly([(17.2, 45), (17.2, 29), (20, 26.5), (22.8, 29), (22.8, 45)], 'glow_jade', 2, **FL)  # ajar: light inside
    S.stroke([(20, 27), (20, 45)], 0.6, 'gold', 1, **FL)
    for i, x in enumerate((7, 12.5, 27.5, 33)):                               # the columns
        S.stroke([(x, 18), (x, 44.5)], 3.0, 'stone', 4, **ST)
        S.poly([(x - 2.2, 17.5), (x + 2.2, 17.5), (x + 1.6, 19.5), (x - 1.6, 19.5)], 'stone', 5, **FL)
        S.poly([(x - 2.2, 44.5), (x + 2.2, 44.5), (x + 2.2, 46), (x - 2.2, 46)], 'stone', 4, **FL)
    for x0, col in ((8.4, 'crimson'), (28.9, 'frost' if 'frost' in PAL else 'violet')):      # banners of the beaten
        S.poly([(x0, 21), (x0 + 3.2, 21), (x0 + 3.2, 33), (x0 + 1.6, 31.5), (x0, 33)], col, 3, **CL)
    for k in range(3): block(S, 2 - k * 1, 46 + k * 2, 38 + k * 1 - 2, 48 + k * 2, 1.5, tone=3 - k % 2)   # the steps
    return S


def catacomb_door(open_=False):
    """the sealed catacomb door on the crypt grounds (day 1 tease, the entrance from day 9): a slab door sunk into a
    mound under a stone lintel, chained and sealed with a jade seal; opened, the slab is gone and stairs lead down into
    the soul light. 36x30"""
    S = new(36, 30)
    S.poly([(0.5, 29.5), (3, 20), (9, 13), (18, 10.5), (27, 13), (33, 20), (35.5, 29.5)], 'soil', 4, **RUF)   # the mound
    S.scatter((4, 14, 32, 28), 10, 'soil', (4,), seed=5)
    block(S, 9, 14, 27, 17.5, 2, tone=4)                                      # the lintel
    rune(S, (14, 15.8), 1, 3); rune(S, (18, 15.8), 2, 3); rune(S, (22, 15.8), 3, 3)
    for x in (9.5, 24.5): block(S, x, 17.5, x + 2.5, 29.5, 1.5, tone=3)       # the jambs
    if not open_:
        S.poly([(12, 17.5), (24.5, 17.5), (24.5, 29.5), (12, 29.5)], 'stone', 2, **ST)   # the slab
        S.stroke([(12.5, 23.5), (24, 23.5)], 0.5, 'stone', 1, **FL)
        S.stroke([(11, 19), (25.5, 28)], 1.0, 'iron', 4, **FL); S.stroke([(25.5, 19), (11, 28)], 1.0, 'iron', 4, **FL)   # chains
        S.ellipse((18.2, 23.5), 2.6, 2.6, 'glow_jade', 2, **FL); S.ellipse((18.2, 23.5), 1.4, 1.4, 'glow_jade', 4, **FL)   # the seal
        S.pix([(18.2, 23.5)], 'glow_jade', 5)
    else:
        S.poly([(12, 17.5), (24.5, 17.5), (24.5, 29.5), (12, 29.5)], 'void', 1, **FL)    # the dark inside
        for k in range(4):                                                    # stairs going down, lit from below
            y = 29.5 - k * 2.4; S.poly([(12 + k * 0.6, y), (24.5 - k * 0.6, y), (24.5 - k * 0.6, y - 0.9), (12 + k * 0.6, y - 0.9)], 'stone', 3 - k // 2, **FL)
        S.ellipse((18.2, 19.5), 4.5, 2.0, 'glow_jade', 1, **FL); S.pix([(17, 19.5), (19.5, 20)], 'glow_jade', 3)
        S.poly([(25, 29.5), (30, 22), (34, 24), (30, 29.5)], 'stone', 2, **ST)  # the slab, pushed aside
        S.stroke([(26, 28), (30.5, 23.5)], 0.6, 'iron', 3, **FL)
    return S


# ================================================================ upgrade stages (MGDD "Visual evolution": bigger silhouettes,
# more torches, banners, runes, spires). Stage 1 is the building above; stages 2 and 3 draw it on a bigger canvas and add
# to it, behind (back) and in front (front), in the base design's own coordinates (y < 0 is above the old top).
def staged(base, W, H, back=None, front=None):
    global CANVAS
    CANVAS = (W, H)
    try:
        S = base(); n = len(S.shapes)
        if back: back(S); S.shapes = S.shapes[n:] + S.shapes[:n]
        if front: front(S)
    finally: CANVAS = None
    return S


def torch(S, x, y, h=6):
    """an iron torch stand with a jade flame"""
    S.stroke([(x, y), (x, y - h)], 0.9, 'iron', 3, **FL); S.stroke([(x - 1, y - h), (x + 1, y - h)], 0.8, 'iron', 4, **FL)
    jade_flame(S, (x, y - h - 0.2), h=4.5, w=1.8)


def pennant(S, x, top, L=10, col='cloth'):
    S.stroke([(x, top), (x, top + L + 6)], 0.8, 'iron', 3, **FL)
    S.poly([(x + 0.4, top + 0.5), (x + 4.5, top + 1.5), (x + 3, top + 3.5), (x + 4.5, top + 5.5), (x + 0.4, top + 6)], col, 3, **CL)


def well_2():
    """soul well, stage 2: a little teal roof over it on its bone posts, a jade lantern hanging from the beam"""
    def front(S):
        S.poly([(1, 4), (15, -5), (29, 4)], 'roof', 3, **ST); S.stroke([(1, 4), (15, -5), (29, 4)], 0.8, 'roof', 4, **FL)
        S.stroke([(15, 6), (15, 8)], 0.5, 'iron', 3, **FL); S.ellipse((15, 9.5), 1.4, 1.8, 'glow_jade', 4, **FL)
    return staged(well, 32, 36, front=front)


def well_3():
    """stage 3: a ring of skulls round the well-head, a pillar of soul light rising out of it, torches either side"""
    def back(S):
        S.poly([(10, 16), (12, -8), (18, -8), (20, 16)], 'glow_jade', 2, **FL); S.poly([(13, 16), (14, -6), (16, -6), (17, 16)], 'glow_jade', 4, **FL)
    def front(S):
        S.poly([(1, 4), (15, -5), (29, 4)], 'roof', 3, **ST); S.stroke([(1, 4), (15, -5), (29, 4)], 0.8, 'roof', 4, **FL)
        for x in (6, 11.5, 18.5, 24): skull(S, (x, 18.5), 0.75)
        torch(S, -2, 27.5, 8); torch(S, 32, 27.5, 8)
    return staged(well, 40, 44, back=back, front=front)


def reliq_2():
    """reliquary, stage 2: a taller gilded spire, gold trim on the roof, candles burning at its foot"""
    def back(S):
        S.poly([(10, 4), (12, -7), (14, 4)], 'roof', 3, **ST)
    def front(S):
        S.stroke([(2.5, 13), (12, 2), (21.5, 13)], 0.6, 'gold', 2, **FL); S.pix([(12, -7.5)], 'gold', 3)
        for x in (1.5, 22.5): S.stroke([(x, 33.5), (x, 30)], 1.1, 'bone', 4, **FL); S.pix([(x, 29.2)], 'glow_ember', 4)
    return staged(reliquary, 30, 46, back=back, front=front)


def reliq_3():
    """stage 3: side niches added, each with a relic of its own, the spire tipped with a jade star"""
    def back(S):
        S.poly([(10, 4), (12, -9), (14, 4)], 'roof', 3, **ST)
        for x0 in (-6, 21): block(S, x0, 18, x0 + 9, 33.5, 1.5, tone=2); S.poly([(x0 - 0.5, 18.5), (x0 + 4.5, 13), (x0 + 9.5, 18.5)], 'roof', 3, **ST)
    def front(S):
        S.stroke([(2.5, 13), (12, 2), (21.5, 13)], 0.6, 'gold', 2, **FL)
        for x in (-1.5, 25.5): S.poly([(x - 2, 30), (x - 2, 23), (x, 21), (x + 2, 23), (x + 2, 30)], 'void', 1, **FL); S.pix([(x, 26)], 'glow_ember', 4); S.pix([(x, 25)], 'glow_ember', 3)
        S.pix([(12, -9.5), (11, -9), (13, -9), (12, -8.5)], 'glow_jade', 5)
    return staged(reliquary, 42, 48, back=back, front=front)


def throne_2():
    """throne of night, stage 2: its back grown taller with iron spikes, black banners hung either side"""
    def back(S):
        for x in (8, 11, 14, 17, 20): S.poly([(x - 1.3, 2), (x, -6 - (x == 14) * 4), (x + 1.3, 2)], 'iron', 4, **MT)
        for x in (-1, 27): pennant(S, x, 4, 14, col='violet')
    return staged(throne, 38, 54, back=back)


def throne_3():
    """stage 3: an arch of great bones over it, a skull at its crown, braziers burning at the dais"""
    def back(S):
        for x in (8, 11, 14, 17, 20): S.poly([(x - 1.3, 2), (x, -6 - (x == 14) * 4), (x + 1.3, 2)], 'iron', 4, **MT)
        S.stroke([(-3, 43), (-4, 10), (2, -6), (14, -13), (26, -6), (32, 10), (31, 43)], 3.2, 'bone', 3, **BN)
        skull(S, (14, -13), 1.3)
    def front(S):
        for x in (-2, 30): torch(S, x, 43.5, 7)
    return staged(throne, 46, 62, back=back, front=front)


def library_3():
    """library of ash, stage 3: the tower and a side wing of stacked shelves under its own roof, more windows lit, ash
    blowing off the roofs"""
    def back(S):
        block(S, -8, 44, 4, 61.5, 2, tone=2)
        S.poly([(-9.5, 44.5), (-2, 37), (5.5, 44.5)], 'roof', 3, **ST)
    def front(S):
        S.poly([(-5, 49), (0, 49), (0, 55), (-5, 55)], 'glow_jade', 3, **FL); S.stroke([(-2.5, 49), (-2.5, 55)], 0.5, 'stone', 1, **FL)
        S.pix([(20, 15.5)], 'glow_jade', 5); S.scatter((14, -6, 28, 4), 4, 'bone', (2, 3), seed=9)
        S.pix([(20, -1.5), (20, -3)], 'glow_jade', 4)
    return staged(lambda: chapel(True), 42, 66, back=back, front=front)


def plaguelab_2():
    """Plague Lab, stage 2: a big copper vat on legs beside it, a pipe from the roof into it, more bile smoke"""
    def back(S):
        S.ellipse((38, 34), 6, 7, 'rust', 3, **MT); S.stroke([(34, 40), (34, 49.5)], 0.9, 'iron', 2, **FL); S.stroke([(42, 40), (42, 49.5)], 0.9, 'iron', 2, **FL)
    def front(S):
        S.stroke([(24, 20), (31, 20), (36, 27.5)], 1.0, 'rust', 4, **FL)
        S.ellipse((38, 28.5), 4.5, 1.4, 'glow_bile', 3, **FL)
        for x, y, r in ((26.5, -3.5, 2.0), (24, -6, 1.4)): S.ellipse((x, y), r, r * 0.8, 'glow_bile', 2, **FL)
    return staged(plague_lab, 46, 56, back=back, front=front)


def plaguelab_3():
    """stage 3: a glasshouse on its roof full of sickly light, the vat bubbling, a second chimney"""
    def back(S):
        S.ellipse((38, 34), 6, 7, 'rust', 3, **MT); S.stroke([(34, 40), (34, 49.5)], 0.9, 'iron', 2, **FL); S.stroke([(42, 40), (42, 49.5)], 0.9, 'iron', 2, **FL)
        S.stroke([(6, 14), (6, 4)], 2.6, 'stone', 2, **ST)
        S.ellipse((6, 1.5), 1.6, 1.2, 'glow_bile', 2, **FL)
    def front(S):
        S.stroke([(24, 20), (31, 20), (36, 27.5)], 1.0, 'rust', 4, **FL)
        S.ellipse((38, 28.5), 4.5, 1.4, 'glow_bile', 4, **FL); S.pix([(36, 26.5), (39.5, 25.5), (38, 24)], 'glow_bile', 5)
        S.poly([(8, 18), (10, 11), (17, 11), (19, 18)], 'glow_bile', 2, **FL)          # the glasshouse
        for x in (10.5, 13.5, 16.5): S.stroke([(x, 11), (x - 0.5, 18)], 0.4, 'iron', 3, **FL)
        S.stroke([(10, 11), (17, 11)], 0.5, 'iron', 3, **FL)
    return staged(plague_lab, 46, 58, back=back, front=front)


def mausoleum_2():
    """Mausoleum, stage 2: stone mourners on the roof corners, jade braziers on the steps"""
    def front(S):
        for x in (4.5, 35.5):
            S.stroke([(x, 15.5), (x, 9)], 2.6, 'stone', 4, **ST); S.ellipse((x, 8), 1.4, 1.5, 'stone', 4, **ST)
            S.poly([(x - 1.8, 15.5), (x - 1.2, 10), (x + 1.2, 10), (x + 1.8, 15.5)], 'stone', 3, **CL)
        for x in (2, 38): torch(S, x, 51.5, 6)
    return staged(mausoleum, 46, 56, front=front)


def mausoleum_3():
    """stage 3: a domed second storey rising behind the pediment with jade lancet windows, the mourners, the braziers"""
    def back(S):
        block(S, 9, -2, 31, 16, 2, tone=2)
        S.poly([(8, -2), (10, -8), (15, -12), (20, -13.5), (25, -12), (30, -8), (32, -2)], 'roof', 3, **ST)
        S.stroke([(20, -13.5), (20, -18)], 0.7, 'iron', 4, **FL); S.pix([(20, -18.5)], 'glow_jade', 5)
        for x in (13, 20, 27): S.poly([(x - 1.3, 12), (x - 1.3, 3), (x, 1.2), (x + 1.3, 3), (x + 1.3, 12)], 'glow_jade', 3, **FL)
    def front(S):
        for x in (4.5, 35.5):
            S.stroke([(x, 15.5), (x, 9)], 2.6, 'stone', 4, **ST); S.ellipse((x, 8), 1.4, 1.5, 'stone', 4, **ST)
            S.poly([(x - 1.8, 15.5), (x - 1.2, 10), (x + 1.2, 10), (x + 1.8, 15.5)], 'stone', 3, **CL)
        for x in (2, 38): torch(S, x, 51.5, 6)
    return staged(mausoleum, 48, 72, back=back, front=front)


PROPS = dict(brazier=brazier, banner=banner, palisade=palisade, well=well, chapel=lambda: chapel(False), chapel2=lambda: chapel(True),
             throne=throne, reliq=reliquary, wseg0=lambda: wall_seg(0), wseg1=lambda: wall_seg(1), wseg2=lambda: wall_seg(2),
             stone0=lambda: stone(0), stone1=lambda: stone(1), stone2=lambda: stone(2), skullcrown=skullcrown,
             grave0=lambda: grave(0), grave1=lambda: grave(1), grave2=lambda: grave(2), circle=circle, corpse=corpse, bones=bones, mound=mound,
             plaguelab=plague_lab, mausoleum=mausoleum, catadoor=lambda: catacomb_door(False), catadoor_open=lambda: catacomb_door(True),
             well_2=well_2, well_3=well_3, reliq_2=reliq_2, reliq_3=reliq_3, throne_2=throne_2, throne_3=throne_3, chapel3=library_3,
             plaguelab_2=plaguelab_2, plaguelab_3=plaguelab_3, mausoleum_2=mausoleum_2, mausoleum_3=mausoleum_3)
SIZE = dict(brazier=(14, 26), banner=(16, 50), palisade=(60, 46), well=(30, 28), chapel=(30, 48), chapel2=(30, 62), throne=(30, 44),
            reliq=(26, 34), wseg0=(16, 28), wseg1=(16, 31), wseg2=(16, 34), stone0=(10, 18), stone1=(10, 22), stone2=(10, 26),
            skullcrown=(34, 22), grave0=(16, 20), grave1=(16, 20), grave2=(16, 20), circle=(56, 16), corpse=(26, 10), bones=(18, 8), mound=(18, 6),
            plaguelab=(34, 50), mausoleum=(40, 52), catadoor=(36, 30), catadoor_open=(36, 30),
            well_2=(32, 36), well_3=(40, 44), reliq_2=(30, 46), reliq_3=(42, 48), throne_2=(38, 54), throne_3=(46, 62), chapel3=(42, 66),
            plaguelab_2=(46, 56), plaguelab_3=(46, 58), mausoleum_2=(46, 56), mausoleum_3=(48, 72))


def draw(key):
    S = PROPS[key](); img, em = S.render(**STYLE)
    w, h = SIZE[key]; img, em = img.crop((1, 1, w + 1, h + 1)), em.crop((1, 1, w + 1, h + 1))     # the renderer pads 1 px
    assert img.size == SIZE[key], (key, img.size)
    return img, em


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    for k in sys.argv[2:] or list(PROPS):
        img, em = draw(k); img.save(f'{out}/{k}.png'); em.save(f'{out}/{k}_e.png')
    print(len(sys.argv[2:] or PROPS), 'props')
