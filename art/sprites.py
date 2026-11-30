"""Procedural pixel-art unit / enemy / prop sprites built from shaded primitives.
Every sprite function takes a theme dict T (material name -> Mat) and returns an SB + material table."""
import numpy as np
from core import SB, Mat, make_ramp, ramp, hx
import math

class MM:
    """material name -> id map bound to a theme."""
    def __init__(self, T):
        self.T = T; self.ids = {}; self.mats = {}
    def __getitem__(self, name):
        if name not in self.ids:
            i = len(self.ids); self.ids[name] = i; self.mats[i] = self.T[name]
        return self.ids[name]

def R(sb, m, **kw):
    return sb.render(m.mats, **kw)

# ======================================================================= UNDEAD
def skeleton_warrior(T, seed=1, helmet=True, pose=0):
    sb = SB(30, 38, seed); m = MM(T)
    g = 37  # ground
    # back leg
    sb.capsule(13, 24, 11, 30, 1.1, 0.9, m['bone'], shade=-1.2)
    sb.capsule(11, 30, 10, 35.5, 0.9, 0.8, m['bone'], shade=-1.2)
    sb.poly([(8, 35), (12, 35), (12, 37), (8, 37)], m['bone'], shade=-1.2)
    # back arm holding shield forward
    sb.capsule(13, 14, 16, 19, 0.9, 0.8, m['bone'], shade=-1.2)
    # cloth loin + tatters
    sb.poly([(10, 22), (17, 22), (18, 28), (16, 27), (15, 30), (13, 27), (11, 29), (9.5, 26)], m['cloth'], normal=(0, -.2, 1), grad=(1, 0, .6))
    # pelvis + spine
    sb.ellipse(13.5, 22.5, 3.4, 1.8, m['bone'])
    sb.capsule(13.5, 21, 13, 13, 1.0, 1.0, m['bone'], shade=-.5)
    # ribcage: dark void then ribs
    sb.ellipse(14, 15.5, 4.3, 4.0, m['void'])
    for i, y in enumerate((12.5, 14.5, 16.5, 18.3)):
        w = 4.2 - abs(i - 1.2) * .5
        sb.capsule(14 - w, y + .6, 14 + w, y - .2, .6, .6, m['bone'])
    sb.capsule(13.2, 11.5, 13.2, 19.5, .7, .7, m['bone'], shade=-.4)
    # clavicle/shoulder
    sb.capsule(10, 11.5, 17.5, 11.5, .8, .8, m['bone'])
    # front leg
    sb.capsule(15, 24, 17, 30, 1.2, 1.0, m['bone'])
    sb.capsule(17, 30, 17.5, 35.5, 1.0, .85, m['bone'])
    sb.poly([(16, 35), (21, 35.5), (21, 37), (16, 37)], m['bone'])
    # skull
    sb.ellipse(15.5, 6.5, 4.4, 4.2, m['bone'])
    sb.poly([(14, 8), (20, 8), (20, 11), (18, 11.5), (14, 11)], m['bone'], normal=(.2, .2, 1))  # jaw/muzzle
    sb.rect(16, 10, 4, 1, m['void'])  # teeth gap
    for x in (16, 18): sb.px(x, 11, m['bone'])
    # sockets
    sb.rect(16, 6, 2, 2, m['void']); sb.rect(19, 6, 1, 2, m['void'])
    sb.px(17, 6, m['eye']); sb.px(19, 6, m['eye'])
    sb.px(18, 9, m['void'])
    if helmet:
        sb.poly([(10.5, 5), (13, 1.2), (17, 0.5), (20.5, 3), (21, 5.5), (10.5, 5.5)], m['rust'], normal=(-.1, -.6, 1), grad=(1, 0, .8))
        sb.rect(10, 5, 11, 1, m['rust'], normal=(0, .3, 1), shade=-.5)
        sb.poly([(14.5, 0), (16.5, 0), (15.5, -4), (15, -4)], m['rust'])
        sb.capsule(11, 6, 11, 10, .8, .5, m['rust'], shade=-.6)  # cheek guard
    # sword arm raised (front)
    sb.capsule(11, 12, 8, 8, .9, .8, m['bone'])
    sb.capsule(8, 8, 9, 4, .8, .8, m['bone'])
    # sword blade from hand up-forward
    sb.poly([(9.5, 3.5), (8.5, 4.5), (20, -6), (21.5, -7.5), (21, -5.5)], m['steel'], normal=(-.3, -.5, 1))
    sb.capsule(7, 2, 11.5, 6, .7, .7, m['gold'])  # crossguard
    sb.ellipse(8.5, 4.5, 1.4, 1.4, m['bone'])
    # shield (front, held by back arm)
    sb.ellipse(20.5, 19.5, 4.2, 6.5, m['wood'], bulge=1.6)
    sb.ellipse(20.8, 19.5, 2.6, 4.8, m['wood'], shade=.5, bulge=1.6)
    sb.ellipse(21.2, 19.5, 1.4, 1.6, m['steel'])
    for yy in (14, 25): sb.px(20, yy, m['steel'])
    sb.px(21, 19, m['rune'])
    return sb, m

def skeleton_archer(T, seed=2):
    sb = SB(30, 38, seed); m = MM(T)
    sb.capsule(13, 24, 10, 30, 1.1, .9, m['bone'], shade=-1.2)
    sb.capsule(10, 30, 9, 35.5, .9, .8, m['bone'], shade=-1.2)
    sb.poly([(7, 35), (11, 35), (11, 37), (7, 37)], m['bone'], shade=-1.2)
    # quiver on back
    sb.poly([(7, 9), (10, 8), (13, 20), (10, 21)], m['leather'], normal=(-.3, 0, 1))
    for x, y in ((6, 7), (7, 6.5), (8, 6.8)): sb.capsule(x + 1, y + 2, x, y, .5, .5, m['cloth2'])
    # hood/cloak
    sb.poly([(9, 22), (18, 22), (19, 29), (16, 27.5), (14, 30), (12, 27.5), (9, 29)], m['cloth'], grad=(1, 0, .6))
    sb.ellipse(13.5, 22.5, 3.2, 1.6, m['bone'])
    sb.capsule(13.5, 21, 13, 13, 1, 1, m['bone'], shade=-.5)
    sb.ellipse(14, 15.5, 4, 3.8, m['void'])
    for i, y in enumerate((12.5, 14.5, 16.5, 18.3)):
        w = 4 - abs(i - 1.2) * .5
        sb.capsule(14 - w, y + .6, 14 + w, y - .2, .6, .6, m['bone'])
    sb.capsule(13.2, 11.5, 13.2, 19.5, .7, .7, m['bone'], shade=-.4)
    sb.capsule(15, 24, 17, 30, 1.2, 1, m['bone'])
    sb.capsule(17, 30, 18, 35.5, 1, .85, m['bone'])
    sb.poly([(16.5, 35), (21.5, 35.5), (21.5, 37), (16.5, 37)], m['bone'])
    # hooded skull
    sb.ellipse(15.5, 6.8, 4.2, 4.0, m['bone'])
    sb.poly([(14, 8), (20, 8), (20, 11), (18, 11.5), (14, 11)], m['bone'], normal=(.2, .2, 1))
    sb.rect(16, 10, 4, 1, m['void'])
    sb.rect(16, 6, 2, 2, m['void']); sb.rect(19, 6, 1, 2, m['void'])
    sb.px(17, 6, m['eye']); sb.px(19, 6, m['eye'])
    sb.poly([(9.5, 10), (10, 3), (14, -0.5), (19, 0), (21, 3.5), (17.5, 3), (13, 5), (12.5, 12), (10, 13)], m['cloth'], normal=(-.4, -.4, 1), grad=(1, 0, .8))
    # bow arm extended forward
    sb.capsule(12, 12, 18, 13, .8, .8, m['bone'], shade=-.8)
    sb.capsule(18, 13, 23, 13, .8, .8, m['bone'], shade=-.8)
    # drawing arm
    sb.capsule(12, 12, 10, 14, .9, .8, m['bone'])
    sb.capsule(10, 14, 14, 13, .8, .8, m['bone'])
    # bow
    pts = []
    for i in range(15):
        t = i / 14; a = (t - .5) * 2.4
        pts.append((22.5 + math.cos(a) * 3.5 - 1, 13 + math.sin(a) * 11))
    for i in range(len(pts) - 1):
        sb.capsule(*pts[i], *pts[i + 1], .7, .7, m['wood'])
    sb.line(int(pts[0][0]), int(pts[0][1]), 14, 13, m['string']); sb.line(14, 13, int(pts[-1][0]), int(pts[-1][1]), m['string'])
    # arrow
    sb.line(13, 13, 25, 13, m['wood']); sb.px(26, 13, m['steel']); sb.px(25, 12, m['steel']); sb.px(25, 14, m['steel'])
    sb.px(13, 12, m['rune']); sb.px(14, 12, m['rune'])
    return sb, m

