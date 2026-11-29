"""Alpha sprite additions: new undead, invaders and bosses built with the Phase 1 primitive kit.
Enemies are authored facing right (like sprites.py) and flipped by the pipeline."""
import math
import numpy as np
from core import SB
from sprites import MM


# ======================================================================= shared skeleton body
def _skel_body(sb, m, legs=True):
    sb.capsule(13, 24, 11, 30, 1.1, 0.9, m['bone'], shade=-1.2)
    sb.capsule(11, 30, 10, 35.5, 0.9, 0.8, m['bone'], shade=-1.2)
    sb.poly([(8, 35), (12, 35), (12, 37), (8, 37)], m['bone'], shade=-1.2)
    sb.poly([(10, 22), (17, 22), (18, 28), (16, 27), (15, 30), (13, 27), (11, 29), (9.5, 26)], m['cloth'], normal=(0, -.2, 1), grad=(1, 0, .6))
    sb.ellipse(13.5, 22.5, 3.4, 1.8, m['bone'])
    sb.capsule(13.5, 21, 13, 13, 1.0, 1.0, m['bone'], shade=-.5)
    sb.ellipse(14, 15.5, 4.3, 4.0, m['void'])
    for i, y in enumerate((12.5, 14.5, 16.5, 18.3)):
        w = 4.2 - abs(i - 1.2) * .5
        sb.capsule(14 - w, y + .6, 14 + w, y - .2, .6, .6, m['bone'])
    sb.capsule(13.2, 11.5, 13.2, 19.5, .7, .7, m['bone'], shade=-.4)
    sb.capsule(10, 11.5, 17.5, 11.5, .8, .8, m['bone'])
    sb.capsule(15, 24, 17, 30, 1.2, 1.0, m['bone'])
    sb.capsule(17, 30, 17.5, 35.5, 1.0, .85, m['bone'])
    sb.poly([(16, 35), (21, 35.5), (21, 37), (16, 37)], m['bone'])


def _skull(sb, m, y=0):
    sb.ellipse(15.5, 6.5 + y, 4.4, 4.2, m['bone'])
    sb.poly([(14, 8 + y), (20, 8 + y), (20, 11 + y), (18, 11.5 + y), (14, 11 + y)], m['bone'], normal=(.2, .2, 1))
    sb.rect(16, 10 + y, 4, 1, m['void'])
    for x in (16, 18): sb.px(x, 11 + y, m['bone'])
    sb.rect(16, 6 + y, 2, 2, m['void']); sb.rect(19, 6 + y, 1, 2, m['void'])
    sb.px(17, 6 + y, m['eye']); sb.px(19, 6 + y, m['eye'])


def skeleton_spearman(T, seed=7):
    sb = SB(34, 40, seed); m = MM(T)
    sb.capsule(13, 14, 17, 18, .9, .8, m['bone'], shade=-1.2)
    _skel_body(sb, m)
    _skull(sb, m)
    # open-face cap
    sb.poly([(11, 5), (13, 2), (17, 1.5), (20, 3.5), (20.5, 5.5), (11, 5.5)], m['rust'], normal=(-.1, -.6, 1), grad=(1, 0, .8))
    # long spear levelled forward
    sb.capsule(11, 12, 14, 16, .9, .8, m['bone'])
    sb.ellipse(15, 16.5, 1.3, 1.3, m['bone'])
    sb.line(2, 21, 30, 13, m['wood'])
    sb.poly([(29, 12), (33.5, 11.5), (30, 14.5)], m['steel'], normal=(.1, -.6, 1))
    sb.px(28, 13, m['rune'])
    # small round buckler on back arm
    sb.ellipse(19, 19, 2.6, 3.4, m['wood'], bulge=1.6)
    sb.px(19, 19, m['steel'])
    return sb, m


