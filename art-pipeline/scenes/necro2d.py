"""The necromancer, drawn: 2D pixel-art versions built with pixel/drawn.py (no 3D render).
usage: python scenes/necro2d.py <out dir> [name ...]"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from pixel.drawn import Sprite, preview

JADE = ('#126a52', '#22a07c', '#3ad6a4', '#8cffd8')


# ---------------------------------------------------------------- A: the original, grown up
def original_plus():
    """the in-game design kept (hood, spiked white crown, pale face, grey pauldron, jade-lined cape, buttoned robe,
    jade orb staff) but drawn about 7 heads tall with sharper shapes"""
    S = Sprite(60, 74, dict(
        robe=('#0c1014', '#162026', '#22303a', '#30424c', '#46606a'),
        hood=('#0a0d12', '#141c24', '#202c36', '#2e3e4a', '#42566a'),
        glow_lining=JADE, glow_eye=('#46ffc4', '#46ffc4', '#9affe0', '#e0fff4'),
        skin=('#4a3c40', '#8a7a7a', '#b8aaa4', '#ded2c8', '#f4ece4'),
        bone=('#4c4c58', '#8c8c9c', '#c4c4d0', '#e8e8f0', '#ffffff'),
        metal=('#2a2e36', '#4a505c', '#727a88', '#a0a8b4', '#cfd6de'),
        belt=('#1e1612', '#3a2a20', '#5a4232', '#7a5e46'),
        staff=('#0e1414', '#1c2a28', '#2e4440', '#44625c', '#60887e'),
    ))
    # cape behind, its jade lining showing along the trailing edge
    S.poly([(25, 22), (21, 30), (15, 44), (9, 60), (5, 72), (20, 72), (21, 44), (24, 30)], 'robe', 1, dark=0.5)
    S.poly([(22, 27), (17, 40), (11, 56), (6, 72), (10, 72), (14, 58), (19, 42), (23, 31)], 'glow_lining', 2)
    S.poly([(21, 32), (16, 46), (12, 60), (10, 72), (11, 72), (14, 60), (18, 46)], 'glow_lining', 1)
    # far arm reaching to the staff
    S.limb((37, 27), (41, 35), 5, 5, 'robe', 1)
    S.limb((41, 35), (45, 39), 5, 6, 'robe', 1)
    # robe
    S.poly([(23, 25), (36, 24), (38, 30), (37, 41), (39, 56), (42, 72), (19, 72), (20, 56), (21, 42), (21, 31)], 'robe', 2)
    S.poly([(32, 45), (34, 45), (37, 72), (34, 72)], 'robe', 1, shade='flat', line=False)                 # front opening shadow
    S.poly([(21, 41), (37, 40), (37, 43), (21, 44)], 'belt', 2, cast=1)
    S.pix([(30, 41), (30, 42)], 'metal', 4)
    S.pix([(35, 49), (35, 54), (36, 59), (36, 64)], 'bone', 3)
    # near arm hanging, a wisp of jade in the hand
    S.limb((24, 27), (21, 37), 6, 6, 'robe', 2, cast=1, group='narm')
    S.limb((21, 37), (23, 45), 6, 8, 'robe', 2, cast=1, group='narm')
    S.ellipse((24, 47.5), 2, 2, 'skin', 2)
    S.ellipse((23, 51), 1.6, 2.2, 'glow_lining', 3)
    # pauldron
    S.poly([(18, 25), (23, 21), (29, 22), (29, 27), (23, 30), (18, 29)], 'metal', 2, cast=1)
    S.poly([(20, 22), (19, 17), (23, 21)], 'metal', 3)
    # staff
    S.limb((46, 18), (46, 72), 2, 2, 'staff', 3, cap=False, lit=0)
    S.stroke([(46, 19), (42, 15), (42, 9)], 1.4, 'staff', 3, shade='flat')
    S.stroke([(46, 19), (50, 15), (50, 9)], 1.4, 'staff', 3, shade='flat')
    S.ellipse((46, 11.5), 3.6, 3.6, 'glow_eye', 1)
    S.ellipse((45, 10.5), 1.4, 1.4, 'glow_eye', 3)
    S.limb((43, 38), (47, 38), 3, 3, 'skin', 2)                                     # fist over the staff
    # head: hood, face, crown behind
    for x, tip in ((24, 6), (27, 3), (30, 1), (33, 3), (36, 6)):
        S.poly([(x - 1.4, 13), (x, tip), (x + 1.4, 13)], 'bone', 3, lit=1, dark=0.5)
    S.poly([(30, 8), (25, 10), (23, 15), (23, 21), (26, 24), (36, 24), (38, 19), (37, 12), (34, 9)], 'hood', 2, cast=1)
    S.poly([(32, 13), (36, 13), (37.5, 17), (36, 22), (33, 23), (31, 18)], 'skin', 3, lit=0, dark=0.62)
    S.poly([(30, 11), (37, 11), (37, 14), (31, 14)], 'hood', 2, cast=2, line=False)         # brow of the hood over the face
    S.pix([(33, 16), (36, 16)], 'glow_eye', 2)
    S.pix([(37, 18)], 'skin', 2)
    return S


# ---------------------------------------------------------------- B: Duelyst-like hero
def soulbinder(k=1.0):
    """heroic and angular: a wide stance, a half skull mask under a horned hood, bone pauldron, split robe over armoured
    legs, a scythe-staff behind, a spell in the raised hand; magic rim light from behind, sel-out outline"""
    S = Sprite(66, 78, dict(
        robe=('#0e0a16', '#1c1428', '#2c2040', '#40305a', '#5a4678'),
        cloth=('#140c10', '#2a141c', '#46202c', '#6a2e3c', '#8e4250'),
        bone=('#4a4440', '#8a8276', '#c4baa8', '#e8e0d0', '#fffaf0'),
        metal=('#1a1c24', '#30343e', '#4c5260', '#6e7686', '#98a0ae'),
        gold=('#3a2410', '#7a5220', '#b88a34', '#e8c058', '#fff0a0'),
        glow_magic=('#1a8a68', '#2ed0a0', '#62ffd0', '#c4fff0'),
        shaft=('#100c0c', '#241a18', '#3a2c26', '#56443a'),
    ), rim=((-1.0, -0.15), 'glow_magic', 1, 1), k=k)
    G = 'glow_magic'
    # cape swirling back, tattered
    S.poly([(27, 22), (19, 25), (11, 32), (5, 43), (2, 56), (6, 54), (4, 64), (9, 60), (9, 71), (14, 63), (18, 72), (21, 61), (25, 40)],
           'robe', 1, dark=0.45, rim=True)
    # scythe-staff behind the body
    S.limb((15, 73), (31, 6), 2, 2, 'shaft', 2, cap=False, lit=0)
    S.poly([(31, 5), (26, 2), (18, 2), (11, 6), (6, 13), (12, 9), (19, 6.5), (27, 7.5)], 'metal', 3, dark=0.5, rim=True)
    # legs: far leg back, near leg forward through the split robe
    S.limb((33, 46), (37, 58), 5, 4, 'metal', 1); S.limb((37, 58), (39, 70), 4, 3, 'metal', 1)
    S.poly([(36, 69), (40, 69), (45, 73), (36, 74)], 'metal', 1)
    S.limb((27, 46), (24, 58), 5, 4, 'metal', 2, cast=1); S.limb((24, 58), (23, 70), 4, 3, 'metal', 2)
    S.poly([(21, 69), (25, 69), (30, 73), (20, 74)], 'metal', 2)
    S.poly([(22, 56), (26, 55), (27, 59), (24, 62)], 'gold', 3)
    # skirt panels: back panel and a tabard between the legs
    S.poly([(22, 43), (30, 44), (27, 54), (21, 68), (13, 70), (17, 54)], 'robe', 2, rim=True)
    S.poly([(29, 44), (34, 44), (35, 62), (32, 67), (29, 62)], 'cloth', 2)
    S.poly([(29, 61), (32, 66), (35, 61), (35, 63), (32, 68), (29, 63)], 'gold', 3, shade='flat')
    # far arm raised forward, casting
    S.limb((36, 25), (42, 31), 5, 5, 'robe', 1); S.limb((42, 31), (48, 26), 5, 4, 'robe', 1)
    S.poly([(46, 24), (50, 22), (51, 25), (48, 28)], 'bone', 2)
    # torso, sash
    S.poly([(23, 24), (36, 23), (39, 30), (36, 45), (23, 46), (21, 34)], 'robe', 2, cast=1, rim=True)
    S.poly([(27, 26), (34, 25), (33, 38), (29, 40), (27, 36)], 'cloth', 2)
    for y in (29, 32, 35): S.stroke([(28, y), (33, y - 0.5)], 1, 'bone', 3, shade='flat')
    S.poly([(22, 42), (37, 41), (37, 45), (22, 46)], 'gold', 2, cast=1)
    S.stroke([(23, 44), (18, 50), (16, 58)], [2.4, 2, 1], 'cloth', 2)
    S.stroke([(24, 45), (21, 53), (21, 60)], [2.2, 1.8, 1], 'cloth', 1)
    # near arm gripping the staff
    S.limb((24, 27), (21, 36), 6, 5, 'robe', 2, cast=1, rim=True); S.limb((21, 36), (23, 41), 5, 5, 'robe', 2)
    S.ellipse((23.5, 41), 2.2, 2, 'bone', 2)
    # bone pauldron with spikes
    S.poly([(16, 25), (21, 19), (29, 21), (28, 27), (21, 31), (16, 29)], 'bone', 2, cast=1, dark=0.5)
    S.poly([(17, 22), (11, 14), (20, 19)], 'bone', 3); S.poly([(21, 20), (17, 10), (24, 19)], 'bone', 3)
    S.stroke([(17, 27), (27, 24)], 1, 'gold', 3, shade='flat')
    # head: high collar, horned hood, half skull mask
    S.poly([(25, 23), (25, 16), (29, 19), (35, 18), (38, 15), (38, 23), (33, 25)], 'robe', 3, rim=True)
    S.poly([(29, 3), (25, 8), (24, 15), (27, 20), (35, 20), (37.5, 13), (35, 8)], 'robe', 2, cast=1, rim=True)
    S.poly([(31, 11), (36, 11), (37.5, 15), (36, 19), (33, 20), (30.5, 15)], 'bone', 3, lit=1)
    S.poly([(30.5, 9), (37, 9), (37, 12), (31, 12)], 'robe', 2, cast=1, line=False)
    S.poly([(31.5, 13), (37, 13), (37, 15), (31.5, 15)], 'metal', 0, shade='flat', line=False)
    S.pix([(33, 14), (36, 14)], G, 3); S.pix([(33, 18), (35, 18)], 'bone', 1)
    # the spell
    S.ellipse((52, 21), 3.2, 3.2, G, 2); S.ellipse((51.5, 20.5), 1.3, 1.3, G, 3)
    S.pix([(56, 18), (49, 16), (55, 25), (58, 21), (53, 14)], G, 2)
    return S


soulbinder.style = dict(outline='selout', selout_k=2, halo=0.25)


def soulbinder_large(): return soulbinder(1.5)


soulbinder_large.style = soulbinder.style


# ---------------------------------------------------------------- C: ink, but a person
def ink_walker():
    """the ink look with real anatomy: a striding figure with legs, hands and a skull mask, one ink with lit edges,
    a moonlit cut-out line, jade fire on the staff"""
    S = Sprite(62, 78, dict(
        ink=('#07080e', '#11141e', '#1c2232', '#2a3348'),
        bone=('#6e685e', '#b8b2a4', '#e4ded0', '#faf6ec'),
        glow_fire=('#18946c', '#34e0aa', '#86ffd8', '#e0fff6'),
    ))
    I = dict(shade='rim', lit=1)
    S.stroke([(23, 46), (15, 56), (9, 62), (4, 61)], [3, 2.5, 1.6, 1], 'ink', 1, **I)                # smoke from the coat
    S.poly([(26, 42), (31, 44), (22, 58), (13, 67), (8, 65), (16, 54)], 'ink', 1, **I)                # coat tail flying back
    S.limb((28, 45), (24, 57), 5, 4, 'ink', 1, **I); S.limb((24, 57), (20, 70), 4, 3, 'ink', 1, **I)
    S.poly([(18, 69), (22, 69), (23, 74), (14, 74)], 'ink', 1, **I)
    S.limb((34, 26), (39, 33), 4, 4, 'ink', 1, **I); S.limb((39, 33), (43, 36), 4, 3, 'ink', 1, **I)  # far arm to the staff
    S.limb((44, 9), (44, 76), 1.8, 1.8, 'ink', 2, cap=False, **I)
    S.poly([(42, 9), (46, 9), (47, 12), (41, 12)], 'ink', 1, **I)
    S.poly([(44, 0), (41.5, 5), (42, 9), (46, 9), (46.5, 5)], 'glow_fire', 1)
    S.poly([(44, 3), (43, 6), (44, 8.5), (45, 6)], 'glow_fire', 3)
    S.pix([(47, 2), (41, 3)], 'glow_fire', 1)
    S.poly([(24, 24), (34, 23), (36, 30), (34, 44), (26, 45), (23, 34)], 'ink', 1, cast=1, **I)        # torso
    S.poly([(30, 43), (35, 43), (37, 52), (33, 54)], 'ink', 1, **I)
    S.limb((29, 45), (34, 57), 5, 4, 'ink', 2, **I); S.limb((34, 57), (35, 70), 4, 3, 'ink', 2, **I)  # near leg forward
    S.poly([(33, 69), (37, 69), (42, 72), (42, 74), (33, 74)], 'ink', 2, **I)
    S.limb((24, 26), (19, 35), 5, 4, 'ink', 2, **I); S.limb((19, 35), (15, 41), 4, 3, 'ink', 2, **I)  # near arm trailing
    S.pix([(13, 43), (14, 44), (15, 44), (12, 42)], 'bone', 2)
    S.stroke([(13, 44), (9, 47), (6, 46)], [1.4, 1, 0.8], 'ink', 1, **I)
    S.ellipse((42.5, 36.5), 1.6, 1.6, 'bone', 2)
    S.stroke([(26, 10), (20, 8), (15, 10), (11, 9)], [3.2, 2.4, 1.6, 0.9], 'ink', 1, **I)            # hood tail
    S.poly([(29, 7), (25, 11), (24, 17), (27, 23), (35, 23), (37, 16), (35, 10)], 'ink', 1, cast=1, **I)
    S.poly([(31, 13), (36, 13), (37.5, 17), (36, 21), (33, 22), (31, 18)], 'bone', 2, lit=1, dark=0.62)
    S.poly([(30.5, 11), (37, 11), (37, 13.5), (31, 13.5)], 'ink', 1, cast=1, line=False, shade='flat')
    S.pix([(33, 15), (36, 15)], 'ink', 0); S.pix([(33, 16), (36, 16)], 'glow_fire', 2); S.pix([(34, 19), (35, 19)], 'bone', 0)
    return S


ink_walker.style = dict(outline='dark', outline_col='#6a7ba4', inner=False)


# ---------------------------------------------------------------- D: 16-bit classic
def sixteen_bit():
    """an SNES-era party mage: about 4.5 heads tall, black outline, 3-4 tone hue-shifted ramps; a vampiric high
    collar, long white hair, a jade circlet and a grimoire glowing open in the hand"""
    S = Sprite(56, 70, dict(
        cape=('#1a0e2a', '#2e1a4a', '#4a2c72', '#6a46a0'),
        lining=('#3a0e1e', '#6a1830', '#9a2a44', '#c84460'),
        coat=('#121022', '#22203c', '#363458', '#4e4c7a'),
        skin=('#6a4040', '#b08078', '#e0b8a4', '#f8e0cc'),
        hair=('#5a5a7a', '#9a9ab8', '#d0d0e4', '#ffffff'),
        gold=('#5a3410', '#a06a20', '#e0a838', '#ffe080'),
        book=('#2a1410', '#5a2a1c', '#8a4228', '#b06038'),
        glow_j=('#1a9070', '#36e0aa', '#90ffda', '#e6fff8'),
        boot=('#100c14', '#241c2a', '#3a2e40', '#544456'),
    ))
    S.poly([(20, 22), (13, 30), (8, 46), (6, 62), (11, 60), (14, 64), (18, 60), (22, 63), (24, 40)], 'cape', 2, dark=0.5)   # cape
    S.poly([(19, 26), (12, 42), (9, 60), (11, 59), (15, 44), (21, 30)], 'lining', 2)
    S.poly([(21, 47), (27, 47), (27, 64), (21, 64)], 'boot', 2); S.poly([(28, 47), (33, 47), (34, 64), (28, 64)], 'boot', 2)
    S.poly([(19, 63), (27, 63), (28, 67), (18, 67)], 'boot', 1); S.poly([(27, 63), (35, 63), (37, 67), (27, 67)], 'boot', 2)
    S.poly([(21, 23), (33, 22), (36, 30), (35, 50), (31, 56), (27, 50), (22, 56), (19, 48), (19, 32)], 'coat', 2)   # long coat
    S.poly([(26, 24), (29, 24), (28, 48), (26, 48)], 'gold', 2, shade='flat')
    S.poly([(19, 38), (35, 37), (35, 40), (19, 41)], 'lining', 2)
    S.limb((32, 25), (37, 31), 5, 4, 'coat', 2); S.limb((37, 31), (41, 35), 4, 4, 'coat', 2)        # arm out with the book
    S.poly([(38, 33), (47, 30), (49, 36), (40, 39)], 'book', 2)
    S.poly([(39, 32), (47, 29.5), (48, 33), (40, 35.5)], 'hair', 3, shade='flat')
    S.ellipse((44, 28), 2.6, 2.6, 'glow_j', 2); S.pix([(46, 24), (42, 24), (49, 27)], 'glow_j', 2)
    S.limb((22, 25), (19, 34), 5, 4, 'coat', 2, cast=1); S.limb((19, 34), (20, 41), 4, 4, 'coat', 2)
    S.ellipse((20.5, 42), 2, 2, 'skin', 2)
    S.poly([(16, 22), (19, 12), (23, 19), (21, 25)], 'cape', 3)                                       # high collar
    S.poly([(36, 21), (37, 11), (32, 18), (33, 24)], 'cape', 2)
    S.stroke([(24, 9), (20, 14), (18, 22), (19, 28)], [4, 4, 3, 1.5], 'hair', 2)                     # hair down the back
    S.ellipse((28.5, 13.5), 6.2, 7, 'skin', 2, dark=0.6)
    S.poly([(22, 13), (24, 7), (29, 5), (34, 7), (35.5, 11), (31, 10), (27, 12), (24, 16)], 'hair', 2, cast=1)
    S.stroke([(23, 10), (34.5, 9.5)], 1.2, 'gold', 3, shade='flat'); S.pix([(33, 9)], 'glow_j', 2)
    S.pix([(30, 14), (33, 14)], 'coat', 0); S.pix([(30, 13), (33, 13)], 'hair', 0); S.pix([(32, 17)], 'skin', 1)
    S.pix([(29, 19), (30, 19), (31, 19)], 'skin', 1)
    return S


sixteen_bit.style = dict(outline='dark', outline_col='#0c0812', inner=True)


# ---------------------------------------------------------------- E: gothic, drawn
def pale_bishop():
    """grim and ornate in hard light: a bone mitre, a veil with one jade eye showing, a crimson cope bordered in gold
    over a white alb, a crozier and a smoking censer; deep shadows, no outer outline"""
    S = Sprite(60, 80, dict(
        cope=('#16060a', '#3a0c16', '#62182a', '#8c2a3c', '#b4465a'),
        alb=('#3a3632', '#7a7268', '#b8b0a0', '#e2dccc', '#fbf6ea'),
        gold=('#2a1806', '#6a4410', '#a8741e', '#dcaa3a', '#fff0a0'),
        bone=('#3a3430', '#7a7064', '#b8ac98', '#e0d6c2', '#fbf4e4'),
        veil=('#08080a', '#16141a', '#26222a', '#3a343e'),
        dark=('#060506', '#121014', '#201c22', '#302a32'),
        glow_j=('#14805e', '#2ed0a0', '#8cffd8', '#e0fff4'),
    ))
    B = dict(dark=0.44, deep=True)
    S.limb((16, 10), (16, 78), 1.6, 1.6, 'gold', 2, cap=False, lit=0)                               # crozier
    S.stroke([(16, 11), (16, 6), (18, 3), (21, 3), (23, 5), (22, 8), (20, 8)], 1.6, 'gold', 3, shade='flat')
    S.ellipse((20, 6), 1.3, 1.3, 'bone', 3)
    S.poly([(22, 26), (30, 27), (28, 60), (24, 78), (9, 78), (13, 50)], 'cope', 2, **B)              # cope halves
    S.poly([(31, 27), (38, 26), (42, 40), (47, 78), (37, 78), (33, 60)], 'cope', 2, **B)
    S.poly([(26, 58), (35, 58), (38, 78), (23, 78)], 'alb', 3, **B)
    S.stroke([(30, 27), (28, 60), (24, 78)], 2.2, 'gold', 3, dark=0.5)
    S.stroke([(31, 27), (33, 60), (37, 78)], 2.2, 'gold', 2, dark=0.5)
    S.stroke([(9, 77), (24, 77)], 1.6, 'gold', 2, shade='flat'); S.stroke([(37, 77), (47, 77)], 1.6, 'gold', 2, shade='flat')
    S.poly([(28.5, 31), (32, 31), (32.5, 60), (30.5, 64), (28.5, 60)], 'dark', 2, **B)
    for y in (36, 44, 52): S.pix([(30, y), (31, y), (30, y + 1), (31, y + 1)], 'bone', 3)
    S.limb((37, 29), (42, 37), 6, 6, 'cope', 2, **B); S.limb((42, 37), (45, 40), 6, 5, 'alb', 2)     # far arm, censer
    S.ellipse((45.5, 41), 1.8, 1.8, 'dark', 2)
    S.stroke([(46, 42), (47, 47), (48, 51)], 0.9, 'gold', 3, shade='flat')
    S.ellipse((48, 54.5), 3, 3.4, 'gold', 2, **B); S.poly([(46, 53), (50, 53), (50, 54), (46, 54)], 'glow_j', 1)
    for x, y, r in ((49, 49, 1.2), (51, 46, 1.5), (50, 42, 1.2), (53, 39, 1.0)): S.ellipse((x, y), r, r, 'glow_j', 0)
    S.limb((23, 29), (19, 39), 6, 7, 'cope', 2, cast=1, **B); S.limb((19, 39), (17, 42), 7, 6, 'alb', 2)   # near arm, crozier
    S.ellipse((16.5, 43), 1.8, 2, 'dark', 2)
    S.poly([(19, 25), (25, 22), (36, 22), (41, 27), (36, 32), (24, 32), (18, 29)], 'cope', 3, cast=1, **B)  # mozzetta
    S.poly([(26, 3), (31, -1), (36, 3), (37, 16), (25, 16)], 'bone', 3, cast=1, **B)                # mitre
    S.poly([(30, 2), (32, 2), (32, 15), (30, 15)], 'gold', 3, shade='flat'); S.pix([(31, 8)], 'glow_j', 2)
    S.poly([(24.5, 14), (37.5, 14), (39, 23), (34, 27), (27, 27), (24, 21)], 'veil', 2, **B)
    S.pix([(35, 19)], 'glow_j', 2); S.pix([(36, 19)], 'glow_j', 1)
    return S


pale_bishop.style = dict(outline=None, inner=True, halo=0.3)


# ---------------------------------------------------------------- F: limited palette, dithered
def plague_doctor():
    """a plague-doctor necromancer in a 16-colour palette with dithered shading: wide hat, beaked mask with jade
    lenses, oilskin coat and capelet, a vial belt, a cane and a jade lantern"""
    S = Sprite(60, 76, dict(
        coat=('#140e0c', '#2a1e18', '#46322a', '#644a3c'),
        hat=('#0c0a0c', '#1c181c', '#302a30', '#463e46'),
        mask=('#4a3a2a', '#8a6e4e', '#b89670', '#dcc29a'),
        metal=('#1e1e22', '#3e3e46', '#64646e', '#8e8e98'),
        wood=('#1e120a', '#3e2614', '#62401e', '#86602e'),
        glow_j=('#14805e', '#2ed0a0', '#8cffd8', '#e0fff4'),
    ))
    S.poly([(22, 26), (34, 25), (37, 34), (38, 54), (42, 74), (17, 74), (20, 54), (20, 34)], 'coat', 2)
    S.poly([(31, 36), (33, 36), (36, 74), (33, 74)], 'coat', 1, shade='flat', line=False)
    S.poly([(20, 44), (37, 43), (37, 46), (20, 47)], 'wood', 1)
    S.pix([(24, 47), (24, 48), (27, 47), (27, 48)], 'glow_j', 1); S.pix([(26, 47)], 'metal', 3)
    S.limb((35, 28), (40, 35), 5, 4, 'coat', 2); S.limb((40, 35), (44, 37), 4, 4, 'coat', 2)
    S.ellipse((44.5, 37.5), 1.7, 1.7, 'hat', 2)
    S.stroke([(45, 39), (46, 42)], 0.9, 'metal', 2, shade='flat')
    S.poly([(43, 42), (49, 42), (49, 51), (43, 51)], 'metal', 1, shade='flat')
    S.poly([(44, 43), (48, 43), (48, 50), (44, 50)], 'glow_j', 2)
    S.poly([(45, 45), (47, 45), (47, 49), (45, 49)], 'glow_j', 3)
    S.poly([(42, 41), (50, 41), (48, 43), (44, 43)], 'metal', 2); S.poly([(43, 51), (49, 51), (50, 53), (42, 53)], 'metal', 2)
    S.stroke([(17, 46), (16, 60), (15, 74)], 1.4, 'wood', 2, shade='flat')
    S.stroke([(17, 46), (17, 44), (20, 43)], 1.6, 'metal', 3, shade='flat')
    S.limb((22, 28), (18, 37), 5, 5, 'coat', 2, cast=1); S.limb((18, 37), (17, 43), 5, 4, 'coat', 2)
    S.ellipse((17.5, 44.5), 1.7, 1.7, 'hat', 2)
    S.poly([(19, 24), (36, 23), (40, 32), (30, 35), (17, 33)], 'coat', 3, cast=1)                    # capelet
    S.poly([(27, 13), (35, 14), (36, 22), (31, 25), (27, 22)], 'mask', 2)
    S.poly([(33, 16), (46, 22), (44, 23), (34, 24)], 'mask', 2, dark=0.5)                             # beak
    S.ellipse((30.5, 17.5), 1.6, 1.6, 'metal', 1); S.ellipse((34.5, 17), 1.6, 1.6, 'metal', 1)
    S.pix([(30, 17), (31, 17), (34, 17), (35, 17)], 'glow_j', 2)
    S.poly([(24, 5), (35, 5), (36, 12), (23, 12)], 'hat', 2, cast=1)
    S.ellipse((30, 13), 11, 2.2, 'hat', 1, cast=2)
    S.stroke([(24, 11), (36, 11)], 1.2, 'wood', 2, shade='flat')
    return S


plague_doctor.style = dict(outline='dark', inner=True, dither=True)


# ---------------------------------------------------------------- G: woodcut
def grave_hermit():
    """a woodcut print: parchment and ink with hatched shadows, only the jade glow in colour; a hunched hermit with a
    long beard and a skull lantern on a crooked pole"""
    S = Sprite(64, 76, dict(
        print=('#16120e', '#ff00ff', '#e4d8bc', '#e4d8bc', '#f4ecd6'),
        glow_j=('#14805e', '#2ed0a0', '#8cffd8', '#e0fff4'),
    ))
    P = dict(dark=0.5)
    S.stroke([(36, 74), (40, 50), (44, 26), (47, 14), (52, 9), (55, 12)], [1.8, 1.8, 1.6, 1.6, 1.4, 1.2], 'print', 2, shade='flat')
    S.ellipse((55.5, 17), 3.4, 3.2, 'print', 3, **P)
    S.pix([(54, 16), (57, 16)], 'glow_j', 2); S.pix([(55, 19), (56, 19)], 'print', 0)
    S.stroke([(55, 12), (55, 14)], 0.9, 'print', 0, shade='flat')
    S.poly([(20, 30), (30, 24), (38, 28), (40, 46), (44, 74), (12, 74), (16, 50)], 'print', 2, **P)  # hunched robe
    S.stroke([(26, 40), (24, 56), (22, 74)], 1, 'print', 0, shade='flat'); S.stroke([(33, 42), (35, 58), (37, 74)], 1, 'print', 0, shade='flat')
    S.limb((34, 31), (39, 38), 5, 5, 'print', 2, **P); S.limb((39, 38), (41, 42), 5, 4, 'print', 3, **P)
    S.ellipse((41.5, 43), 2, 2, 'print', 3)
    S.poly([(23, 18), (30, 14), (37, 18), (39, 26), (33, 33), (24, 32), (19, 26)], 'print', 2, cast=1, **P)   # hood
    S.poly([(30, 21), (36, 21), (37, 26), (33, 29), (30, 27)], 'print', 3, lit=0)
    S.poly([(30, 27), (36, 27), (37, 40), (34, 46), (31, 40)], 'print', 4, lit=0, dark=0.7)           # beard
    S.stroke([(32, 30), (33, 42)], 0.8, 'print', 0, shade='flat'); S.stroke([(34.5, 30), (35, 41)], 0.8, 'print', 0, shade='flat')
    S.pix([(32, 23), (35, 23)], 'glow_j', 2); S.pix([(31, 22), (32, 22), (35, 22), (36, 22)], 'print', 0)
    return S


grave_hermit.style = dict(outline='dark', outline_col='#16120e', inner=True, hatch=True)


# ---------------------------------------------------------------- H: the original's world, armoured
def bone_knight():
    """the original's palette and line, a heavier hero: horned skull helm, rib breastplate, skull pauldrons, jade-lined
    tattered cape and a bone glaive held across"""
    S = Sprite(68, 78, dict(
        robe=('#0c1014', '#162026', '#22303a', '#30424c', '#46606a'),
        armour=('#0e1216', '#1a2228', '#2a363e', '#3e4e58', '#5a6e78'),
        glow_lining=JADE, glow_eye=('#46ffc4', '#46ffc4', '#9affe0', '#e0fff4'),
        bone=('#4c4a44', '#8c887c', '#c4beae', '#e8e2d2', '#fffaf0'),
        shaft=('#0e1414', '#1c2a28', '#2e4440', '#44625c'),
    ))
    S.poly([(26, 22), (17, 28), (10, 44), (6, 60), (9, 58), (8, 70), (13, 64), (15, 74), (19, 64), (23, 72), (25, 44)], 'robe', 1, dark=0.5)
    S.poly([(22, 28), (14, 44), (9, 60), (12, 57), (16, 44), (24, 32)], 'glow_lining', 2)
    S.limb((33, 46), (38, 58), 6, 5, 'armour', 1); S.limb((38, 58), (40, 71), 5, 4, 'armour', 1)
    S.poly([(37, 70), (41, 70), (46, 74), (36, 75)], 'armour', 1)
    S.limb((27, 46), (24, 58), 6, 5, 'armour', 2, cast=1); S.limb((24, 58), (23, 71), 5, 4, 'armour', 2)
    S.poly([(20, 70), (25, 70), (30, 74), (19, 75)], 'armour', 2)
    S.poly([(22, 56), (26, 55), (27, 59), (23, 61)], 'bone', 3); S.poly([(36, 56), (40, 55), (41, 59), (37, 61)], 'bone', 2)
    S.poly([(23, 44), (37, 44), (40, 56), (33, 54), (30, 58), (27, 54), (20, 56)], 'robe', 2)          # faulds
    S.limb((48, 6), (14, 66), 2.2, 2.2, 'shaft', 2, cap=False, lit=0)                                   # glaive across
    S.poly([(48, 6), (52, 1), (58, 2), (62, 7), (60, 14), (57, 8), (52, 6)], 'bone', 3, dark=0.5)
    S.poly([(22, 24), (37, 23), (40, 31), (38, 45), (22, 46), (20, 34)], 'armour', 2, cast=1)          # breastplate
    for i, y in enumerate((28, 32, 36, 40)):
        S.stroke([(30, y), (25 - i * 0.4, y + 1.5)], 1.3, 'bone', 3, shade='flat')
        S.stroke([(31, y), (36 - i * 0.4, y + 1.2)], 1.3, 'bone', 2, shade='flat')
    S.stroke([(30.5, 26), (30.5, 43)], 1.6, 'bone', 3, shade='flat')
    S.limb((35, 27), (40, 34), 6, 5, 'armour', 1); S.limb((40, 34), (40, 22), 5, 5, 'armour', 1)       # far hand up on the shaft
    S.ellipse((40.5, 21), 2.2, 2.2, 'bone', 2)
    S.limb((24, 27), (21, 37), 6, 5, 'armour', 2, cast=1); S.limb((21, 37), (25, 43), 5, 5, 'armour', 2)
    S.ellipse((25.5, 44), 2.2, 2.2, 'bone', 2)
    for c in ((19, 25), (39, 24)):
        S.ellipse(c, 4.6, 4, 'bone', 3 if c[0] < 30 else 2, cast=1, dark=0.55)
        S.pix([(c[0] - 1, c[1]), (c[0] + 1, c[1])], 'robe', 0); S.pix([(c[0], c[1] + 2)], 'robe', 0)
    S.stroke([(27, 12), (23, 8), (21, 4), (22, 2)], [2.4, 2, 1.4, 0.8], 'bone', 3)                    # horns
    S.stroke([(35, 11), (38, 7), (39, 3), (38, 1)], [2.4, 2, 1.4, 0.8], 'bone', 2)
    S.poly([(27, 10), (34, 9), (37, 13), (37, 18), (35, 22), (29, 22), (26, 18), (26, 13)], 'bone', 3, cast=1, dark=0.55)
    S.poly([(31, 14), (33, 14), (33, 16), (31, 16)], 'robe', 0, shade='flat'); S.poly([(35, 14), (36.5, 14), (36.5, 16), (35, 16)], 'robe', 0, shade='flat')
    S.pix([(32, 15), (35, 15)], 'glow_eye', 2)
    S.pix([(31, 20), (33, 20), (35, 20)], 'robe', 0); S.pix([(36, 18)], 'robe', 0)
    return S


bone_knight.style = dict(outline='dark', inner=True, halo=0.2)


# ---------------------------------------------------------------- B3: from the reference, on B's base
import numpy as _np


def ragged(a, b, n, depth, seed, up=False):
    """a torn hem from a to b: n teeth of random depth (downward, or upward with up=True)"""
    rng = _np.random.default_rng(seed); pts = []
    for i in range(1, n * 2):
        t = i / (n * 2); x = a[0] + (b[0] - a[0]) * t; y = a[1] + (b[1] - a[1]) * t
        if i % 2: y += (-1 if up else 1) * depth * (0.4 + 0.6 * rng.random())
        else: y -= (-1 if up else 1) * depth * 0.25 * rng.random()
        pts.append((x + rng.normal(0, 0.4), y))
    return pts


SKULL7 = ['..444..', '.44443.', '4444432', '4vv4vv2', '3vv3vv2', '.33v32.', '.2v2v2.']
SKULL5 = ['.444.', '44432', '4v3v2', '.3v2.', '.2v2.']
SKULL6 = ['.444.', '44443', '4v4v2', '3v3v2', '.3v2.', '.2v2.']


def skull(S, c, size, r='skull', tone=3, sock='void', teeth=True, **o):
    """a small hand-pixelled skull facing the viewer (templates of 5, 6 and 7 px), centred near c"""
    T = SKULL7 if size >= 7 else SKULL6 if size >= 5.8 else SKULL5
    sh = tone - 4
    key = {str(v): (r, max(0, min(5, v + sh))) for v in range(6)}; key['v'] = (sock, 0)
    if not teeth: T = T[:-1]
    S.tpl(T, (round(c[0] - len(T[0]) / 2), round(c[1] - len(T) / 2)), key, outline=True)


def grave_lord(k=1.0):
    """a Duelyst-scale grave lord after the reference: a deep hood with a black void and teal slit eyes, pauldrons
    built of skulls and spikes, a skull gorget with a soul gem, layered and torn robes (charcoal, purple, teal
    undertones), a gnarled staff topped with skulls, a crescent hook and a hanging crystal, an open clawed gauntlet"""
    S = Sprite(100, 106, dict(
        cloth=('#07080b', '#101318', '#1a1e25', '#262b34', '#353c47', '#4a5260'),
        cloth_p=('#09070d', '#141020', '#1f1a2e', '#2c2540', '#3b3254', '#4e446a'),
        cloth_t=('#060b0c', '#0e1719', '#162326', '#203236', '#2c4248', '#3c5a60'),
        robe=('#0e0a16', '#1a1428', '#2a2040', '#3c2e58', '#504074', '#64548c'),
        skull=('#16181c', '#2e3238', '#50565e', '#7c838c', '#a8afb8', '#d4dae0'),
        metal=('#0b0c10', '#181b22', '#262b34', '#3a404c', '#566070', '#7a8494'),
        wood=('#0a0908', '#16130f', '#241f19', '#352d24', '#4a3f33'),
        void=('#020304', '#05070a', '#0a0e12', '#10161c'),
        glow_t=('#0a6a66', '#12aaa0', '#34e6d6', '#a8fff6'),
    ), rim=((-1.0, -0.1), 'cloth_t', 5, 1), k=k)
    C = dict(tex=[dict(kind='mottle', scale=2, thr=0.85), dict(kind='streak', dir=(0.08, 1), n=18, len=(4, 12), dt=-1),
                  dict(kind='alt', ramp='cloth_p', scale=4, thr=0.7)], rim=True)
    H_ = dict(tex=[dict(kind='mottle', scale=2, thr=0.9), dict(kind='streak', dir=(-0.3, 1), n=7, len=(3, 7), dt=-1)], rim=True)
    Cs = dict(tex=[dict(kind='mottle', scale=1.5, thr=0.9), dict(kind='streak', dir=(0.05, 1), n=6, len=(3, 8), dt=-1)], group='robe')
    Cr = dict(Cs, rim=True, group=None)
    M = dict(tex=[dict(kind='streak', dir=(1, 0.35), n=6, len=(2, 4), dt=1), dict(kind='speck', n=3, dt=2)])
    Sk = dict(tex=[dict(kind='speck', n=2, dt=1), dict(kind='streak', dir=(0.4, 1), n=1, len=(2, 3), dt=-2)])
    # cloak behind everything, torn hem and holes
    cl = S.poly([(41, 29), (31, 39), (23, 58), (15, 80), (8, 103)] + ragged((8, 103), (90, 103), 13, 5, 1) +
                [(90, 103), (84, 86), (76, 63), (69, 42), (62, 31)], 'cloth', 2, dark=0.5, **C)
    for h in ([(20, 88), (23, 86), (22, 92)], [(76, 90), (79, 88), (79, 94), (77, 95)], [(14, 97), (16, 95), (17, 99)]): S.cut(cl, h)
    S.poly([(30, 44), (24, 60), (17, 80), (12, 100), (16, 98), (20, 82), (26, 62), (32, 48)], 'cloth_t', 2, **Cr)
    # staff, far behind the near arm
    S.stroke([(31, 104), (30, 88), (31.5, 72), (30, 56), (29, 40), (30.5, 27), (29.5, 18)], [3, 3, 2.8, 2.8, 2.6, 2.6, 2.4], 'wood', 2,
             tex=[dict(kind='streak', dir=(0, 1), n=10, len=(3, 7), dt=-1), dict(kind='mottle', scale=1, thr=1.0)])
    for y_ in (34, 47, 79, 92): S.ellipse((30.5, y_), 2, 1.2, 'wood', 3)
    S.poly([(30, 12), (25, 9.5), (20, 5.5), (17, 1), (16.5, 3.5), (19, 8), (24, 12.5), (28.5, 15)], 'metal', 4, dark=0.5, **M)  # crescent
    S.stroke([(20, 7), (20, 10), (20.5, 13)], 0.8, 'metal', 3, shade='flat')
    S.poly([(20.5, 13), (22.5, 17), (20.5, 22.5), (18.5, 17)], 'glow_t', 2); S.pix([(20, 16), (20, 17)], 'glow_t', 3)
    skull(S, (30, 21.5), 5.5, tone=3, **Sk)
    skull(S, (29.5, 14.5), 7, tone=4, cast=1, **Sk)
    S.poly([(26, 18), (24, 22), (26, 21)], 'metal', 3); S.poly([(33.5, 17), (36, 20), (33.5, 20)], 'metal', 2)
    S.pix([(26, 12), (27, 11)], 'glow_t', 1)
    # robes: purple inner, teal underlayer, charcoal outer panels, hanging strips
    S.poly([(46, 57), (61, 57), (63, 80)] + ragged((65, 101), (42, 101), 4, 3, 2) + [(44, 80)], 'robe', 2, group='robe',
           tex=[dict(kind='mottle', scale=2, thr=0.9), dict(kind='streak', dir=(0.05, 1), n=10, len=(4, 10), dt=-1)])
    S.poly([(58, 60), (62, 60), (66, 100), (61, 100)], 'cloth_t', 3, **Cs)
    S.poly([(38, 55), (48, 57), (45, 80), (41, 101)] + ragged((41, 101), (25, 101), 3, 4, 3) + [(30, 78)], 'cloth', 3, dark=0.55, **dict(C, group='robe', rim=False))
    S.poly([(59, 57), (68, 55), (73, 78), (80, 101)] + ragged((80, 101), (65, 101), 3, 4, 4) + [(63, 80)], 'cloth', 2, dark=0.5, **dict(C, group='robe', rim=False))
    for (x0, x1, y1, tn, sd) in ((40, 44, 84, 2, 5), (45, 48, 76, 1, 6), (60, 63, 82, 2, 7), (66, 70, 88, 3, 8), (35, 39, 92, 2, 9)):
        S.poly([(x0, 58), (x1, 58), (x1 + 0.5, y1 - 3), ((x0 + x1) / 2 + 0.5, y1), (x0 + 0.3, y1 - 4)], 'cloth', tn, **Cs)
    S.poly([(42, 56), (66, 55), (66, 59.5), (42, 60.5)], 'metal', 2, cast=1, **M)
    skull(S, (54, 58), 5, tone=4)
    # far arm reaching out, clawed gauntlet
    S.limb((65, 40), (74, 50), 9, 8, 'cloth', 2, **dict(Cr, group='farm')); S.limb((74, 50), (81, 50), 8, 6, 'cloth', 2, **dict(Cr, group='farm'))
    S.poly([(69, 50), (80, 52), (78, 59), (75, 57), (73, 63), (70, 56)], 'cloth', 1, **dict(Cr, group='farm'))
    S.limb((78, 50), (83, 49), 4, 4, 'metal', 3, **M)
    S.ellipse((84.5, 48), 2.6, 2.2, 'metal', 3)
    for pts in ([(85, 46), (87.5, 41), (88.5, 37.5)], [(86.5, 47), (90, 43), (92.5, 41)], [(86.5, 49), (91, 47), (94, 46.5)],
                [(83, 46), (83.5, 42.5), (82.5, 40)]):
        S.stroke(pts, [1.4, 1.1, 0.7], 'metal', 4, shade='flat')
    for c_, r_ in (((91, 37), 1.4), ((94, 41), 1.0), ((89, 33), 0.9), ((95, 36), 0.7)): S.ellipse(c_, r_, r_, 'glow_t', 1)
    S.pix([(88, 30), (93, 32), (96, 43)], 'glow_t', 2)
    # chest plate, skull gorget, soul gem
    S.poly([(42, 37), (64, 37), (67, 49), (63, 58), (45, 58), (40, 49)], 'metal', 2, cast=1, **M)
    S.poly([(52, 40), (56, 40), (55.5, 56), (52.5, 56)], 'metal', 1, shade='flat', line=False)
    S.poly([(54, 45), (57, 48.5), (54, 52.5), (51, 48.5)], 'glow_t', 2); S.pix([(54, 47), (54, 48)], 'glow_t', 3)
    for c_ in ((48, 41), (54, 42), (60, 41)): skull(S, c_, 4.6, tone=3, teeth=False)
    # near arm down to the staff, bell sleeve torn
    S.limb((37, 40), (31, 53), 10, 9, 'cloth', 3, cast=1, **dict(Cr, group='narm'))
    S.poly([(25, 51), (36, 51), (37, 62), (34, 67), (32, 64), (29, 68), (24, 63)], 'cloth', 2, cast=1, **dict(Cr, group='narm'))
    S.ellipse((30.5, 63.5), 3.2, 3.6, 'metal', 3, **M)
    S.stroke([(28, 61.5), (33, 61.5)], 0.8, 'metal', 1, shade='flat'); S.stroke([(28, 64), (33, 64)], 0.8, 'metal', 1, shade='flat')
    # mantle under the pauldrons
    S.poly([(33, 33), (46, 32), (63, 33), (71, 40)] + ragged((71, 46), (29, 48), 8, 3, 11) + [(29, 41)], 'cloth', 3, cast=1, **C)
    # pauldrons of skulls and spikes
    S.poly([(27, 36), (35, 29), (46, 30), (48, 38), (42, 46), (29, 45)], 'metal', 3, cast=1, dark=0.5, **M)
    for a_, b_ in (((30, 33), (25, 23)), ((37, 30), (36, 19)), ((44, 31), (48, 22))):
        S.poly([(a_[0] - 1.6, a_[1]), b_, (a_[0] + 1.6, a_[1])], 'metal', 4, dark=0.5)
    skull(S, (40.5, 34), 6.5, tone=4, cast=1, **Sk); skull(S, (33, 37), 7.5, tone=4, cast=1, **Sk); skull(S, (38.5, 41.5), 6, tone=3, **Sk)
    S.poly([(58, 33), (66, 31), (72, 36), (70, 43), (62, 43)], 'metal', 2, cast=1, dark=0.5, **M)
    S.poly([(68.5, 33), (74, 26), (70.5, 34.5)], 'metal', 3)
    skull(S, (66, 37), 5.5, tone=3, **Sk)
    # hood: deep, peaked forward, a void with teal slit eyes
    S.poly([(43, 16), (36, 26), (33, 37), (40, 39), (45, 37)], 'cloth', 2, **H_)
    S.poly([(48, 7), (43, 12), (40, 21), (40, 31), (43, 37), (58, 38.5), (63.5, 33), (64.5, 26), (63, 19), (59.5, 13), (54, 9)],
           'cloth', 3, cast=1, dark=0.55, **H_)
    S.poly([(55, 17), (61, 19), (63.2, 25), (62, 31), (57, 35), (53, 30), (53, 22)], 'void', 1, shade='flat', line=False)
    S.poly([(53, 14.5), (60, 15.5), (63.5, 20), (61, 19), (55, 18), (52.5, 23)], 'cloth', 4, line=False, shade='flat', mk=False)
    S.pix([(56, 24), (57, 24), (60, 24), (61, 24)], 'glow_t', 3); S.pix([(57, 25), (61, 25)], 'glow_t', 1)
    S.pix([(58, 29), (59, 30), (57, 32)], 'void', 3)
    return S


grave_lord.style = dict(outline='dark', outline_col='#040507', inner=True, halo=0.25)


DESIGNS = {'A_original_plus': original_plus, 'B_soulbinder': soulbinder, 'C_ink_walker': ink_walker, 'D_16bit': sixteen_bit, 'E_pale_bishop': pale_bishop,
           'F_plague_doctor': plague_doctor, 'G_woodcut_hermit': grave_hermit, 'H_bone_knight': bone_knight,
           'B2_soulbinder_x1.5': soulbinder_large, 'B3_grave_lord': grave_lord}


def woodcut(img):
    """replace the marker tone with diagonal hatching (ink every third diagonal on parchment)"""
    import numpy as np
    from PIL import Image
    a = np.array(img); m = (a[..., 0] == 255) & (a[..., 1] == 0) & (a[..., 2] == 255)
    yy, xx = np.indices(m.shape); ink = (xx + yy) % 3 == 0
    a[m & ink, :3] = (0x16, 0x12, 0x0e); a[m & ~ink, :3] = (0xe4, 0xd8, 0xbc)
    return Image.fromarray(a, 'RGBA')


if __name__ == '__main__':
    out = sys.argv[1]; os.makedirs(out, exist_ok=True)
    names = sys.argv[2:] or list(DESIGNS)
    for n in names:
        S = DESIGNS[n]()
        st = dict(getattr(DESIGNS[n], 'style', dict(outline='dark'))); hatch = st.pop('hatch', False)
        img, emit = S.render(**st)
        if hatch: img = woodcut(img)
        img.save(f'{out}/{n}.png'); emit.save(f'{out}/{n}_e.png'); preview(img).save(f'{out}/{n}_x6.png')
        print(n, img.size)