def ghoul(T, seed=3):
    sb = SB(34, 34, seed); m = MM(T)
    # back limbs
    sb.capsule(12, 21, 9, 27, 2, 1.5, m['flesh'], shade=-1.3)
    sb.capsule(9, 27, 11, 32.5, 1.5, 1.2, m['flesh'], shade=-1.3)
    sb.capsule(18, 13, 21, 22, 1.7, 1.4, m['flesh'], shade=-1.3)
    sb.capsule(21, 22, 25, 29, 1.4, 1.1, m['flesh'], shade=-1.3)
    for k in range(3): sb.capsule(25, 29, 26 + k, 32 - k * .3, .6, .5, m['claw'], shade=-1)
    # hunched torso
    sb.ellipse(15.5, 16, 7.5, 6.5, m['flesh'], bulge=1.2)
    sb.ellipse(12, 20.5, 5, 4, m['flesh'])
    # spine nubs
    for i, (x, y) in enumerate(((9, 12), (11, 10), (13.5, 9), (16.5, 9.2))):
        sb.ellipse(x, y, 1.1, 1.1, m['bone'])
    # ribs showing
    for y in (15, 17.5, 20):
        sb.capsule(14, y, 19.5, y - 1, .5, .5, m['flesh'], shade=-1.4)
    # rags
    sb.poly([(8, 21), (16, 22), (17, 27), (14, 25.5), (12, 28), (10, 25), (7.5, 26)], m['cloth'], grad=(1, 0, .6))
    # head forward low
    sb.ellipse(23, 13.5, 4, 3.6, m['flesh'])
    sb.poly([(23, 14), (28.5, 14.5), (28, 18), (24, 18)], m['flesh'], shade=-.4)
    sb.rect(24, 16, 4, 1, m['void'])
    for x in (24, 26): sb.px(x, 17, m['bone'])
    for x in (25, 27): sb.px(x, 16, m['bone'])
    sb.px(25, 13, m['eye']); sb.px(27, 13, m['eye'])
    sb.poly([(19, 10), (22, 9.5), (24, 10), (21, 12)], m['hair'])
    # front limbs
    sb.capsule(14, 22, 17, 27, 2.1, 1.6, m['flesh'])
    sb.capsule(17, 27, 15, 32.5, 1.6, 1.3, m['flesh'])
    sb.poly([(13.5, 31.5), (18.5, 32), (19, 33.5), (13.5, 33.5)], m['flesh'], shade=-.3)
    sb.capsule(17, 14, 22, 20, 1.9, 1.5, m['flesh'])
    sb.capsule(22, 20, 28, 24, 1.5, 1.2, m['flesh'])
    for k in range(3): sb.capsule(28, 24, 30.5 + k * .4, 25 + k * 1.3, .6, .5, m['claw'])
    # stitches
    for x, y in ((12, 15), (13, 16), (14, 15), (15, 16)): sb.px(x, y, m['void'])
    # glowing pustule
    sb.px(10, 17, m['bile']); sb.px(19, 21, m['bile'])
    return sb, m

def wraith(T, seed=4):
    sb = SB(34, 42, seed); m = MM(T)
    # tattered spectral robe
    pts = [(9, 10), (20, 7), (25, 14), (26, 26), (29, 38), (25, 34), (23, 40), (20, 35), (17, 41), (14, 34), (10, 39), (9, 32), (5, 36), (6, 24)]
    sb.poly(pts, m['spectral'], normal=(-.2, -.2, 1), grad=(1, 0, .9))
    sb.poly([(9, 14), (14, 12), (16, 30), (12, 33), (8, 28)], m['spectral'], shade=-1)
    # hood
    sb.ellipse(17, 9.5, 6.5, 6.8, m['spectral'])
    sb.poly([(14, 1), (19, 3), (22, 8), (12, 6)], m['spectral'])
    sb.ellipse(19.5, 10.5, 3.6, 4, m['void'])
    sb.px(19, 10, m['eye']); sb.px(21, 10, m['eye'])
    # skeletal hands + scythe
    sb.capsule(14, 15, 22, 19, 1.4, 1.1, m['spectral'], shade=-.6)
    sb.ellipse(23, 19, 1.5, 1.3, m['bone'])
    sb.capsule(27, 0, 19, 40, .7, .7, m['wood'])
    blade = [(26, 1), (31, -2), (33, 4), (33, 11), (31, 6), (28, 3)]
    sb.poly([(x - 0, y + 1) for x, y in blade], m['steel'], normal=(.2, -.6, 1))
    sb.ellipse(26.5, 21, 1.5, 1.3, m['bone'])
    sb.capsule(16, 16, 26, 21, 1.3, 1, m['spectral'])
    # soul chains
    for i in range(4): sb.px(8 + i, 22 + i * 2, m['eye2'])
    return sb, m

def necromancer(T, seed=5, scale=1.0):
    sb = SB(44, 56, seed); m = MM(T)
    # cape behind
    sb.poly([(10, 14), (24, 12), (26, 40), (28, 55), (20, 52), (14, 55), (8, 53), (4, 55), (6, 40)], m['cloth2'], normal=(-.2, -.2, 1), grad=(1, 0, .7))
    # robe
    sb.poly([(13, 18), (25, 17), (28, 40), (31, 55), (9, 55), (11, 38)], m['cloth'], grad=(1, 0, 1))
    sb.poly([(18, 20), (21, 20), (23, 55), (17, 55)], m['cloth'], shade=-1.2)  # front fold
    sb.rect(12, 30, 15, 2, m['leather'])
    sb.ellipse(19, 31, 1.6, 1.4, m['gold'])
    # skull pauldrons
    sb.ellipse(14, 18, 4, 3.4, m['bone'])
    sb.px(14, 18, m['void']); sb.px(16, 18, m['void'])
    sb.ellipse(25, 18, 3.5, 3, m['metal'])
    # hood + face
    sb.ellipse(20, 11, 6.5, 7, m['cloth'], bulge=1.2)
    sb.poly([(14, 8), (18, -1), (24, 3), (26, 10)], m['cloth'])
    sb.ellipse(22.5, 12, 3.4, 4.2, m['void'])
    sb.poly([(22, 11), (25.5, 11), (25, 16), (22.5, 15)], m['skin'])
    sb.px(23, 12, m['eye']); sb.px(25, 12, m['eye'])
    # crown of bone spikes
    for i, x in enumerate((15, 18, 21, 24)):
        sb.poly([(x, 6 - (i % 2)), (x + 1.5, 6 - (i % 2)), (x + .8, 0 - (i % 2) * 2)], m['bone'])
    # staff arm
    sb.capsule(25, 20, 31, 26, 2.1, 1.7, m['cloth'], shade=-.3)
    sb.ellipse(32, 26, 1.8, 1.8, m['skin'])
    sb.capsule(33, 5, 31, 54, .9, .9, m['wood'])
    # staff head: skull cradle + orb
    sb.capsule(30, 8, 33, 2, .7, .7, m['bone']); sb.capsule(36, 8, 33, 2, .7, .7, m['bone'])
    sb.ellipse(33.5, 4, 3.6, 3.6, m['orb'])
    sb.ellipse(33, 3.2, 1.4, 1.4, m['orb'], shade=1)
    # other hand casting
    sb.capsule(14, 21, 11, 28, 2, 1.6, m['cloth'], shade=-.6)
    sb.ellipse(10.5, 29, 1.7, 1.7, m['skin'])
    # runes on robe
    for y in (38, 43, 48): sb.px(20, y, m['rune'])
    return sb, m

