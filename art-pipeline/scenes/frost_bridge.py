"""Frostgrave Pass, stage 2 (bg_frost_1, waves 13-24): the frozen gorge bridge.

A long stone bridge crosses a deep gorge at mid-height. Lamp pillars stand on its far balustrade; beyond it the gorge
runs away from the camera between snowy cliff walls, past an older, lower bridge, to a waterfall frozen into ice
columns at its far end. The crypt stands on the rock ledge at the left bridgehead; foes come out of a tunnel in the
right cliff, where the pass road leaves the bridge.

Same stage camera and game contract as bg_frost (scenes/frostgrave.py): lane y 0..13.6 at z 0 = screen rows 460..366.

Layout (metres; camera looks north, +Y):
  bridge deck (the battle lane)                 x -12.5..12.5, y -3.5..13.6, z 0
  far balustrade with five lamp pillars          y 13.6..14.2
  left ledge (crypt) / right ledge + tunnel      |x| > 12.5, z 0; cliffs rise behind them from y 12
  the gorge: floor z ~ -55, walls up to z ~ 20-30, bending a little to the right
  the lower bridge                               y ~ 92, deck z -12
  the frozen waterfall at the gorge's end        y ~ 228
  upland ridges with forest, then the peaks      y 240..2400, then 6.5-15 km
"""
import sys, math, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, mats, arch, nature, props, util
from lib.arch import Opening
from scenes.frostgrave import mountain_height, LIGHTS, setup_camera, aim_moon

LANE = 13.6          # far edge of the deck (the balustrade line)
BX = 12.5            # half length of the bridge span
Y_END = 236.0        # the gorge's far end wall (the waterfall's lip)
PORTAL_X = 17.0      # tunnel centre
PORTAL_Y = 12.3      # tunnel face
BORE_L = 18.0        # length of the tunnel's hall into the rock
WIDE = False         # set by --wide: the 1040-px stage needs rock, ground and pines past both old edges


def xc(y):
    """gorge centre line: bends right, then back left, so the walls overlap in layers as the gorge runs away"""
    return 7.0 * np.sin(np.clip(y - 15, 0, None) / 55.0)


def hw(y):
    return 12.5 + 0.03 * np.clip(y - 15, 0, None)


def rim(X, Y):
    """height of the cliff tops either side of the gorge"""
    n = util.noise2(X * .045, Y * .045, 301, 3)
    side = np.where(X > xc(Y), 4.0, -3.0 * np.exp(-((Y - 15) / 25.0) ** 2))   # right side higher (over the tunnel), near left lower
    back = np.clip((Y - 15) / 220, 0, 1) * 4.0
    notch = 9.0 * np.exp(-((X - xc(Y)) / 12.0) ** 2) * np.clip((Y - 170) / 50, 0, 1)   # the waterfall's notch
    crest = (util.noise2(X * .2, Y * .2, 306, 2) - .5) * 3.0                             # a ragged skyline
    out = 0.0
    if WIDE:      # the cliffs keep climbing toward both frame edges, so the wide view is framed by rock, not by a flat top
        out = np.clip((np.abs(X) - 30.0) / 30.0, 0, 1) ** 1.5 * 12.0 * np.clip((Y + 5.0) / 20.0, 0, 1)
    return 18.0 + 8.0 * n + side + back - notch + crest + out


def gorge_height(X, Y):
    zf = -55.0 + 0.04 * np.clip(Y - 15, 0, None) + (util.noise2(X * .08, Y * .08, 302, 2) - .5) * 1.5
    zt = rim(X, Y)
    n1 = util.noise2(X * .07, Y * .05, 303, 3); n2 = util.noise2(X * .05, Y * .09, 304, 3)
    g = util.noise2(X * .35, Y * .35, 307, 2)                 # gullies and buttresses down the faces
    u = np.abs(X - xc(Y)) - hw(Y) + (n1 - .5) * 7.0 + (g - .5) * 2.2   # outside the floor, across the gorge
    v = Y - (Y_END - 12.0) + (n2 - .5) * 5.0 + (g - .5) * 2.0          # toward the end wall
    d = np.maximum(u, v)
    t = np.clip(d / 18.0, 0, 1)
    # benches: the wall climbs in steps with flat ledges, so snow (and a few pines) can sit on them
    k = 6.0
    f = t * k; i = np.floor(f); r = f - i
    r = np.clip((r - 0.42) / 0.58, 0, 1); r = r * r * (3 - 2 * r)
    s = np.clip((i + r) / k, 0, 1)
    z = zf + (zt - zf) * s
    # the rock masses either side of the bridge: ledges at z 0 in front, cliffs rising behind them
    right = X > 0
    y0 = 12.0
    rise = np.where(right, 3.5, 6.0)
    ty = np.clip((Y - y0) / rise, 0, 1); ty = ty * ty * (3 - 2 * ty)
    e = BX + np.clip((Y - 16) * 0.5, 0, 10)                    # the rock retreats outward as the gorge opens
    tx = np.clip((np.abs(X) - e) / 2.5, 0, 1); tx = tx * tx * (3 - 2 * tx)
    zs = -0.05 + (zt + 1.5 - (-0.05)) * ty
    zs = zs + (util.noise2(X * .3, Y * .3, 305, 3) - .5) * 1.2 * ty
    side = np.where(tx > 0, zs * tx + z * (1 - tx), -1e4)
    z = np.maximum(z, side)
    # the tunnel's bore runs into the rock: lift the cliff surface over it so the passage stays open (owner, 20261202-2240)
    bore = (np.abs(X - PORTAL_X) < 2.4) & (Y > PORTAL_Y + 0.2) & (Y < PORTAL_Y + BORE_L + 1.0)
    z = np.where(bore, np.maximum(z, 5.6), z)
    if WIDE:      # in front of the cliffs (y < 12) the ledges are flat ground right out to the frame edges
        z = np.where((Y < 12.0) & (tx > 0), side, z)
    # under the deck the gorge is deep; in front of the ledges (y < 12) the ground is flat
    return z