def bone_guard(T, seed=8):
    sb = SB(32, 40, seed); m = MM(T)
    _skel_body(sb, m)
    _skull(sb, m, y=1)
    # great helm
    sb.poly([(10.5, 6), (12, 1.5), (16, 0), (20, 1.5), (21.5, 6), (21.5, 10), (10.5, 10)], m['rust'], normal=(-.1, -.4, 1), grad=(1, 0, .8))
    sb.rect(15, 6, 6, 1, m['void']); sb.px(17, 6, m['eye']); sb.px(19, 6, m['eye'])
    sb.poly([(15, 0), (17, 0), (16, -3)], m['rust'])
    # mail mantle
    sb.poly([(9, 10.5), (19, 10.5), (20, 14), (8, 14)], m['metal'], normal=(0, -.3, 1))
    # short axe raised behind
    sb.capsule(11, 12, 8, 7, .9, .8, m['bone'])
    sb.line(8, 9, 6, -1, m['wood'])
    sb.poly([(3, 0), (8, -2), (8, 3), (4, 3)], m['steel'], normal=(-.3, -.4, 1))
    # tower shield, tall
    sb.poly([(18, 10), (27, 10), (27.5, 30), (22.5, 34), (17.5, 30)], m['rust'], normal=(.15, -.15, 1), grad=(1, 0, .6))
    sb.poly([(19.5, 12), (25.5, 12), (26, 29), (22.5, 32), (19, 29)], m['wood'], normal=(.1, -.1, 1))
    sb.ellipse(22.5, 19, 2.4, 2.4, m['bone'])
    sb.px(21, 19, m['void']); sb.px(23, 19, m['void']); sb.px(22, 21, m['rune'])
    for y in (13, 27): sb.px(22, y, m['steel'])
    return sb, m


def rotting_corpse(T, seed=9):
    sb = SB(30, 38, seed); m = MM(T)
    # dragging back leg
    sb.capsule(12, 24, 9, 31, 1.6, 1.3, m['flesh'], shade=-1.3)
    sb.capsule(9, 31, 8, 36, 1.3, 1.2, m['flesh'], shade=-1.3)
    sb.poly([(6, 36), (11, 36), (11, 37.5), (6, 37.5)], m['flesh'], shade=-1.4)
    sb.capsule(16, 24, 18, 31, 1.7, 1.4, m['cloth2'])
    sb.capsule(18, 31, 18.5, 36, 1.4, 1.2, m['flesh'])
    sb.poly([(16.5, 36), (21.5, 36), (21.5, 37.5), (16.5, 37.5)], m['flesh'], shade=-.4)
    # torn shirt, hunched
    sb.poly([(9, 13), (19, 12), (21, 26), (8, 26)], m['cloth'], grad=(1, 0, .8))
    sb.poly([(14, 16), (18, 15), (18, 22), (15, 21)], m['flesh'], shade=-.6)  # exposed ribs
    for y in (16.5, 18.5, 20.5): sb.line(15, int(y), 17, int(y) - 1, m['bone'])
    sb.rect(8, 22, 13, 1.5, m['rope'])
    # sagging head
    sb.ellipse(17, 8.5, 3.8, 4, m['flesh'])
    sb.poly([(17, 9), (21.5, 10), (21, 12), (17.5, 12)], m['flesh'], shade=-.5)
    sb.rect(18, 11, 3, 1, m['void'])
    sb.px(18, 8, m['eye']); sb.px(20, 8, m['void'])
    sb.poly([(13, 6), (16, 3.5), (20, 4), (19, 6), (14, 8)], m['hair'])
    # arms reaching forward
    sb.capsule(12, 14, 19, 17, 1.4, 1.2, m['flesh'], shade=-1.1)
    sb.capsule(19, 17, 26, 16, 1.2, 1, m['flesh'], shade=-1.1)
    sb.capsule(15, 14, 21, 19, 1.5, 1.3, m['flesh'])
    sb.capsule(21, 19, 28, 18, 1.3, 1.1, m['flesh'])
    for k in range(3): sb.px(28 + (k % 2), 17 + k, m['claw'])
    sb.px(11, 18, m['bile'])
    return sb, m


def bile_ghoul(T, seed=10):
    from sprites import ghoul
    sb, m = ghoul(T, seed)
    # bloated bile sac belly and dripping pustules
    sb.ellipse(14, 22.5, 5.5, 4.2, m['flesh2'], bulge=1.4)
    for x, y in ((12, 21), (16, 23), (14, 24.5), (10, 14), (18, 12), (21, 19)):
        sb.px(x, y, m['bile'])
    sb.ellipse(13, 22, 1.4, 1.2, m['bile'])
    sb.capsule(26, 18, 26, 21, .5, .4, m['bile'])
    # tube from back
    sb.capsule(9, 11, 12, 6, .7, .7, m['metal'])
    sb.ellipse(12.5, 5.5, 1.6, 1.6, m['bile'])
    return sb, m


def wisp(T, seed=11):
    sb = SB(20, 26, seed); m = MM(T)
    # trailing tail
    for i in range(7):
        t = i / 6
        sb.ellipse(9 - t * 4 + math.sin(t * 5) * 1.5, 16 + t * 8, 3.4 * (1 - t) + .6, 2.4 * (1 - t) + .5, m['soulfire'], shade=-1 - t)
    sb.poly([(5, 12), (7, 4), (9, 8), (11, 1), (13, 8), (15, 6), (15, 14)], m['soulfire'])
    sb.ellipse(10, 13, 5.5, 5, m['soulfire'])
    sb.ellipse(10.5, 12.5, 3, 2.8, m['soulfire'], shade=1.5)
    sb.px(9, 12, m['void']); sb.px(12, 12, m['void']); sb.px(10, 15, m['void']); sb.px(11, 15, m['void'])
    return sb, m