def abomination(T, seed=6):
    sb = SB(56, 54, seed); m = MM(T)
    sb.capsule(20, 36, 16, 46, 4, 3.4, m['flesh'], shade=-1.2)
    sb.poly([(11, 46), (21, 46), (21, 52), (10, 52)], m['flesh'], shade=-1.2)
    sb.capsule(16, 16, 12, 30, 4, 3.5, m['flesh'], shade=-1.3)
    sb.ellipse(12, 33, 4, 3.5, m['flesh'], shade=-1.3)
    sb.ellipse(26, 26, 16, 15, m['flesh'], bulge=1.3)
    sb.ellipse(28, 37, 11, 7, m['flesh2'])
    # stitches
    for i in range(9):
        x = 20 + i * 1.6; y = 18 + i * 1.7
        sb.px(int(x), int(y), m['void']); sb.px(int(x) - 1, int(y) + 1, m['stitch']); sb.px(int(x) + 1, int(y) - 1, m['stitch'])
    for i in range(7):
        sb.px(30 + i, 33, m['void']); sb.px(30 + i, 32 + (i % 2) * 2, m['stitch'])
    # head small, sunk
    sb.ellipse(36, 13, 5.5, 5, m['flesh2'])
    sb.rect(36, 15, 6, 2, m['void']); sb.px(37, 16, m['bone']); sb.px(40, 16, m['bone'])
    sb.px(37, 12, m['eye']); sb.px(40, 12, m['eye2'])
    sb.poly([(33, 8), (40, 7), (42, 10), (34, 11)], m['metal'])
    # chains / hooks
    for i in range(6): sb.px(14 + i * 2, 12 + i, m['metal'])
    # front leg
    sb.capsule(32, 36, 35, 46, 4.5, 3.6, m['flesh'])
    sb.poly([(30, 46), (41, 46), (42, 52), (30, 52)], m['flesh'], shade=-.3)
    # cleaver arm
    sb.capsule(38, 20, 44, 30, 4, 3.4, m['flesh'])
    sb.ellipse(45, 31, 3, 3, m['flesh'])
    sb.capsule(46, 31, 46, 25, 1, 1, m['wood'])
    sb.poly([(43, 26), (55, 18), (55, 4), (50, 3), (44, 18)], m['steel'], normal=(-.2, -.6, 1))
    sb.poly([(50, 3), (55, 4), (55, 6), (50, 5)], m['rust'])
    # bile tubes
    sb.capsule(18, 20, 24, 12, 1, 1, m['metal'])
    sb.ellipse(17, 21, 2, 2, m['bile'])
    return sb, m

# ======================================================================= ENEMIES (built facing right, then flipped to face left)
def militia(T, seed=11, torch=True):
    sb = SB(30, 38, seed); m = MM(T)
    sb.capsule(12, 24, 10, 31, 1.6, 1.3, m['ecloth2'], shade=-1.2)
    sb.capsule(10, 31, 9, 35, 1.3, 1.2, m['ecloth2'], shade=-1.2)
    sb.poly([(7, 35), (12, 35), (12, 37), (7, 37)], m['leather'], shade=-1)
    sb.capsule(16, 24, 18, 31, 1.6, 1.3, m['ecloth2'])
    sb.capsule(18, 31, 19, 35, 1.3, 1.2, m['ecloth2'])
    sb.poly([(17, 35), (22, 35), (22, 37), (17, 37)], m['leather'])
    # tunic
    sb.poly([(9, 12), (19, 12), (21, 26), (8, 26)], m['ecloth'], grad=(1, 0, .8))
    sb.rect(9, 20, 12, 2, m['leather'])
    # head + hat
    sb.ellipse(15.5, 7.5, 3.8, 4, m['skin'])
    sb.poly([(15.5, 8), (19.8, 8.5), (19, 10), (16, 10)], m['skin'], shade=-.3)
    sb.px(17, 7, m['void']); sb.px(18, 9, m['skin'], shade=-1)
    sb.poly([(11, 5), (14, 1), (19, 2), (20, 5)], m['hair'])
    sb.poly([(9.5, 5), (21, 4.5), (21.5, 5.8), (9.5, 6.2)], m['leather'])
    sb.capsule(12, 7, 13, 10, 1, 1, m['hair'])
    # pitchfork forward
    sb.capsule(14, 14, 18, 19, 1.4, 1.2, m['ecloth'], shade=-.5)
    sb.line(4, 25, 27, 12, m['wood'])
    sb.line(26, 12, 29, 10, m['steel']); sb.line(25, 10, 28, 8, m['steel']); sb.line(27, 14, 30, 12, m['steel'])
    sb.ellipse(19, 19, 1.4, 1.4, m['skin'])
    if torch:
        sb.capsule(11, 14, 8, 10, 1.4, 1.2, m['ecloth'])
        sb.capsule(8, 12, 6, 2, .8, .8, m['wood'])
        sb.ellipse(7, 10, 1.4, 1.4, m['skin'])
        sb.ellipse(6, 1.5, 2.3, 2.8, m['fire'])
        sb.ellipse(6, 1.8, 1.2, 1.5, m['fire'], shade=2)
        sb.poly([(4.5, 0), (7.5, 0), (6.5, -4), (5.5, -3)], m['fire'])
    return sb, m

def footman(T, seed=12):
    sb = SB(32, 40, seed); m = MM(T)
    sb.capsule(13, 26, 11, 32, 1.7, 1.4, m['steel'], shade=-1.2)
    sb.capsule(11, 32, 10, 37, 1.4, 1.3, m['steel'], shade=-1.2)
    sb.poly([(8, 37), (13, 37), (13, 39), (8, 39)], m['steel'], shade=-1.5)
    sb.capsule(17, 26, 19, 32, 1.7, 1.4, m['steel'])
    sb.capsule(19, 32, 20, 37, 1.4, 1.3, m['steel'])
    sb.poly([(18, 37), (23, 37), (23, 39), (18, 39)], m['steel'], shade=-.5)
    # tabard
    sb.poly([(10, 13), (21, 13), (22, 28), (19, 27), (15, 29), (11, 27), (9, 28)], m['ecloth'], grad=(1, 0, .8))
    sb.ellipse(15.5, 15, 5.5, 4, m['steel'], bulge=1.4)
    sb.rect(10, 22, 12, 1.5, m['leather'])
    # helmet
    sb.ellipse(16, 8, 4.4, 4.6, m['steel'], bulge=1.2)
    sb.poly([(11.6, 8), (20.5, 8), (20.5, 12), (12, 12)], m['steel'], shade=-.4)
    sb.rect(17, 9, 4, 1, m['void'])
    sb.poly([(15, 3.5), (17, 3.5), (13, -3), (11.5, -2)], m['plume'])
    # sword arm back
    sb.capsule(11, 15, 7, 20, 1.5, 1.3, m['steel'], shade=-.3)
    sb.poly([(6, 21), (7.5, 19), (1, 6), (0, 7)], m['steel'], normal=(-.3, -.5, 1), shade=.8)
    sb.capsule(5, 22, 9, 18, .7, .7, m['gold'])
    # kite shield forward
    sb.poly([(20, 12), (28, 12), (28.5, 20), (24, 28), (19.5, 20)], m['paint'], normal=(.15, -.2, 1), grad=(1, 0, .6))
    sb.poly([(23.3, 13), (24.7, 13), (24.7, 26), (23.3, 26)], m['gold'])
    sb.poly([(20, 16.5), (28, 16.5), (28, 18), (20, 18)], m['gold'])
    sb.ellipse(24, 17.3, 1.8, 1.8, m['holy'])
    return sb, m

def crossbowman(T, seed=13):
    sb = SB(32, 38, seed); m = MM(T)
    sb.capsule(12, 24, 9, 31, 1.6, 1.3, m['ecloth2'], shade=-1.2)
    sb.capsule(9, 31, 9, 35, 1.3, 1.2, m['ecloth2'], shade=-1.2)
    sb.poly([(7, 35), (12, 35), (12, 37), (7, 37)], m['leather'], shade=-1)
    sb.capsule(16, 24, 19, 30, 1.6, 1.3, m['ecloth2'])
    sb.capsule(19, 30, 20, 35, 1.3, 1.2, m['ecloth2'])
    sb.poly([(18, 35), (23, 35), (23, 37), (18, 37)], m['leather'])
    sb.poly([(9, 12), (19, 12), (21, 27), (16, 26), (12, 28), (8, 26)], m['ecloth'], grad=(1, 0, .8))
    sb.poly([(9, 12), (19, 12), (19, 19), (9, 19)], m['leather'], shade=0)
    sb.ellipse(15.5, 7.5, 3.8, 4, m['skin'])
    sb.px(17, 7, m['void'])
    # kettle hat
    sb.ellipse(15.5, 5, 4.2, 3, m['steel'])
    sb.poly([(9, 5.5), (22, 5.5), (21, 7), (10, 7)], m['steel'], shade=-.3)
    # crossbow
    sb.capsule(12, 14, 17, 16, 1.4, 1.2, m['ecloth'])
    sb.capsule(17, 16, 22, 14, 1.1, 1, m['skin'])
    sb.poly([(14, 12.5), (27, 12.5), (27, 14.5), (14, 14.5)], m['wood'])
    sb.line(25, 8, 25, 19, m['steel']); sb.line(24, 9, 24, 18, m['steel'], shade=-1)
    sb.line(26, 13, 29, 13, m['steel'])
    return sb, m

