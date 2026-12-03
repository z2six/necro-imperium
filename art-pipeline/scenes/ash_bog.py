"""Ashen Hamlet, stage 2 (bg_ash_1, waves 13-24): Mother Mire's bog.

A causeway of packed earth and sunken planks (the lane) crosses the bog. Behind it black water lies in pools between
reed beds and tussocks; dead willows lean over it, their bare twigs trailing. A plank boardwalk leaves the causeway,
bends through the reeds (the Glimpse: a child behind a hut shutter / something in the reeds at the bend) and runs out
to Mother Mire's stilt hut, its windows lit green-gold, a lantern on its porch, bundles of herbs and bones hanging
under the eaves. Beyond, the bog runs to a line of dark alder woods and low hills under a sickly moon.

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

WZ = -0.6                    # the water level
HX, HY = 12.0, 30.0          # the stilt hut


def bog(X, Y):
    """tussocks and reed islands just above the water, pools just below it"""
    n = util.noise2(X * .06, Y * .06, 1101, 4)
    m = util.noise2(X * .2, Y * .2, 1102, 2)
    return WZ + (n - 0.52) * 1.6 + (m - .5) * 0.3


def board_path(t):
    """the boardwalk: from the causeway at x -4 it bends left round the reeds, then right out to the hut"""
    x = -4.0 + 6.0 * math.sin(t * math.pi * 1.2) * (1 - t) + (HX - 2.5 + 4.0) * t ** 1.5
    y = LANE + 0.5 + (HY - 3.5 - LANE - 0.5) * t
    return x, y


def build(quality='final', light=None, wide=False):
    light = light or 'bog_night'
    sc = stage.reset()
    M = library_ash()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(21)
    xw = 75 if wide else 36

    # ------------------------------------------------------------------ the causeway (lane): earth, sunken planks, puddles
    def cause_h(X, Y):
        edge = np.clip((Y - (LANE + 0.6)) / 2.0, 0, 1)
        n = util.noise2(X * 0.3, Y * 0.3, 1103, 3)
        return (1 - edge) * (0.0 + (n - .5) * 0.06) + edge * bog(X, Y)
    xs = np.arange(-xw, xw + 0.01, 0.2); ys = np.arange(-7, LANE + 3.0, 0.2)
    util.grid_mesh('causeway', xs, ys, cause_h, M['mud'], C['terrain'], mat2=M['grass_dry'],
                   mat_fn=lambda X, Y: (util.noise2(X * .2, Y * .35, 1104, 3) > 0.62) | (Y > LANE + 0.3))
    mb = util.MeshBuilder(); rp = util.rng(1105)
    for i in range(140 if wide else 70):                          # old planks sunk in the mud, across the track
        x = rp.uniform(-xw, xw); y = rp.uniform(2.0, 11.0)
        if rp.random() < 0.5: continue
        arch.add_box(mb, (x, y, 0.0), (0.35, rp.uniform(1.5, 3.0), 0.06), M['wood_grey'], rz=rp.uniform(-.2, .2))
    mb.build('planks', C['props'])

    # ------------------------------------------------------------------ the bog and its water, the far woods and hills
    xs = np.concatenate([np.arange(-200, -60, 1.0), np.arange(-60, 60, 0.4), np.arange(60, 200.01, 1.0)])
    ys = np.concatenate([np.arange(LANE + 1.0, 80, 0.4), np.arange(80, 300.01, 1.2)])
    marsh, _ = util.grid_mesh('bog', xs, ys, bog, M['moss'], C['terrain'])
    bpy.ops.mesh.primitive_plane_add(size=1.0, location=(0, 300, WZ)); wo = bpy.context.active_object
    wo.scale = (3000, 600, 1); wo.name = 'water'; wo.data.materials.append(M['water'])
    for c in wo.users_collection: c.objects.unlink(wo)
    C['terrain'].objects.link(wo)
    xs2 = np.arange(-3000, 3000.01, 12); ys2 = np.arange(290, 6000.01, 14)
    far, _ = util.grid_mesh('far', xs2, ys2, lambda X, Y: farmland(X, Y, 290.0, WZ + 0.5) * 0.6, M['moss'], C['far'])

    # ------------------------------------------------------------------ reeds: dense beds along the causeway and round the pools
    mb = util.MeshBuilder(); rr = util.rng(1106)
    nreed = 22000 if wide else 12000
    for i in range(nreed):
        x = rr.uniform(-xw, xw); y = LANE + 1.0 + rr.exponential(9.0)
        if y > 70: continue
        z = float(bog(np.array([x]), np.array([y]))[0])
        if z < WZ - 0.25 and rr.random() < 0.85: continue           # few in open water
        if util.noise2(np.array([x * .15]), np.array([y * .15]), 1107, 2)[0] < 0.42: continue
        L = rr.uniform(0.9, 2.0)
        arch.add_box(mb, (x, y, max(z, WZ) + L / 2 - 0.1), (0.08, 0.08, L), M['wheat'] if rr.random() < 0.3 else M['grass_dry'],
                     rz=rr.uniform(0, 3), taper=0.85)
        if rr.random() < 0.12:
            arch.add_box(mb, (x, y, max(z, WZ) + L - 0.05), (0.1, 0.1, 0.3), M['timber'])     # a bulrush head
    mb.build('reeds', C['vegetation'])

    # ------------------------------------------------------------------ the boardwalk out to the hut, on posts
    mb = util.MeshBuilder()
    N = 40
    for i in range(N):
        t0, t1 = i / N, (i + 1) / N
        xa, ya = board_path(t0); xb, yb = board_path(t1)
        c = ((xa + xb) / 2, (ya + yb) / 2); ang = math.atan2(yb - ya, xb - xa)
        L = math.hypot(xb - xa, yb - ya)
        sag = -0.15 * math.sin(math.pi * t0 * 3) ** 2
        arch.add_box(mb, (c[0], c[1], 0.15 + sag), (L + 0.05, 1.3, 0.08), M['wood_grey'], rz=ang)
        if i % 3 == 0:
            for sgn in (-1, 1):
                px_ = c[0] - math.sin(ang) * 0.6 * sgn; py_ = c[1] + math.cos(ang) * 0.6 * sgn
                arch.add_box(mb, (px_, py_, -0.2), (0.14, 0.14, 1.1), M['wood_grey'], taper=0.1)
    # a rope rail on one side along the bend, and a marker pole with a rag where it turns
    bx_, by_ = board_path(0.33)
    arch.add_box(mb, (bx_ - 0.8, by_, 0.9), (0.1, 0.1, 1.8), M['wood_grey'])
    arch.add_box(mb, (bx_ - 0.7, by_, 1.65), (0.3, 0.02, 0.4), M['cloth_red'])
    mb.build('boardwalk', C['architecture'])

    # ------------------------------------------------------------------ Mother Mire's stilt hut
    mb = util.MeshBuilder()
    w, d, h, zf = 7.5, 5.5, 3.4, 1.8
    x0, x1, y0, y1 = HX - w / 2, HX + w / 2, HY - d / 2, HY + d / 2
    for sx in (-1, 1):
        for sy in (-1, 0, 1):
            arch.add_box(mb, (HX + sx * (w / 2 - 0.3), HY + sy * (d / 2 - 0.3), (zf + WZ - 1.0) / 2), (0.25, 0.25, zf - WZ + 1.0),
                         M['wood_grey'], taper=0.05)
    arch.add_box(mb, (HX, HY - 0.6, zf - 0.1), (w + 0.6, d + 2.2, 0.2), M['wood_grey'])          # the floor and porch
    ops = [Opening(1.4, 0.0, 1.0, 2.0, 'door', arch=False, frame=0.16), Opening(4.2, 0.9, 0.8, 0.8, 'window', frame=0.14)]
    arch.timber_frame_wall(mb, (x0, y0), (x1, y0), zf, h, M, seed=1110, windows=[(4.2, 0.9, 0.8, 0.8, True), (1.4, 0.0, 1.0, 2.0, True)], braces=False)
    for (p0, p1) in [((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        arch.timber_frame_wall(mb, p0, p1, zf, h, M, seed=1111, windows=[(2.5, 0.9, 0.7, 0.7, True)] if p0[0] == x0 else [], braces=False)
    arch.gable_roof(mb, x0, y0 - 1.0, x1, y1, zf + h, 52, M, seed=1112, axis='x', over=0.7, mat='thatch', snow_cover=0.0)
    arch.add_box(mb, (x1 - 1.0, HY + 1.2, zf + h + 3.0), (0.6, 0.6, 2.0), M['stone_dark'])           # a crooked chimney
    for i in range(9):                                       # bundles of herbs and bones hanging under the eave
        xx = x0 + 0.4 + i * (w - 0.8) / 8
        L = R.uniform(0.3, 0.7)
        arch.add_box(mb, (xx, y0 - 1.2, zf + h - 0.1 - L / 2), (0.14, 0.14, L), M['bone'] if i % 3 == 0 else M['leaf_dead'], taper=0.5)
    props.hanging_lantern(mb, sc, (x0 + 0.4, y0 - 1.3, zf + 2.2), M, seed=1113, watts=30)
    # her cauldron on the porch, a little green fire under it
    arch.round_masonry(mb, (x1 - 1.0, y0 - 1.0), 0.45, 0.5, zf, 0.6, M, seed=1114, course=(0.2, 0.25))
    mb.build('hut', C['architecture'])
    stage.point(sc, (x1 - 1.0, y0 - 1.4, zf + 0.5), 40, '#7ae070', radius=0.3)
    stage.area(sc, (HX, y0 + 0.4, zf + 1.3), (math.radians(90), 0, 0), 4.0, 30, '#e0c060', size_y=1.0)

    # ------------------------------------------------------------------ dead willows
    wv = [nature.bare_tree_mesh(f'willow{i}', M, H=h_, seed=1120 + i, depth=5, branches=(2, 4), spread=0.9, gnarl=0.4)
          for i, h_ in enumerate((8, 10, 7, 12))]
    trees = [(-12.0, 22.0, 1.2), (-20.0, 30.0, 1.4), (5.0, 26.0, 1.0), (24.0, 30.0, 1.3), (-30.0, 18.0, 1.1), (32.0, 20.0, 1.2),
             (-6.0, 55.0, 1.3), (30.0, 55.0, 1.4), (-40.0, 60.0, 1.5)]
    if wide: trees += [(-50.0, 20.0, 1.3), (-62.0, 28.0, 1.5), (48.0, 22.0, 1.3), (62.0, 30.0, 1.5)]
    for i, (x, y, s) in enumerate(trees):
        nature.instance(wv[i % 4], f'willow_{i}', (x, y, float(bog(np.array([x]), np.array([y]))[0]) - 0.2), rot_z=R.uniform(0, 6.28),
                        scale=s * 1.4, collection=C['vegetation'], tilt=(R.uniform(-.12, .12), R.uniform(-.12, .12)))
    far_coll = bpy.data.collections.new('alder_src')
    for i in range(3):
        o = bpy.data.objects.new(f'alder{i}', nature.pine_mesh(f'alder{i}', M, H=9 + 2 * i, R=2.6, seed=1130 + i, whorl_gap=0.9, fronds=(4, 6), rag=0.3))
        far_coll.objects.link(o)
    from lib import scatter
    scatter.scatter(far, far_coll, density=0.008, seed=12, scale=(0.8, 1.4), min_nz=0.8, noise_scale=0.004, noise_thresh=0.35, name='far_woods')

    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('hut', (HX, HY, 3.0)), ('bend', board_path(0.33) + (0.2,))],
        'out/ash_bog_preview.png')