def acolyte(T, seed=12):
    sb = SB(30, 38, seed); m = MM(T)
    sb.poly([(10, 12), (19, 11), (22, 37), (7, 37)], m['cloth'], grad=(1, 0, .9))
    sb.poly([(14, 13), (16, 13), (17, 37), (13, 37)], m['cloth'], shade=-1.2)
    sb.rect(9, 22, 12, 1.5, m['rope'])
    for y in (27, 31, 35): sb.px(15, y, m['rune'])
    # hood
    sb.ellipse(15.5, 8, 5, 5.5, m['cloth'], bulge=1.2)
    sb.poly([(11, 6), (14, 0), (18, 2), (20, 8)], m['cloth'])
    sb.ellipse(17.5, 9, 2.4, 3, m['void'])
    sb.px(17, 9, m['eye']); sb.px(19, 9, m['eye'])
    # skull lantern held forward
    sb.capsule(14, 14, 20, 18, 1.4, 1.2, m['cloth'], shade=-.5)
    sb.ellipse(21, 18.5, 1.3, 1.3, m['bone'])
    sb.line(22, 18, 22, 21, m['metal'])
    sb.ellipse(22.5, 23.5, 2.6, 2.4, m['bone'])
    sb.px(21, 23, m['rune']); sb.px(23, 23, m['rune'])
    # scroll on back hand
    sb.capsule(11, 14, 9, 19, 1.3, 1.1, m['cloth'], shade=-1)
    sb.rect(7, 19, 4, 5, m['page'])
    return sb, m


def grave_priest(T, seed=13):
    sb = SB(36, 46, seed); m = MM(T)
    # long robe with bone mantle
    sb.poly([(11, 15), (24, 14), (28, 45), (7, 45)], m['cloth'], grad=(1, 0, .9))
    sb.poly([(16, 16), (19, 16), (20, 45), (15, 45)], m['cloth2'], shade=.4)
    for y in (24, 30, 36, 42): sb.px(17, y, m['rune'])
    sb.poly([(10, 14), (25, 13), (26, 19), (9, 20)], m['bone'], normal=(0, -.4, 1))
    for x in range(11, 25, 3): sb.px(x, 17, m['void'])
    # skull mitre
    sb.ellipse(18, 9.5, 4.4, 4.6, m['bone'])
    sb.rect(17, 9, 2, 2, m['void']); sb.rect(20, 9, 1, 2, m['void']); sb.px(18, 9, m['eye']); sb.px(20, 9, m['eye'])
    sb.poly([(13.5, 7), (16, -1), (18, 3), (20, -2), (22.5, 7)], m['cloth2'], normal=(0, -.4, 1))
    sb.px(18, 2, m['rune'])
    # crook staff with hanging censer
    sb.capsule(23, 17, 28, 23, 1.6, 1.3, m['cloth'], shade=-.3)
    sb.ellipse(29, 23.5, 1.4, 1.4, m['bone'])
    sb.line(30, 4, 30, 45, m['wood'])
    sb.capsule(30, 4, 34, 3, .7, .6, m['wood']); sb.capsule(34, 3, 34.5, 7, .6, .6, m['wood'])
    sb.line(34, 7, 34, 11, m['metal'])
    sb.ellipse(34, 13, 2, 1.8, m['metal'])
    sb.px(34, 13, m['soulfire']); sb.px(33, 15, m['soulfire'])
    return sb, m