def priest(T, seed=14):
    sb = SB(32, 40, seed); m = MM(T)
    sb.poly([(10, 12), (20, 12), (24, 38), (7, 38)], m['robe'], grad=(1, 0, .9))
    sb.poly([(14, 14), (17, 14), (18, 38), (13, 38)], m['robe'], shade=-1)
    sb.poly([(14.5, 13), (16.5, 13), (17, 30), (14, 30)], m['paint'])  # stole
    sb.rect(14, 20, 3, 1, m['gold']); sb.rect(15, 18, 1, 5, m['gold'])
    sb.ellipse(15.5, 13, 5.5, 2.5, m['gold'])
    # hood/head
    sb.ellipse(15.5, 7.5, 3.8, 4, m['skin'])
    sb.poly([(11, 3), (17, 2), (20, 4), (19, 12), (12, 12)], m['robe'], shade=-.2)
    sb.ellipse(17, 8, 2.2, 3, m['skin'])
    sb.px(18, 7, m['void'])
    # halo
    for i in range(24):
        a = i / 24 * math.tau
        sb.px(int(round(14.5 + math.cos(a) * 4.5)), int(round(1.5 + math.sin(a) * 1.2)), m['holy'])
    # book + glowing hand
    sb.capsule(13, 15, 19, 19, 1.5, 1.2, m['robe'], shade=-.4)
    sb.poly([(19, 16), (25, 15), (25, 21), (19, 22)], m['leather'])
    sb.poly([(20, 16.5), (24, 16), (24, 20.5), (20, 21)], m['page'])
    sb.ellipse(22, 13, 2, 2, m['holy'])
    return sb, m

def hound(T, seed=15):
    sb = SB(36, 24, seed); m = MM(T)
    sb.capsule(10, 13, 7, 19, 1.6, 1.2, m['fur'], shade=-1.2)
    sb.capsule(7, 19, 8, 23, 1.2, 1, m['fur'], shade=-1.2)
    sb.capsule(24, 13, 27, 19, 1.6, 1.2, m['fur'], shade=-1.2)
    sb.capsule(27, 19, 28, 23, 1.2, 1, m['fur'], shade=-1.2)
    sb.capsule(6, 10, 1, 6, 1.3, .7, m['fur'])  # tail
    sb.ellipse(16, 11.5, 11, 4.8, m['fur'], bulge=1.2)
    sb.ellipse(23, 10, 5.5, 5.4, m['fur'])
    sb.poly([(8, 14), (24, 14), (22, 16), (10, 16)], m['fur'], shade=-1)
    sb.rect(19, 6, 6, 1.5, m['leather']); sb.px(22, 7, m['steel'])  # collar
    sb.ellipse(29, 7.5, 3.6, 3.2, m['fur'])
    sb.poly([(29, 6), (35, 7.5), (35, 10.5), (29, 10.5)], m['fur'])
    sb.rect(31, 10, 4, 1, m['void']); sb.px(32, 10, m['bone']); sb.px(34, 10, m['bone'])
    sb.poly([(26, 4), (28, 0), (29.5, 4.5)], m['fur'], shade=-.6)
    sb.px(30, 6, m['eye'])
    sb.capsule(12, 13, 14, 19, 1.7, 1.3, m['fur'])
    sb.capsule(14, 19, 13, 23, 1.3, 1, m['fur'])
    sb.capsule(26, 13, 30, 18, 1.7, 1.3, m['fur'])
    sb.capsule(30, 18, 31, 23, 1.3, 1, m['fur'])
    return sb, m

def boss_knight(T, seed=16):
    sb = SB(64, 70, seed); m = MM(T)
    # cape
    sb.poly([(18, 16), (34, 14), (30, 40), (26, 66), (18, 62), (12, 67), (6, 62), (10, 40)], m['cape'], grad=(1, 0, .8))
    # legs
    sb.capsule(25, 44, 20, 56, 3, 2.6, m['steel'], shade=-1.2)
    sb.capsule(20, 56, 19, 66, 2.6, 2.3, m['steel'], shade=-1.2)
    sb.poly([(15, 65), (23, 65), (23, 69), (14, 69)], m['steel'], shade=-1.4)
    sb.capsule(32, 44, 36, 56, 3.2, 2.7, m['steel'])
    sb.capsule(36, 56, 38, 66, 2.7, 2.4, m['steel'])
    sb.poly([(35, 65), (44, 65), (45, 69), (35, 69)], m['steel'], shade=-.5)
    sb.ellipse(36, 55.5, 2.4, 2.2, m['gold'])
    # tasset/tabard
    sb.poly([(21, 36), (39, 36), (41, 52), (36, 50), (30, 53), (24, 50), (19, 52)], m['ecloth'], grad=(1, 0, .8))
    sb.poly([(28.5, 38), (31.5, 38), (31.5, 50), (28.5, 50)], m['gold'])
    # torso armor
    sb.ellipse(30, 30, 10, 9, m['steel'], bulge=1.3)
    sb.ellipse(31, 29, 5, 5, m['steel'], shade=.6, bulge=1.3)
    sb.ellipse(31, 29, 2.6, 2.6, m['holy'])
    sb.rect(20, 37, 21, 2, m['leather'])
    # pauldrons
    sb.ellipse(22, 23, 6, 5, m['steel'], bulge=1.3)
    sb.ellipse(39, 23, 5.5, 4.6, m['steel'], bulge=1.3)
    sb.ellipse(39.5, 22.5, 2, 1.8, m['gold'])
    # helm with crown visor
    sb.ellipse(31, 13, 6.5, 7, m['steel'], bulge=1.2)
    sb.poly([(25, 12), (38, 12), (37.5, 20), (26, 20)], m['steel'], shade=-.4)
    sb.rect(31, 14, 7, 1.5, m['void']); sb.px(34, 14, m['holy']); sb.px(36, 14, m['holy'])
    for i, x in enumerate((25, 29, 33, 37)):
        sb.poly([(x, 7), (x + 2.5, 7), (x + 1.2, 2 - (i % 2) * 2)], m['gold'])
    sb.rect(25, 6, 14, 2, m['gold'])
    sb.poly([(24, 6), (21, -2), (18, 3), (22, 9)], m['plume'])
    # greatsword held forward diagonally down
    sb.capsule(38, 26, 44, 34, 2.4, 2, m['steel'], shade=-.2)
    sb.ellipse(45, 35, 2.4, 2.4, m['leather'])
    sb.poly([(46, 36), (49, 33), (63, 60), (62, 63), (59, 62)], m['blade'], normal=(.3, -.6, 1))
    sb.capsule(41, 39, 50, 31, 1, 1, m['gold'])
    sb.capsule(42, 33, 45, 37, 1, 1, m['leather'])
    # holy aura sparks on blade
    for t in (.3, .55, .8): sb.px(int(48 + 14 * t), int(35 + 26 * t), m['holy'])
    return sb, m

# ======================================================================= PROPS
def gravestone(T, seed=20, kind=0):
    sb = SB(16, 20, seed); m = MM(T)
    if kind == 0:
        sb.poly([(3, 19), (3, 6), (5, 2.5), (8, 1.5), (11, 2.5), (13, 6), (13, 19)], m['stone'], normal=(-.1, -.1, 1), grad=(1, 0, .6))
        sb.rect(5, 7, 6, 1, m['stone'], shade=-1.5); sb.rect(7, 5, 2, 6, m['stone'], shade=-1.5)
        sb.px(10, 13, m['moss']); sb.px(4, 17, m['moss']); sb.px(5, 18, m['moss']); sb.px(12, 16, m['moss'])
    elif kind == 1:
        sb.rect(6.5, 2, 3, 17, m['stone'], normal=(-.2, 0, 1))
        sb.rect(2.5, 6, 11, 3, m['stone'], normal=(0, -.3, 1))
        sb.px(7, 10, m['moss']); sb.px(8, 14, m['moss'])
    else:
        sb.poly([(2, 19), (2.5, 9), (7, 7), (13, 8.5), (14, 19)], m['stone'], normal=(-.3, -.2, 1))
        sb.line(5, 11, 8, 15, m['stone'], shade=-2)
        sb.px(3, 18, m['moss']); sb.px(12, 17, m['moss'])
    return sb, m

