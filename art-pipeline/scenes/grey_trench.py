"""Greywall, stage 2 (bg_eclipse_1, waves 13-24): the sappers' yard at the wall's foot.

Revised after review 20261203-0558-greywall-layouts-rev1 (owner: not another straight road; the floor was empty; the
stair led to an empty door frame; the wall and tower too uniform):
- The lane runs through a round, paved sappers' yard dug into the ground in the middle of the view, the Dawn church's
  sun inlaid in its paving; trenches lead off left and right on duckboards. The lane rows are unchanged (y 0..13.6),
  but the yard reads as a place, not as a road.
- Its back half is a revetted bay crowded with the sappers' work: a windlass over the spoil shaft, pit props, spoil
  carts, barrels and crates, a tool rack, gabions, sandbags, a bell post, braziers; ladders lean on the bank.
- A stone stair climbs the bank to a breach the sappers have cut through the wall's outer skin: through it you see
  inside the double wall, a lit passage between the two skins with a stair climbing to the wall-walk (the Glimpse).
- Over it all the wall's foot rises sheer, buttressed, with cracks, patched and stained courses, and the round tower
  to the left treated the same.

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

BANK_Y = LANE + 0.8          # the trenches' back wall (revetment face), left and right of the yard
BANK_H = 2.4
YC, YR = 6.0, 12.0           # the round yard: centre y and radius (centre x 0)
WY = 34.0                    # the city wall's outer face
WH = 22.0
SKIN = 2.0                   # each skin of the double wall
GAP = 3.2                    # the passage between the skins
MX = 4.0                     # the breach


def bank_line(X):
    """y of the bank's foot: the straight trench sides, bowed back round the yard"""
    X = np.asarray(X, float)
    r2 = YR ** 2 - X ** 2
    return np.where(r2 > (BANK_Y - YC) ** 2, YC + np.sqrt(np.clip(r2, 0, None)), BANK_Y)


def ground(X, Y):
    fy = bank_line(X)
    bank = np.clip((Y - fy) / 0.4, 0, 1) * BANK_H
    berm = np.clip((Y - fy - 0.4) / 16.0, 0, 1) * 1.6
    n = (util.noise2(X * .15, Y * .15, 1501, 3) - .5) * 0.4 * np.clip((Y - fy) / 2, 0, 1)
    return bank + berm + n + util.noise2(X * 1.1, Y * 1.1, 1502, 2) * 0.04


def crack(mb, M, x, z, L, rg, y=WY, w=0.14, branch=True):
    """a crack running down a wall face (y = const, facing -y): a jagged dark line, sometimes forking"""
    pts = [(x, z)]; a = -math.pi / 2 + rg.uniform(-0.5, 0.5)
    for k in range(int(L / 0.7)):
        a += rg.uniform(-0.6, 0.6); a = min(-0.5, max(-2.6, a))
        px, pz = pts[-1]; pts.append((px + math.cos(a) * 0.7, pz + math.sin(a) * 0.7))
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        ln = math.hypot(x1 - x0, z1 - z0); ang = math.atan2(z1 - z0, x1 - x0)
        mb.add_bm(util.bevel_box_bm((ln + 0.08, 0.06, w * rg.uniform(0.7, 1.3)), 0.005), M['charred'],
                  util.mat_trs(((x0 + x1) / 2, y - 0.03, (z0 + z1) / 2), (0, -ang, 0), (1, 1, 1)))
    if branch and len(pts) > 4:
        i = rg.integers(1, len(pts) - 2)
        crack(mb, M, pts[i][0], pts[i][1], L * 0.4, rg, y, w * 0.7, branch=False)


def patch(mb, M, x, z, w, h, mat, seed, y=WY):
    """a patch of re-laid masonry in another stone, standing a little proud of the face"""
    arch.masonry_wall(mb, (x - w / 2, y - 0.1), (x + w / 2, y - 0.1), z, h, 0.2, M, seed=seed, cap=False, snow=False,
                      course=(0.5, 0.7), slen=(0.7, 1.3), stone=mat)