# ======================================================================= enemies (face right)
def peasant(T, seed=20, hat='brim', weapon='pitchfork', torch=False):
    sb = SB(30, 38, seed); m = MM(T)
    sb.capsule(12, 24, 10, 31, 1.6, 1.3, m['ecloth2'], shade=-1.2)
    sb.capsule(10, 31, 9, 35, 1.3, 1.2, m['ecloth2'], shade=-1.2)
    sb.poly([(7, 35), (12, 35), (12, 37), (7, 37)], m['leather'], shade=-1)
    sb.capsule(16, 24, 18, 31, 1.6, 1.3, m['ecloth2'])
    sb.capsule(18, 31, 19, 35, 1.3, 1.2, m['ecloth2'])
    sb.poly([(17, 35), (22, 35), (22, 37), (17, 37)], m['leather'])
    sb.poly([(9, 12), (19, 12), (21, 26), (8, 26)], m['ecloth'], grad=(1, 0, .8))
    sb.rect(9, 20, 12, 2, m['leather'])
    sb.ellipse(15.5, 7.5, 3.8, 4, m['skin'])
    sb.poly([(15.5, 8), (19.8, 8.5), (19, 10), (16, 10)], m['skin'], shade=-.3)
    sb.px(17, 7, m['void'])
    if hat == 'brim':
        sb.poly([(11, 5), (14, 1), (19, 2), (20, 5)], m['hair'])
        sb.poly([(9.5, 5), (21, 4.5), (21.5, 5.8), (9.5, 6.2)], m['leather'])
    elif hat == 'hood':
        sb.poly([(10.5, 9), (11, 3), (15, 1), (19, 2.5), (20, 5), (13, 5), (13, 12)], m['ecloth2'], normal=(-.3, -.3, 1))
    elif hat == 'cap':
        sb.ellipse(15.5, 4.5, 4.2, 2.6, m['steel'])
        sb.rect(11, 5, 9, 1, m['steel'], shade=-.5)
    else:
        sb.poly([(11, 5), (14, 2), (19, 2.5), (20, 5)], m['hair'])
    sb.capsule(14, 14, 18, 19, 1.4, 1.2, m['ecloth'], shade=-.5)
    if weapon == 'pitchfork':
        sb.line(4, 25, 27, 12, m['wood'])
        sb.line(26, 12, 29, 10, m['steel']); sb.line(25, 10, 28, 8, m['steel']); sb.line(27, 14, 30, 12, m['steel'])
    elif weapon == 'club':
        sb.capsule(19, 19, 25, 9, .8, 1.6, m['wood'])
        for p in ((24, 9), (26, 11), (23, 12)): sb.px(*p, m['steel'])
    elif weapon == 'sickle':
        sb.line(19, 19, 22, 14, m['wood'])
        for i in range(8):
            a = -1.2 + i * .35
            sb.px(int(22 + math.cos(a) * 4), int(12 + math.sin(a) * 4), m['steel'])
    sb.ellipse(19, 19, 1.4, 1.4, m['skin'])
    if torch:
        sb.capsule(11, 14, 8, 10, 1.4, 1.2, m['ecloth'])
        sb.capsule(8, 12, 6, 2, .8, .8, m['wood'])
        sb.ellipse(7, 10, 1.4, 1.4, m['skin'])
        sb.ellipse(6, 1.5, 2.3, 2.8, m['fire'])
        sb.ellipse(6, 1.8, 1.2, 1.5, m['fire'], shade=2)
        sb.poly([(4.5, 0), (7.5, 0), (6.5, -4), (5.5, -3)], m['fire'])
    return sb, m


def archer_scout(T, seed=21, hood=True):
    sb = SB(32, 38, seed); m = MM(T)
    sb.capsule(12, 24, 9, 31, 1.5, 1.2, m['ecloth2'], shade=-1.2)
    sb.capsule(9, 31, 9, 35, 1.2, 1.1, m['ecloth2'], shade=-1.2)
    sb.poly([(7, 35), (12, 35), (12, 37), (7, 37)], m['leather'], shade=-1)
    sb.capsule(16, 24, 19, 30, 1.5, 1.2, m['ecloth2'])
    sb.capsule(19, 30, 20, 35, 1.2, 1.1, m['ecloth2'])
    sb.poly([(18, 35), (23, 35), (23, 37), (18, 37)], m['leather'])
    sb.poly([(5, 9), (8, 8), (11, 20), (8, 21)], m['leather'], normal=(-.3, 0, 1))
    for x in (5, 6, 7): sb.line(x + 1, 9, x, 6, m['ecloth'])
    sb.poly([(9, 12), (19, 12), (20, 27), (8, 27)], m['ecloth'], grad=(1, 0, .8))
    sb.rect(9, 20, 11, 1.5, m['leather'])
    sb.ellipse(15.5, 7.5, 3.6, 4, m['skin'])
    sb.px(17, 7, m['void'])
    if hood:
        sb.poly([(10.5, 10), (11, 3), (15, 1), (19, 3), (19.5, 5), (13, 5.5), (13, 12)], m['ecloth2'], normal=(-.3, -.3, 1))
    # bow drawn forward
    sb.capsule(12, 13, 24, 13, .9, .8, m['skin'], shade=-.6)
    sb.capsule(13, 13, 12, 15, .9, .8, m['ecloth'])
    pts = [(24 + math.cos(a) * 3.5 - 1, 13 + math.sin(a) * 11) for a in [(t / 14 - .5) * 2.4 for t in range(15)]]
    for i in range(14): sb.capsule(*pts[i], *pts[i + 1], .6, .6, m['wood'])
    sb.line(int(pts[0][0]), int(pts[0][1]), 13, 13, m['string']); sb.line(13, 13, int(pts[-1][0]), int(pts[-1][1]), m['string'])
    sb.line(13, 13, 28, 13, m['wood']); sb.px(29, 13, m['steel'])
    return sb, m