def dead_tree(T, seed=21, h=90, w=70):
    sb = SB(w, h, seed); m = MM(T)
    rng = np.random.default_rng(seed)
    def branch(x, y, ang, length, r, depth):
        if depth == 0 or r < .45: return
        x2 = x + math.cos(ang) * length; y2 = y + math.sin(ang) * length
        sb.capsule(x, y, x2, y2, r, r * .7, m['bark'])
        n = 2 if depth > 1 else 1
        for k in range(n):
            na = ang + rng.uniform(-.7, .7) + (k - .5) * .6
            branch(x2, y2, na, length * rng.uniform(.6, .8), r * .68, depth - 1)
    sb.poly([(w / 2 - 6, h), (w / 2 + 7, h), (w / 2 + 2, h - 8), (w / 2 - 2, h - 8)], m['bark'], shade=-.5)
    branch(w / 2, h, -math.pi / 2 + .05, h * .32, 3.6, 6)
    return sb, m

def brazier(T, seed=22):
    sb = SB(14, 26, seed); m = MM(T)
    sb.poly([(5, 25), (9, 25), (8, 14), (6, 14)], m['metal'])
    sb.poly([(3, 25), (11, 25), (10, 23), (4, 23)], m['metal'])
    sb.poly([(1, 11), (13, 11), (11, 15), (3, 15)], m['metal'], normal=(0, .3, 1))
    sb.rect(1, 10, 12, 1, m['metal'], shade=1)
    sb.ellipse(7, 7, 5, 5, m['fire'])
    sb.ellipse(7, 7.5, 3, 3.5, m['fire'], shade=1.5)
    sb.poly([(4, 5), (6, 0), (7, 4)], m['fire']); sb.poly([(8, 4), (10, -1), (11, 6)], m['fire'])
    return sb, m

def banner(T, seed=23, h=40):
    sb = SB(16, h, seed); m = MM(T)
    sb.capsule(3, 2, 3, h - 1, .8, .8, m['wood'])
    sb.ellipse(3, 2, 1.5, 1.5, m['gold'])
    sb.capsule(3, 5, 14, 5, .6, .6, m['wood'])
    pts = [(4, 5), (14, 5), (14, h * .62), (11.5, h * .55), (9, h * .66), (6.5, h * .55), (4, h * .62)]
    sb.poly(pts, m['cloth'], grad=(1, 0, .9))
    sb.ellipse(9, h * .3, 2.6, 2.6, m['bone'])
    sb.px(8, int(h * .3), m['void']); sb.px(10, int(h * .3), m['void'])
    sb.px(9, int(h * .3) + 2, m['rune'])
    return sb, m

def corpse(T, seed=24):
    sb = SB(26, 10, seed); m = MM(T)
    sb.capsule(3, 7, 15, 7.5, 2.3, 2.1, m['cloth'])
    sb.ellipse(19, 7, 2.6, 2.4, m['skin'])
    sb.capsule(15, 6, 23, 4, 1, .9, m['cloth'], shade=-.5)
    sb.capsule(2, 8, -1, 6, 1.4, 1.2, m['cloth2'])
    sb.ellipse(10, 8.5, 3, 1, m['blood'])
    return sb, m

def crypt(T, seed=30, w=150, h=170, tier=2):
    """Necromancer stronghold: gothic mausoleum with spires and glowing rune door."""
    sb = SB(w, h, seed); m = MM(T)
    cx = w // 2 - 10
    # back tower
    sb.poly([(cx - 46, h), (cx - 46, 60), (cx - 26, 60), (cx - 26, h)], m['stone'], normal=(-.3, 0, 1), shade=-1.3)
    sb.poly([(cx - 50, 62), (cx - 36, 10), (cx - 22, 62)], m['roof'], normal=(-.4, -.3, 1), shade=-.8)
    # main hall
    sb.poly([(cx - 34, h), (cx - 34, 74), (cx + 40, 74), (cx + 40, h)], m['stone'], normal=(0, 0, 1))
    sb.poly([(cx + 40, h), (cx + 40, 74), (cx + 52, 80), (cx + 52, h)], m['stone'], normal=(.8, 0, .6))
    # pediment / roof
    sb.poly([(cx - 40, 76), (cx + 3, 36), (cx + 46, 76)], m['roof'], normal=(0, -.6, 1))
    sb.poly([(cx + 46, 76), (cx + 3, 36), (cx + 56, 80)], m['roof'], normal=(.7, -.4, .7))
    sb.poly([(cx - 26, 72), (cx + 3, 46), (cx + 32, 72)], m['stone'], normal=(0, .2, 1), shade=-.6)
    # rose window
    sb.ellipse(cx + 3, 62, 7, 7, m['stone'], shade=.6)
    sb.ellipse(cx + 3, 62, 5.3, 5.3, m['glass'])
    for a in range(8):
        aa = a / 8 * math.tau
        sb.line(cx + 3, 62, int(cx + 3 + math.cos(aa) * 5), int(62 + math.sin(aa) * 5), m['stone'], shade=-1)
    # columns
    for x in (cx - 30, cx - 18, cx + 24, cx + 36):
        sb.capsule(x, 80, x, h - 6, 3, 3, m['stone'], shade=.3)
        sb.rect(x - 4, 77, 8, 3, m['stone'], shade=.8)
        sb.rect(x - 4, h - 7, 8, 5, m['stone'], shade=-.3)
    # door arch
    sb.poly([(cx - 10, h - 2), (cx - 10, 108), (cx - 6, 98), (cx + 3, 92), (cx + 12, 98), (cx + 16, 108), (cx + 16, h - 2)], m['stone'], shade=-.5)
    sb.poly([(cx - 7, h - 2), (cx - 7, 110), (cx - 4, 102), (cx + 3, 96.5), (cx + 10, 102), (cx + 13, 110), (cx + 13, h - 2)], m['doorglow'])
    sb.poly([(cx - 5, h - 2), (cx - 5, 112), (cx + 3, 101), (cx + 11, 112), (cx + 11, h - 2)], m['doorglow'], shade=-2)
    # runes around arch
    for i in range(9):
        a = math.pi + i / 8 * math.pi
        sb.px(int(cx + 3 + math.cos(a) * 15), int(112 + math.sin(a) * 18), m['rune'])
    # steps
    for i in range(3):
        sb.rect(cx - 22 - i * 4, h - 6 + i * 2, 50 + i * 8, 2, m['stone'], normal=(0, -.8, .6), shade=.5 - i * .2)
    # spires
    for sx, top, sh in ((cx + 47, 22, 0), (cx - 36, 10, -1)):
        if sh == 0:
            sb.poly([(sx - 6, 82), (sx + 6, 82), (sx + 6, 50), (sx - 6, 50)], m['stone'], normal=(.3, 0, 1))
            sb.poly([(sx - 8, 52), (sx, top), (sx + 8, 52)], m['roof'], normal=(.3, -.4, 1))
            sb.rect(sx - 2, 60, 4, 8, m['glass'])
    # skull keystone
    sb.ellipse(cx + 3, 86, 4, 3.6, m['bone'])
    sb.px(cx + 1, 86, m['rune']); sb.px(cx + 5, 86, m['rune'])
    # cracks / moss texture lines
    rng = np.random.default_rng(seed)
    for _ in range(18 + tier * 6):
        x = rng.integers(cx - 33, cx + 39); y = rng.integers(80, h - 8)
        L = rng.integers(2, 6)
        sb.line(x, y, x + rng.integers(-2, 3), y + L, m['stone'], shade=-1.6, only_empty=False)
    for _ in range(25):
        x = rng.integers(cx - 34, cx + 52); y = rng.integers(140, h - 2)
        if sb.mat[y, x] >= 0: sb.px(x, y, m['moss'])
    # brick courses
    for y in range(84, h - 8, 7):
        for x in range(cx - 33, cx + 40):
            if sb.mat[y, x] == m['stone']: sb.off[y, x] -= .9
    return sb, m

