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
from scenes import farfield as FF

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
    # the court runs on under the stair, the landing and the curtain walls (owner: no dead space under the foundations)
    arch.add_box(mb, (0, (KY + 3 - 7) / 2, -0.3), (2 * xw + 40, KY + 3 + 7, 0.6), M['stone_dark'])
    y = -7.0
    while y < KY + 2:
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
    # the city beyond the court, all the way to its outer wall; then the hills outside, where the siege camp's fires
    # burn (owner, review 20261203-0558: the valley behind was an empty desert). The far field's plan: roofs in
    # receding bands, the outer wall and its towers as one band, the hills with their fires as the last.
    mb = util.MeshBuilder()
    rc = util.rng(1650)
    def roof_house(hx, hy, w_, d_, h_, k):
        arch.add_box(mb, (hx, hy, h_ / 2), (w_, d_, h_), M['stone'] if k % 3 else M['stone_warm'])
        rh = d_ * 0.55
        arch.add_vprism(mb, (hx, hy, h_), (0, 1), (1, 0), [(-d_ / 2 - 0.3, 0), (d_ / 2 + 0.3, 0), (0, rh)], w_ + 0.4, M['slate'])
        if k % 4 == 0: arch.add_box(mb, (hx + w_ * 0.3, hy, h_ + rh * 0.7), (0.8, 0.8, 1.6), M['stone_dark'])
        if rc.random() < 0.25: arch.add_box(mb, (hx + rc.uniform(-w_ / 3, w_ / 3), hy - d_ / 2 - 0.05, h_ * 0.6), (0.8, 0.1, 1.1), M['glass_dim'])
    for k in range(110 if wide else 60):                       # the near city: full houses with shingled roofs
        hx = rc.uniform(-170, 170); hy = rc.uniform(ST_Y + 14, 120)
        if abs(hx) < KW / 2 + 8 and hy < KY + KD + 6: continue
        w_, d_, h_ = rc.uniform(5, 9), rc.uniform(5, 8), rc.uniform(8, 16)
        arch.add_box(mb, (hx, hy, h_ / 2), (w_, d_, h_), M['stone'])
        arch.gable_roof(mb, hx - w_ / 2, hy - d_ / 2, hx + w_ / 2, hy + d_ / 2, h_, 50, M, seed=1651 + k, axis='x', over=0.3, mat='slate', snow_cover=0.0)
    for k in range(700 if wide else 380):                      # the far city, packed roofs on rising ground to the outer wall
        hy = rc.uniform(120, 520); span = 170 + (hy - 120) * 0.8
        hx = rc.uniform(-span, span)
        lift = (hy - 120) * 0.05
        roof_house(hx, hy, rc.uniform(6, 12), rc.uniform(6, 10), rc.uniform(9, 18) + lift, k)
    for (sx, sy, h) in [(-50.0, 110.0, 44.0), (70.0, 95.0, 50.0), (-95.0, 130.0, 40.0), (90.0, 140.0, 46.0), (-160.0, 260.0, 60.0),
                        (30.0, 300.0, 70.0), (210.0, 230.0, 56.0), (-260.0, 380.0, 64.0), (-120.0, 420.0, 72.0)]:
        arch.round_masonry(mb, (sx, sy), 3.5, 3.0, 0, h, M, seed=1660 + int(sx), course=(1.0, 1.2), slen=(1.4, 2.4))
        arch.cone_roof(mb, (sx, sy), 3.8, h, 11.0, M, seed=1661 + int(sx), mat='slate', snow_cover=0.0)
    OW = 560.0                                                 # the outer wall: a long grey band with round towers
    arch.add_box(mb, (0, OW, 14.0), (1800.0, 8.0, 28.0), M['stone'])
    for k in range(-14, 15):
        tx = k * 60.0 + rc.uniform(-6, 6)
        bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=12, radius1=9.0, radius2=8.0, depth=40.0)
        mb.add_bm(bm, M['stone'], util.mat_trs((tx, OW - 2, 20.0), (0, 0, 0), (1, 1, 1)))
        bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=12, radius1=10.0, radius2=0.5, depth=16.0)
        mb.add_bm(bm, M['slate'], util.mat_trs((tx, OW - 2, 48.0), (0, 0, 0), (1, 1, 1)))
        if k % 3 == 0: stage.point(sc, (tx, OW - 12, 34.0), 3000, '#ff8a4a', radius=1.0)
    mb.build('city', C['far'])
    def hills(X, Y): return FF.ridge_land(X, Y, OW + 20, base=0.0, seed=2620, crests=((900.0, 30.0, 120.0), (1700.0, 70.0, 220.0), (3600.0, 170.0, 400.0)))
    xs2 = np.arange(-6000, 6000.01, 24); ys2 = np.arange(OW + 4, 9000.01, 24)
    util.grid_mesh('beyond', xs2, ys2, hills, M['grass_dry'], C['far'])
    mb = util.MeshBuilder()
    cr = ((900.0, 30.0, 120.0), (1700.0, 70.0, 220.0), (3600.0, 170.0, 400.0))
    for i, n in ((0, 26), (1, 18)):
        xs_ = np.sort(rc.uniform(-cr[i][0] * 1.1, cr[i][0] * 1.1, n))
        cx, cy, cz = FF.crest(i, xs_, OW + 20, 0.0, seed=2620, crests=cr)
        FF.camp_fires(mb, sc, M, hills, list(zip(cx, cy - 20)), watts=30000 if i == 0 else 90000, k=2.5 if i == 0 else 4.0)
    mb.build('siege_camp', C['far'])
    D = FF.Dresser(M, C, hills, seed=2780)
    for i in (0, 1, 2):
        xs_ = np.arange(-cr[i][0] * 1.2, cr[i][0] * 1.2, 40.0 * (i + 1))
        cx, cy, cz = FF.crest(i, xs_, OW + 20, 0.0, seed=2620, crests=cr, back=0.6)
        for x, y in zip(cx, cy):
            if util.noise2(np.array([x * 0.004]), np.array([i * 2.0]), 2790, 2)[0] > 0.45:
                D.copse(x, y, 30.0 * (i + 1), 6, 'leaf_dead', 20.0 * (i + 1), seed=2791 + i)
    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('keep door', (0, KY, LAND_Z + 3.0)), ('keep top', (0, KY, LAND_Z + KH))],
        'out/grey_keep_preview.png')