def soldier(T, seed=22, helm='kettle', shield='kite', weapon='sword', tabard='ecloth', plume=False, big=False, cross=False, banner=False):
    W_, H_ = (36, 44) if big else (32, 40)
    sb = SB(W_, H_, seed); m = MM(T)
    o = 4 if big else 0  # vertical offset for big
    g = H_ - 1
    lw = 2.0 if big else 1.7
    sb.capsule(13, 26 + o, 11, 32 + o, lw, lw - .3, m['steel'], shade=-1.2)
    sb.capsule(11, 32 + o, 10, g - 2, lw - .3, lw - .4, m['steel'], shade=-1.2)
    sb.poly([(8, g - 2), (13, g - 2), (13, g), (8, g)], m['steel'], shade=-1.5)
    sb.capsule(17, 26 + o, 19, 32 + o, lw, lw - .3, m['steel'])
    sb.capsule(19, 32 + o, 20, g - 2, lw - .3, lw - .4, m['steel'])
    sb.poly([(18, g - 2), (23, g - 2), (23, g), (18, g)], m['steel'], shade=-.5)
    if banner:
        sb.line(6, 0, 6, g, m['wood'])
        sb.poly([(6, 1), (1, 1), (1, 12), (3.5, 10), (6, 12)], m['cape'], grad=(0, 1, .4))
        sb.px(3, 5, m['holy'])
    sb.poly([(10, 13 + o), (21, 13 + o), (22, 28 + o), (19, 27 + o), (15, 29 + o), (11, 27 + o), (9, 28 + o)], m[tabard], grad=(1, 0, .8))
    if cross:
        sb.rect(15, 16 + o, 1.5, 10, m['gold']); sb.rect(12, 19 + o, 7, 1.5, m['gold'])
    sb.ellipse(15.5, 15 + o, 5.5 + (1 if big else 0), 4, m['steel'], bulge=1.4)
    sb.rect(10, 22 + o, 12, 1.5, m['leather'])
    if big:
        sb.ellipse(10, 14 + o, 3.5, 3, m['steel'], bulge=1.3); sb.ellipse(21, 14 + o, 3.5, 3, m['steel'], bulge=1.3)
    hy = 8 + o
    if helm == 'kettle':
        sb.ellipse(15.5, hy - .5, 3.8, 4, m['skin']); sb.px(17, hy - .5, m['void'])
        sb.ellipse(15.5, hy - 3, 4.2, 3, m['steel'])
        sb.poly([(9, hy - 2.5), (22, hy - 2.5), (21, hy - 1), (10, hy - 1)], m['steel'], shade=-.3)
    elif helm == 'great':
        sb.poly([(11, hy - 4), (13, hy - 6), (19, hy - 6), (21, hy - 4), (21, hy + 4), (11, hy + 4)], m['steel'], normal=(-.1, -.3, 1), grad=(1, 0, .8))
        sb.rect(16, hy - 1, 5, 1, m['void'])
        if cross: sb.rect(18, hy - 5, 1, 8, m['gold'])
    elif helm == 'sallet':
        sb.ellipse(16, hy, 4.4, 4.6, m['steel'], bulge=1.2)
        sb.poly([(11.6, hy), (20.5, hy), (20.5, hy + 4), (12, hy + 4)], m['steel'], shade=-.4)
        sb.rect(17, hy + 1, 4, 1, m['void'])
    else:  # coif + open face
        sb.ellipse(15.5, hy - .5, 4.2, 4.4, m['metal'])
        sb.ellipse(17, hy, 2.4, 3, m['skin']); sb.px(18, hy - 1, m['void'])
    if plume:
        sb.poly([(15, hy - 4.5), (17, hy - 4.5), (13, hy - 11), (11.5, hy - 10)], m['plume'])
    # weapon arm back
    if weapon == 'sword':
        sb.capsule(11, 15 + o, 7, 20 + o, 1.5, 1.3, m['steel'], shade=-.3)
        sb.poly([(6, 21 + o), (7.5, 19 + o), (1, 6 + o), (0, 7 + o)], m['steel'], normal=(-.3, -.5, 1), shade=.8)
        sb.capsule(5, 22 + o, 9, 18 + o, .7, .7, m['gold'])
    elif weapon == 'mace':
        sb.capsule(11, 15 + o, 7, 20 + o, 1.5, 1.3, m['steel'], shade=-.3)
        sb.line(7, 20 + o, 4, 9 + o, m['wood'])
        sb.ellipse(4, 8 + o, 2.4, 2.4, m['steel'])
        for p in ((2, 7), (6, 7), (4, 5)): sb.px(p[0], p[1] + o, m['steel'])
    elif weapon == 'greatsword':
        sb.capsule(12, 15 + o, 18, 21 + o, 1.6, 1.4, m['steel'], shade=-.3)
        sb.poly([(19, 21 + o), (21, 19 + o), (34, 2), (35, 3), (21, 22 + o)], m['blade'], normal=(.2, -.6, 1))
        sb.capsule(17, 23 + o, 22, 18 + o, .8, .8, m['gold'])
    elif weapon == 'halberd':
        sb.capsule(12, 15 + o, 18, 19 + o, 1.5, 1.3, m['steel'], shade=-.3)
        sb.line(18, g - 4, 26, 0, m['wood'])
        sb.poly([(24, 2), (30, 4), (29, 8), (25, 6)], m['steel'], normal=(.2, -.4, 1))
        sb.px(26, -1 if False else 0, m['steel'])
    # shield forward
    if shield == 'kite':
        sb.poly([(20, 12 + o), (28, 12 + o), (28.5, 20 + o), (24, 28 + o), (19.5, 20 + o)], m['paint'], normal=(.15, -.2, 1), grad=(1, 0, .6))
        sb.poly([(23.3, 13 + o), (24.7, 13 + o), (24.7, 26 + o), (23.3, 26 + o)], m['gold'])
        sb.poly([(20, 16.5 + o), (28, 16.5 + o), (28, 18 + o), (20, 18 + o)], m['gold'])
        sb.ellipse(24, 17.3 + o, 1.8, 1.8, m['holy'])
    elif shield == 'round':
        sb.ellipse(23.5, 19 + o, 5, 5.5, m['wood'], bulge=1.5)
        sb.ellipse(23.5, 19 + o, 1.8, 1.8, m['steel'])
        sb.ellipse(23.5, 19 + o, 5, 5.5, m['wood'], only_empty=True)
        for a in range(10):
            aa = a / 10 * math.tau
            sb.px(int(23.5 + math.cos(aa) * 4.6), int(19 + o + math.sin(aa) * 5.1), m['steel'])
    elif shield == 'pavise':
        sb.poly([(20, 8 + o), (29, 8 + o), (29, g - 3), (20, g - 3)], m['paint'], normal=(.15, -.1, 1), grad=(1, 0, .5))
        sb.rect(24, 10 + o, 1.5, g - 15 - o, m['gold'])
        sb.ellipse(24.7, 16 + o, 2, 2, m['holy'])
    return sb, m