def stain(mb, M, x, z_top, L, w, rg, y=WY):
    """a dark rain streak running down from a crenel"""
    pts = [(x - w / 2, z_top), (x + w / 2, z_top), (x + w * 0.3 + rg.uniform(-.2, .2), z_top - L), (x - w * 0.3, z_top - L * rg.uniform(0.7, 1.0))]
    arch.add_vprism(mb, (0, y - 0.03, 0), (1, 0), (0, -1), pts, 0.02, M['stain'])


def build(quality='final', light=None, wide=False):
    light = light or 'eclipse'
    sc = stage.reset()
    M = library_ash()
    M['stone_patch'] = mats.make('stone_patch', [(0.2, '#5a5c62'), (0.5, '#73767c'), (0.8, '#66686e')], 'stone', scale=1.4, rough=0.9)
    M['stain'] = mats.make('stain', [(0.3, '#4a4a50'), (0.7, '#54545a')], 'stone_dark', scale=2.0, rough=0.95)
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(51)
    xw = 80 if wide else 40

    # ------------------------------------------------------------------ the ground: trenches, the round yard, its paving
    def floor_mat(X, Y):
        r = np.hypot(X, Y - YC)
        inside = (r < YR - 0.35)
        ring = inside & (((r % 2.4) < 0.28) | (r < 2.6))
        sun = (r < 2.2) & ((np.cos(np.arctan2(Y - YC, X) * 12) > 0.3) | (r < 1.3))
        return np.where(sun, 3, np.where(ring, 2, np.where(inside, 1, 0)))
    xs = np.arange(-xw - 20, xw + 20.01, 0.2); ys = np.arange(-7, WY + 1, 0.2)
    util.grid_mesh('trench', xs, ys, ground, M['mud'], C['terrain'], mats=[M['cobble'], M['stone_dark'], M['stone_warm']], mat_idx_fn=floor_mat)

    mb = util.MeshBuilder(); rr = util.rng(1503)
    # the kerb round the yard (front half sunk flush, back half where the bank stands)
    for k in range(96):
        a = 2 * math.pi * k / 96
        x, y = math.cos(a) * YR, YC + math.sin(a) * YR
        arch.add_oriented_box(mb, (x, y, 0.06), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)), (0.82, 0.45, 0.14), M['stone'])
    # the revetment: planks held by posts, along the straight trench sides and round the yard's back half
    pts = []
    x = -xw - 20
    while x < -8.0: pts.append((x, BANK_Y)); x += 2.0
    for k in range(13):
        a = math.radians(180 - 45 - k * 7.5); pts.append((math.cos(a) * (YR + 0.15), YC + math.sin(a) * (YR + 0.15)))
    x = 8.6
    while x < xw + 20: pts.append((x, BANK_Y)); x += 2.0
    for (x0_, y0_), (x1_, y1_) in zip(pts[:-1], pts[1:]):
        if abs((x0_ + x1_) / 2 - MX) < 1.2 and y0_ > BANK_Y: continue          # the stair's cut
        L = math.hypot(x1_ - x0_, y1_ - y0_); u = ((x1_ - x0_) / L, (y1_ - y0_) / L); n = (u[1], -u[0])
        arch.add_box(mb, (x0_, y0_ - 0.05, BANK_H / 2), (0.22, 0.22, BANK_H + 0.4), M['timber'])
        for k in range(7):
            arch.add_oriented_box(mb, ((x0_ + x1_) / 2 + n[0] * 0.07, (y0_ + y1_) / 2 + n[1] * 0.07, 0.17 + k * 0.33), u, n,
                                  (L + 0.05, 0.08, 0.3), M['wood_grey'])
    # duckboards along the trenches left and right of the yard
    for k in range(int((2 * xw + 40) / 1.6)):
        xx = -xw - 20 + k * 1.6 + rr.uniform(-.1, .1)
        if abs(xx) < YR + 0.5 or rr.random() < 0.2: continue
        arch.add_box(mb, (xx, 8.0 + rr.uniform(-.3, .3), 0.05), (1.5, 1.0, 0.07), M['wood_grey'], rz=rr.uniform(-.05, .05))
    # ladders leaning on the bank
    for lx in (-26.0, 21.0, -48.0, 52.0):
        for sgn in (-1, 1):
            arch.add_box(mb, (lx + sgn * 0.3, BANK_Y - 0.6, 1.4), (0.08, 0.08, 3.2), M['wood'])
        for k in range(8):
            arch.add_box(mb, (lx, BANK_Y - 0.6, 0.3 + k * 0.38), (0.65, 0.06, 0.06), M['wood'])
    mb.build('revetment', C['architecture'])

    # ------------------------------------------------------------------ the double wall: outer skin, passage, inner skin
    mb = util.MeshBuilder()
    gz = float(ground(np.array([MX]), np.array([WY - 0.5]))[0])          # the ground at the breach
    bw, bh = 2.6, 3.6
    for (a, b) in [(-200.0, -40.0), (-40.0, 0.0), (0.0, 40.0), (40.0, 200.0)]:
        ops = [Opening(MX - a, gz, bw, bh, 'passage', arch=True, frame=0.0)] if a <= MX < b else []
        arch.masonry_wall(mb, (a, WY + SKIN / 2), (b, WY + SKIN / 2), 0, WH, SKIN, M, seed=1520 + int(a), openings=ops, cap=False,
                          snow=False, course=(0.9, 1.2), slen=(1.4, 2.6))
    yi = WY + SKIN + GAP + SKIN / 2
    arch.masonry_wall(mb, (-200.0, yi), (200.0, yi), 0, WH + 2.0, SKIN, M, seed=1527, cap=False, snow=False, course=(0.8, 1.1), slen=(1.2, 2.2))
    arch.add_box(mb, (0, WY + SKIN + GAP / 2, WH - 0.4), (400.0, GAP + 0.2, 0.8), M['stone_dark'])     # the wall-walk over the passage
    arch.add_box(mb, (0, WY + SKIN + GAP / 2, gz - 0.2), (400.0, GAP + 0.2, 0.4), M['rock'])          # the passage floor (rubble core)
    # inside the passage: a stone stair climbing along the inner skin toward the wall-walk, a torch, timber shoring
    arch.stair(mb, (MX - 1.0, WY + SKIN + GAP - 0.9, gz), (1, 0), 1.6, 18, 0.32, 0.42, M, seed=1528, cheek=False, snow=False)
    props.wall_torch(mb, sc, (MX - 0.4, WY + SKIN + GAP - 0.1, gz + 2.4), (0, -1), M, seed=1529, watts=150)
    for sgn in (-1, 1):                                       # the sappers' shoring in the breach: posts and a cap beam
        arch.add_box(mb, (MX + sgn * (bw / 2 - 0.15), WY + 0.3, gz + 1.6), (0.25, 0.25, 3.2), M['timber'])
    arch.add_box(mb, (MX, WY + 0.3, gz + 3.3), (bw + 0.1, 0.3, 0.25), M['timber'])
    rb = util.rng(1532)
    for k in range(9):                                        # rubble spilled out of the breach
        arch.add_box(mb, (MX + rb.uniform(-1.8, 1.8), WY - rb.uniform(0.2, 1.4), gz + 0.15), (rb.uniform(0.3, 0.8), rb.uniform(0.3, 0.6), rb.uniform(0.2, 0.4)),
                     M['stone'], rz=rb.uniform(0, 3))
    stage.point(sc, (MX, WY + SKIN + GAP / 2, gz + 2.0), 380, '#ffa050', radius=0.3)
    # the stepped buttresses on the outer face
    for bx_ in range(-180, 181, 22):
        if abs(bx_ - MX) < 8 or abs(bx_ - (-52.0)) < 12: continue
        for k, (dp, hz) in enumerate(((4.0, 0.35), (3.0, 0.6), (2.0, 0.8))):
            z0_ = WH * ([0.0, 0.35, 0.6][k]); z1_ = WH * hz
            arch.add_box(mb, (bx_, WY - dp / 2 + 0.05, (z0_ + z1_) / 2), (3.6, dp, z1_ - z0_), M['stone'])
            arch.add_box(mb, (bx_, WY - dp / 2 - 0.1, z1_ + 0.15), (3.8, dp * 0.7, 0.3), M['stone'], taper=0.3)
    # the round tower, further left, with corbels and merlons
    TXW = -52.0; zt_ = WH + 4.0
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
    arch.battlements(mb, (-200.0, WY + 3.0), (200.0, WY + 3.0), WH, 6.0, M, seed=1535, merlon=1.6, crenel=1.1, mh=1.8)
    for bx_ in (-60.0, -12.0, 30.0, 70.0):
        props.brazier(mb, sc, (bx_, WY - 3.4, WH + 1.9), M, seed=int(bx_) + 1536, watts=1500)
        arch.add_box(mb, (bx_, WY - 3.4, WH + 0.95), (1.2, 1.2, 1.9), M['stone'])
    mb.build('wall_foot', C['far'])

    # ------------------------------------------------------------------ breaking up the wall: cracks, patches, stains
    mb = util.MeshBuilder(); rc = util.rng(1570)
    for k, (x, z, L) in enumerate([(-30.0, 18.0, 9.0), (-17.0, 12.0, 6.0), (13.0, 20.0, 11.0), (24.0, 9.0, 5.0), (41.0, 16.0, 8.0),
                                   (MX + 1.0, gz + bh + 1.2, 4.0), (MX - 2.2, gz + bh + 0.8, 3.0), (-70.0, 14.0, 7.0), (63.0, 19.0, 9.0),
                                   (-88.0, 8.0, 6.0), (86.0, 12.0, 6.0)]):
        crack(mb, M, x, z, L, rc, y=WY - 0.01)
    for k, (x, z, w, h, mat) in enumerate([(-22.0, 3.0, 6.0, 4.5, 'stone_patch'), (18.0, 13.0, 5.0, 3.5, 'stone_dark'), (34.0, 1.0, 7.0, 3.0, 'stone_patch'),
                                           (-6.0, 15.0, 4.0, 3.0, 'stone_patch'), (58.0, 6.0, 5.0, 5.0, 'stone_dark'), (-78.0, 10.0, 6.0, 4.0, 'stone_patch')]):
        patch(mb, M, x, z, w, h, mat, seed=1571 + k)
    for x in np.arange(-150.0, 150.0, 2.7):
        if rc.random() < 0.18:
            stain(mb, M, x + rc.uniform(-.3, .3), WH - 0.1, rc.uniform(2.0, 6.0), rc.uniform(0.6, 1.4), rc, y=WY - 0.02)
    # the tower: cracks and a patch on the side we see
    for k, (a_deg, z, L) in enumerate([(-80.0, 16.0, 7.0), (-60.0, 8.0, 5.0), (-110.0, 22.0, 6.0)]):
        a = math.radians(a_deg); px, py = -52.0 + math.cos(a) * 8.05, WY - 1.0 + math.sin(a) * 8.05
        zz = z; ang = -math.pi / 2
        for j in range(int(L / 0.7)):
            ang += rc.uniform(-0.6, 0.6); ang = min(-0.6, max(-2.5, ang))
            dz = math.sin(ang) * 0.7; da = math.cos(ang) * 0.7 / 8.05
            a2 = a + da; qx, qy = -52.0 + math.cos(a2) * 8.05, WY - 1.0 + math.sin(a2) * 8.05
            arch.add_oriented_box(mb, ((px + qx) / 2, (py + qy) / 2, zz + dz / 2), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)),
                                  (0.15, 0.08, abs(dz) + 0.15), M['charred'])
            px, py, zz, a = qx, qy, zz + dz, a2
    for k in range(5):
        a = math.radians(-125 + k * 9)
        arch.add_oriented_box(mb, (-52.0 + math.cos(a) * 8.1, WY - 1.0 + math.sin(a) * 8.1, 4.5), (-math.sin(a), math.cos(a)), (math.cos(a), math.sin(a)),
                              (1.5, 0.15, 3.0), M['stone_patch'])
    mb.build('wall_wear', C['far'])

    # ------------------------------------------------------------------ the bay behind the yard: the sappers at work
    mb = util.MeshBuilder()
    bz = BANK_H
    # the stair cut up the bank from the yard to the berm, then a plank path up to the breach
    sy = float(bank_line(np.array([MX]))[0])
    arch.stair(mb, (MX, sy - 1.2, 0.0), (0, 1), 1.8, 8, BANK_H / 8 + 0.02, 0.3, M, seed=1562, snow=False)
    for k in range(12):
        t = k / 11.0
        y_ = sy + 1.3 + t * (WY - 1.6 - sy - 1.3)
        arch.add_box(mb, (MX, y_, float(ground(np.array([MX]), np.array([y_]))[0]) + 0.05), (1.6, (WY - sy - 2.9) / 11 + 0.05, 0.08), M['wood_grey'])
    # left of the stair: the windlass over the spoil shaft, the spoil heap, pit props stacked
    wx, wy = -5.0, 15.6
    for sgn in (-1, 1):
        arch.add_box(mb, (wx + sgn * 1.1, wy, 1.0), (0.2, 0.2, 2.0), M['wood'])
    arch.add_box(mb, (wx, wy, 1.9), (2.6, 0.22, 0.22), M['wood'])
    for k in range(4):
        a = k * math.pi / 2
        arch.add_box(mb, (wx + 1.45, wy + math.cos(a) * 0.4, 1.9 + math.sin(a) * 0.4), (0.06, 0.06, 0.8), M['wood'], rz=0)
    arch.add_box(mb, (wx, wy, 0.12), (1.8, 1.8, 0.24), M['timber'])                       # the shaft's collar
    arch.add_box(mb, (wx, wy, 0.26), (1.2, 1.2, 0.04), M['glass_dark'])
    arch.add_box(mb, (wx, wy, 1.0), (0.04, 0.04, 1.8), M['iron'])                         # the rope
    arch.add_box(mb, (wx, wy, 0.55), (0.5, 0.5, 0.5), M['wood'])                          # a bucket coming up
    for k in range(6):
        arch.add_box(mb, (-8.6 + (k % 3) * 0.32, 16.4, 0.2 + (k // 3) * 0.32), (0.3, 3.2, 0.3), M['timber'], rz=0.15)
    # right of the stair: barrels, powder kegs, crates, a tool rack with picks and shovels, a bell post
    for (x, y) in [(7.2, 15.2), (7.9, 15.8), (8.5, 15.0)]:
        props.barrel(mb, (x, y, 0.0), M, seed=int(x * 10), snow=False)
    props.crate(mb, (6.4, 16.4, 0.0), M, seed=1580, s=0.8, rz=0.2, snow=False)
    props.crate(mb, (6.4, 16.4, 0.8), M, seed=1581, s=0.6, rz=0.5, snow=False)
    arch.add_box(mb, (9.8, 13.2, 1.0), (0.12, 0.12, 2.0), M['wood']); arch.add_box(mb, (11.2, 12.4, 1.0), (0.12, 0.12, 2.0), M['wood'])
    arch.add_box(mb, (10.5, 12.8, 1.7), (1.7, 0.1, 0.1), M['wood'], rz=-0.52)
    for k in range(5):
        tx = 9.9 + k * 0.28; ty = 13.15 - k * 0.16
        arch.add_box(mb, (tx, ty - 0.1, 1.0), (0.05, 0.05, 1.5), M['wood'], rz=-0.52)
        arch.add_box(mb, (tx, ty - 0.1, 0.25), (0.25 if k % 2 else 0.4, 0.05, 0.08 if k % 2 else 0.3), M['iron'], rz=-0.52)
    arch.add_box(mb, (-10.4, 12.0, 1.4), (0.18, 0.18, 2.8), M['wood'])                    # the alarm bell on its post
    arch.add_box(mb, (-10.0, 12.0, 2.75), (0.9, 0.12, 0.12), M['wood'])
    arch.add_box(mb, (-9.7, 12.0, 2.4), (0.4, 0.4, 0.5), M['iron'], taper=0.4)
    # a spoil cart and a wheelbarrow at the yard's edge, gabions and sandbags along the bank top
    props.cart(mb, (-14.0, 15.6, BANK_H), M, seed=1590, rz=0.1)
    for (x, y) in [(-19.0, BANK_Y + 1.6), (-20.4, BANK_Y + 1.7), (15.0, BANK_Y + 1.7), (16.4, BANK_Y + 1.6), (29.0, BANK_Y + 1.8), (-34.0, BANK_Y + 1.7)]:
        z = float(ground(np.array([x]), np.array([y]))[0])
        bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.6, radius2=0.6, depth=1.2)
        mb.add_bm(bm, M['wood_grey'], util.mat_trs((x, y, z + 0.6), (0, 0, 0), (1, 1, 1)))
    for k in range(14):
        x = 22.0 + (k % 7) * 0.75 + (0.37 if k >= 7 else 0); z = float(ground(np.array([x]), np.array([BANK_Y + 0.7]))[0])
        arch.pillow(mb, (x, BANK_Y + 0.7, z + 0.17 + (0.3 if k >= 7 else 0)), (0.72, 0.45, 0.32), M['plaster_burnt'], 0.12, seed=1600 + k)
    # the front strip, edges only: a gabion, a crate and a dropped shovel, a sledge of stone
    for (x, y) in [(-34.0, -2.0), (36.0, -2.4)]:
        bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=10, radius1=0.6, radius2=0.6, depth=1.2)
        mb.add_bm(bm, M['wood_grey'], util.mat_trs((x, y, 0.6), (0, 0, 0), (1, 1, 1)))
    props.crate(mb, (-24.0, -2.2, 0.0), M, seed=1595, s=0.7, rz=0.4, snow=False)
    arch.add_box(mb, (16.0, -2.0, 0.05), (1.5, 0.08, 0.06), M['wood'], rz=0.5); arch.add_box(mb, (16.7, -1.6, 0.05), (0.35, 0.28, 0.04), M['iron'], rz=0.5)
    arch.add_box(mb, (-52.0, 11.0, 0.3), (2.2, 1.2, 0.2), M['wood']); arch.add_box(mb, (-52.0, 11.0, 0.65), (1.6, 0.9, 0.5), M['stone'])
    # braziers on the yard's rim and torches
    for (bx_, by_) in [(-12.5, 11.8), (12.8, 11.4)]:
        props.brazier(mb, sc, (bx_, by_, 0.0), M, seed=int(bx_) + 1560, watts=200)
    props.wall_torch(mb, sc, (MX - 2.2, sy - 0.1, 1.9), (0, -1), M, seed=1561, watts=60)
    mzz = float(ground(np.array([MX]), np.array([WY - 1.0]))[0])
    for k, tx_ in enumerate((-50.0, -20.0, MX - 2.6, MX + 2.6, 26.0, 56.0)):   # the sappers' work torches along the foot
        props.wall_torch(mb, sc, (tx_, WY - 0.3, mzz + 2.2), (0, -1), M, seed=1563 + k, watts=120)
    mb.build('yard_props', C['props'])

    # ------------------------------------------------------------------ the berm at the wall's foot: the sappers' camp
    # (owner: the area between the trench and the wall was empty): tents round a cook fire, mantlets on wheels, a
    # treadwheel crane lifting stone by the breach, stacked blocks and timber, a covered wagon
    mb = util.MeshBuilder(); rq = util.rng(1610)
    def gz_(x, y): return float(ground(np.array([x]), np.array([y]))[0])
    for (x, y, L, col) in [(-38.0, 27.0, 4.5, 'cloth_white'), (-30.0, 29.5, 3.8, 'wood_grey'), (33.0, 28.0, 4.2, 'cloth_white'), (62.0, 26.0, 4.0, 'wood_grey')]:
        z = gz_(x, y)
        arch.add_vprism(mb, (x, y, z), (0, 1), (1, 0), [(-1.6, 0), (1.6, 0), (0, 2.3)], L, M[col])
        arch.add_box(mb, (x - L / 2 - 0.1, y, z + 1.2), (0.1, 0.1, 2.5), M['wood']); arch.add_box(mb, (x + L / 2 + 0.1, y, z + 1.2), (0.1, 0.1, 2.5), M['wood'])
        arch.add_vprism(mb, (x - L / 2 - 0.02, y - 0.2, z), (0, 1), (1, 0), [(-0.5, 0), (0.5, 0), (0, 1.6)], 0.04, M['glass_dark'])   # the open flap
    fx, fy = -34.0, 23.5; fz = gz_(fx, fy)                                 # the cook fire with its pot on a tripod
    arch.add_box(mb, (fx, fy, fz + 0.15), (1.0, 1.0, 0.3), M['ember'])
    for k in range(3):
        a = k * 2.09
        arch.add_box(mb, (fx + math.cos(a) * 0.5, fy + math.sin(a) * 0.5, fz + 0.9), (0.07, 0.07, 1.9), M['wood'], rz=a)
    arch.add_box(mb, (fx, fy, fz + 0.75), (0.5, 0.5, 0.45), M['iron'], taper=-0.15)
    stage.point(sc, (fx, fy - 0.5, fz + 1.0), 700, '#ff7a30', radius=0.4)
    for (x, y) in [(-31.0, 22.5), (-37.0, 22.0)]:
        props.crate(mb, (x, y, gz_(x, y)), M, seed=int(-x * 7), s=0.6, rz=rq.uniform(0, 1), snow=False)
    for (x, y, a) in [(-16.0, 23.0, 0.2), (-24.0, 19.5, -0.3), (24.0, 21.0, -0.15), (44.0, 22.0, 0.25)]:   # mantlets
        z = gz_(x, y)
        arch.add_oriented_box(mb, (x, y, z + 1.1), (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)), (2.6, 0.18, 1.9), M['wood_grey'])
        for sgn in (-1, 1):
            c = (x + math.cos(a) * sgn * 1.0, y + math.sin(a) * sgn * 1.0 + 0.3, z + 0.35)
            bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=12, radius1=0.35, radius2=0.35, depth=0.12)
            mb.add_bm(bm, M['wood'], util.mat_trs(c, (0, math.pi / 2, a), (1, 1, 1)))
        arch.add_box(mb, (x, y + 0.9, z + 0.7), (0.1, 1.8, 0.1), M['wood'], rz=a)
    cx_, cy_ = 13.0, 28.5; cz_ = gz_(cx_, cy_)                            # the treadwheel crane
    for k in range(16):
        a = 2 * math.pi * k / 16
        mb.add_bm(util.bevel_box_bm((0.2, 0.9, 0.2), 0.01), M['wood'], util.mat_trs((cx_ - 1.6, cy_ + math.cos(a) * 2.2, cz_ + 2.4 + math.sin(a) * 2.2), (a, 0, 0), (1, 1, 1)))
        mb.add_bm(util.bevel_box_bm((0.2, 0.9, 0.2), 0.01), M['wood'], util.mat_trs((cx_ - 0.4, cy_ + math.cos(a) * 2.2, cz_ + 2.4 + math.sin(a) * 2.2), (a, 0, 0), (1, 1, 1)))
    for k in range(8):
        a = 2 * math.pi * k / 8
        arch.add_box(mb, (cx_ - 1.0, cy_ + math.cos(a) * 2.2, cz_ + 2.4 + math.sin(a) * 2.2), (1.3, 0.12, 0.12), M['wood'])
    arch.add_box(mb, (cx_ - 1.0, cy_, cz_ + 2.4), (1.8, 0.25, 0.25), M['timber'])
    for sgn in (-1, 1):
        arch.add_box(mb, (cx_ - 1.0, cy_ + sgn * 1.2, cz_ + 1.25), (0.25, 0.25, 2.5), M['timber'], rz=0)
    mb.add_bm(util.bevel_box_bm((0.3, 0.3, 9.0), 0.01), M['timber'], util.mat_trs((cx_ + 1.4, cy_, cz_ + 4.3), (0, 0.32, 0), (1, 1, 1)))   # the jib
    mb.add_bm(util.bevel_box_bm((0.25, 0.25, 6.0), 0.01), M['timber'], util.mat_trs((cx_ + 0.2, cy_, cz_ + 3.0), (0, -0.15, 0), (1, 1, 1)))
    arch.add_box(mb, (cx_ + 2.85, cy_, cz_ + 5.4), (0.04, 0.04, 3.6), M['iron'])
    arch.add_box(mb, (cx_ + 2.85, cy_, cz_ + 3.3), (1.0, 0.8, 0.7), M['stone'])                      # a block on the hook
    for k in range(10):                                                       # dressed blocks stacked, timber baulks
        x = 17.5 + (k % 4) * 1.1; y = 26.0 + (k // 4) * 0.9
        arch.add_box(mb, (x, y, gz_(x, y) + 0.35 + (0.7 if k >= 8 else 0)), (1.0, 0.8, 0.7), M['stone'], rz=rq.uniform(-.05, .05))
    for k in range(7):
        x = -22.0 + (k % 4) * 0.35; y = 27.0
        arch.add_box(mb, (x, y, gz_(x, y) + 0.18 + (k // 4) * 0.34), (0.32, 3.6, 0.32), M['timber'], rz=0.05)
    wx2, wy2 = 50.0, 30.0; wz2 = gz_(wx2, wy2)                            # the covered wagon
    arch.add_box(mb, (wx2, wy2, wz2 + 1.1), (4.2, 1.8, 0.6), M['wood'])
    arch.add_vprism(mb, (wx2, wy2, wz2 + 1.4), (0, 1), (1, 0), [(-0.95, 0), (-0.95, 0.9), (-0.6, 1.4), (0, 1.6), (0.6, 1.4), (0.95, 0.9), (0.95, 0)], 3.8, M['cloth_white'])
    for sx in (-1.4, 1.4):
        for sgn in (-1, 1):
            bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=14, radius1=0.6, radius2=0.6, depth=0.1)
            mb.add_bm(bm, M['wood'], util.mat_trs((wx2 + sx, wy2 + sgn * 1.0, wz2 + 0.6), (math.pi / 2, 0, 0), (1, 1, 1)))
    mb.build('berm_camp', C['props'])
    rk = [nature.rock_mesh(f'spoil{i}', M, size=(1.6, 1.3, 0.8), seed=1550 + i, cuts=8, mat='rock') for i in range(3)]
    for i in range(14):
        x = -8.0 - R.uniform(0, 7); y = WY - R.uniform(2.0, 10)
        nature.instance(rk[i % 3], f'spoil_{i}', (x, y, float(ground(np.array([x]), np.array([y]))[0]) + R.uniform(-0.3, 0.6)),
                        rot_z=R.uniform(0, 6.28), scale=R.uniform(0.8, 1.5), collection=C['terrain'])

    xs2 = np.arange(-3000, 3000.01, 20); ys2 = np.arange(WY + 10, 3000.01, 20)
    util.grid_mesh('beyond', xs2, ys2, lambda X, Y: farmland(X, Y, WY, 0.0), M['grass_dry'], C['far'])
    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('breach', (MX, WY, 3.5)), ('wall top', (0, WY, WH)),
                ('yard back', (0, YC + YR, 0))], 'out/grey_trench_preview.png')
