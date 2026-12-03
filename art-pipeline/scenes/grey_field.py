"""Greywall, stage 1 (bg_eclipse, waves 1-12): the barricade field before the torn wall, under the crimson eclipse.

A churned field (the lane) lies before a line of sharpened-stake palisades and chevaux-de-frise; a gap in the palisade
is the Glimpse. Behind them the kingdom's last wall, grey and enormous, runs across the whole view with its towers;
left of centre it is torn open, a breach with a slope of rubble, fires burning in it. Spires of the city show over the
wall. The eclipse hangs low; the land is lit blood-red and by braziers.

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

WY = 62.0                    # the wall's face
WH = 24.0                    # its height
BR0, BR1 = -26.0, -8.0       # the breach
PAL_Y = LANE + 3.5           # the palisade line
GAP_X = 6.0                  # the gap in it


def field(X, Y):
    n = util.noise2(X * .12, Y * .12, 1401, 3)
    return (n - .5) * 0.35 * np.clip((Y - 2) / 6, 0, 1) + np.clip((Y - WY + 14) / 14, 0, 1) * 1.5


def build(quality='final', light=None, wide=False):
    light = light or 'eclipse'
    sc = stage.reset()
    M = library_ash()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(41)
    xw = 80 if wide else 40

    xs = np.arange(-xw - 40, xw + 40.01, 0.3); ys = np.arange(-7, WY + 2, 0.3)
    util.grid_mesh('field', xs, ys, lambda X, Y: field(X, Y) + util.noise2(X * 1.1, Y * 1.1, 1402, 2) * 0.05, M['mud'], C['terrain'],
                   mat2=M['grass_dry'], mat_fn=lambda X, Y: (util.noise2(X * .1, Y * .15, 1403, 3) > 0.58) & (Y > 3))
    xs2 = np.arange(-3000, 3000.01, 12); ys2 = np.arange(WY + 1, 6000.01, 14)
    util.grid_mesh('beyond', xs2, ys2, lambda X, Y: farmland(X, Y, WY, 1.5), M['grass_dry'], C['far'])

    # ------------------------------------------------------------------ the wall, its towers, the breach
    mb = util.MeshBuilder()
    x = -260.0
    while x < 260.0:
        x1 = x + 30.0
        segs = [(x, x1)]
        if x1 > BR0 and x < BR1: segs = [(x, BR0), (BR1, x1)]
        for (a, b) in segs:
            if b - a < 0.5: continue
            arch.masonry_wall(mb, (a, WY), (b, WY), 0, WH, 5.0, M, seed=1410 + int(a), cap=False, snow=False,
                              course=(0.9, 1.2), slen=(1.4, 2.6))
            arch.battlements(mb, (a, WY), (b, WY), WH, 5.0, M, seed=1411 + int(a), merlon=1.6, crenel=1.1, mh=1.8)
        if not (BR0 - 6 < x1 < BR1 + 6):
            arch.round_masonry(mb, (x1, WY + 1.0), 5.5, 5.0, 0, WH + 7.0, M, seed=1412 + int(x1), course=(0.8, 1.0), slen=(1.2, 2.0))
            arch.cone_roof(mb, (x1, WY + 1.0), 5.6, WH + 7.0, 6.0, M, seed=1413 + int(x1), mat='slate', snow_cover=0.0)
        x = x1
    # the torn edges: stepped broken masonry either side of the breach, and a long rubble slope through it
    rg = util.rng(1420)
    for sgn, xe in ((-1, BR0), (1, BR1)):
        for k in range(14):
            h = WH * (1 - k / 14) * rg.uniform(0.7, 1.0)
            xx = xe - sgn * (k * 0.7)
            arch.add_box(mb, (xx + sgn * 0.6, WY, h / 2), (1.4, 5.0, h), M['stone'])
    mb.build('wall', C['far'])
    rk = [nature.rock_mesh(f'rubble{i}', M, size=(rg.uniform(1.0, 2.2), rg.uniform(0.8, 1.6), rg.uniform(0.6, 1.2)), seed=1430 + i, cuts=8, mat='stone')
          for i in range(6)]
    for i in range(160):
        xx = rg.uniform(BR0 - 4, BR1 + 4); yy = rg.uniform(WY - 16, WY + 4)
        hmax = 7.0 * (1 - abs(yy - WY + 2) / 18) * (1 - abs(xx - (BR0 + BR1) / 2) / ((BR1 - BR0) / 2 + 6))
        nature.instance(rk[i % 6], f'rub{i}', (xx, yy, max(0.0, hmax * rg.uniform(0.3, 1.0)) - 0.4), rot_z=rg.uniform(0, 6.28),
                        scale=rg.uniform(0.8, 2.0), collection=C['far'])
    # fires in the breach and on the wall-walk
    mb = util.MeshBuilder(); rf = util.rng(1440)
    for (fx, fy, fz, n) in [((BR0 + BR1) / 2 - 3, WY - 4, 3.0, 8), ((BR0 + BR1) / 2 + 4, WY - 1, 5.0, 6)]:
        for k in range(n):
            props.flame(mb, (fx + rf.uniform(-2, 2), fy + rf.uniform(-1, 1), fz), rf.uniform(1.0, 2.6), rf.uniform(0.6, 1.2), M['fire'], rf)
        stage.point(sc, (fx, fy - 1.0, fz + 1.5), 2500, '#ff6a2a', radius=1.0)
    for bx_ in (-60.0, 20.0, 50.0):
        props.brazier(mb, sc, (bx_, WY - 2.6, WH + 0.2), M, seed=int(bx_) + 1441, watts=900)
    mb.build('wall_fires', C['far'])
    # spires of the city over the wall
    mb = util.MeshBuilder()
    for (sx, sy, h) in [(-50.0, 140.0, 46.0), (10.0, 180.0, 58.0), (35.0, 130.0, 42.0), (80.0, 200.0, 50.0), (-110.0, 220.0, 40.0)]:
        arch.round_masonry(mb, (sx, sy), 4.0, 3.4, 0, h, M, seed=1450 + int(sx), course=(1.0, 1.2), slen=(1.4, 2.4))
        arch.cone_roof(mb, (sx, sy), 4.3, h, 12.0, M, seed=1451 + int(sx), mat='slate', snow_cover=0.0)
    mb.build('spires', C['far'])

    # ------------------------------------------------------------------ the palisade with its gap, chevaux-de-frise, banners
    mb = util.MeshBuilder(); rp = util.rng(1460)
    x = -xw - 10
    while x < xw + 10:
        if abs(x - GAP_X) < 1.6: x += 0.32; continue
        L = rp.uniform(2.4, 3.2)
        y = PAL_Y + 0.3 * math.sin(x * 0.07) + rp.uniform(-.06, .06)
        arch.add_box(mb, (x, y, L / 2 - 0.3), (0.3, 0.3, L), M['wood'], rz=rp.uniform(0, 1), taper=0.0)
        arch.add_box(mb, (x, y, L - 0.2), (0.3, 0.3, 0.5), M['wood'], taper=0.95)
        x += 0.32
    for sgn in (-1, 1):                                       # the gap's posts lean, one has fallen
        arch.add_box(mb, (GAP_X + sgn * 1.4, PAL_Y + 0.6, 1.2), (0.3, 0.3, 2.8), M['wood'], rz=0.2)
    arch.add_box(mb, (GAP_X + 0.4, PAL_Y - 0.6, 0.15), (2.8, 0.3, 0.3), M['wood'], rz=0.5)
    for k in range(5 if not wide else 9):                     # chevaux-de-frise in front of the palisade
        cx = -xw + 8 + k * (2 * xw - 16) / (4 if not wide else 8)
        if abs(cx - GAP_X) < 5: cx += 6
        arch.add_box(mb, (cx, PAL_Y - 1.6, 0.6), (4.0, 0.25, 0.25), M['wood'])
        for j in range(5):
            xx = cx - 1.8 + j * 0.9
            for a in (0.7, -0.7):
                arch.add_oriented_box(mb, (xx, PAL_Y - 1.6, 0.6), (0, 1), (1, 0), (0.15, 2.4, 0.15), M['wood']) if False else \
                    arch.add_box(mb, (xx, PAL_Y - 1.6 + 0.5 * math.sin(a), 0.6 + 0.5 * math.cos(a)), (0.14, 0.14, 2.0), M['wood'])
    for (bx_, col) in [(-18.0, 'cloth_red'), (GAP_X + 3.5, 'cloth_red'), (24.0, 'cloth_red')]:
        arch.add_box(mb, (bx_, PAL_Y + 0.8, 2.5), (0.14, 0.14, 5.0), M['wood'])
        props.banner(mb, (bx_ + 0.65, PAL_Y + 0.8, 4.8), 1.1, 2.6, (0, -1), M, col, seed=int(bx_) + 1470)
    props.brazier(mb, sc, (GAP_X - 3.0, PAL_Y - 1.2, 0.0), M, seed=1471, watts=180)
    props.brazier(mb, sc, (-28.0, PAL_Y - 1.0, 0.0), M, seed=1472, watts=180)
    props.brazier(mb, sc, (30.0, PAL_Y - 1.0, 0.0), M, seed=1473, watts=180)
    mb.build('palisade', C['architecture'])
    # the wreck of a siege tower on the field, and dead trees
    mb = util.MeshBuilder()
    stx, sty = -40.0, 36.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            arch.add_box(mb, (stx + sx * 2.2, sty + sy * 2.2, 5.0), (0.4, 0.4, 10.0), M['charred'], rz=0.05 * sx)
    for z_ in (2.5, 5.0, 7.5):
        arch.add_box(mb, (stx, sty - 2.2, z_), (4.8, 0.3, 0.3), M['charred'])
    mb.build('siege_wreck', C['props'])
    tv = [nature.bare_tree_mesh(f'deadtree{i}', M, H=h_, seed=1480 + i, depth=4) for i, h_ in enumerate((7, 9, 6))]
    for i, (x, y) in enumerate([(-33.0, 24.0), (36.0, 26.0), (18.0, 44.0)] + ([(-55.0, 22.0), (58.0, 24.0)] if wide else [])):
        nature.instance(tv[i % 3], f'dt{i}', (x, y, -0.2), rot_z=R.uniform(0, 6.28), scale=1.2, collection=C['vegetation'])

    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('gap', (GAP_X, PAL_Y, 1.5)), ('wall top', (0, WY, WH)),
                ('breach', ((BR0 + BR1) / 2, WY, 3.0))], 'out/grey_field_preview.png')