def upland_height(X, Y):
    """beyond the gorge's end: rolling upland rising to forested ridges"""
    t = np.clip((Y - 240) / 1800, 0, 1)
    n = util.noise2(X * .003, Y * .005, 311, 4)
    return 22.0 + t * 70.0 + (n - .5) * (10 + 70 * t)


def build(quality='final', light='night'):
    sc = stage.reset()
    M = mats.library()
    M['ice_fall'] = mats.make('ice_fall', [(0.25, '#9cc4d8'), (0.6, '#c4e0ee'), (0.9, '#e2f2fa')], 'ice', scale=1.2, rough=0.12,
                              spec=0.8, emission='#6fc8de', emit_strength=0.35, bump=0.3, bump_scale=3)
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(2)

    # ------------------------------------------------------------------ the deck: slab, flagstones, lying snow
    mb = util.MeshBuilder()
    arch.add_box(mb, (0, 5.05, -0.7), (2 * BX, 17.3, 1.4), M['stone_dark'])
    y = -3.8
    while y < LANE - 0.1:
        dpt = R.uniform(0.6, 0.9); x = -BX + R.uniform(0, 0.6)
        while x < BX - 0.05:
            w = min(R.uniform(0.8, 1.4), BX - x)
            arch.add_box(mb, (x + w / 2, y + dpt / 2, 0.02 + R.uniform(-0.015, 0.015)), (w - 0.06, dpt - 0.06, 0.1), M['cobble'])
            x += w
        y += dpt
    ob = mb.build('deck', C['architecture']); util.add_modifier_bevel(ob, 0.02)

    def track_c(X):
        # the trodden path: along the deck, then up to the tunnel mouth on the right
        k = np.clip((X - 9.0) / 8.0, 0, 1)
        return 6.6 + (util.noise2(X * 0.05, 3.0, 23, 2) - .5) * 1.2 + k * k * (PORTAL_Y - 1.0 - 6.6)

    def track(X, Y):
        edge = (util.noise2(X * 0.16, Y * 0.3, 25, 3) - .5) * 2.0
        wdt = 4.0 + edge - np.clip((X - 9.0) / 8.0, 0, 1) * 1.6
        return np.exp(-((Y - track_c(X)) / wdt) ** 4)

    def snow_h(X, Y):
        n = util.noise2(X * 0.18, Y * 0.45, 21, 4)
        tr = track(X, Y)
        cov = n - tr * 0.45 + 0.5 + np.clip((Y - (LANE - 2.5)) / 2.0, 0, 1) * 0.6 + np.clip((-Y - 0.5) / 3, 0, 1) * 0.6
        t = np.clip((cov - 0.30) / 0.1, 0, 1); t = t * t * (3 - 2 * t)
        drift = np.clip((Y - (LANE - 1.8)) / 1.8, 0, 1) ** 2 * 0.1   # low against the parapet, so its moon shadow starts at its foot (owner, 20261202-2240) + np.clip((-Y - 1.0) / 4, 0, 1) * 1.0
        # the ledges are rock under snow: a little lumpier than the paved deck
        ledge = np.clip((np.abs(X) - BX) / 1.5, 0, 1) * (util.noise2(X * 0.4, Y * 0.4, 27, 3) - .5) * 0.35
        return 0.12 + t * (0.06 + drift - tr * 0.03) + ledge + util.noise2(X * 1.3, Y * 1.3, 22, 2) * 0.03
    xw = 70 if WIDE else 34
    xs = np.arange(-xw, xw + 0.01, 0.2); ys = np.arange(-6, LANE + 0.2, 0.2)
    util.grid_mesh('deck_snow', xs, ys, snow_h, M['snow_road'], C['terrain'], mat2=M['trampled'],
                   mat_fn=lambda X, Y: (track(X, Y) + (util.noise2(X * .25, Y * .5, 24, 2) - .5) * 0.35) > 0.5)

    # ------------------------------------------------------------------ the gorge, its rims, the upland and the peaks
    xs = np.concatenate([np.arange(-110, -40, 1.0), np.arange(-40, 40, 0.35), np.arange(40, 110.01, 1.0)])
    ys = np.concatenate([np.arange(9.0, 60, 0.35), np.arange(60, 250.01, 0.8)])
    M['cliff'] = mats.make('cliff', [(0.15, '#343a48'), (0.4, '#4b5464'), (0.62, '#5a6374'), (0.85, '#444c5b')], 'rock',
                           scale=0.11, detail=8, rough=0.92, bump=0.5, bump_scale=1.2, snow=(0.72, 0.06, 0.25))
    gorge, _ = util.grid_mesh('gorge', xs, ys, gorge_height, M['cliff'], C['terrain'])
    # open the tunnel mouth: drop the cliff sheet's faces that cross the bore below the vault (they sit behind the portal wall)
    import bmesh as _bm
    bmg = _bm.new(); bmg.from_mesh(gorge.data)
    cut = [f for f in bmg.faces if abs(f.calc_center_median().x - PORTAL_X) < 2.0
           and PORTAL_Y - 0.6 < f.calc_center_median().y < PORTAL_Y + 1.6 and max(v.co.z for v in f.verts) < 6.0]
    _bm.ops.delete(bmg, geom=cut, context='FACES'); bmg.to_mesh(gorge.data); bmg.free()
    if WIDE:      # the ground in front of the cliffs out to the frame edges (its own mesh, so no forest is scattered on it)
        util.grid_mesh('ledge_front', xs, np.arange(-8.0, 9.36, 0.35), gorge_height, M['cliff'], C['terrain'])
    xs2 = np.arange(-2500, 2500.01, 10); ys2 = np.arange(240, 2400.01, 10)
    upland, _ = util.grid_mesh('upland', xs2, ys2, upland_height, M['rock'], C['far'])
    xs3 = np.arange(-9000, 9000.01, 28); ys3 = np.arange(6500, 15000.01, 28)
    util.grid_mesh('mountains', xs3, ys3, mountain_height, M['mountain'], C['far'])

    # ------------------------------------------------------------------ far balustrade, lamp pillars, bridgeheads
    mb = util.MeshBuilder()
    yb = LANE + 0.3
    arch.add_box(mb, (0, yb, 0.18), (2 * BX, 0.62, 0.36), M['stone'])
    arch.add_box(mb, (0, yb, 0.39), (2 * BX, 0.7, 0.07), M['stone'])
    x = -BX + 0.3
    while x < BX - 0.2:
        arch.add_box(mb, (x, yb, 0.43 + 0.29), (0.15, 0.15, 0.58), M['stone'], taper=0.25)
        x += 0.34
    arch.add_box(mb, (0, yb + 0.05, 0.72), (2 * BX, 0.22, 0.66), M['stone_dark'])   # solid core behind the balusters: a continuous shadow (owner, 20261202-2240)
    arch.add_box(mb, (0, yb, 1.06), (2 * BX, 0.5, 0.14), M['stone'])
    arch.pillow(mb, (0, yb, 1.13), (2 * BX, 0.5, 0.1), M['snow'], r=0.2, seed=401)
    lamps = [-11.0, -5.5, 0.0, 5.5, 11.0]
    for i, lx in enumerate(lamps):
        arch.add_box(mb, (lx, yb, 1.2), (0.8, 0.8, 2.4), M['stone'])
        arch.add_box(mb, (lx, yb, 0.25), (0.95, 0.95, 0.5), M['stone'])
        arch.add_box(mb, (lx, yb, 2.47), (1.0, 1.0, 0.14), M['stone'])
        arch.pillow(mb, (lx, yb, 2.55), (0.95, 0.95, 0.09), M['snow'], r=0.18, seed=410 + i)
        # the lantern: an iron cage with a glowing core and a little pyramid hood
        arch.add_box(mb, (lx, yb, 2.62), (0.5, 0.5, 0.08), M['iron'])
        for sx in (-1, 1):
            for sy in (-1, 1):
                arch.add_box(mb, (lx + sx * 0.2, yb + sy * 0.2, 2.95), (0.05, 0.05, 0.6), M['iron'])
        arch.add_box(mb, (lx, yb, 2.95), (0.3, 0.3, 0.5), M['lantern'])
        arch.add_box(mb, (lx, yb, 3.27), (0.58, 0.58, 0.06), M['iron'])
        arch.add_box(mb, (lx, yb, 3.42), (0.36, 0.36, 0.26), M['iron'], taper=0.85)
        arch.pillow(mb, (lx, yb, 3.32), (0.5, 0.5, 0.06), M['snow'], r=0.12, seed=420 + i)
        stage.point(sc, (lx, yb - 0.35, 2.95), 45, '#ffb060', radius=0.12)
    # bridgeheads: heavy piers where the span meets the rock, each with a hooded stone guardian
    for sgn in (-1, 1):
        cx = sgn * (BX + 1.1)
        arch.masonry_wall(mb, (cx - 1.2, LANE - 0.9), (cx + 1.2, LANE - 0.9), 0, 1.9, 2.4, M, seed=430 + sgn, cap=True,
                          course=(0.32, 0.42), slen=(0.5, 0.9))
        arch.add_box(mb, (cx, LANE + 0.3, 2.05), (2.0, 2.0, 0.3), M['stone'])
        arch.pillow(mb, (cx, LANE + 0.3, 2.2), (1.95, 1.95, 0.1), M['snow'], r=0.22, seed=440 + sgn)
        # guardian: a cloaked figure leaning on a sword, simple stacked forms
        g = Vector((cx, LANE + 0.3, 2.2))
        arch.add_box(mb, tuple(g + Vector((0, 0, 1.0))), (0.9, 0.7, 2.0), M['stone'], taper=0.45)
        arch.add_box(mb, tuple(g + Vector((0, 0, 2.2))), (0.5, 0.5, 0.55), M['stone'], taper=0.3)
        arch.add_box(mb, tuple(g + Vector((0, -0.42, 0.9))), (0.12, 0.08, 1.8), M['stone_dark'])
        arch.add_box(mb, tuple(g + Vector((0, -0.42, 1.75))), (0.45, 0.1, 0.1), M['stone_dark'])
        arch.pillow(mb, tuple(g + Vector((0, 0, 2.47))), (0.45, 0.45, 0.07), M['snow'], r=0.12, seed=450 + sgn)
        arch.pillow(mb, tuple(g + Vector((0, 0, 1.98))), (0.6, 0.5, 0.06), M['snow'], r=0.12, seed=452 + sgn)
    ob = mb.build('balustrade', C['architecture']); util.add_modifier_bevel(ob, 0.015)

    # ------------------------------------------------------------------ the tunnel in the right cliff
    mb = util.MeshBuilder()
    tx0, tx1 = PORTAL_X - 4.2, PORTAL_X + 4.6
    op = Opening(PORTAL_X - tx0, 0.0, 3.4, 3.1, 'passage', arch=True, frame=0.36)
    arch.masonry_wall(mb, (tx0, PORTAL_Y), (tx1, PORTAL_Y), 0, 7.0, 1.4, M, seed=501, openings=[op], cap=False,
                      course=(0.36, 0.48), slen=(0.6, 1.2))
    # the bore: side walls, vault and a slushy floor running into the rock; a fire deep inside
    for sgn in (-1, 1):
        arch.add_box(mb, (PORTAL_X + sgn * 1.85, PORTAL_Y + BORE_L / 2, 2.2), (0.3, BORE_L, 4.4), M['stone_dark'])
    segs = 10
    for i in range(segs):
        a0 = math.pi * i / segs; a1 = math.pi * (i + 1) / segs; r = 1.75
        xa, za = PORTAL_X - math.cos(a0) * r, 3.1 + math.sin(a0) * r
        xb, zb = PORTAL_X - math.cos(a1) * r, 3.1 + math.sin(a1) * r
        mb.add([(xa, PORTAL_Y + 0.6, za), (xb, PORTAL_Y + 0.6, zb), (xb, PORTAL_Y + BORE_L, zb), (xa, PORTAL_Y + BORE_L, za)], [(0, 1, 2, 3)], M['stone_dark'])
    arch.add_box(mb, (PORTAL_X, PORTAL_Y + BORE_L / 2, 0.03), (3.6, BORE_L, 0.06), M['slush'])
    arch.add_box(mb, (PORTAL_X, PORTAL_Y + BORE_L + 0.1, 2.5), (4.0, 0.3, 5.0), M['stone_dark'])
    # icicles hanging from the arch and the cornice
    for i in range(16):
        xx = tx0 + 0.3 + i * (tx1 - tx0 - 0.6) / 15 + R.uniform(-.1, .1)
        L = R.uniform(0.25, 0.8)
        arch.add_box(mb, (xx, PORTAL_Y - 0.72, 7.0 - L / 2), (0.08, 0.08, L), M['ice'], taper=0.92)
    for i in range(9):
        a = math.pi * (0.12 + 0.76 * i / 8)
        xx = PORTAL_X - math.cos(a) * 2.05; zz = 3.1 + math.sin(a) * 2.05
        L = R.uniform(0.2, 0.55)
        arch.add_box(mb, (xx, PORTAL_Y - 0.74, zz - L / 2 - 0.05), (0.07, 0.07, L), M['ice'], taper=0.92)
    arch.pillow(mb, ((tx0 + tx1) / 2, PORTAL_Y, 7.05), (tx1 - tx0, 1.4, 0.12), M['snow'], r=0.25, seed=505)
    props.wall_torch(mb, sc, (PORTAL_X - 2.7, PORTAL_Y - 0.72, 2.5), (0, -1), M, seed=510, watts=70)
    props.wall_torch(mb, sc, (PORTAL_X + 2.7, PORTAL_Y - 0.72, 2.5), (0, -1), M, seed=511, watts=70)
    props.banner(mb, (PORTAL_X, PORTAL_Y - 0.75, 6.6), 1.0, 1.7, (0, -1), M, 'cloth_red', seed=3)
    stage.point(sc, (PORTAL_X, PORTAL_Y + 3.0, 2.0), 90, '#ff9a48', radius=0.25)
    stage.point(sc, (PORTAL_X, PORTAL_Y + 8.0, 2.0), 50, '#ff8a3a', radius=0.25)
    for k, yy in enumerate((6.5, 11.5, 16.0)):      # torches down the hall, alternating sides, so it reads as a passage
        side = -1 if k % 2 == 0 else 1
        props.wall_torch(mb, sc, (PORTAL_X + side * 1.68, PORTAL_Y + yy, 2.4), (-side, 0), M, seed=520 + k, watts=35)
    ob = mb.build('tunnel', C['architecture']); util.add_modifier_bevel(ob, 0.015)
    # a few crates and barrels by the tunnel mouth (the foes' supplies), kept off the lane
    mb = util.MeshBuilder()
    props.barrel(mb, (PORTAL_X + 3.3, PORTAL_Y - 1.3, 0.1), M, seed=520); props.barrel(mb, (PORTAL_X + 3.9, PORTAL_Y - 0.9, 0.1), M, seed=521)
    props.crate(mb, (PORTAL_X - 3.4, PORTAL_Y - 1.2, 0.1), M, seed=522, s=0.8, rz=0.2)
    ob = mb.build('tunnel_props', C['props']); util.add_modifier_bevel(ob, 0.01)

    # ------------------------------------------------------------------ the old bridge: one great arch, far down the gorge
    from mathutils import Matrix
    mb = util.MeshBuilder()
    yl = 120.0; c = float(xc(np.array(yl))); h = float(hw(np.array(yl)))
    xa, xb = c - h - 2.0, c + h + 2.0
    zs, rise, zd, tk, dp = -27.0, 15.5, -9.0, 1.4, 2.8
    span = xb - xa; cxm = (xa + xb) / 2
    r = (span * span / 4 + rise * rise) / (2 * rise); zc = zs + rise - r
    th0 = math.asin(min(1.0, (span / 2) / r))
    nv = 45
    for i in range(nv):
        an = -th0 + 2 * th0 * (i + 0.5) / nv
        p = Vector((cxm + (r + tk / 2) * math.sin(an), yl, zc + (r + tk / 2) * math.cos(an)))
        bm = util.bevel_box_bm((2 * th0 * r / nv - 0.08, dp + 0.2, tk), 0.04)
        mb.add_bm(bm, M['stone'], Matrix.Translation(p) @ Matrix.Rotation(an, 4, 'Y'))
    poly = [(-span / 2 - 3, zs - 3), (-span / 2 - 3, zd), (span / 2 + 3, zd), (span / 2 + 3, zs - 3)]
    for k in range(25):
        an = th0 - 2 * th0 * k / 24
        poly.append(((r + tk) * math.sin(an), zc + (r + tk) * math.cos(an) - cxm * 0 - 0.05))
    arch.add_vprism(mb, (cxm, yl, 0), (1, 0), (0, 1), poly, dp, M['stone_dark'])
    arch.add_box(mb, (cxm, yl, zd + 0.25), (span + 6, dp + 0.4, 0.5), M['stone'])
    for sgn in (-1, 1):
        arch.add_box(mb, (cxm, yl + sgn * (dp / 2), zd + 0.95), (span + 4, 0.4, 0.9), M['stone'])
        arch.pillow(mb, (cxm, yl + sgn * (dp / 2), zd + 1.4), (span + 4, 0.45, 0.1), M['snow'], r=0.2, seed=605 + sgn)
    # the bridge leads somewhere: at each end a small gatehouse stands against the gorge wall, an arched door facing
    # us at deck level and a lamp inside (owner, review 20261202-2240: the bridge must connect, with a doorway at both ends)
    gw, gd, gh = 5.5, 6.0, 9.0
    for sgn in (-1, 1):
        # the right one stands on the deck's end, out in front of the cliff bend, so it is seen (owner, 20261202-2253)
        gx = cxm + sgn * (span / 2 + 3 + gw / 2 - 0.6) if sgn < 0 else cxm + span / 2 - 1.0
        arch.add_box(mb, (gx, yl + 2.5, zs - 8 + (zd + gh - (zs - 8)) / 2), (gw, 3.0, zd + gh - (zs - 8)), M['stone_dark'])     # the block, behind a hall
        arch.add_box(mb, (gx, yl - 0.5, zs - 8 + (zd + 0.5 - (zs - 8)) / 2), (gw, 3.0, zd + 0.5 - (zs - 8)), M['stone_dark'])  # its footing
        for sx in (-1, 1):
            arch.add_box(mb, (gx + sx * (gw / 2 - 0.3), yl - 0.5, zd + gh / 2), (0.6, 3.0, gh), M['stone_dark'])     # hall side walls
        arch.add_box(mb, (gx, yl - 0.5, zd + gh - 0.3), (gw, 3.0, 0.6), M['stone_dark'])                            # hall ceiling
        door = Opening(gw / 2, 0.0, 2.2, 3.0, 'passage', arch=True, frame=0.3)
        arch.masonry_wall(mb, (gx - gw / 2, yl - gd / 2 + 1.0), (gx + gw / 2, yl - gd / 2 + 1.0), zd + 0.5, gh - 0.5, 0.8, M,
                          seed=620 + sgn, openings=[door], cap=True, course=(0.36, 0.48), slen=(0.6, 1.1))
        arch.pillow(mb, (gx, yl + 1.0, zd + gh), (gw + 0.2, gd + 0.2, 0.14), M['snow'], r=0.3, seed=630 + sgn)
        stage.point(sc, (gx, yl - 0.3, zd + 2.2), 400, '#ffa050', radius=0.3)
    arch.pillow(mb, (cxm, yl, zd + 0.5), (span + 4, dp - 0.4, 0.12), M['snow'], r=0.3, seed=604)
    for f in (0.32, 0.68):
        props.lantern_post(mb, sc, (xa + span * f, yl - dp / 2 + 0.5, zd + 0.5), M, seed=610 + int(f * 10), watts=90)
    ob = mb.build('old_bridge', C['far']); util.add_modifier_bevel(ob, 0.02)

    # ------------------------------------------------------------------ the frozen waterfall at the gorge's end
    import bmesh
    mb = util.MeshBuilder(); rg = util.rng(700)
    yw = Y_END - 7.5; cw = float(xc(np.array(yw)))
    ztop = float(rim(np.array([cw]), np.array([Y_END]))[0]) + 1.0; zbot = -50.0
    for i in range(30):
        x = cw + rg.uniform(-9.5, 9.5); yy = yw + rg.uniform(-1.5, 1.8)
        r0 = rg.uniform(0.8, 2.3) * (1.0 - abs(x - cw) / 14)
        top = ztop - rg.uniform(0, 6) * (abs(x - cw) / 9.5) ** 2
        bot = zbot + rg.uniform(0, 10) * (abs(x - cw) / 9.5)
        nseg, ring = 16, 10
        vs = []; fs = []
        for k in range(nseg + 1):
            z = top + (bot - top) * k / nseg
            r = r0 * (0.75 + 0.5 * rg.random()) * (1.0 + 0.35 * (k / nseg) ** 3)
            for j in range(ring):
                a = 2 * math.pi * j / ring
                vs.append((x + math.cos(a) * r, yy + math.sin(a) * r * 0.8, z))
        for k in range(nseg):
            for j in range(ring):
                a0 = k * ring + j; a1 = k * ring + (j + 1) % ring
                fs.append((a0, a1, a1 + ring, a0 + ring))
        mb.add(vs, fs, M['ice_fall'], smooth=True)
    # icicle fringe along the lip, and the frozen pool with ice mounds at the foot
    for i in range(30):
        x = cw + rg.uniform(-11, 11); L = rg.uniform(1.0, 4.5)
        arch.add_box(mb, (x, yw - 1.8 + rg.uniform(-.5, .5), ztop - 0.5 - L / 2), (0.35, 0.35, L), M['ice_fall'], taper=0.95)
    bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, segments=24, radius=1.0)
    mb.add_bm(bm, M['ice'], util.mat_trs((cw, yw - 9, zbot + 0.3), (0, 0, 0), (17, 9, 1)))
    for i in range(7):
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        mb.add_bm(bm, M['ice_fall'], util.mat_trs((cw + rg.uniform(-8, 8), yw - rg.uniform(1, 5), zbot + 0.5),
                                                  (0, 0, 0), (rg.uniform(1.5, 3), rg.uniform(1.2, 2), rg.uniform(1.5, 4))), smooth=True)
    ob = mb.build('frozen_fall', C['far'])
    stage.point(sc, (cw, yw - 14, -38), 2500, '#7fd0e8', radius=3.0)        # cold glow off the ice into the mist
    nature.instance  # (keeps linters quiet)

    # ------------------------------------------------------------------ rocks: break up the heightfield at the ledges
    rk = [nature.rock_mesh(f'rock{i}', M, size=(R.uniform(1.4, 2.6), R.uniform(1.0, 2.0), R.uniform(0.9, 1.8)), seed=900 + i, cuts=11) for i in range(6)]
    def zg(x, y):
        return float(gorge_height(np.array([x]), np.array([y]))[0])
    for i, (x, y, s) in enumerate([(-15.0, 12.8, 1.5), (-19.0, 13.5, 2.4), (-24.5, 12.6, 2.8), (-30.0, 13.0, 3.0),
                                   (12.9, 11.6, 1.3), (22.6, 11.8, 2.2), (27.0, 12.4, 2.8), (-33.0, 4.0, 1.6),
                                   (31.5, 5.0, 1.4), (-14.2, -2.8, 0.6), (14.5, -2.4, 0.5)]):
        z = 0.0 if y < 12 else max(0.0, zg(x, y) * 0.5)
        nature.instance(rk[i % 6], f'rk{i}', (x, y, z - 0.3), rot_z=R.uniform(0, 6.28), scale=s, collection=C['terrain'])

    # relief: big rocks set into the gorge walls and the near cliff faces, so the faces break up into buttresses and
    # boulders that catch the light, instead of reading as flat sheets
    rr = util.rng(950)
    big = []
    for i in range(8):       # crags: tall, faceted, slab-like (vertical columns of rock, not round boulders)
        bm = nature.rock_bm((rr.uniform(0.9, 1.4), rr.uniform(0.45, 0.7), rr.uniform(2.2, 3.4)), seed=960 + i, cuts=16, subdiv=2, rough=0.28)
        me = bpy.data.meshes.new(f'crag{i}'); bm.to_mesh(me); bm.free(); me.materials.append(M['cliff']); big.append(me)
    def wall_x(y, side, z):
        ts = np.arange(-2.0, 40.0, 0.4)
        xx = float(xc(np.array(y))) + side * (float(hw(np.array(y))) + ts)
        zz = gorge_height(xx, np.full_like(xx, y))
        k = int(np.argmax(zz >= z)) if np.any(zz >= z) else len(ts) - 1
        return float(xx[k])
    n = 0
    for i in range(140):
        side = 1 if rr.random() < 0.5 else -1
        y = float(rr.uniform(18, 222))
        zf = -55.0 + 0.04 * (y - 15); zt = float(rim(np.array([xc(np.array(y)) + side * 22]), np.array([y]))[0])
        z = float(rr.uniform(zf + 4, zt - 2))
        x = wall_x(y, side, z) - side * rr.uniform(0.0, 0.6)
        o = nature.instance(big[i % 8], f'crag_{n}', (x, y, z - 2.0), rot_z=math.pi / 2 + rr.uniform(-.35, .35), scale=1.0,
                            collection=C['terrain'], tilt=(rr.uniform(-.12, .12), rr.uniform(-.12, .12))); n += 1
        sc_ = rr.uniform(2.0, 4.0); o.scale = (sc_ * rr.uniform(0.8, 1.3), sc_ * rr.uniform(0.7, 1.0), sc_ * rr.uniform(0.9, 1.6))
    for i in range(40):
        side = 1 if i % 2 else -1
        x = side * rr.uniform(13.5, 34.0); y = rr.uniform(12.6, 15.5)
        z = rr.uniform(1.5, max(2.0, float(gorge_height(np.array([x]), np.array([y + 2.0]))[0]) - 1.5))
        if 11.5 < x < 23.0 and z < 9.0: continue        # keep the tunnel portal clear
        o = nature.instance(big[i % 8], f'crag_{n}', (x, y, z - 1.5), rot_z=rr.uniform(-.4, .4), scale=1.0,
                            collection=C['terrain'], tilt=(rr.uniform(-.1, .1), rr.uniform(-.1, .1))); n += 1
        sc_ = rr.uniform(1.3, 2.6); o.scale = (sc_ * rr.uniform(0.8, 1.4), sc_ * rr.uniform(0.6, 1.0), sc_ * rr.uniform(1.0, 1.8))

    # ------------------------------------------------------------------ pines: on the cliff shoulders and the rims
    pv = [nature.pine_mesh(f'pine_v{i}', M, H=hh, R=rr, seed=1000 + i, whorl_gap=g) for i, (hh, rr, g) in
          enumerate([(15, 3.2, 0.45), (12, 2.7, 0.42), (10, 2.3, 0.4), (8, 2.0, 0.38), (13, 2.5, 0.45), (6, 1.6, 0.35)])]
    far_coll = bpy.data.collections.new('pine_far_src')
    for i in range(4):
        me = nature.pine_mesh(f'pine_far{i}', M, H=11 + i, R=2.4 + i * 0.2, seed=1100 + i, whorl_gap=0.9, fronds=(4, 6), rag=0.25)
        o = bpy.data.objects.new(f'pine_far{i}', me); far_coll.objects.link(o)
    def put_pine(x, y, s=1.0):
        z = zg(x, y)
        nature.instance(pv[int(R.integers(0, 6))], f'pine_{x:.0f}_{y:.0f}', (x, y, z - 0.4), rot_z=R.uniform(0, 6.28),
                        scale=s * R.uniform(0.9, 1.1), collection=C['vegetation'], tilt=(R.uniform(-.03, .03), R.uniform(-.03, .03)))
    # (no pines on the near-left shoulder: their moon shadows fell across the lane as dirty blobs)
    for x, y, s in [(-27.0, 30.0, 1.0), (-36.0, 27.0, 1.25),
                    (-23.0, 33.0, 1.0), (-31.0, 36.0, 1.1), (-38.0, 28.0, 1.3), (-26.0, 45.0, 1.1), (-35.0, 50.0, 1.2),
                    (22.0, 20.5, 0.9), (26.0, 18.0, 1.05), (30.5, 21.5, 1.2), (24.0, 28.0, 1.0), (34.0, 26.0, 1.2),
                    (28.5, 36.0, 1.1), (37.0, 40.0, 1.25), (31.0, 52.0, 1.2), (24.5, 60.0, 1.0)]:
        put_pine(x, y, s)
    if WIDE:      # pines and crags on the outer shoulders that only the wide view shows
        rw = util.rng(1200)
        for i in range(36):
            side = 1 if i % 2 else -1
            x = side * rw.uniform(38.0, 75.0); y = rw.uniform(16.0, 60.0)
            put_pine(x, y, rw.uniform(1.0, 1.4))
        for i in range(30):
            side = 1 if i % 2 else -1
            x = side * rw.uniform(34.0, 72.0); y = rw.uniform(12.6, 16.0)
            z = rw.uniform(1.5, max(2.0, float(gorge_height(np.array([x]), np.array([y + 2.0]))[0]) - 1.5))
            o = nature.instance(big[i % 8], f'crag_w{i}', (x, y, z - 1.5), rot_z=rw.uniform(-.4, .4), scale=1.0,
                                collection=C['terrain'], tilt=(rw.uniform(-.1, .1), rw.uniform(-.1, .1)))
            sc_ = rw.uniform(1.6, 3.0); o.scale = (sc_ * rw.uniform(0.8, 1.4), sc_ * rw.uniform(0.6, 1.0), sc_ * rw.uniform(1.0, 1.8))
    from lib import scatter
    scatter.scatter(gorge, far_coll, density=0.012, seed=7, scale=(0.45, 0.85), min_nz=0.82, noise_scale=0.03, noise_thresh=0.4,
                    name='gorge_forest', zmin=-30)
    scatter.scatter(upland, far_coll, density=0.0045, seed=8, scale=(0.8, 1.4), min_nz=0.8, noise_scale=0.004, noise_thresh=0.38,
                    name='upland_forest')

    # ------------------------------------------------------------------ light: moon, sky, warm sources (as bg_frost)
    LP = LIGHTS[light]
    stage.world_sky(sc, zenith=LP['zenith'], horizon=LP['horizon'], strength=LP['sky'], ground=LP['ground'])
    ms = sc.world.mist_settings; ms.start = 40; ms.depth = 12000; ms.falloff = 'QUADRATIC'
    if LP['key']:
        d = Vector(LP['key_dir']).normalized()
        key = stage.sun(sc, (0, 0, 0), LP['key'], LP['key_col'], angle_deg=LP['key_angle'])
        key.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type in ('POINT', 'AREA'): o.data.energy *= LP['warm']
    if LP['moon_disc']:
        mb = util.MeshBuilder()
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=3, radius=420)
        mb.add_bm(bm, M['moon'])
        mv = Vector((-0.24, 0.96, 0.165)).normalized()
        o = mb.build('moon_disc', C['far'], location=tuple(Vector((0, -33, 18.2)) + mv * 20000))
        o.visible_shadow = False
    for i, o in enumerate(sorted(bpy.data.objects, key=lambda o: o.name)):
        o.pass_index = i + 1
    return sc, M


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--cam', default='level44'); ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--samples', type=int, default=24); ap.add_argument('--out', default='out/bridge_preview.png')
    ap.add_argument('--passes', action='store_true'); ap.add_argument('--save', default='')
    ap.add_argument('--light', default='night')
    ap.add_argument('--wide', action='store_true'); ap.add_argument('--moon', default='', help='px_x,px_y of the moon in the (wide) frame')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    t = time.time()
    WIDE = a.wide
    sc, M = build(light=a.light)
    print('build', round(time.time() - t, 1), 's; objects', len(bpy.data.objects))
    cam = setup_camera(sc, a.cam)
    WPX = 1040 if a.wide else 520
    stage.render_settings(sc, WPX * a.scale, 480 * a.scale, samples=a.samples)
    if a.wide:      # as frostgrave.py: same camera, frame doubled, today's pixel 0 at 260, rows unchanged
        cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36 * WPX / 520
        cam.data.shift_x = 0.0; cam.data.shift_y = cam.data.shift_y * 520 / WPX
    if a.moon:
        mx, my = (float(v) for v in a.moon.split(','))
        aim_moon(sc, mx - (WPX - 520) / 2, my)
    for nm, p in [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('portal', (PORTAL_X, PORTAL_Y, 0)),
                  ('portal top', (PORTAL_X, PORTAL_Y, 4.9)), ('lamp 0', (0, LANE + 0.3, 3.0)), ('old bridge', (float(xc(np.array(120.0))), 120, -9)),
                  ('fall top', (float(xc(np.array(Y_END - 7.5))), Y_END - 7.5, 26)), ('fall foot', (float(xc(np.array(Y_END - 7.5))), Y_END - 7.5, -50))]:
        x, y, z = stage.project(sc, cam, p); k = a.scale; print(f'{nm:14s} -> 520x480 px ({x / k:6.1f}, {y / k:6.1f})')
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    if a.passes:
        stage.enable_passes(sc); sc.render.filepath = a.out
    else:
        sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')
