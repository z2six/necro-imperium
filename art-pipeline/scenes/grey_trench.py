"""Greywall, stage 2 (bg_eclipse_1, waves 13-24): the sappers' trench at the wall's foot.

The lane is the floor of a broad siege trench, duckboards in the mud. Its back side is a timber-revetted earth bank
with gabions and powder barrels on top; over it the wall's foot rises sheer, filling the sky, buttressed, scarred.
Into the foundation runs the sappers' mine: a timbered entrance with a lantern (the Glimpse), spoil heaped beside
it, a windlass. Ladders lean on the bank. The eclipse shows high in the slot of sky to the left of a tower.

Same stage camera and game contract as bg_frost: lane y 0..13.6 at z 0 = screen rows 460..366.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, arch, nature, props, util
from lib.arch import Opening
from scenes.ashen import LANE, library_ash, farmland, lights, run

BANK_Y = LANE + 0.8          # the trench's back wall (revetment face)
BANK_H = 2.4
WY = 34.0                    # the city wall's foot
WH = 22.0
MX = 4.0                     # the mine entrance


def ground(X, Y):
    bank = np.clip((Y - BANK_Y) / 0.4, 0, 1) * BANK_H
    berm = np.clip((Y - BANK_Y - 0.4) / 16.0, 0, 1) * 1.6
    n = (util.noise2(X * .15, Y * .15, 1501, 3) - .5) * 0.4 * np.clip((Y - BANK_Y) / 2, 0, 1)
    return bank + berm + n + util.noise2(X * 1.1, Y * 1.1, 1502, 2) * 0.04


def build(quality='final', light=None, wide=False):
    light = light or 'eclipse'
    sc = stage.reset()
    M = library_ash()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(51)
    xw = 80 if wide else 40
    xs = np.arange(-xw - 20, xw + 20.01, 0.25); ys = np.arange(-7, WY + 1, 0.2)
    util.grid_mesh('trench', xs, ys, ground, M['mud'], C['terrain'])

    mb = util.MeshBuilder(); rr = util.rng(1503)
    # the revetment: planks held by posts along the bank face, a few sagging
    x = -xw - 20
    while x < xw + 20:
        if abs(x - MX) < 2.2: x += 2.0; continue
        arch.add_box(mb, (x, BANK_Y - 0.05, BANK_H / 2), (0.22, 0.22, BANK_H + 0.4), M['timber'])
        for k in range(7):
            arch.add_box(mb, (x + 1.0, BANK_Y - 0.12, 0.17 + k * 0.33), (2.0, 0.08, 0.3), M['wood_grey'], rz=rr.uniform(-.02, .02))
        x += 2.0
    # duckboards along the trench floor
    for k in range(int((2 * xw + 40) / 1.6)):
        xx = -xw - 20 + k * 1.6 + rr.uniform(-.1, .1)
        if rr.random() < 0.2: continue
        arch.add_box(mb, (xx, 8.5 + rr.uniform(-.3, .3), 0.05), (1.5, 1.0, 0.07), M['wood_grey'], rz=rr.uniform(-.05, .05))
    # gabions and powder barrels on the bank, ladders leaning on it
    for (bx_, by_) in [(MX + 3.2, BANK_Y + 2.0), (MX + 4.0, BANK_Y + 2.4), (-14.0, BANK_Y + 1.8)]:
        props.barrel(mb, (bx_, by_, BANK_H + 0.4), M, seed=int(bx_ * 10), snow=False)
    for lx in (-22.0, 17.0):
        for sgn in (-1, 1):
            arch.add_box(mb, (lx + sgn * 0.3, BANK_Y - 0.6, 1.4), (0.08, 0.08, 3.2), M['wood'], rz=0.0)
        for k in range(8):
            arch.add_box(mb, (lx, BANK_Y - 0.6 + k * 0.0, 0.3 + k * 0.38), (0.65, 0.06, 0.06), M['wood'])
    mb.build('revetment', C['architecture'])

    # ------------------------------------------------------------------ the wall's foot: sheer, buttressed, scarred
    mb = util.MeshBuilder()
    for (a, b) in [(-200.0, -40.0), (-40.0, 0.0), (0.0, 40.0), (40.0, 200.0)]:
        arch.masonry_wall(mb, (a, WY + 3.0), (b, WY + 3.0), 0, WH, 6.0, M, seed=1520 + int(a), cap=False, snow=False, course=(0.9, 1.2), slen=(1.4, 2.6))
    for bx_ in range(-180, 181, 22):
        if abs(bx_ - MX) < 8 or abs(bx_ - (-52.0)) < 12: continue
        for k, (dp, hz) in enumerate(((4.0, 0.35), (3.0, 0.6), (2.0, 0.8))):   # stepped, back face flush on the wall
            z0_ = WH * ([0.0, 0.35, 0.6][k]); z1_ = WH * hz
            arch.add_box(mb, (bx_, WY - dp / 2 + 0.05, (z0_ + z1_) / 2), (3.6, dp, z1_ - z0_), M['stone'])
            arch.add_box(mb, (bx_, WY - dp / 2 - 0.1, z1_ + 0.15), (3.8, dp * 0.7, 0.3), M['stone'], taper=0.3)
    TXW = -52.0; zt_ = WH + 4.0                               # the round tower, further left, with corbels and merlons
    arch.round_masonry(mb, (TXW, WY - 1.0), 8.0, 7.5, 0, zt_, M, seed=1530, course=(0.8, 1.0), slen=(1.2, 2.0))
    for i in range(40):
        a = 2 * math.pi * i / 40
        arch.add_oriented_box(mb, (TXW + math.cos(a) * 7.4, WY - 1.0 + math.sin(a) * 7.4, zt_ - 0.4), (-math.sin(a), math.cos(a)),
                              (math.cos(a), math.sin(a)), (0.5, 0.9, 0.8), M['stone'])
    arch.round_masonry(mb, (TXW, WY - 1.0), 7.9, 7.9, zt_, 1.4, M, seed=1531, course=(0.6, 0.7), slen=(0.9, 1.4))
    for i in range(20):
        a = 2 * math.pi * (i + 0.5) / 20
        arch.add_oriented_box(mb, (TXW + math.cos(a) * 7.7, WY - 1.0 + math.sin(a) * 7.7, zt_ + 2.1), (-math.sin(a), math.cos(a)),
                              (math.cos(a), math.sin(a)), (1.4, 0.7, 1.5), M['stone'])
    # the mine: a timbered portal into the foundation, spoil heap, windlass, lantern
    mw, mh = 3.4, 3.8
    mz = float(ground(np.array([MX]), np.array([WY - 1.0]))[0]) - 0.2
    for sgn in (-1, 1):
        arch.add_box(mb, (MX + sgn * mw / 2, WY - 0.6, mh / 2 + mz), (0.35, 0.35, mh), M['timber'])
    arch.add_box(mb, (MX, WY - 0.6, mh + mz + 0.15), (mw + 0.8, 0.4, 0.35), M['timber'])
    arch.add_box(mb, (MX, WY + 1.5, mz + mh / 2), (mw - 0.3, 3.0, mh), M['glass_dark'])
    for k in range(3):
        arch.add_box(mb, (MX, WY + 0.2 + k * 1.0, mz + mh + 0.05), (mw + 0.4, 0.25, 0.25), M['timber'])
    props.hanging_lantern(mb, sc, (MX + mw / 2 + 0.1, WY - 1.0, mz + 2.4), M, seed=1540, watts=40)
    arch.add_box(mb, (MX - 3.5, WY - 2.5, 2.4), (0.2, 0.2, 1.4), M['wood'])
    arch.add_box(mb, (MX - 2.6, WY - 2.5, 2.4), (0.2, 0.2, 1.4), M['wood'])
    arch.add_box(mb, (MX - 3.05, WY - 2.5, 3.0), (1.3, 0.25, 0.25), M['wood'])
    arch.battlements(mb, (-200.0, WY + 3.0), (200.0, WY + 3.0), WH, 6.0, M, seed=1535, merlon=1.6, crenel=1.1, mh=1.8)
    for bx_ in (-60.0, -12.0, 30.0, 70.0):
        props.brazier(mb, sc, (bx_, WY - 3.4, WH + 1.9), M, seed=int(bx_) + 1536, watts=1500)
        arch.add_box(mb, (bx_, WY - 3.4, WH + 0.95), (1.2, 1.2, 1.9), M['stone'])
    mb.build('wall_foot', C['far'])
    stage.point(sc, (MX, WY + 0.5, mz + 1.6), 700, '#ffa050', radius=0.3)
    rk = [nature.rock_mesh(f'spoil{i}', M, size=(1.6, 1.3, 0.8), seed=1550 + i, cuts=8, mat='rock') for i in range(3)]
    for i in range(20):
        x = MX + 5.0 + R.uniform(0, 6); y = WY - R.uniform(1.5, 6)
        nature.instance(rk[i % 3], f'spoil_{i}', (x, y, float(ground(np.array([x]), np.array([y]))[0]) + R.uniform(-0.3, 1.0)),
                        rot_z=R.uniform(0, 6.28), scale=R.uniform(0.8, 1.6), collection=C['terrain'])

    # trench braziers and a torch by the mine path
    mb = util.MeshBuilder()
    for (bx_, by_) in [(-12.0, 11.8), (14.0, 11.8)]:
        props.brazier(mb, sc, (bx_, by_, 0.0), M, seed=int(bx_) + 1560, watts=200)
    props.wall_torch(mb, sc, (MX - 2.2, BANK_Y - 0.15, 1.9), (0, -1), M, seed=1561, watts=60)
    mzz = float(ground(np.array([MX]), np.array([WY - 1.0]))[0])
    for k, tx_ in enumerate((-50.0, -20.0, MX - 2.6, MX + 2.6, 26.0, 56.0)):   # the sappers' work torches along the foot
        props.wall_torch(mb, sc, (tx_, WY - 0.3, mzz + 2.2), (0, -1), M, seed=1563 + k, watts=120)
    for k in range(10):                                       # a plank ramp from the cut steps up to the mine mouth
        t = k / 9.0
        arch.add_box(mb, (MX, BANK_Y + 0.6 + t * (WY - BANK_Y - 2.0), BANK_H + 0.05 + t * (mzz - BANK_H)), (1.6, 2.2, 0.08), M['wood_grey'])
    # the steps cut up the bank to the mine
    arch.stair(mb, (MX, BANK_Y - 1.2, 0.0), (0, 1), 1.8, 8, BANK_H / 8 + 0.02, 0.3, M, seed=1562, snow=False)
    mb.build('trench_props', C['props'])

    xs2 = np.arange(-3000, 3000.01, 20); ys2 = np.arange(WY + 6, 3000.01, 20)
    util.grid_mesh('beyond', xs2, ys2, lambda X, Y: farmland(X, Y, WY, 0.0), M['grass_dry'], C['far'])
    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('mine', (MX, WY - 0.6, 3.5)), ('wall top', (0, WY, WH))],
        'out/grey_trench_preview.png')