def summoning_circle(T, rx=34, ry=9, seed=31):
    w, h = rx * 2 + 4, ry * 2 + 4
    sb = SB(w, h, seed); m = MM(T)
    cx, cy = w / 2, h / 2
    for r_, mat in ((1.0, 'rune'), (.72, 'rune')):
        for i in range(int(260 * r_)):
            a = i / (260 * r_) * math.tau
            sb.px(int(cx + math.cos(a) * rx * r_), int(cy + math.sin(a) * ry * r_), m[mat])
    # pentagram-ish star
    pts = [(cx + math.cos(a) * rx * .72, cy + math.sin(a) * ry * .72) for a in [(-math.pi / 2 + k * 4 * math.pi / 5) for k in range(6)]]
    for i in range(5):
        sb.line(int(pts[i][0]), int(pts[i][1]), int(pts[i + 1][0]), int(pts[i + 1][1]), m['rune'])
    for k in range(10):
        a = k / 10 * math.tau
        sb.px(int(cx + math.cos(a) * rx * .86), int(cy + math.sin(a) * ry * .86), m['rune2'])
    return sb, m

def wagon(T, seed=32):
    sb = SB(52, 30, seed); m = MM(T)
    sb.poly([(4, 10), (44, 14), (43, 22), (5, 19)], m['wood'], normal=(0, -.2, 1))
    for x in range(8, 42, 6): sb.line(x, 11, x, 20, m['wood'], shade=-1.5)
    sb.poly([(40, 14), (51, 4), (52, 6), (42, 17)], m['wood'], shade=-.5)
    sb.ellipse(12, 22, 7, 7, m['wood'], shade=-.4)
    sb.ellipse(12, 22, 5, 5, m['void'])
    for a in range(6):
        aa = a / 6 * math.pi
        sb.line(int(12 - math.cos(aa) * 5), int(22 - math.sin(aa) * 5), int(12 + math.cos(aa) * 5), int(22 + math.sin(aa) * 5), m['wood'])
    sb.ellipse(36, 26, 4, 3, m['wood'], shade=-1)  # broken wheel lying
    sb.erase_px(44, 14)
    return sb, m

def bones_pile(T, seed=33):
    sb = SB(18, 8, seed); m = MM(T)
    sb.ellipse(5, 5, 2.4, 2.2, m['bone'])
    sb.px(5, 5, m['void']); sb.px(6, 5, m['void'])
    sb.capsule(8, 6, 16, 4, .7, .7, m['bone']); sb.capsule(9, 3, 14, 7, .6, .6, m['bone'], shade=-.5)
    return sb, m

def fence(T, seed=34, w=60):
    sb = SB(w, 22, seed); m = MM(T)
    for x in range(2, w, 7):
        sb.rect(x, 3, 2, 18, m['metal'])
        sb.poly([(x - .5, 4), (x + 2.5, 4), (x + 1, 0)], m['metal'], shade=.5)
    sb.rect(0, 7, w, 1, m['metal'], shade=.6); sb.rect(0, 16, w, 1, m['metal'], shade=-.2)
    return sb, m

# ======================================================================= ICONS (16x16)
def icon(T, kind, seed=40, size=16):
    sb = SB(size, size, seed); m = MM(T)
    c = size / 2
    if kind == 'soul':
        sb.poly([(4, 10), (6, 4), (8, 7), (9, 1), (12, 7), (12.5, 11)], m['soulfire'])
        sb.ellipse(8, 11, 4.8, 4, m['soulfire'])
        sb.ellipse(8, 11, 2.6, 2.4, m['soulfire'], shade=1.5)
        sb.px(7, 11, m['void']); sb.px(9, 11, m['void'])
    elif kind == 'gold':
        sb.ellipse(9.5, 9.5, 5.5, 5.5, m['gold'], shade=-1)
        sb.ellipse(7, 7, 5.5, 5.5, m['gold'], bulge=1.5)
        sb.ellipse(7, 7, 3.3, 3.3, m['gold'], shade=-1.2, bulge=2)
        sb.rect(6, 5, 2, 4, m['gold'], shade=1)
    elif kind == 'corpse':
        sb.poly([(5, 1), (11, 1), (13.5, 5), (11, 15), (5, 15), (2.5, 5)], m['wood'], normal=(-.2, -.2, 1))
        sb.rect(7, 4, 2, 7, m['bone']); sb.rect(5, 6, 6, 2, m['bone'])
    elif kind == 'bone':
        sb.capsule(4, 12, 12, 4, 1.4, 1.4, m['bone'])
        for x, y in ((3, 11), (5, 13), (11, 3), (13, 5)): sb.ellipse(x, y, 1.8, 1.8, m['bone'])
    elif kind == 'essence':
        sb.poly([(8, 1), (13, 7), (8, 15), (3, 7)], m['crystal'], normal=(-.3, -.3, 1))
        sb.poly([(8, 1), (13, 7), (8, 8)], m['crystal'], shade=1.2)
        sb.poly([(3, 7), (8, 8), (8, 15)], m['crystal'], shade=-1)
    elif kind == 'blood':
        sb.rect(6, 1, 4, 3, m['wood'])
        sb.ellipse(8, 10, 5, 5, m['glassv'])
        sb.ellipse(8, 11, 4, 3.6, m['blood2'])
        sb.px(6, 8, m['white'])
    elif kind == 'relic':
        sb.poly([(8, 0), (11, 5), (9, 15), (7, 15), (5, 5)], m['relic'], normal=(-.3, -.3, 1))
        sb.poly([(8, 0), (11, 5), (8, 7)], m['relic'], shade=1)
    elif kind == 'skull':
        sb.ellipse(8, 7, 6, 5.6, m['bone'])
        sb.rect(5, 10, 6, 4, m['bone'])
        sb.rect(4, 6, 3, 3, m['void']); sb.rect(9, 6, 3, 3, m['void'])
        sb.px(5, 7, m['eye']); sb.px(10, 7, m['eye'])
        sb.px(7, 12, m['void']); sb.px(9, 12, m['void'])
    elif kind == 'sword':
        sb.poly([(2, 14), (3, 15), (14, 3), (14, 1), (12, 1)], m['steel'], normal=(-.3, -.3, 1))
        sb.capsule(2, 10, 6, 14, .8, .8, m['gold']); sb.capsule(1, 15, 3, 13, 1, 1, m['leather'])
    elif kind == 'shield':
        sb.poly([(2, 2), (14, 2), (14, 8), (8, 15), (2, 8)], m['steel'], normal=(-.2, -.3, 1))
        sb.poly([(4, 4), (12, 4), (12, 8), (8, 12.5), (4, 8)], m['bone'])
    elif kind == 'scroll':
        sb.rect(3, 3, 10, 10, m['page'])
        sb.capsule(2, 3, 14, 3, 1.6, 1.6, m['page'], shade=-.6)
        sb.capsule(2, 13, 14, 13, 1.6, 1.6, m['page'], shade=-.6)
        for y in (6, 8, 10): sb.line(5, y, 11, y, m['void'])
    elif kind == 'crown':
        sb.poly([(2, 13), (2, 4), (5, 8), (8, 2), (11, 8), (14, 4), (14, 13)], m['gold'], normal=(-.2, -.3, 1))
        sb.rect(2, 11, 12, 2, m['gold'], shade=-1)
        sb.px(8, 9, m['eye']); sb.px(5, 11, m['relic']); sb.px(11, 11, m['relic'])
    elif kind == 'chest':
        sb.rect(2, 7, 12, 8, m['wood'])
        sb.poly([(2, 7), (2, 4), (5, 2), (11, 2), (14, 4), (14, 7)], m['wood'], normal=(0, -.4, 1))
        sb.rect(2, 7, 12, 1, m['gold']); sb.rect(7, 6, 2, 3, m['gold'], shade=1)
    elif kind == 'tower':
        sb.rect(4, 5, 8, 10, m['stone'])
        sb.poly([(3, 6), (8, 0), (13, 6)], m['roof'])
        sb.rect(7, 10, 2, 5, m['glassg'])
    elif kind == 'flask':
        sb.rect(6.5, 1, 3, 5, m['glassv'])
        sb.ellipse(8, 10.5, 5, 4.8, m['glassv'])
        sb.ellipse(8, 11.5, 4, 3.5, m['bile'])
    elif kind == 'map':
        sb.poly([(1, 3), (5, 1), (11, 3), (15, 1), (15, 13), (11, 15), (5, 13), (1, 15)], m['page'])
        sb.line(4, 11, 7, 7, m['blood2']); sb.line(7, 7, 11, 6, m['blood2']); sb.px(12, 5, m['eye'])
    elif kind == 'hourglass':
        sb.rect(3, 1, 10, 2, m['wood']); sb.rect(3, 13, 10, 2, m['wood'])
        sb.poly([(4, 3), (12, 3), (8.5, 8), (12, 13), (4, 13), (7.5, 8)], m['glassv'])
        sb.poly([(5, 11), (11, 11), (11, 13), (5, 13)], m['gold'])
    elif kind == 'gear':
        for a in range(8):
            aa = a / 8 * math.tau
            sb.ellipse(8 + math.cos(aa) * 5.5, 8 + math.sin(aa) * 5.5, 1.6, 1.6, m['steel'])
        sb.ellipse(8, 8, 5, 5, m['steel']); sb.ellipse(8, 8, 2, 2, m['void'])
    elif kind == 'raise':
        sb.rect(1, 12, 14, 4, m['dirt'])
        sb.capsule(8, 13, 8, 6, 1.5, 1.4, m['bone'])
        for k, x in enumerate((5.5, 7, 8.5, 10)):
            sb.capsule(8, 6, x + (k - 1.5) * .6, 2 - (k % 2), .6, .6, m['bone'])
        sb.px(4, 10, m['soulfire']); sb.px(12, 9, m['soulfire']); sb.px(10, 4, m['soulfire'])
    elif kind == 'burst':
        for a in range(8):
            aa = a / 8 * math.tau
            sb.line(8, 8, int(8 + math.cos(aa) * 7), int(8 + math.sin(aa) * 7), m['soulfire'])
        sb.ellipse(8, 8, 3.5, 3.5, m['soulfire'], shade=1.5)
    elif kind == 'wall':
        for i, x in enumerate((2, 6, 10)):
            sb.poly([(x, 15), (x + 4, 15), (x + 2, 3 + (i % 2) * 2)], m['bone'])
        sb.rect(1, 12, 14, 3, m['bone'], shade=-1)
    elif kind == 'plague':
        for x, y, r in ((5, 9, 4), (10, 7, 4.5), (8, 11, 4)):
            sb.ellipse(x, y, r, r * .9, m['bile'])
        sb.px(6, 8, m['void']); sb.px(10, 6, m['void'])
    elif kind == 'haste':
        sb.ellipse(8, 9, 6, 6, m['steel'])
        sb.ellipse(8, 9, 4.5, 4.5, m['page'])
        sb.line(8, 9, 8, 5, m['void']); sb.line(8, 9, 11, 9, m['void'])
        sb.rect(6, 1, 4, 2, m['steel'])
    elif kind == 'heart':
        sb.ellipse(5.5, 6, 3.5, 3.5, m['blood2']); sb.ellipse(10.5, 6, 3.5, 3.5, m['blood2'])
        sb.poly([(2.2, 7), (13.8, 7), (8, 14.5)], m['blood2'])
    elif kind == 'play':
        sb.poly([(4, 2), (14, 8), (4, 14)], m['white'])
    elif kind == 'portal':
        sb.ellipse(8, 8, 6.5, 7, m['soulfire'])
        sb.ellipse(8, 8, 4, 5, m['void'])
        sb.ellipse(8, 8, 1.6, 2, m['soulfire'], shade=1)
    elif kind == 'ad':
        sb.rect(1, 3, 14, 10, m['steel'])
        sb.rect(2, 4, 12, 8, m['void'])
        sb.poly([(6, 5), (11, 8), (6, 11)], m['gold'])
    return sb, m

