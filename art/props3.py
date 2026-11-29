"""Crypt-growth buildings and spell props for the alpha (0.4). Same SB vector-to-pixel pipeline as the characters."""
import numpy as np, math
from core import SB
from sprites import MM


def wall_seg(T, seed=0, h=30):
    """one column of the bone wall: stacked femurs, ribs and a skull on top"""
    sb = SB(16, h, seed); m = MM(T); rng = np.random.default_rng(seed)
    # core spine of the column
    sb.capsule(8, h, 8 + rng.uniform(-1, 1), 6, 2.2, 1.6, m['bone'], shade=-.8)
    for i in range(4):
        y = h - 4 - i * (h - 8) / 4
        a = rng.uniform(-.6, .6)
        sb.capsule(8 - math.cos(a) * 6, y + math.sin(a) * 3, 8 + math.cos(a) * 6, y - math.sin(a) * 3, 1.2, 1.2, m['bone'], shade=-.2 * i)
        sb.ellipse(8 - math.cos(a) * 6, y + math.sin(a) * 3, 1.6, 1.6, m['bone'])
        sb.ellipse(8 + math.cos(a) * 6, y - math.sin(a) * 3, 1.6, 1.6, m['bone'])
    # rib spikes
    for s in (-1, 1):
        sb.capsule(8, 10 + rng.uniform(0, 4), 8 + s * 6, 3 + rng.uniform(0, 3), 1, .4, m['bone'], shade=.3)
    # skull
    sb.ellipse(8, 5, 3.4, 3.2, m['bone'])
    sb.rect(6, 4, 1, 2, m['void']); sb.rect(9, 4, 1, 2, m['void'])
    sb.px(6, 4, m['eye']); sb.px(9, 4, m['eye'])
    sb.rect(7, 7, 3, 1, m['void'])
    return sb, m


def soul_well(T, seed=1):
    sb = SB(30, 28, seed); m = MM(T)
    sb.ellipse(15, 22, 13, 5, m['stone'], shade=-.6)
    sb.rect(3, 12, 24, 10, m['stone'], normal=(0, 0, 1))
    for i, x in enumerate(range(3, 27, 5)):
        sb.rect(x, 12 + (i % 2) * 5, 4, 4, m['stone'], shade=-.9)
    sb.ellipse(15, 12, 12, 4, m['stone'], shade=.6)
    sb.ellipse(15, 12, 10, 3, m['void'])
    sb.ellipse(15, 12.5, 8.5, 2.2, m['soulfire'])
    # roof posts and little peaked roof
    sb.rect(4, 0, 2, 12, m['wood']); sb.rect(24, 0, 2, 12, m['wood'])
    sb.poly([(1, 2), (15, -5), (29, 2), (27, 3), (15, -3), (3, 3)], m['roof'], normal=(0, -.6, 1))
    sb.capsule(6, 1, 24, 1, .6, .6, m['wood'])
    sb.line(15, 1, 15, 9, m['rope'])
    return sb, m


def chapel(T, seed=2, tall=False):
    """library: a narrow chapel-tower full of forbidden books, lit window"""
    H = 62 if tall else 48
    sb = SB(30, H, seed); m = MM(T)
    base = H
    sb.rect(4, base - 26, 22, 26, m['stone'])
    sb.poly([(2, base - 26), (15, base - 38), (28, base - 26)], m['roof'], normal=(0, -.6, 1))
    sb.rect(11, base - 20, 8, 12, m['void'])
    sb.poly([(11, base - 20), (15, base - 24), (19, base - 20)], m['void'])
    sb.rect(12, base - 19, 6, 10, m['glass'])
    sb.line(15, base - 21, 15, base - 9, m['stone']); sb.line(12, base - 15, 18, base - 15, m['stone'])
    sb.rect(12, base - 7, 6, 7, m['wood'], shade=-.6)
    if tall:
        sb.rect(18, base - H + 8, 8, H - 34, m['stone'], shade=-.3)
        sb.poly([(16, base - H + 9), (22, base - H), (28, base - H + 9)], m['roof'], normal=(0, -.6, 1))
        sb.rect(21, base - H + 13, 2, 4, m['glass'])
    return sb, m


def reliquary(T, seed=3):
    sb = SB(26, 34, seed); m = MM(T)
    sb.rect(3, 26, 20, 8, m['stone'], shade=-.4)
    sb.rect(5, 22, 16, 4, m['stone'])
    sb.rect(6, 8, 3, 14, m['stone']); sb.rect(17, 8, 3, 14, m['stone'])
    sb.poly([(4, 9), (13, 1), (22, 9)], m['roof'], normal=(0, -.6, 1))
    sb.ellipse(13, 15, 3.2, 3.6, m['relic'])
    sb.ellipse(13, 15, 1.6, 1.8, m['orb'])
    sb.px(13, 3, m['rune'])
    return sb, m


def throne(T, seed=4):
    sb = SB(30, 44, seed); m = MM(T)
    sb.rect(1, 38, 28, 6, m['stone'], shade=-.5); sb.rect(4, 34, 22, 4, m['stone'])
    sb.rect(7, 6, 16, 22, m['metal'], shade=-.6)
    for i, x in enumerate((7, 11, 15, 19, 22)):
        sb.poly([(x, 7), (x + 1, -2 - (i % 2) * 4), (x + 2, 7)], m['bone'])
    sb.ellipse(15, 10, 3, 2.8, m['bone']); sb.px(14, 10, m['eye']); sb.px(16, 10, m['eye'])
    sb.rect(5, 26, 20, 8, m['metal'])
    sb.rect(4, 22, 3, 12, m['metal'], shade=.4); sb.rect(23, 22, 3, 12, m['metal'], shade=.4)
    sb.rect(8, 27, 14, 2, m['cloth2'])
    return sb, m


def standing_stone(T, seed=5, h=22):
    sb = SB(10, h, seed); m = MM(T); rng = np.random.default_rng(seed)
    sb.poly([(1, h), (9, h), (8 + rng.uniform(-1, 1), 2), (4, 0), (2, 3)], m['stone'], normal=(-.3, -.2, 1), grad=(1, 0, .7))
    for y in range(5, h - 4, 5): sb.px(5, y, m['rune'])
    return sb, m


def skull_crown(T, seed=6):
    """crowns the crypt spire at high heart levels"""
    sb = SB(34, 22, seed); m = MM(T)
    for i, x in enumerate(range(2, 32, 6)):
        hh = 10 + (3 if i in (2,) else 0) + (i % 2) * 2
        sb.poly([(x, 20), (x + 3, 20 - hh), (x + 6, 20)], m['bone'], normal=(0, -.3, 1))
    sb.ellipse(17, 15, 5, 4.6, m['bone'])
    sb.rect(14, 14, 2, 2, m['void']); sb.rect(18, 14, 2, 2, m['void']); sb.px(14, 14, m['eye']); sb.px(19, 14, m['eye'])
    sb.capsule(1, 20, 33, 20, 1.2, 1.2, m['metal'])
    return sb, m


def mound(T, seed=7):
    """fresh grave dirt a skeleton digs out of"""
    sb = SB(18, 6, seed); m = MM(T)
    sb.ellipse(9, 4, 8.5, 2.6, m['stone'], shade=-1.4)
    sb.ellipse(9, 4, 5, 1.4, m['void'])
    return sb, m
