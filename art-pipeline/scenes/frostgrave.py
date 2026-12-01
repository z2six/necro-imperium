"""Frostgrave Pass - the Last Guard's Watch.  A 3D reinterpretation of the production stage `bg_frost`
(the watch terrace): same game contract - 520x480 backdrop, units walk on screen rows 366-460, the player's crypt
stands at the left, the living march in from the right.

Layout (metres; camera looks north, +Y):
  courtyard / pass road (the battle lane)  y 0..11,  z 0
  retaining wall with a stair climbing along its face          y 12.5
  upper terrace with the village                                y 12.5..45, z 3.5
     inn (stone ground floor, jettied timber storey, gable roof) left of centre
     cottage with a half-hipped slate roof                       far left, behind
     the Last Guard's round tower with a conical roof           centre
     chapel with bellcote and rose window, small graveyard      right of centre
  gatehouse straddling the pass road (foes pour out of it)      right, y 11..17
  bastion rock with pines                                       left
  forest slopes, cliffs, then the peaks under the moon          y 45..2500
"""
import sys, math, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, mats, arch, nature, props, util
from lib.arch import Opening

TERR = 3.5          # terrace height
WALL_Y = 14.5       # retaining wall front face
EDGE_Y = 50.0       # far edge of the terrace; beyond it the land drops into the valley

WIDE = False        # set by --wide: the 1040-px stage (today's x 0 at pixel 260) needs scenery past both old edges
CRYPT_PAD = (-24.0, -9.0, -1.0, 9.0)   # x0, x1, y0, y1: kept clear for the crypt (option 5: door at (-13.0, 3.5), size 1.3)