def plague_hunter(T, seed=23):
    sb = SB(32, 40, seed); m = MM(T)
    sb.capsule(12, 25, 10, 32, 1.6, 1.3, m['leather'], shade=-1.2)
    sb.capsule(10, 32, 9, 37, 1.3, 1.2, m['leather'], shade=-1.2)
    sb.poly([(7, 37), (12, 37), (12, 39), (7, 39)], m['leather'], shade=-1.5)
    sb.capsule(16, 25, 18, 32, 1.6, 1.3, m['leather'])
    sb.capsule(18, 32, 19, 37, 1.3, 1.2, m['leather'])
    sb.poly([(17, 37), (22, 37), (22, 39), (17, 39)], m['leather'], shade=-.5)
    # long coat
    sb.poly([(9, 12), (20, 12), (23, 34), (19, 32), (15, 35), (11, 32), (7, 34)], m['ecloth2'], grad=(1, 0, .9))
    sb.rect(9, 21, 12, 1.5, m['leather'])
    for y in (14, 17): sb.px(14, y, m['steel'])
    # wide hat + beaked mask
    sb.ellipse(15, 8, 3.8, 4, m['leather'])
    sb.poly([(17, 7), (25, 10.5), (17, 11)], m['page'], normal=(.2, -.3, 1))
    sb.ellipse(17.5, 7.5, 1.1, 1.1, m['holy'])
    sb.poly([(8, 4.5), (22, 4), (22.5, 5.5), (8, 6)], m['leather'])
    sb.poly([(11, 4.5), (12, 0), (18, 0), (19, 4.5)], m['leather'], shade=-.4)
    # fire lance forward
    sb.capsule(13, 14, 19, 18, 1.4, 1.2, m['ecloth2'], shade=-.4)
    sb.line(8, 22, 26, 15, m['metal'])
    sb.ellipse(26, 15, 1.6, 1.6, m['metal'])
    sb.ellipse(29, 14, 2, 1.6, m['fire']); sb.px(31, 14, m['fire'])
    # tank on back
    sb.capsule(7, 12, 7, 22, 2, 2, m['metal'])
    return sb, m


