"""Ashen Hamlet, stage 3 (bg_ash_2, waves 25+): the lantern chapel and its churchyard.

The village road (the lane) runs past the churchyard's low stone wall and lychgate. Behind the wall the graves stand
crooked among yews, a lantern on a crook over almost every one (the Lantern Priest's vigil). The chapel stands
centre-right on a rise: stone nave, a squat bell tower, its great doors open and lit gold (the Glimpse). A cottage or
two of the hamlet beyond, then the farmland falls away under a russet night and a moon behind thin cloud.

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

CX, CY = 8.0, 29.0           # the chapel nave centre (it runs along x)
WALL_Y = LANE + 1.2


def land(X, Y):
    rise = 1.4 * np.exp(-(((X - CX) / 22.0) ** 2 + ((Y - CY) / 14.0) ** 2)) * np.clip((Y - WALL_Y) / 3, 0, 1)
    fall = -np.clip((Y - 60) / 120, 0, 1) * 6.0
    return rise + fall + (util.noise2(X * .08, Y * .08, 1201, 3) - .5) * 0.3 * np.clip((Y - WALL_Y) / 3, 0, 1)


def build(quality='final', light=None, wide=False):
    light = light or 'ash_night'
    sc = stage.reset()
    M = library_ash()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(31)
    xw = 75 if wide else 36

    # ------------------------------------------------------------------ the road, the churchyard grass, the land beyond
    def track(X, Y):
        return np.exp(-((Y - 6.4 - (util.noise2(X * 0.04, 3.0, 1202, 2) - .5) * 1.2) / 4.3) ** 4)
    def ground_h(X, Y):
        return land(X, Y) - track(X, Y) * 0.04 + util.noise2(X * 1.1, Y * 1.1, 1203, 2) * 0.04
    xs = np.arange(-xw, xw + 0.01, 0.2); ys = np.arange(-7, 44.0, 0.25)
    util.grid_mesh('ground', xs, ys, ground_h, M['grass_dry'], C['terrain'], mat2=M['cobble'],
                   mat_fn=lambda X, Y: (track(X, Y) + (util.noise2(X * .25, Y * .5, 1204, 2) - .5) * 0.3) > 0.5)
    def far_h(X, Y):          # continuous with the churchyard ground, easing into the far farmland (no seam)
        w_ = np.clip((Y - 42.0) / 150.0, 0, 1)
        return land(X, Y) * (1 - w_) + farmland(X, Y, 42.0, -6.0) * w_
    xs2 = np.concatenate([np.arange(-3000, -100, 12.0), np.arange(-100, 100, 1.0), np.arange(100, 3000.01, 12.0)])
    ys2 = np.concatenate([np.arange(42.0, 200, 1.0), np.arange(200, 6000.01, 12.0)])
    far, _ = util.grid_mesh('far', xs2, ys2, far_h, M['grass_dry'], C['far'])

    # ------------------------------------------------------------------ the churchyard wall and lychgate
    mb = util.MeshBuilder()
    gx = -3.0
    arch.masonry_wall(mb, (-xw, WALL_Y), (gx - 1.8, WALL_Y), 0, 1.1, 0.6, M, seed=1210, cap=True, snow=False, stone='stone_warm')
    arch.masonry_wall(mb, (gx + 1.8, WALL_Y), (xw, WALL_Y), 0, 1.1, 0.6, M, seed=1211, cap=True, snow=False, stone='stone_warm')
    for sx in (-1, 1):
        for sy in (-1, 1):
            arch.add_box(mb, (gx + sx * 1.6, WALL_Y + sy * 0.9, 1.3), (0.25, 0.25, 2.6), M['timber'])
    arch.gable_roof(mb, gx - 2.1, WALL_Y - 1.3, gx + 2.1, WALL_Y + 1.3, 2.6, 50, M, seed=1212, axis='x', over=0.3, mat='shingle', snow_cover=0.0)
    props.hanging_lantern(mb, sc, (gx, WALL_Y - 1.1, 2.3), M, seed=1213, watts=30)
    mb.build('wall', C['architecture'])

    # ------------------------------------------------------------------ the chapel
    mb = util.MeshBuilder()
    nw, nd, nh = 16.0, 9.0, 7.5
    zb = float(land(np.array([CX]), np.array([CY]))[0]) - 0.2
    x0, x1, y0, y1 = CX - nw / 2, CX + nw / 2, CY - nd / 2, CY + nd / 2
    # the doors in the west gable end face us at an angle: the nave runs along y, gable toward the camera
    x0, x1, y0, y1 = CX - nd / 2, CX + nd / 2, CY - nw / 2, CY + nw / 2
    ops = [Opening(nd / 2, 0.0, 2.6, 3.4, 'passage', arch=True, frame=0.3), Opening(nd / 2, 5.3, 1.0, 1.2, 'window', arch=True, frame=0.2)]
    arch.masonry_wall(mb, (x0, y0), (x1, y0), zb, nh, 0.8, M, seed=1220, openings=ops, cap=False, snow=False, stone='stone_warm')
    side_w = [Opening(3.0 + 3.0 * i, 1.6, 0.9, 2.2, 'window', arch=True, frame=0.18) for i in range(3)]
    arch.masonry_wall(mb, (x0, y1), (x0, y0), zb, nh, 0.8, M, seed=1221, openings=side_w, cap=False, snow=False, stone='stone_warm')
    arch.masonry_wall(mb, (x1, y0), (x1, y1), zb, nh, 0.8, M, seed=1222, openings=side_w, cap=False, snow=False, stone='stone_warm')
    arch.masonry_wall(mb, (x1, y1), (x0, y1), zb, nh, 0.8, M, seed=1223, cap=False, snow=False, stone='stone_warm')
    arch.gable_roof(mb, x0, y0, x1, y1, zb + nh, 52, M, seed=1224, axis='y', over=0.5, mat='slate', snow_cover=0.0, gable_fill='stone_warm')
    # the inside glows: candles all the way to the altar
    # the nave inside, seen through the open doors (owner, 20261203-0012: no glowing panel, show the inside)
    arch.add_box(mb, (CX, CY, zb + 0.05), (nd - 1.6, nw - 1.6, 0.1), M['cobble'])
    for k in range(7):                                         # pews either side of the aisle
        yy = y0 + 2.6 + k * 1.3
        for sgn in (-1, 1):
            arch.add_box(mb, (CX + sgn * 2.1, yy, zb + 0.45), (2.6, 0.35, 0.1), M['wood'])
            arch.add_box(mb, (CX + sgn * 2.1, yy + 0.2, zb + 0.75), (2.6, 0.08, 0.6), M['wood'])
            for ex in (-1.2, 1.2):
                arch.add_box(mb, (CX + sgn * 2.1 + ex, yy, zb + 0.3), (0.08, 0.35, 0.5), M['wood'])
    arch.add_box(mb, (CX, y1 - 1.6, zb + 0.55), (2.2, 1.0, 1.1), M['stone'])                 # the altar, candles on it
    arch.add_box(mb, (CX, y1 - 1.6, zb + 1.12), (2.3, 1.05, 0.04), M['cloth_red'])
    rgc = util.rng(1235)
    for k in range(7):
        cxk = CX - 0.9 + k * 0.3
        arch.add_box(mb, (cxk, y1 - 1.75, zb + 1.3), (0.06, 0.06, 0.32 + 0.1 * (k % 3)), M['bone'])
        props.flame(mb, (cxk, y1 - 1.75, zb + 1.46 + 0.1 * (k % 3)), 0.12, 0.05, M['fire'], rgc)
    for sgn in (-1, 1):                                        # the two door leaves stand open inward
        arch.add_box(mb, (CX + sgn * 1.42, y0 + 1.1, zb + 1.7), (0.08, 1.3, 3.4), M['wood'])   # swung right back, clear of the view in
    # the bell tower on the far right corner, squat and square, a lantern in its open belfry
    tx, ty, ts, th = x1 + 1.8, y1 - 3.0, 4.8, 16.0
    for (p0, p1) in [((tx - ts / 2, ty - ts / 2), (tx + ts / 2, ty - ts / 2)), ((tx + ts / 2, ty - ts / 2), (tx + ts / 2, ty + ts / 2)),
                     ((tx + ts / 2, ty + ts / 2), (tx - ts / 2, ty + ts / 2)), ((tx - ts / 2, ty + ts / 2), (tx - ts / 2, ty - ts / 2))]:
        bel = [Opening(ts / 2, th - 3.2, 1.2, 2.0, 'window', arch=True, frame=0.18)]
        arch.masonry_wall(mb, p0, p1, zb, th, 0.7, M, seed=1230, openings=bel, cap=False, snow=False, stone='stone_warm')
    arch.pyramid_roof(mb, tx - ts / 2, ty - ts / 2, tx + ts / 2, ty + ts / 2, zb + th, 5.0, M, seed=1231, mat='slate', over=0.35, snow_cover=0.0)
    props.hanging_lantern(mb, sc, (tx, ty, zb + th - 1.6), M, seed=1232, watts=80)
    props.wall_torch(mb, sc, (CX - 1.8, y0 - 0.45, zb + 2.6), (0, -1), M, seed=1233, watts=60)
    props.wall_torch(mb, sc, (CX + 1.8, y0 - 0.45, zb + 2.6), (0, -1), M, seed=1234, watts=60)
    mb.build('chapel', C['architecture'])
    stage.point(sc, (CX, y1 - 2.3, zb + 1.8), 160, '#ffb060', radius=0.4)          # the altar candles
    stage.point(sc, (CX, CY - 1.0, zb + 4.5), 140, '#ffa050', radius=0.6)          # a candle wheel over the aisle
    stage.point(sc, (CX, y0 + 2.5, zb + 2.6), 220, '#ffa050', radius=0.4)

    # ------------------------------------------------------------------ graves, each with its lantern on a crook
    mb = util.MeshBuilder(); rg = util.rng(1240)
    pts = nature.poisson(rg, (-xw + 3, xw - 3), (WALL_Y + 2.0, 50.0), 3.6, 3000,
                         accept=lambda x, y: not (x0 - 2.5 < x < x1 + 4.5 and y0 - 3.5 < y < y1 + 1.0) and not (abs(x - gx) < 1.6 and y < y0))
    nl = 0
    for i, (x, y) in enumerate(pts):
        z = float(land(np.array([x]), np.array([y]))[0])
        props.gravestone(mb, (x, y, z), M, seed=1300 + i, kind=i % 4, rz=rg.uniform(-.2, .2), lean=rg.uniform(-.12, .12))
        if False:   # (owner: no lantern on every grave)
            nl += 1
            arch.add_box(mb, (x + 0.6, y, z + 0.9), (0.06, 0.06, 1.8), M['iron'])
            arch.add_box(mb, (x + 0.42, y, z + 1.78), (0.4, 0.05, 0.05), M['iron'])
            arch.add_box(mb, (x + 0.25, y, z + 1.55), (0.16, 0.16, 0.24), M['lantern'])
            stage.point(sc, (x + 0.25, y - 0.2, z + 1.55), 12, '#ffb060', radius=0.08)
    for k, (lx, ly) in enumerate([(gx + 1.2, WALL_Y + 4.0), (CX - 2.2, y0 - 2.5), (CX + 2.2, y0 - 2.5)]):
        props.lantern_post(mb, sc, (lx, ly, float(land(np.array([lx]), np.array([ly]))[0])), M, seed=1290 + k, watts=30)
    mb.build('graves', C['props'])

    # ------------------------------------------------------------------ yews and a couple of hamlet cottages beyond
    yv = [nature.pine_mesh(f'yew{i}', M, H=h_, R=r_, seed=1250 + i, whorl_gap=0.35, fronds=(7, 10), droop=(0.1, 0.25))
          for i, (h_, r_) in enumerate(((7, 3.0), (9, 3.4), (6, 2.6)))]
    trees = [(-14.0, 24.0), (-22.0, 33.0), (22.0, 22.0), (-6.0, 44.0), (30.0, 36.0)]
    if wide: trees += [(-40.0, 22.0), (-55.0, 30.0), (44.0, 24.0), (60.0, 32.0)]
    for i, (x, y) in enumerate(trees):
        nature.instance(yv[i % 3], f'yew_{i}', (x, y, float(land(np.array([x]), np.array([y]))[0]) - 0.3), rot_z=R.uniform(0, 6.28),
                        scale=R.uniform(1.0, 1.3), collection=C['vegetation'])
    mb = util.MeshBuilder()
    for (hx, hy, sd) in [(-30.0, 52.0, 1260), (36.0, 56.0, 1261)]:
        hz = float(land(np.array([hx]), np.array([hy]))[0])
        for (p0, p1) in [((hx - 3, hy - 2.5), (hx + 3, hy - 2.5)), ((hx + 3, hy - 2.5), (hx + 3, hy + 2.5)), ((hx + 3, hy + 2.5), (hx - 3, hy + 2.5)), ((hx - 3, hy + 2.5), (hx - 3, hy - 2.5))]:
            ops = [Opening(3.0, 0.8, 0.8, 0.9, 'window', frame=0.14)] if p0[1] == hy - 2.5 and p1[1] == hy - 2.5 else []
            arch.masonry_wall(mb, p0, p1, hz, 2.8, 0.5, M, seed=sd, openings=ops, cap=False, snow=False, stone='stone_warm')
        arch.gable_roof(mb, hx - 3, hy - 2.5, hx + 3, hy + 2.5, hz + 2.8, 50, M, seed=sd + 3, axis='x', over=0.4, mat='thatch', snow_cover=0.0)
    mb.build('cottages', C['far'])

    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('chapel door', (CX, CY - 7.0, 1.5)), ('tower top', (CX + 5.35, CY + 4.5, 19)),
                ('lychgate', (-3.0, WALL_Y, 2.0))], 'out/ash_chapel_preview.png')