def bone_palisade(T, seed=50, w=70, h=60):
    """Crude barricade of sharpened stakes, lashed bones and skulls - gritty-direction stronghold edge."""
    sb = SB(w, h, seed); m = MM(T)
    rng = np.random.default_rng(seed)
    for i, x in enumerate(range(3, w - 3, 7)):
        top = 6 + rng.integers(0, 12)
        lean = rng.uniform(-2, 2)
        sb.poly([(x - 3, h), (x + 3, h), (x + 3 + lean, top + 6), (x + lean, top), (x - 3 + lean, top + 6)], m['wood'], normal=(-.3, -.1, 1), grad=(1, 0, .8))
        if i % 2 == 0:
            sb.ellipse(x + lean, top + 2, 3.2, 3, m['bone'])
            sb.px(int(x + lean) - 1, top + 2, m['void']); sb.px(int(x + lean) + 1, top + 2, m['void'])
    for y in (h * .45, h * .75):
        sb.capsule(0, y, w, y + rng.uniform(-3, 3), 1.2, 1.2, m['rope'])
    for _ in range(10):
        x = rng.uniform(4, w - 4); y = rng.uniform(h * .4, h - 4)
        a = rng.uniform(0, math.pi)
        sb.capsule(x, y, x + math.cos(a) * 6, y + math.sin(a) * 3, .9, .9, m['bone'], shade=-.5)
    return sb, m

def crow(T, seed=51, flying=True):
    sb = SB(12, 8, seed); m = MM(T)
    sb.ellipse(6, 4.5, 3, 1.6, m['feather'])
    sb.ellipse(9, 3.5, 1.4, 1.3, m['feather'])
    sb.px(11, 4, m['claw'])
    if flying:
        sb.poly([(4, 4), (7, 4), (3, 0), (1, 1)], m['feather'], shade=-.5)
    sb.poly([(3, 4), (0, 3), (0, 5)], m['feather'])
    return sb, m

def siege_ram_cart(T, seed=52):
    """enemy mantlet / siege shield on wheels."""
    sb = SB(34, 30, seed); m = MM(T)
    sb.poly([(4, 2), (30, 4), (30, 24), (4, 24)], m['wood'], normal=(.1, -.1, 1))
    for x in range(7, 30, 5): sb.line(x, 3, x, 23, m['wood'], shade=-1.4)
    sb.rect(4, 10, 26, 2, m['metal']); sb.rect(4, 18, 26, 2, m['metal'])
    sb.ellipse(17, 13, 4, 4, m['paint'])
    sb.px(17, 13, m['holy'])
    sb.ellipse(9, 25, 4.5, 4.5, m['wood'], shade=-.6); sb.ellipse(9, 25, 1.4, 1.4, m['metal'])
    sb.ellipse(26, 25, 4.5, 4.5, m['wood'], shade=-.6); sb.ellipse(26, 25, 1.4, 1.4, m['metal'])
    return sb, m