def wide_dressing(sc, M, C, R, put_pine, put_rock):
    """left: the crypt's surroundings, an old graveyard with dead trees; right: the outer gate the foes come through"""
    x0, x1, y0, y1 = CRYPT_PAD
    free = lambda x, y, m=0.0: not (x0 - m < x < x1 + m and y0 - m < y < y1 + m)
    # ---- left: graveyard behind and beside the crypt, iron fence, dead trees, a lantern, pines framing the edge
    mb = util.MeshBuilder()
    pts = nature.poisson(R, (-44.0, -8.5), (-1.5, 12.6), 1.5, 900,
                         accept=lambda x, y: free(x, y, 1.2) and not (-10.5 < x and y < 11.0) and (y > 8.6 or x < -26.5))
    for i, (x, y) in enumerate(pts):
        props.gravestone(mb, (x, y, 0.0), M, seed=1500 + i, kind=i % 3, rz=R.uniform(-0.25, 0.25), lean=R.uniform(-0.12, 0.12))
    props.fence(mb, (-44.0, 13.0, 0.0), (-16.5, 13.0, 0.0), M, seed=1601, h=1.1, iron=True)
    props.fence(mb, (-26.8, -1.8, 0.0), (-26.8, 8.2, 0.0), M, seed=1602, h=1.0, iron=True)
    props.lantern_post(mb, sc, (-27.6, 9.0, 0.0), M, seed=1603, watts=28)
    props.lantern_post(mb, sc, (-36.5, 0.6, 0.0), M, seed=1604, watts=24)
    ob = mb.build('graveyard_wide', C['props']); util.add_modifier_bevel(ob, 0.01)
    for i, (x, y, h) in enumerate([(-31.0, 10.6, 7.5), (-39.0, 5.5, 8.5), (-25.5, 11.8, 6.0)]):
        me = nature.bare_tree_mesh(f'dead_tree{i}', M, H=h, seed=1700 + i)
        nature.instance(me, f'dead_tree{i}', (x, y, 0.0), rot_z=R.uniform(0, 6.28), collection=C['vegetation'])
    for x, y, s in [(-43.0, 1.0, 1.2), (-45.0, 9.5, 1.3), (-41.0, 12.0, 1.0), (-34.0, 16.6, 1.1), (-38.5, 17.2, 1.25),
                    (-30.5, 15.8, 0.95), (-42.0, 20.0, 1.3)]:
        put_pine(x, y, s)
    for i, (x, y, s) in enumerate([(-33.5, -2.2, 0.8), (-40.0, 7.0, 0.7), (-29.0, 13.9, 0.6)]):
        put_rock(i, x, y, z=-0.1, s=s)
    for i, (x, y, s) in enumerate([(-40.5, 16.5, 3.4), (-36.0, 18.5, 2.6)]):      # fill the notch behind the bastion
        put_rock(i + 3, x, y, z=TERR - 0.8, s=s)
    put_pine(-44.5, 17.0, 1.3); put_pine(-37.5, 21.5, 1.2)
    # ---- right: the outer gate across the road, torches and banners on its face, stakes and a brazier before it
    mb = util.MeshBuilder()
    gx = 30.0
    gate = Opening(15.0 - 6.6, 0.0, 6.4, 4.2, 'passage', arch=True, frame=0.4)
    arch.masonry_wall(mb, (gx, 15.0), (gx, -3.0), 0.0, 8.5, 1.8, M, seed=1801, openings=[gate], cap=True,
                      course=(0.4, 0.52), slen=(0.6, 1.2))
    for yy in (-3.6, 15.6):                        # two squat flanking towers
        arch.masonry_wall(mb, (gx - 1.6, yy + 1.6), (gx - 1.6, yy - 1.6), 0.0, 11.0, 3.4, M, seed=1802 + int(yy), cap=True,
                          course=(0.4, 0.52), slen=(0.6, 1.2))
    props.wall_torch(mb, sc, (gx - 1.0, 6.6 - 4.4, 3.4), (-1, 0), M, seed=1810, watts=70)
    props.wall_torch(mb, sc, (gx - 1.0, 6.6 + 4.4, 3.4), (-1, 0), M, seed=1811, watts=70)
    props.banner(mb, (gx - 1.0, 6.6 - 6.4, 7.8), 1.3, 3.6, (-1, 0), M, seed=1812)
    props.banner(mb, (gx - 1.0, 6.6 + 6.4, 7.8), 1.3, 3.6, (-1, 0), M, seed=1813)
    props.brazier(mb, sc, (25.5, 12.2, 0.0), M, seed=1820, watts=100)
    for i, y in enumerate(np.arange(-2.6, 0.2, 0.7)):
        arch.add_box(mb, (27.6 + R.uniform(-.2, .2), y, 0.8), (0.22, 0.22, 1.6 + R.uniform(-.3, .3)), M['timber'])
    props.barrel(mb, (22.2, 13.2, 0.0), M, seed=1830); props.crate(mb, (21.4, 12.9, 0.0), M, seed=1831, s=0.8, rz=0.3)
    ob = mb.build('outer_gate', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    for x, y, s in [(24.5, 17.2, 1.0), (28.5, 18.5, 1.2), (34.5, 19.0, 1.15), (39.0, 17.0, 1.3), (33.0, 25.0, 1.1),
                    (38.0, 28.0, 1.3), (35.0, -4.5, 1.2), (41.0, 5.0, 1.3), (40.0, 13.5, 1.2)]:
        put_pine(x, y, s)

def terrain_height(X, Y):
    """the ground north of the retaining wall: terrace, bastion rock on the left, rising slopes behind"""
    z = np.full_like(X, TERR, dtype=float)
    z += (util.noise2(X * .15, Y * .15, 3, 3) - .5) * 0.25
    # beyond the terrace edge the ground falls away into the valley
    back = np.clip(Y - EDGE_Y, 0, None)
    z -= np.clip(back * 0.9, 0, 120) + (util.noise2(X * .03, Y * .03, 5, 4) - .5) * np.clip(back, 0, 20) * 0.4
    # bastion rock: a ridge on the left rising steeply from the terrace
    bx = np.clip((-X - 17.5) / 5.0, 0, 1)
    bx = bx * bx * (3 - 2 * bx)
    by = np.clip((34 - Y) / 6, 0, 1)
    ridge = bx * by * (8 + 4 * util.noise2(X * .12, Y * .12, 9, 3)) * np.clip((Y - WALL_Y + 1) / 3, 0, 1)
    z += ridge
    # right side: the pass road climbs north behind the gatehouse in a cutting
    rx = np.clip((X - 11) / 3.0, 0, 1) * np.clip((24 - abs(X - 14) * 3) / 10, 0, 1)
    z -= rx * 0 
    return z

def ridge_height(X, Y):
    """forested ridges across the valley (d ~ 600-2400 m): long, gentle, layered"""
    n = util.noise2(X * .0025, Y * .006, 31, 4)
    h = -35 + n * 55 + np.clip((Y - 500) / 1900, 0, 1) * 70
    # the near flank runs down to the valley floor, so no ray can slip under the ridge's front edge
    t = np.clip((Y - 350) / 250, 0, 1); t = t * t * (3 - 2 * t)
    return -95 * (1 - t) + h * t

def mountain_height(X, Y):
    """the peaks, 8-14 km away, sized to stand below the top sky band. Ridged multifractal with domain warp:
    each octave is weighted by the one before, so sharp crests carry the fine detail and valleys stay smooth."""
    d = np.clip((Y - 7000) / 2000, 0, 1)
    wx = X + (util.noise2(X * 0.0003, Y * 0.0003, 50, 2) - .5) * 1800
    wy = Y + (util.noise2(X * 0.0003 + 9, Y * 0.0003, 51, 2) - .5) * 1800
    h = np.zeros_like(X); w = np.ones_like(X); amp = 1.0; fr = 0.00030
    for o in range(7):
        n = util.noise2(wx * fr, wy * fr, 40 + o, 1)
        r = (1 - np.abs(n * 2 - 1)) ** 2
        h += r * amp * w
        w = np.clip(r * 1.6, 0, 1)
        amp *= 0.5; fr *= 2.05
    peaks = h * 700 * d + 40
    notch = np.exp(-((X - 1200) / 1500) ** 2) * 260 * d
    return peaks - notch

def build(quality='final', light='night'):
    sc = stage.reset()
    M = mats.library()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(1)
    W = WALL_Y

    # ------------------------------------------------------------------ courtyard: base slab, flagstones, lying snow
    mb = util.MeshBuilder(); arch.add_box(mb, (0, W / 2 - 10, -0.3), (140, W + 40, 0.6), M['ground']); mb.build('courtyard_base', C['terrain'])
    mb = util.MeshBuilder()
    y = -4.0
    while y < W - 0.1:
        dpt = R.uniform(0.6, 0.9); x = -45 + R.uniform(0, 0.6)
        while x < 45:
            w = R.uniform(0.8, 1.4)
            arch.add_box(mb, (x + w / 2, y + dpt / 2, 0.02 + R.uniform(-0.015, 0.015)), (w - 0.06, dpt - 0.06, 0.1), M['cobble'])
            x += w
        y += dpt
    ob = mb.build('flagstones', C['terrain']); util.add_modifier_bevel(ob, 0.02)
    xs = np.arange(-46, 46.01, 0.2); ys = np.arange(-10, W + 0.6, 0.2)
    def track(X, Y):
        wob = (util.noise2(X * 0.05, 3.0, 23, 2) - .5) * 1.5
        edge = (util.noise2(X * 0.16, Y * 0.3, 25, 3) - .5) * 2.4      # ragged, not ruler-straight, verges
        return np.exp(-((Y - 6.6 - wob) / (4.2 + edge)) ** 4)
    def snow_h(X, Y):
        n = util.noise2(X * 0.18, Y * 0.45, 21, 4)
        tr = track(X, Y)
        cov = n - tr * 0.45 + 0.5 + np.clip((Y - (W - 3)) / 2.5, 0, 1) * 0.5 + np.clip((-Y - 0.5) / 3, 0, 1) * 0.6
        t = np.clip((cov - 0.30) / 0.1, 0, 1); t = t * t * (3 - 2 * t)
        fy = -Y - 1.0 + (util.noise2(X * 0.12, 7.0, 26, 3) - .5) * 3.0
        drift = np.clip((Y - (W - 2.0)) / 2.0, 0, 1) ** 2 * 0.5 + np.clip(fy / 4, 0, 1) * 1.0
        ruts = -0.03 * (np.exp(-((Y - 6.8 - 0.8) / 0.18) ** 2) + np.exp(-((Y - 6.8 + 0.8) / 0.18) ** 2))
        return 0.12 + t * (0.06 + drift - tr * 0.03) + ruts * tr + util.noise2(X * 1.3, Y * 1.3, 22, 2) * 0.03
    util.grid_mesh('road_snow', xs, ys, snow_h, M['snow_road'], C['terrain'], mat2=M['trampled'],
                   mat_fn=lambda X, Y: (track(X, Y) + (util.noise2(X * .25, Y * .5, 24, 2) - .5) * 0.35) > 0.5)

    # ------------------------------------------------------------------ terrace heightfield (+ valley drop, bastion rock)
    xs = np.concatenate([np.arange(-70, -30, 0.6), np.arange(-30, 30, 0.25), np.arange(30, 70.01, 0.6)])
    ys = np.concatenate([np.arange(W + 0.4, 60, 0.25), np.arange(60, 200.01, 1.5)])
    util.grid_mesh('terrace', xs, ys, terrain_height, M['rock'], C['terrain'])
    # far ridges across the valley, with a forest scattered on them
    xs2 = np.arange(-3000, 3000.01, 12); ys2 = np.arange(350, 2400.01, 12)
    ridges, _ = util.grid_mesh('ridges', xs2, ys2, ridge_height, M['rock'], C['far'])
    # the valley floor between the terrace and the ridges (otherwise the sky shows through the gap)
    xs4 = np.arange(-2000, 2000.01, 10); ys4 = np.arange(120, 700.01, 10)
    valley, _ = util.grid_mesh('valley', xs4, ys4, lambda X, Y: -95 + util.noise2(X * .01, Y * .01, 61, 3) * 30 - np.clip(350 - Y, 0, None) * 0.0,
                               M['rock'], C['far'])
    xs3 = np.arange(-9000, 9000.01, 28); ys3 = np.arange(6500, 15000.01, 28)
    util.grid_mesh('mountains', xs3, ys3, mountain_height, M['mountain'], C['far'])

    # ------------------------------------------------------------------ retaining wall + stair along its face
    mb = util.MeshBuilder()
    arch.masonry_wall(mb, (-50, W + 0.6), (13.5, W + 0.6), 0, TERR, 1.2, M, seed=101, cap=True, course=(0.34, 0.46), slen=(0.55, 1.1))
    rise, run, n = TERR / 18, 0.38, 18
    sx0 = -8.0
    arch.stair(mb, (sx0, W - 0.95, 0.0), (1, 0, 0), 1.8, n, rise, run, M, seed=102, cheek=False)
    # newel block at the foot of the flight
    arch.add_box(mb, (sx0 - 0.3, W - 1.9, 0.45), (0.5, 0.5, 0.9), M['stone'])
    arch.pillow(mb, (sx0 - 0.3, W - 1.9, 0.9), (0.55, 0.55, 0.08), M['snow'], r=0.15, seed=299)
    lx = sx0 + run * n + 1.1
    arch.add_box(mb, (lx, W - 1.05, TERR / 2), (2.2, 2.3, TERR), M['stone'])
    arch._pillow_oriented(mb, (lx, W - 1.05, TERR), (1, 0), (0, 1), (2.1, 2.1, 0.08), M['snow'], 333)
    ob = mb.build('retaining_wall', C['architecture']); util.add_modifier_bevel(ob, 0.015)

    # ------------------------------------------------------------------ gatehouse (right): the pass road comes through
    mb = util.MeshBuilder()
    gx0, gx1, gy0, gy1, GH = 13.5, 20.5, 13.0, 19.0, 11.5
    gs = 3.5
    arch.masonry_wall(mb, (gx0, gy0), (gx1, gy0), 0, GH, 1.2, M, seed=201, cap=False, course=(0.36, 0.48), slen=(0.6, 1.2),
                      openings=[Opening(gs, 0.0, 3.2, 3.0, 'passage', arch=True, frame=0.3), Opening(gs, 7.0, 0.9, 1.3, 'window', arch=True)])
    arch.masonry_wall(mb, (gx0, gy1), (gx0, gy0), 0, GH, 1.2, M, seed=202, cap=False, course=(0.36, 0.48), slen=(0.6, 1.2),
                      openings=[Opening(3.0, 7.4, 0.22, 1.1, 'slit', lit=False, frame=0.12)])
    arch.masonry_wall(mb, (gx1, gy0), (gx1, gy1), 0, GH, 1.2, M, seed=203, cap=False, course=(0.36, 0.48))
    arch.masonry_wall(mb, (gx1, gy1), (gx0, gy1), 0, GH, 1.2, M, seed=204, cap=False, course=(0.36, 0.48),
                      openings=[Opening(gx1 - gx0 - gs, 0.0, 3.2, 3.0, 'passage', arch=True, frame=0.3)])
    for sgn in (-1, 1):
        arch.add_box(mb, (gx0 + gs + sgn * 1.75, (gy0 + gy1) / 2, 1.5), (0.3, gy1 - gy0 - 0.4, 3.0), M['stone_dark'])
    segs = 10
    for i in range(segs):
        a0 = math.pi * i / segs; a1 = math.pi * (i + 1) / segs; r = 1.65
        xa, za = gx0 + gs - math.cos(a0) * r, 3.0 + math.sin(a0) * r
        xb, zb = gx0 + gs - math.cos(a1) * r, 3.0 + math.sin(a1) * r
        mb.add([(xa, gy0 + 0.3, za), (xb, gy0 + 0.3, zb), (xb, gy1 - 0.3, zb), (xa, gy1 - 0.3, za)], [(0, 1, 2, 3)], M['stone_dark'])
    arch.add_box(mb, (gx0 + gs, (gy0 + gy1) / 2, 0.03), (3.4, gy1 - gy0, 0.06), M['slush'])
    for i in range(8):
        x = gx0 + gs - 1.5 + i * 3.0 / 7
        arch.add_box(mb, (x, gy0 + 0.55, 4.3), (0.07, 0.07, 1.6), M['iron'])
        arch.add_box(mb, (x, gy0 + 0.55, 3.45), (0.05, 0.05, 0.2), M['iron'], taper=0.8)
    for zz in (3.7, 4.2, 4.7):
        arch.add_box(mb, (gx0 + gs, gy0 + 0.55, zz), (3.1, 0.06, 0.07), M['iron'])
    for (a, b) in (((gx0 - 0.1, gy0 - 0.1), (gx1 + 0.1, gy0 - 0.1)), ((gx1 + 0.1, gy0 - 0.1), (gx1 + 0.1, gy1 + 0.1)),
                   ((gx1 + 0.1, gy1 + 0.1), (gx0 - 0.1, gy1 + 0.1)), ((gx0 - 0.1, gy1 + 0.1), (gx0 - 0.1, gy0 - 0.1))):
        arch.masonry_wall(mb, a, b, GH, 0.5, 0.5, M, seed=210, cap=False, quoins=False)
        arch.battlements(mb, a, b, GH + 0.5, 0.5, M, seed=211, merlon=0.75, crenel=0.5, mh=0.95)
    for i in range(14):
        x = gx0 + 0.25 + i * (gx1 - gx0 - 0.5) / 13
        arch.add_box(mb, (x, gy0 - 0.18, GH - 0.25), (0.28, 0.4, 0.5), M['stone'], taper=0.3)
    arch.add_box(mb, ((gx0 + gx1) / 2, (gy0 + gy1) / 2, GH + 1.4), (4.4, 4.0, 2.8), M['stone'])
    arch.pyramid_roof(mb, (gx0 + gx1) / 2 - 2.2, (gy0 + gy1) / 2 - 2.0, (gx0 + gx1) / 2 + 2.2, (gy0 + gy1) / 2 + 2.0,
                      GH + 2.8, 4.2, M, seed=212, mat='slate', snow_cover=0.8)
    props.wall_torch(mb, sc, (gx0 + gs - 2.6, gy0 - 0.62, 2.6), (0, -1), M, seed=220, watts=70)
    props.wall_torch(mb, sc, (gx0 + gs + 2.6, gy0 - 0.62, 2.6), (0, -1), M, seed=221, watts=70)
    props.banner(mb, (gx0 + 1.0, gy0 - 0.65, GH - 0.6), 0.9, 3.4, (0, -1), M, 'cloth_red', seed=1)
    props.banner(mb, (gx1 - 1.0, gy0 - 0.65, GH - 0.6), 0.9, 3.4, (0, -1), M, 'cloth_red', seed=2)
    stage.point(sc, (gx0 + gs, (gy0 + gy1) / 2, 2.4), 60, '#ff9a48', radius=0.2)
    ob = mb.build('gatehouse', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    mb = util.MeshBuilder()
    arch.masonry_wall(mb, (gx1, W + 0.6), (50, W + 0.6), 0, TERR + 1.6, 1.2, M, seed=230, cap=True)
    ob = mb.build('east_wall', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    # beyond the gate: the road climbs away between snowbanks (seen through the arch)
    mb = util.MeshBuilder()
    for k in range(10):
        y = gy1 + 0.5 + k * 2.0
        arch.add_box(mb, (gx0 + gs, y, 0.02 + k * 0.25), (3.6, 2.1, 0.1 + k * 0.5), M['slush'])
    for sgn in (-1, 1):
        arch.add_box(mb, (gx0 + gs + sgn * 3.2, gy1 + 10, 2.0), (2.8, 20, 4.0), M['ground'])
    mb.build('pass_road', C['terrain'])

    # ------------------------------------------------------------------ the inn (centre-left)
    mb = util.MeshBuilder()
    ix0, ix1, iy0, iy1, z0 = -12.0, -4.5, 20.0, 25.0, TERR
    arch.masonry_wall(mb, (ix0, iy0), (ix1, iy0), z0, 3.0, 0.55, M, seed=301, stone='stone_warm', cap=False,
                      openings=[Opening(3.2, 0.0, 1.1, 1.9, 'door', arch=True, frame=0.18), Opening(1.2, 1.0, 0.8, 1.0, 'window', shutters=True),
                                Opening(5.8, 1.0, 0.9, 1.0, 'window')])
    arch.masonry_wall(mb, (ix1, iy0), (ix1, iy1), z0, 3.0, 0.55, M, seed=302, stone='stone_warm', cap=False, openings=[Opening(2.5, 1.0, 0.7, 1.0, 'window', lit=False)])
    arch.masonry_wall(mb, (ix1, iy1), (ix0, iy1), z0, 3.0, 0.55, M, seed=303, stone='stone_warm', cap=False)
    arch.masonry_wall(mb, (ix0, iy1), (ix0, iy0), z0, 3.0, 0.55, M, seed=304, stone='stone_warm', cap=False, openings=[Opening(2.5, 1.0, 0.7, 1.0, 'window')])
    J = 0.35
    arch.timber_frame_wall(mb, (ix0 - J, iy0 - J), (ix1 + J, iy0 - J), z0 + 3.0, 2.7, M, seed=305,
                           windows=[(1.5, 0.9, 0.8, 0.95, True), (4.1, 0.9, 0.8, 0.95, False), (6.7, 0.9, 0.8, 0.95, True)])
    arch.timber_frame_wall(mb, (ix1 + J, iy0 - J), (ix1 + J, iy1 + J), z0 + 3.0, 2.7, M, seed=306, windows=[(2.85, 0.9, 0.7, 0.9, True)])
    arch.timber_frame_wall(mb, (ix1 + J, iy1 + J), (ix0 - J, iy1 + J), z0 + 3.0, 2.7, M, seed=307)
    arch.timber_frame_wall(mb, (ix0 - J, iy1 + J), (ix0 - J, iy0 - J), z0 + 3.0, 2.7, M, seed=308)
    for i in range(13):
        x = ix0 + 0.2 + i * (ix1 - ix0 - 0.4) / 12
        arch.add_box(mb, (x, iy0 - 0.15, z0 + 2.95), (0.14, 0.6, 0.16), M['timber'])
    arch.gable_roof(mb, ix0 - J, iy0 - J, ix1 + J, iy1 + J, z0 + 5.7, 50, M, seed=309, axis='x', over=0.45, mat='shingle', snow_cover=0.95)
    cx, cy = -6.2, 23.6
    arch.add_box(mb, (cx, cy, z0 + 8.1), (1.0, 0.9, 6.2), M['stone'])
    arch.masonry_wall(mb, (cx - 0.55, cy - 0.5), (cx + 0.55, cy - 0.5), z0 + 7.0, 4.2, 0.12, M, seed=310, cap=False, core=False, quoins=False,
                      slen=(0.3, 0.5), course=(0.22, 0.3))
    arch.add_box(mb, (cx, cy, z0 + 11.3), (1.25, 1.15, 0.2), M['stone'])
    arch.add_box(mb, (cx, cy, z0 + 11.45), (0.6, 0.5, 0.15), M['stone_dark'])
    arch.pillow(mb, (cx, cy, z0 + 11.4), (1.2, 1.1, 0.1), M['snow'], r=0.2, seed=311)
    sgx = ix0 + 3.2 + 1.3
    arch.add_box(mb, (sgx, iy0 - 0.7, z0 + 2.75), (0.06, 1.0, 0.06), M['iron'])
    arch.add_box(mb, (sgx, iy0 - 0.95, z0 + 2.3), (0.06, 0.7, 0.55), M['wood'])
    props.hanging_lantern(mb, sc, (ix0 + 3.2 - 1.0, iy0 - 0.45, z0 + 2.35), M, seed=311, watts=22)
    props.barrel(mb, (ix0 + 0.6, iy0 - 0.8, z0), M, seed=312)
    props.barrel(mb, (ix0 + 1.25, iy0 - 0.65, z0), M, seed=313)
    props.crate(mb, (ix1 - 0.8, iy0 - 0.9, z0), M, seed=314, rz=0.2)
    props.crate(mb, (ix1 - 0.75, iy0 - 0.9, z0 + 0.7), M, seed=315, s=0.55, rz=-0.1)
    props.firewood(mb, (ix1 + 1.0, iy0 + 2.5, z0), M, seed=316, w=2.4, h=1.1, rz=math.pi / 2)
    ob = mb.build('inn', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    stage.point(sc, (ix0 + 3.2, iy0 - 1.3, z0 + 0.7), 30, '#ff9a48', radius=0.3)   # warm pool on the snow at the inn door
    for (x, z, w, h, wt) in [(ix0 + 3.2, 1.2, 1.0, 1.8, 40), (ix0 + 1.2, 1.5, 0.8, 1.0, 16), (ix0 + 5.8, 1.5, 0.8, 1.0, 16),
                             (ix0 - J + 1.5, 4.4, 0.8, 1.0, 12), (ix0 - J + 6.7, 4.4, 0.8, 1.0, 12)]:
        stage.area(sc, (x, iy0 - 0.5, z0 + z), (math.radians(90), 0, 0), w, wt, '#ffa050', size_y=h)

    # ------------------------------------------------------------------ cottage with a half-hipped roof (behind, left)
    mb = util.MeshBuilder()
    kx0, kx1, ky0, ky1, kz = -17.5, -12.0, 31.0, 35.0, TERR
    arch.masonry_wall(mb, (kx0, ky0), (kx1, ky0), kz, 2.8, 0.5, M, seed=401, stone='stone_warm', cap=False,
                      openings=[Opening(1.4, 0.0, 0.95, 1.8, 'door'), Opening(3.8, 1.0, 0.8, 0.9, 'window')])
    arch.masonry_wall(mb, (kx1, ky0), (kx1, ky1), kz, 2.8, 0.5, M, seed=402, stone='stone_warm', cap=False, openings=[Opening(2.0, 1.0, 0.7, 0.9, 'window', lit=False, shutters=True)])
    arch.masonry_wall(mb, (kx1, ky1), (kx0, ky1), kz, 2.8, 0.5, M, seed=403, stone='stone_warm', cap=False)
    arch.masonry_wall(mb, (kx0, ky1), (kx0, ky0), kz, 2.8, 0.5, M, seed=404, stone='stone_warm', cap=False)
    arch.hip_roof(mb, kx0, ky0, kx1, ky1, kz + 2.8, 48, M, seed=405, half_hip=0.45, mat='slate', snow_cover=0.8)
    arch.add_box(mb, (kx1 - 1.2, ky1 - 0.9, kz + 5.0), (0.6, 0.6, 2.6), M['stone'])
    ob = mb.build('cottage', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    stage.area(sc, (kx0 + 3.8, ky0 - 0.4, kz + 1.4), (math.radians(90), 0, 0), 0.8, 14, '#ffa050', size_y=0.9)

    # ------------------------------------------------------------------ the Last Guard's tower (centre)
    mb = util.MeshBuilder()
    tx, ty, TH = 3.2, 25.0, 14.0
    ops = [(-math.pi / 2, Opening(0, 0.0, 1.2, 2.0, 'door', arch=True, frame=0.2)),
           (-math.pi / 2, Opening(0, 5.0, 0.6, 1.3, 'window', arch=True, frame=0.16)),
           (-math.pi / 2 - 0.55, Opening(0, 8.2, 0.2, 1.0, 'slit', lit=False, frame=0.1)),
           (-math.pi / 2 + 0.3, Opening(0, 10.4, 0.65, 1.3, 'window', arch=True, frame=0.16)),
           (-math.pi / 2 + 0.9, Opening(0, 3.2, 0.2, 1.0, 'slit', lit=False, frame=0.1))]
    arch.round_masonry(mb, (tx, ty), 3.0, 2.75, TERR, TH, M, seed=501, batter=0.6, openings=ops, course=(0.34, 0.44))
    zc = TERR + TH
    for i in range(28):
        a = 2 * math.pi * i / 28
        arch.add_oriented_box(mb, (tx + math.cos(a) * 2.95, ty + math.sin(a) * 2.95, zc - 0.3), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)), (0.3, 0.5, 0.6), M['stone'])
    arch.round_masonry(mb, (tx, ty), 3.25, 3.25, zc, 1.3, M, seed=502, course=(0.3, 0.36), slen=(0.5, 0.8), sd=0.25)
    arch.cone_roof(mb, (tx, ty), 3.3, zc + 1.3, 6.4, M, seed=503, mat='slate', over=0.45, snow_cover=0.82)
    props.banner(mb, (tx - 1.3, ty - 3.2, zc + 0.9), 0.8, 2.8, (0, -1), M, 'cloth_blue', seed=5)
    props.hanging_lantern(mb, sc, (tx + 1.1, ty - 3.3, TERR + 2.5), M, seed=504, watts=18)
    ob = mb.build('tower', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    stage.area(sc, (tx, ty - 3.5, TERR + 1.0), (math.radians(90), 0, 0), 1.0, 25, '#ff9a48', size_y=1.8)
    stage.point(sc, (tx, ty - 4.3, TERR + 0.7), 22, '#ff9a48', radius=0.3)
    stage.area(sc, (tx, ty - 3.3, TERR + 5.6), (math.radians(90), 0, 0), 0.6, 10, '#ffa050', size_y=1.2)
    stage.area(sc, (tx + 0.85, ty - 3.2, TERR + 11.0), (math.radians(90), 0, 0), 0.6, 10, '#ffa050', size_y=1.2)

    # ------------------------------------------------------------------ chapel (right of centre), gable to the camera
    mb = util.MeshBuilder()
    cx0, cx1, cy0, cy1 = 8.5, 13.1, 28.5, 36.5
    arch.masonry_wall(mb, (cx0, cy0), (cx1, cy0), TERR, 5.0, 0.6, M, seed=601, stone='stone_warm', cap=False, course=(0.32, 0.42),
                      openings=[Opening(2.3, 0.0, 1.2, 2.0, 'door', arch=True, frame=0.2)])
    arch.masonry_wall(mb, (cx1, cy0), (cx1, cy1), TERR, 5.0, 0.6, M, seed=602, stone='stone_warm', cap=False,
                      openings=[Opening(2.0, 1.6, 0.6, 1.6, 'window', arch=True), Opening(5.5, 1.6, 0.6, 1.6, 'window', arch=True)])
    arch.masonry_wall(mb, (cx1, cy1), (cx0, cy1), TERR, 5.0, 0.6, M, seed=603, stone='stone_warm', cap=False)
    arch.masonry_wall(mb, (cx0, cy1), (cx0, cy0), TERR, 5.0, 0.6, M, seed=604, stone='stone_warm', cap=False,
                      openings=[Opening(2.5, 1.6, 0.6, 1.6, 'window', arch=True), Opening(6.0, 1.6, 0.6, 1.6, 'window', arch=True)])
    rzc = arch.gable_roof(mb, cx0, cy0, cx1, cy1, TERR + 5.0, 58, M, seed=605, axis='y', over=0.4, mat='slate', snow_cover=0.8, gable_fill='stone')
    rw = Vector(((cx0 + cx1) / 2, cy0 - 0.15, TERR + 6.6)); seg = 16
    vs = [tuple(rw + Vector((math.cos(2 * math.pi * i / seg) * 0.6, 0, math.sin(2 * math.pi * i / seg) * 0.6))) for i in range(seg)]
    mb.add(vs + [tuple(rw)], [(i, (i + 1) % seg, seg) for i in range(seg)][::-1], M['glass'])
    for i in range(seg):
        a0 = 2 * math.pi * i / seg; a1 = 2 * math.pi * (i + 1) / seg
        vv = [tuple(rw + Vector((math.cos(a) * r, -0.05, math.sin(a) * r))) for a, r in ((a0, 0.6), (a1, 0.6), (a1, 0.85), (a0, 0.85))]
        vv += [tuple(Vector(p) + Vector((0, -0.12, 0))) for p in vv]
        mb.add(vv, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['stone'])
    for k in range(4):   # wheel tracery: 4 thin bars through the centre, rotated in the wall plane (x-z)
        a = math.pi * k / 4
        d = Vector((math.cos(a), 0, math.sin(a))); q = Vector((-math.sin(a), 0, math.cos(a)))
        c0 = rw + Vector((0, -0.04, 0))
        vv = [tuple(c0 + d * sl * 0.6 + q * sw * 0.035 + Vector((0, dy, 0))) for dy in (-0.03, 0.03) for sl, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mb.add(vv, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['iron'])
    arch.add_box(mb, tuple(rw + Vector((0, -0.05, 0))), (0.16, 0.07, 0.16), M['iron'])
    bx, by, bz = (cx0 + cx1) / 2, cy0 + 0.1, rzc - 0.2
    for sgn in (-1, 1):
        arch.add_box(mb, (bx + sgn * 0.55, by, bz + 0.9), (0.3, 0.5, 1.8), M['stone'])
    arch.add_box(mb, (bx, by, bz + 1.9), (1.5, 0.6, 0.25), M['stone'])
    arch.add_box(mb, (bx, by, bz + 2.25), (0.8, 0.5, 0.5), M['stone'], taper=0.6)
    arch._pillow_oriented(mb, (bx, by, bz + 2.03), (1, 0), (0, 1), (1.5, 0.6, 0.1), M['snow'], 606)
    seg = 10
    vs = [(bx + math.cos(2 * math.pi * i / seg) * r, by + math.sin(2 * math.pi * i / seg) * r, z) for r, z in ((0.3, bz + 0.65), (0.12, bz + 1.2)) for i in range(seg)]
    mb.add(vs, [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg - 1, -1, -1))], M['iron'])
    props.hanging_lantern(mb, sc, (cx0 + 2.3 - 1.1, cy0 - 0.4, TERR + 2.4), M, seed=607, watts=16)
    ob = mb.build('chapel', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    stage.area(sc, (rw.x, rw.y - 0.4, rw.z), (math.radians(90), 0, 0), 1.0, 18, '#ffb060')
    stage.area(sc, (cx0 + 2.3, cy0 - 0.4, TERR + 1.0), (math.radians(90), 0, 0), 1.0, 14, '#ff9a48', size_y=1.8)
    stage.point(sc, (cx0 + 2.3, cy0 - 1.2, TERR + 0.7), 16, '#ff9a48', radius=0.3)

    # ------------------------------------------------------------------ graveyard in front of the chapel
    mb = util.MeshBuilder(); rg = util.rng(700)
    gpts = [(7.0, 19.8), (8.4, 20.5), (9.8, 19.9), (11.2, 20.6), (7.6, 22.0), (9.1, 22.4), (10.6, 22.6), (12.0, 21.8), (8.0, 24.2), (10.0, 24.6), (11.6, 24.2)]
    for i, (x, y) in enumerate(gpts):
        props.gravestone(mb, (x + rg.uniform(-.2, .2), y + rg.uniform(-.2, .2), TERR), M, seed=710 + i,
                         kind=(1 if i % 3 == 0 else int(rg.integers(0, 3))), rz=rg.uniform(-.25, .25), lean=rg.uniform(-.06, .06))
    props.fence(mb, (6.2, 18.2, TERR), (12.6, 18.2, TERR), M, seed=720, h=0.9, iron=True)
    ob = mb.build('graveyard', C['props']); util.add_modifier_bevel(ob, 0.01)
    me = nature.bare_tree_mesh('dead_tree', M, H=6.5, seed=730)
    nature.instance(me, 'dead_tree', (12.6, 23.2, TERR), rot_z=0.8, collection=C['vegetation'])
    # low parapet along the far edge of the terrace (beyond it: the drop into the valley)
    mb = util.MeshBuilder()
    arch.masonry_wall(mb, (-40, EDGE_Y - 1.0), (40, EDGE_Y - 1.0), TERR - 0.3, 1.1, 0.6, M, seed=740, cap=True)
    ob = mb.build('edge_parapet', C['architecture']); util.add_modifier_bevel(ob, 0.015)

    # ------------------------------------------------------------------ courtyard props, kept to the lane's back edge
    mb = util.MeshBuilder()
    props.lantern_post(mb, sc, (-13.0, W - 1.0, 0), M, seed=801, watts=30)
    props.lantern_post(mb, sc, (8.5, W - 1.0, 0), M, seed=802, watts=30)
    props.brazier(mb, sc, (2.6, W - 1.4, 0), M, seed=803, watts=110)
    props.lantern_post(mb, sc, (14.2, W - 2.4, 0), M, seed=808, watts=30)
    props.cart(mb, (24.0, 12.0, 0), M, seed=804, rz=0.25)
    props.barrel(mb, (-15.0, W - 0.7, 0), M, seed=805); props.barrel(mb, (-14.3, W - 0.5, 0), M, seed=806)
    props.crate(mb, (10.4, W - 0.8, 0), M, seed=807, s=0.75, rz=0.15)
    ob = mb.build('yard_props', C['props']); util.add_modifier_bevel(ob, 0.01)

    # ------------------------------------------------------------------ rocks
    rk = [nature.rock_mesh(f'rock{i}', M, size=(R.uniform(1.4, 2.6), R.uniform(1.0, 2.0), R.uniform(0.9, 1.8)), seed=900 + i, cuts=11) for i in range(6)]
    def put_rock(i, x, y, z=None, s=1.0):
        if z is None: z = float(terrain_height(np.array([x]), np.array([y]))[0])
        return nature.instance(rk[i % 6], f'rk{i}_{x:.0f}_{y:.0f}', (x, y, z), rot_z=R.uniform(0, 6.28), scale=s, collection=C['terrain'])
    for i, (x, y, s) in enumerate([(-19.5, 16.0, 2.6), (-24.0, 15.5, 3.2), (-21.0, 21.0, 2.4)]):
        put_rock(i, x, y, z=TERR - 0.6 + max(0, abs(x) - 17.5) * 1.2, s=s)
    for i, (x, y, s) in enumerate([(-21.0, -2.6, 0.7), (17.0, -2.2, 0.55), (-11.0, -3.2, 0.4), (22.5, -0.5, 0.8), (-25, 1.0, 0.9),
                                   (0.0, 16.8, 0.35), (-2.0, 17.5, 0.3), (14.6, 24.5, 0.5)]):
        put_rock(i + 3, x, y, z=(0.0 if y < W else TERR) - 0.1, s=s)

    # ------------------------------------------------------------------ conifers
    pv = [nature.pine_mesh(f'pine_v{i}', M, H=h, R=r, seed=1000 + i, whorl_gap=g) for i, (h, r, g) in
          enumerate([(15, 3.2, 0.45), (12, 2.7, 0.42), (10, 2.3, 0.4), (8, 2.0, 0.38), (13, 2.5, 0.45), (6, 1.6, 0.35)])]
    far_coll = bpy.data.collections.new('pine_far_src')
    for i in range(4):
        me = nature.pine_mesh(f'pine_far{i}', M, H=11 + i, R=2.4 + i * 0.2, seed=1100 + i, whorl_gap=0.9, fronds=(4, 6), rag=0.25)
        ob = bpy.data.objects.new(f'pine_far{i}', me); far_coll.objects.link(ob)
    def put_pine(x, y, s=1.0, v=None):
        z = float(terrain_height(np.array([x]), np.array([y]))[0]) if y > W + 0.5 else 0.0
        me = pv[v if v is not None else int(R.integers(0, 6))]
        return nature.instance(me, f'pine_{x:.0f}_{y:.0f}', (x, y, z - 0.3), rot_z=R.uniform(0, 6.28), scale=s * R.uniform(0.9, 1.1),
                               collection=C['vegetation'], tilt=(R.uniform(-.03, .03), R.uniform(-.03, .03)))
    for x, y, s in [(-21.5, 26.5, 1.0), (-24.5, 23.0, 1.1), (-27.5, 26.5, 1.2), (-19.0, 19.5, 0.9), (-23.0, 18.0, 1.0),
                    (-27.0, 17.0, 1.15), (-17.8, 23.0, 0.8), (-19.5, 38.0, 0.9), (-23.0, 33.0, 1.0),
                    (-7.5, 31.0, 1.0), (-2.5, 30.0, 0.8), (-10.0, 39.0, 1.1), (16.0, 30.0, 0.9), (18.0, 25.5, 1.0),
                    (16.5, 38.0, 1.1), (0.5, 38.0, 1.0), (-4.0, 43.0, 1.2), (6.5, 42.0, 1.1), (-30.0, 20.0, 1.3), (22.0, 30.0, 1.0),
                    (25.0, 23.0, 1.2), (21.0, 38.0, 1.1), (-14.0, 44.0, 1.1), (12.0, 45.0, 1.2), (27.0, 41.0, 1.2), (-26.0, 43.0, 1.2),
                    (-33.0, 30.0, 1.3), (31.0, 28.0, 1.3)]:
        put_pine(x, y, s)
    if WIDE: wide_dressing(sc, M, C, R, put_pine, put_rock)
    # forest over the far ridges: geometry-nodes instancing
    from lib import scatter
    scatter.scatter(ridges, far_coll, density=0.0045, seed=7, scale=(0.8, 1.4), min_nz=0.8, noise_scale=0.004, noise_thresh=0.38, name='ridge_forest')
    scatter.scatter(valley, far_coll, density=0.004, seed=8, scale=(0.8, 1.4), min_nz=0.85, noise_scale=0.006, noise_thresh=0.45, name='valley_forest')

    # ------------------------------------------------------------------ light: moon / sun, sky, warm sources
    import bmesh
    LP = LIGHTS[light]
    stage.world_sky(sc, zenith=LP['zenith'], horizon=LP['horizon'], strength=LP['sky'], ground=LP['ground'])
    ms = sc.world.mist_settings; ms.start = 40; ms.depth = 12000; ms.falloff = 'QUADRATIC'
    if LP['key']:
        d = Vector(LP['key_dir']).normalized()
        key = stage.sun(sc, (0, 0, 0), LP['key'], LP['key_col'], angle_deg=LP['key_angle'])
        key.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type in ('POINT', 'AREA'): o.data.energy *= LP['warm']
    for nm in ('glass_warm', 'glass_dim', 'lantern', 'fire'):
        m = bpy.data.materials.get(nm)
        if m:
            for n in m.node_tree.nodes:
                if n.type == 'EMISSION': n.inputs['Strength'].default_value *= LP['warm_emit']
    if LP['moon_disc']:
        mb = util.MeshBuilder()
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=420)
        mb.add_bm(bm, M['moon'])
        mv = Vector((-0.24, 0.96, 0.165)).normalized()
        ob = mb.build('moon_disc', C['far'], location=tuple(Vector((0, -33, 18.2)) + mv * 20000))
        ob.visible_shadow = False
    # unique object ids for the Object Index pass (the converter keeps object silhouettes crisp with them)
    for i, o in enumerate(sorted(bpy.data.objects, key=lambda o: o.name)):
        o.pass_index = i + 1
    return sc, M

LIGHTS = {
    # moonlit night: cool key from behind-left, strong blue sky fill, warm windows and fires
    'night': dict(zenith='#0a1024', horizon='#34486a', ground='#10161f', sky=2.3, key=1.25, key_col='#bccff5',
                  key_dir=(-0.48, 0.42, 0.77), key_angle=1.5, warm=1.0, warm_emit=1.0, moon_disc=True),
    # the moon in the sky: its light comes from where it is drawn (aim_moon), low and from behind; more sky fill
    'night_moon': dict(zenith='#0a1024', horizon='#34486a', ground='#10161f', sky=3.7, key=2.2, key_col='#bccff5',
                  key_dir=(-0.17, 1.0, 0.2), key_angle=1.0, warm=1.1, warm_emit=1.0, moon_disc=True),
    # first light: low warm sun from the left-front, cold blue shadows, windows still lit
    'dawn': dict(zenith='#46679a', horizon='#f2b48a', ground='#2a2a34', sky=1.2, key=4.0, key_col='#ffb27a',
                 key_dir=(-0.80, -0.35, 0.22), key_angle=2.0, warm=0.5, warm_emit=0.6, moon_disc=False),
    # overcast snowfall: no direct key, bright grey sky, everything soft; fog does the depth work
    'blizzard': dict(zenith='#7d8aa0', horizon='#aeb8c8', ground='#5a6270', sky=3.2, key=0.35, key_col='#dfe6f2',
                     key_dir=(-0.3, 0.2, 0.93), key_angle=25.0, warm=0.8, warm_emit=0.8, moon_disc=False),
}

CAMERAS = {
    # primary: level camera (vertical walls stay vertical), lens shift frames the lane at the bottom
    'level44': dict(loc=(0, -33.0, 18.2), target=(0, 100, 18.2), lens=40, shift=(0.0, -0.192)),
    # HD-2D-like: higher and pitched down ~22 degrees, verticals converge, little or no sky
    'pitched': dict(loc=(0, -42.0, 34.0), pitch_for_lane=True, lens=56, shift=(0.0, 0.0)),
    # low and close: the village towers over the lane, lots of sky
    'low': dict(loc=(0, -24.0, 9.0), target=(0, 100, 9.0), lens=34, shift=(0.0, 0.058)),
}

def aim_moon(sc, px, py, F=520 * 40 / 36.0, cam_loc=(0, -33.0, 18.2), horizon=140.0):
    """one source of truth for the moon: its pixel in the (520-wide) stage frame sets both the moon disc and the
    direction of the moonlight, so every shadow points away from the moon you see"""
    d = Vector(((px - 260) / F, 1.0, (horizon - py) / F)).normalized()
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN': o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    m = bpy.data.objects.get('moon_disc')
    if m: m.location = Vector(cam_loc) + d * 20000
    print(f'moon at px ({px:.0f}, {py:.0f}) -> light direction {tuple(round(v, 3) for v in d)}, '
          f'elevation {math.degrees(math.asin(d.z)):.1f} deg')
    return d

def setup_camera(sc, name, W=520, H=480):
    c = CAMERAS[name]
    if c.get('pitch_for_lane'):
        # aim so the lane centre (y 6.8, z 0) lands on screen row 413 of 480 without lens shift
        f = W * c['lens'] / 36.0
        lx, ly, lz = c['loc']; dist = 6.8 - ly
        alpha = math.atan2(lz, dist)
        theta = alpha - math.atan((413 - H / 2) / f * (W / 520))
        target = (0, ly + 100 * math.cos(theta), lz - 100 * math.sin(theta))
        return stage.camera(sc, c['loc'], target, lens=c['lens'], shift=c['shift'])
    return stage.camera(sc, c['loc'], c['target'], lens=c['lens'], shift=c['shift'])

if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--cam', default='level44'); ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--samples', type=int, default=24); ap.add_argument('--out', default='out/preview.png')
    ap.add_argument('--passes', action='store_true'); ap.add_argument('--save', default='')
    ap.add_argument('--light', default='night'); ap.add_argument('--density', type=int, default=1)
    ap.add_argument('--wide', action='store_true'); ap.add_argument('--moon', default='', help='px_x,px_y of the moon in the wide frame')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    t = time.time()
    WIDE = a.wide
    sc, M = build(light=a.light)
    print('build', round(time.time() - t, 1), 's; objects', len(bpy.data.objects), 'polys',
          sum(len(o.data.polygons) for o in bpy.data.objects if o.type == 'MESH' and o.data.users == 1))
    cam = setup_camera(sc, a.cam)
    WPX = 1040 if a.wide else 520
    stage.render_settings(sc, WPX * a.scale * a.density, 480 * a.scale * a.density, samples=a.samples)
    if a.wide:      # same camera, frame doubled: today's pixel 0 lands at 260, horizon and lane rows unchanged
        cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36 * WPX / 520
        cam.data.shift_x = 0.0; cam.data.shift_y = cam.data.shift_y * 520 / WPX
    if a.moon:
        mx, my = (float(v) for v in a.moon.split(','))
        aim_moon(sc, mx - (WPX - 520) / 2, my)
    for nm, p in [('lane front', (0, 0, 0)), ('lane back', (0, 13.6, 0)), ('wall foot', (0, WALL_Y, 0)), ('wall top', (0, WALL_Y, TERR)),
                  ('tower apex', (3.2, 25, 25.3)), ('right edge lane', (17, 6, 0)), ('left edge lane', (-17, 6, 0)), ('gate centre', (17, 13, 1.5))]:
        x, y, z = stage.project(sc, cam, p); k = a.scale * a.density; print(f'{nm:16s} -> 520x480 px ({x / k:6.1f}, {y / k:6.1f})')
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
    if a.passes:
        stage.enable_passes(sc)
        sc.render.filepath = a.out
    else:
        sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')
