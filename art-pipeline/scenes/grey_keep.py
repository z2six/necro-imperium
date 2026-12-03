"""Greywall, stage 3 (bg_eclipse_2, waves 25+): Hadrik's keep, its inner court and grand stair.

The lane is the inner court's flagstones. Behind it a grand stair climbs between braziers to a broad landing and the
keep's great door (the Glimpse), lit from within. The keep rises above it, square and grim, corner turrets, long
banners in the Dawn church's white and gold; arcaded curtain walls close the court either side. The eclipse hangs
right of the keep.

Same stage camera and game contract as bg_frost: lane y 0..13.6 at z 0 = screen rows 460..366.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, arch, nature, props, util, mats
from lib.arch import Opening
from scenes.ashen import LANE, library_ash, farmland, lights, run

ST_Y = LANE + 4.0            # the stair's foot
N_ST, RISE, RUN = 20, 0.3, 0.5
LAND_Z = N_ST * RISE         # the landing's height
KY = ST_Y + N_ST * RUN + 3.0 # the keep's front face
KW, KD, KH = 22.0, 18.0, 30.0


def build(quality='final', light=None, wide=False):
    light = light or 'eclipse'
    sc = stage.reset()
    M = library_ash()
    M['cloth_white'] = mats.make('cloth_white', [(0.3, '#c8c0ae'), (0.7, '#ddd6c4')], 'cloth', scale=2, rough=0.9)
    M['cloth_gold'] = mats.make('cloth_gold', [(0.3, '#8a6a22'), (0.7, '#a8842c')], 'cloth', scale=2, rough=0.8)
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(61)
    xw = 80 if wide else 40

    # ------------------------------------------------------------------ the court: big worn flagstones
    mb = util.MeshBuilder(); rf = util.rng(1601)
    arch.add_box(mb, (0, (ST_Y - 7) / 2 + 3, -0.3), (2 * xw + 40, ST_Y + 14, 0.6), M['stone_dark'])
    y = -7.0
    while y < ST_Y + 2:
        d = rf.uniform(0.9, 1.3); x = -xw - 20 + rf.uniform(0, 0.8)
        while x < xw + 20:
            w = rf.uniform(1.0, 1.8)
            arch.add_box(mb, (x + w / 2, y + d / 2, 0.02 + rf.uniform(-.02, .02)), (w - 0.06, d - 0.06, 0.1), M['cobble'])
            x += w
        y += d
    mb.build('court', C['terrain'])

    # ------------------------------------------------------------------ the grand stair, its braziers, the landing
    mb = util.MeshBuilder()
    arch.stair(mb, (0, ST_Y, 0.0), (0, 1), 10.0, N_ST, RISE, RUN, M, seed=1610, cheek=True, cheek_w=0.9, snow=False)
    ly0 = ST_Y + N_ST * RUN
    TW = KW / 2 + 3.2                                          # out to the curtain walls (owner: no open air beside the stair)
    arch.add_box(mb, (0, (ly0 + KY + 2) / 2, LAND_Z / 2 - 0.1), (2 * TW, KY + 2 - ly0, LAND_Z - 0.2), M['stone_dark'])
    for sgn in (-1, 1):
        a, b = (sgn * 5.0, sgn * TW)
        p0, p1 = ((min(a, b), ly0), (max(a, b), ly0))
        arch.masonry_wall(mb, p0, p1, 0, LAND_Z, 1.0, M, seed=1612 + sgn, cap=True, snow=False, course=(0.5, 0.7), slen=(0.8, 1.4))
        arch.battlements(mb, p0, p1, LAND_Z, 1.0, M, seed=1613 + sgn, merlon=0.9, crenel=0.7, mh=1.0)
    for sgn in (-1, 1):
        for k in (0, N_ST // 2, N_ST):
            yy = ST_Y + k * RUN; zz = k * RISE
            arch.add_box(mb, (sgn * 5.5, yy, zz + 0.6), (1.0, 1.0, 1.2), M['stone'])
            props.brazier(mb, sc, (sgn * 5.5, yy, zz + 1.2), M, seed=1611 + k + (sgn + 1) * 50, watts=260)
    mb.build('stair', C['architecture'])

    # ------------------------------------------------------------------ the keep
    mb = util.MeshBuilder()
    door = Opening(KW / 2, 0.0, 4.0, 6.5, 'door', arch=True, frame=0.5)   # closed double doors (owner, 20261203-0018)
    wins = [Opening(KW / 2 + dx, z, 1.0, 2.2, 'window', arch=True, frame=0.25) for dx in (-6.0, 0.0, 6.0) for z in (11.0, 18.0)]
    arch.masonry_wall(mb, (-KW / 2, KY), (KW / 2, KY), LAND_Z, KH, 2.5, M, seed=1620, openings=[door] + wins, cap=False, snow=False,
                      course=(0.6, 0.8), slen=(0.9, 1.6))
    arch.masonry_wall(mb, (KW / 2, KY), (KW / 2, KY + KD), LAND_Z, KH, 2.5, M, seed=1621, cap=False, snow=False, course=(0.6, 0.8), slen=(0.9, 1.6))
    arch.masonry_wall(mb, (-KW / 2, KY + KD), (-KW / 2, KY), LAND_Z, KH, 2.5, M, seed=1622, cap=False, snow=False, course=(0.6, 0.8), slen=(0.9, 1.6))
    arch.masonry_wall(mb, (KW / 2, KY + KD), (-KW / 2, KY + KD), LAND_Z, KH, 2.5, M, seed=1623, cap=False, snow=False)
    arch.battlements(mb, (-KW / 2, KY), (KW / 2, KY), LAND_Z + KH, 2.5, M, seed=1624, merlon=1.2, crenel=0.9, mh=1.5)
    for sx in (-1, 1):
        for sy in (0, 1):
            cx, cy = sx * KW / 2, KY + sy * KD
            arch.round_masonry(mb, (cx, cy), 3.0, 2.8, LAND_Z, KH + 6.0, M, seed=1625 + sx + sy * 3, course=(0.6, 0.8))
            arch.cone_roof(mb, (cx, cy), 3.2, LAND_Z + KH + 6.0, 7.0, M, seed=1626 + sx + sy * 3, mat='slate', snow_cover=0.0)
    arch.add_box(mb, (0, KY - 1.12, LAND_Z + 4.2), (0.06, 0.06, 8.4), M['iron'])     # the seam between the two leaves
    for k, (bx_, col) in enumerate([(-9.0, 'cloth_white'), (-3.0, 'cloth_gold'), (3.0, 'cloth_gold'), (9.0, 'cloth_white')]):
        props.banner(mb, (bx_, KY - 1.35, LAND_Z + KH - 3.0), 2.0, 11.0, (0, -1), M, col, seed=1630 + k)
    props.wall_torch(mb, sc, (-3.2, KY - 1.3, LAND_Z + 3.5), (0, -1), M, seed=1635, watts=120)
    props.wall_torch(mb, sc, (3.2, KY - 1.3, LAND_Z + 3.5), (0, -1), M, seed=1636, watts=120)
    mb.build('keep', C['architecture'])

    # ------------------------------------------------------------------ arcaded curtain walls either side of the court
    mb = util.MeshBuilder()
    for sgn in (-1, 1):
        x0 = sgn * (KW / 2 + 3.0); x1 = sgn * (xw + 30)
        arc = [Opening(abs(k * 4.0 + 2.0), 0.0, 2.6, 4.0, 'passage', arch=True, frame=0.3) for k in range(int(abs(x1 - x0) / 4.0) - 1)]
        p0, p1 = ((x0, ST_Y + 4.0), (x1, ST_Y + 4.0)) if sgn > 0 else ((x1, ST_Y + 4.0), (x0, ST_Y + 4.0))
        if sgn < 0: arc = [Opening(abs(x1 - x0) - o.s, 0.0, 2.6, 4.0, 'passage', arch=True, frame=0.3) for o in arc]
        arch.masonry_wall(mb, p0, p1, 0, 12.0, 2.0, M, seed=1640 + sgn, openings=arc, cap=False, snow=False, course=(0.5, 0.7))
        arch.battlements(mb, p0, p1, 12.0, 2.0, M, seed=1641 + sgn, merlon=1.0, crenel=0.8, mh=1.3)
        arch.add_box(mb, ((x0 + x1) / 2, ST_Y + 6.5, 6.0), (abs(x1 - x0), 3.0, 12.0), M['stone_dark'])
        for k in range(3 if not wide else 6):
            props.hanging_lantern(mb, sc, (x0 + sgn * (6.0 + k * 12.0), ST_Y + 2.6, 3.6), M, seed=1645 + k + sgn * 10, watts=30)
    mb.build('curtain', C['architecture'])
    mb = util.MeshBuilder()                                    # the city's roofs and spires beyond the court
    rc = util.rng(1650)
    for k in range(70 if wide else 40):
        hx = rc.uniform(-160, 160); hy = rc.uniform(ST_Y + 14, 140)
        if abs(hx) < KW / 2 + 8 and hy < KY + KD + 6: continue
        w_, d_, h_ = rc.uniform(5, 9), rc.uniform(5, 8), rc.uniform(8, 16)
        arch.add_box(mb, (hx, hy, h_ / 2), (w_, d_, h_), M['stone'])
        arch.gable_roof(mb, hx - w_ / 2, hy - d_ / 2, hx + w_ / 2, hy + d_ / 2, h_, 50, M, seed=1651 + k, axis='x', over=0.3, mat='slate', snow_cover=0.0)
    for (sx, sy, h) in [(-50.0, 110.0, 44.0), (70.0, 95.0, 50.0), (-95.0, 130.0, 40.0), (90.0, 140.0, 46.0)]:
        arch.round_masonry(mb, (sx, sy), 3.5, 3.0, 0, h, M, seed=1660 + int(sx), course=(1.0, 1.2), slen=(1.4, 2.4))
        arch.cone_roof(mb, (sx, sy), 3.8, h, 11.0, M, seed=1661 + int(sx), mat='slate', snow_cover=0.0)
    mb.build('city', C['far'])
    xs2 = np.arange(-3000, 3000.01, 20); ys2 = np.arange(KY + KD, 3000.01, 20)
    util.grid_mesh('beyond', xs2, ys2, lambda X, Y: farmland(X, Y, KY + KD, 0.0), M['grass_dry'], C['far'])
    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('keep door', (0, KY, LAND_Z + 3.0)), ('keep top', (0, KY, LAND_Z + KH))],
        'out/grey_keep_preview.png')