def bone_dragon(T, seed=60):
    """Elite monstrosity: skeletal dragon in flight, facing right, ~120x84."""
    sb = SB(124, 86, seed); m = MM(T)
    # far wing (behind body), raised up-right
    sb.poly([(58, 36), (66, 16), (74, 2), (78, 14), (88, 0), (90, 14), (100, 8), (84, 28), (70, 36)], m['membrane'], shade=-1.3, alpha=.85)
    sb.capsule(58, 36, 66, 16, 1.6, 1.2, m['bone'], shade=-1.3)
    for (x, y) in ((74, 2), (88, 0), (100, 8)):
        sb.capsule(66, 16, x, y, .9, .5, m['bone'], shade=-1.3)
    # tail: chain of vertebrae curving back-left
    pts = [(46, 46), (36, 52), (26, 54), (16, 52), (8, 46), (3, 38)]
    for i in range(len(pts) - 1):
        r = 2.6 - i * .4
        sb.capsule(*pts[i], *pts[i + 1], r, r - .3, m['bone'], shade=-.4)
        sb.px(int(pts[i][0]), int(pts[i][1] - r - 1), m['bone'])
    sb.poly([(3, 38), (0, 32), (6, 35)], m['bone'])
    # rear leg
    sb.capsule(46, 48, 44, 60, 2.2, 1.6, m['bone'], shade=-.8)
    sb.capsule(44, 60, 50, 68, 1.6, 1.2, m['bone'], shade=-.8)
    for k in range(3): sb.capsule(50, 68, 51 + k * 2, 72, .6, .5, m['bone'], shade=-.8)
    # ribcage body
    sb.ellipse(58, 46, 14, 9, m['void'])
    sb.capsule(44, 42, 74, 38, 2, 2.2, m['bone'])  # spine
    for i, x in enumerate(range(48, 74, 4)):
        sb.capsule(x, 40, x - 2 + i * .2, 52 + math.sin(i * .6) * 2, .9, .7, m['bone'])
    sb.ellipse(58, 47, 3, 3, m['soulcore'])  # soul heart
    # neck: S-curve vertebrae
    neck = [(74, 38), (82, 30), (88, 24), (96, 22), (102, 24)]
    for i in range(len(neck) - 1):
        sb.capsule(*neck[i], *neck[i + 1], 2.4 - i * .25, 2.2 - i * .25, m['bone'])
        sb.px(int(neck[i][0]), int(neck[i][1] - 3), m['bone'], shade=-.5)
    # skull
    sb.poly([(100, 20), (110, 18), (122, 24), (121, 28), (110, 30), (102, 30)], m['bone'], normal=(.1, -.3, 1))
    sb.poly([(104, 30), (118, 30), (121, 34), (106, 34)], m['bone'], shade=-.6)  # jaw open
    sb.rect(106, 30, 13, 1, m['void'])
    for x in range(107, 120, 2): sb.px(x, 31, m['bone'], shade=1)
    sb.ellipse(108, 23, 2, 1.6, m['void']); sb.px(108, 23, m['eye'])
    sb.poly([(101, 20), (94, 12), (98, 13), (104, 19)], m['bone'], shade=-.3)  # horns
    sb.poly([(104, 19), (100, 8), (103, 10), (107, 18)], m['bone'])
    # front leg
    sb.capsule(70, 46, 74, 58, 2.4, 1.8, m['bone'])
    sb.capsule(74, 58, 82, 62, 1.8, 1.2, m['bone'])
    for k in range(3): sb.capsule(82, 62, 85 + k, 64 + k * 1.5, .6, .5, m['bone'])
    # near wing (in front): arm bones + scalloped membrane swept back
    wr_ = (56, 8)
    sb.poly([(64, 38), (72, 22), wr_, (50, 0), (46, 14), (32, 2), (32, 18), (14, 10), (24, 28), (38, 34), (50, 42)], m['membrane'], alpha=.92, grad=(1, 1, .5))
    sb.capsule(64, 38, 72, 22, 2.2, 1.8, m['bone'])
    sb.capsule(72, 22, wr_[0], wr_[1], 1.8, 1.3, m['bone'])
    for (x, y) in ((50, 0), (32, 2), (14, 10)):
        sb.capsule(wr_[0], wr_[1], x, y, 1, .5, m['bone'])
    sb.poly([(56, 8), (60, 2), (59, 9)], m['bone'])  # wrist claw
    return sb, m

def vampire_lord(T, seed=61):
    """Crimson Court noble (spirit/vampire line) with high collar cape and blood rapier."""
    sb = SB(34, 44, seed); m = MM(T)
    sb.poly([(8, 12), (22, 10), (27, 30), (30, 43), (22, 40), (16, 43), (9, 40), (3, 43), (6, 28)], m['cloth2'], grad=(1, 0, .8))
    sb.poly([(6, 6), (11, 13), (9, 4)], m['cloth2']); sb.poly([(22, 4), (21, 12), (26, 6)], m['cloth2'])
    sb.capsule(14, 28, 12, 42, 1.5, 1.3, m['cloth'], shade=-1.1)
    sb.capsule(18, 28, 20, 42, 1.5, 1.3, m['cloth'])
    sb.poly([(11, 13), (21, 13), (22, 30), (10, 30)], m['cloth'], grad=(1, 0, .7))
    sb.rect(15, 14, 2, 14, m['gold'])
    sb.ellipse(16, 8, 3.6, 4, m['skin'])
    sb.poly([(12, 5), (16, 2.5), (20, 5), (19, 7), (13, 7)], m['hair'])
    sb.px(17, 8, m['eye']); sb.px(19, 8, m['eye'])
    sb.capsule(20, 15, 26, 20, 1.3, 1, m['cloth'])
    sb.ellipse(26.5, 20.5, 1.3, 1.3, m['skin'])
    sb.poly([(27, 20), (33, 8), (34, 9), (28, 21)], m['bloodblade'])
    sb.capsule(25, 22, 29, 18, .6, .6, m['gold'])
    return sb, m

def snow_pine(T, seed=70, h=90):
    """Foreground conifer: drooping boughs built from overlapping fronds, ragged needle fringes and snow clumps
    resting on the upper side of each bough (light from the upper left)."""
    w = int(h * .66); sb = SB(w, h, seed); m = MM(T); rng = np.random.default_rng(seed)
    cx = w / 2 + rng.uniform(-1, 1)
    # trunk runs up inside the canopy so the boughs always sit on it; flared root at the base
    ty = int(h * .45)
    sb.poly([(cx - 1.5, ty), (cx + 1.5, ty), (cx + 2.5, h - 3), (cx + 4, h), (cx - 4, h), (cx - 2.5, h - 3)], m['bark'], normal=(-.4, 0, 1), grad=(0, 1, .8))
    tiers = max(6, int(h / 11))
    for i in range(tiers):
        t = i / (tiers - 1)
        y0 = 3 + t * (h - 20) * .88 + rng.uniform(-1, 1)
        reach = 3 + t * (w / 2 - 3) * rng.uniform(.88, 1.0)
        drop = 5 + t * 9
        snows = []   # drawn after both sides' boughs so the far side can't cover the near side's snow
        for side in (-1, 1):
            nf = 2 + int(t * 3)
            for k in range(nf):
                f = (k + 1) / nf
                r = reach * (.45 + .55 * f) * rng.uniform(.9, 1.05)
                tipx = cx + side * r; tipy = y0 + drop * (.55 + .45 * f) + rng.uniform(-1, 1.5)
                base = y0 + (k * 1.5)
                nrm = (side * .55 - .25, -.35 - .2 * (1 - f), 1)
                sb.poly([(cx - side * 2, base - 1), (tipx - side * r * .25, base + (tipy - base) * .35), (tipx, tipy), (tipx - side * r * .35, tipy + 1.5),
                         (cx - side * 2, base + 4 + drop * .3)], m['needle'], normal=nrm, grad=(1, 0, .9))
                # ragged fringe under the bough
                for j in range(int(r / 3)):
                    fx = cx + side * (r * (j + .5) / max(1, int(r / 3)))
                    fy = base + (tipy - base) * ((j + .5) / max(1, int(r / 3))) + 1.5
                    sb.poly([(fx - 1.2, fy - 1), (fx + 1.2, fy - 1), (fx + side * .4, fy + 2 + rng.uniform(0, 1.5))], m['needle'], normal=(side * .3, .5, 1))
                # snow resting on top of the bough, heavier toward the lit side
                if rng.random() < (.9 if side < 0 else .7):
                    sl = .55 + .3 * rng.random()
                    snows.append([(cx - side * .5, base - 1.1), (cx + side * r * sl, base + (tipy - base) * sl - 1.6), (cx + side * r * (sl + .12), base + (tipy - base) * (sl + .12) - .4),
                             (cx + side * r * sl * .5, base + (tipy - base) * sl * .5 + .6)])
        for pts in snows: sb.poly(pts, m['snow'], normal=(-.25, -.9, .6))
    # crown
    sb.poly([(cx, 0), (cx + 2.5, 7), (cx - 2.5, 7)], m['needle'], normal=(-.3, -.4, 1))
    sb.poly([(cx, 0), (cx + 1, 3), (cx - 1.5, 3.5)], m['snow'], normal=(-.2, -.9, .6))
    # the boughs of each side carry their own normal, which leaves a hard light/dark seam down the middle; replace
    # the sideways part with one that turns smoothly around the trunk (a cone), keeping each bough's up/down tilt
    nd = sb.mat == m['needle']
    if nd.any():
        P = sb.pad; u = np.clip((sb.X - (cx + P)) / (w / 2), -1, 1)
        nx = np.sin(u * 1.2) * .6 - .2
        n = sb.n.copy(); n[..., 0] = nx
        n /= np.linalg.norm(n, axis=-1, keepdims=True) + 1e-6
        sb.n[nd] = n[nd]
    return sb, m

def snow_rock(T, seed=71, w=40, h=22):
    sb = SB(w, h, seed); m = MM(T)
    sb.poly([(2, h), (5, 8), (14, 3), (26, 4), (36, 10), (w - 1, h)], m['stone'], normal=(-.3, -.3, 1), grad=(1, 0, .8))
    sb.poly([(5, 9), (14, 3), (26, 4), (36, 11), (28, 9), (20, 10), (12, 8)], m['snow'], normal=(0, -.9, .5))
    return sb, m