def sapper(T, seed=24):
    sb = SB(32, 38, seed); m = MM(T)
    sb.capsule(12, 24, 9, 31, 1.6, 1.3, m['ecloth2'], shade=-1.2)
    sb.capsule(9, 31, 8, 35, 1.3, 1.2, m['ecloth2'], shade=-1.2)
    sb.poly([(6, 35), (11, 35), (11, 37), (6, 37)], m['leather'], shade=-1)
    sb.capsule(16, 24, 19, 30, 1.6, 1.3, m['ecloth2'])
    sb.capsule(19, 30, 20, 35, 1.3, 1.2, m['ecloth2'])
    sb.poly([(18, 35), (23, 35), (23, 37), (18, 37)], m['leather'])
    sb.poly([(9, 13), (19, 13), (21, 26), (8, 26)], m['leather'], grad=(1, 0, .8))
    sb.rect(9, 21, 12, 1.5, m['ecloth'])
    # padded cap + goggles
    sb.ellipse(15.5, 8.5, 3.8, 4, m['skin'])
    sb.ellipse(15.5, 6, 4.2, 3, m['ecloth2'])
    sb.rect(15, 7.5, 5, 1.5, m['metal']); sb.px(18, 8, m['holy'])
    # keg bomb carried in front, lit fuse
    sb.capsule(13, 15, 19, 19, 1.4, 1.2, m['leather'], shade=-.4)
    sb.ellipse(23, 20, 5, 5.5, m['wood'], bulge=1.4)
    sb.rect(18, 17, 10, 1, m['metal']); sb.rect(18, 22.5, 10, 1, m['metal'])
    sb.line(23, 14, 25, 10, m['rope'])
    sb.ellipse(25.5, 9, 1.3, 1.3, m['fire'])
    return sb, m


# ======================================================================= bosses
def huntmaster(T, seed=30):
    sb = SB(50, 58, seed); m = MM(T)
    # wolf pelt cloak
    sb.poly([(12, 12), (28, 10), (30, 34), (27, 50), (20, 46), (14, 52), (9, 46), (6, 30)], m['fur'], grad=(1, 0, .8))
    sb.ellipse(19, 9, 6, 4.5, m['fur'])  # wolf head hood
    sb.poly([(14, 7), (16, 1), (18, 6)], m['fur'], shade=-.5); sb.poly([(21, 6), (23, 1), (25, 7)], m['fur'], shade=-.5)
    sb.px(17, 8, m['holy']); sb.px(22, 8, m['holy'])
    # legs
    sb.capsule(20, 36, 17, 46, 2.4, 2, m['leather'], shade=-1.2)
    sb.capsule(17, 46, 16, 54, 2, 1.8, m['leather'], shade=-1.2)
    sb.poly([(13, 54), (19, 54), (19, 57), (12, 57)], m['leather'], shade=-1.4)
    sb.capsule(25, 36, 28, 46, 2.4, 2, m['leather'])
    sb.capsule(28, 46, 29, 54, 2, 1.8, m['leather'])
    sb.poly([(27, 54), (34, 54), (34, 57), (27, 57)], m['leather'], shade=-.5)
    # body
    sb.poly([(15, 16), (30, 15), (32, 38), (14, 38)], m['ecloth2'], grad=(1, 0, .8))
    sb.ellipse(23, 22, 7.5, 6.5, m['leather'], bulge=1.3)
    sb.rect(14, 31, 18, 2, m['metal'])
    for x in (17, 21, 25, 29): sb.px(x, 32, m['bone'])
    # face under hood
    sb.ellipse(24, 14, 3.6, 3.8, m['skin'])
    sb.poly([(21, 15), (28, 15), (27, 19), (22, 18)], m['hair'])
    sb.px(26, 13, m['void'])
    # boar spear forward
    sb.capsule(28, 20, 34, 26, 2.2, 1.8, m['leather'])
    sb.ellipse(35, 26, 2, 2, m['skin'])
    sb.line(16, 38, 47, 16, m['wood'])
    sb.poly([(45, 15), (50, 12), (47, 19)], m['blade'])
    sb.capsule(41, 17, 43, 22, .7, .7, m['steel'])
    return sb, m


def mother_mire(T, seed=31):
    sb = SB(56, 56, seed); m = MM(T)
    # bloated hunched hag body with rag shawl
    sb.ellipse(26, 34, 15, 14, m['flesh2'], bulge=1.3)
    sb.poly([(10, 26), (30, 16), (42, 24), (44, 44), (38, 52), (30, 48), (22, 54), (14, 48), (8, 52), (8, 36)], m['ecloth2'], grad=(1, 0, .9))
    for x, y in ((18, 36), (24, 42), (34, 32), (14, 44), (30, 40)):
        sb.ellipse(x, y, 1.6, 1.4, m['bile'])
    # stubby legs
    sb.capsule(20, 48, 19, 54, 2.6, 2.2, m['flesh2'], shade=-1)
    sb.capsule(33, 48, 35, 54, 2.6, 2.2, m['flesh2'])
    # head jutting forward
    sb.ellipse(40, 18, 6, 6, m['flesh2'])
    sb.poly([(36, 12), (42, 9), (48, 13), (46, 16)], m['hair'])
    sb.poly([(40, 19), (49, 21), (47, 25), (41, 24)], m['flesh2'], shade=-.6)
    sb.rect(42, 22, 5, 1, m['void'])
    sb.px(43, 17, m['bile']); sb.px(46, 18, m['bile'])
    # crooked cauldron-staff
    sb.capsule(40, 30, 47, 36, 2.2, 1.8, m['flesh2'])
    sb.line(50, 6, 47, 55, m['wood'])
    sb.ellipse(50, 7, 3.6, 3, m['metal'])
    sb.ellipse(50, 5.5, 2.4, 1.2, m['bile'])
    sb.capsule(48, 9, 48, 12, .5, .5, m['bile'])
    # hanging fetishes
    for x in (14, 20, 26): sb.line(x, 22, x, 26, m['rope']); sb.px(x, 27, m['bone'])
    return sb, m


def tall_cleric(T, seed=32, kind='lantern'):
    sb = SB(48, 64, seed); m = MM(T)
    sb.poly([(14, 18), (30, 17), (36, 63), (8, 63)], m['robe'], grad=(1, 0, .9))
    sb.poly([(20, 19), (24, 19), (26, 63), (19, 63)], m['robe'], shade=-1)
    sb.poly([(19, 18), (25, 18), (26, 46), (18, 46)], m['paint'])
    sb.rect(21, 26, 2, 10, m['gold']); sb.rect(18, 29, 8, 2, m['gold'])
    sb.ellipse(22, 18, 8, 3.5, m['gold'])
    # tall hood / mitre
    sb.ellipse(23, 11, 5, 5.5, m['skin'])
    sb.poly([(17, 8), (19, -1), (23, -6), (27, -1), (29, 8), (28, 16), (18, 16)], m['robe'], shade=-.3)
    sb.ellipse(25, 11, 3, 4, m['skin']); sb.px(26, 10, m['void'])
    sb.rect(22, 0, 2, 6, m['gold'])
    if kind == 'lantern':
        sb.capsule(29, 22, 35, 28, 2.2, 1.8, m['robe'], shade=-.3)
        sb.ellipse(36, 28.5, 1.8, 1.8, m['skin'])
        sb.line(37, 6, 36, 63, m['wood'])
        sb.capsule(37, 6, 44, 6, .7, .7, m['metal'])
        sb.line(44, 6, 44, 10, m['metal'])
        sb.poly([(41, 10), (47, 10), (46.5, 19), (41.5, 19)], m['metal'])
        sb.ellipse(44, 14.5, 2.2, 3.4, m['holy'])
        sb.ellipse(44, 14.5, 1.1, 1.8, m['holy'], shade=1)
    else:  # exorcist: sun disc staff + censer swing
        sb.capsule(29, 22, 35, 28, 2.2, 1.8, m['robe'], shade=-.3)
        sb.ellipse(36, 28.5, 1.8, 1.8, m['skin'])
        sb.line(37, 8, 36, 63, m['wood'])
        sb.ellipse(37, 6, 5.5, 5.5, m['gold'])
        sb.ellipse(37, 6, 3.4, 3.4, m['holy'])
        for a in range(8):
            aa = a / 8 * math.tau
            sb.px(int(37 + math.cos(aa) * 7), int(6 + math.sin(aa) * 7), m['holy'])
    # halo
    for i in range(30):
        a = i / 30 * math.tau
        sb.px(int(round(22 + math.cos(a) * 7)), int(round(-1 + 4 + math.sin(a) * 1.8)), m['holy'])
    # book hand
    sb.capsule(15, 21, 12, 30, 2, 1.7, m['robe'], shade=-.6)
    sb.poly([(7, 28), (14, 27), (14, 34), (7, 35)], m['leather'])
    sb.poly([(8, 29), (13, 28.5), (13, 33), (8, 33.5)], m['page'])
    return sb, m
