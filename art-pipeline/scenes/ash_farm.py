"""Ashen Hamlet, stage 1 (bg_ash, waves 1-12): the burning farmstead.

A muddy farm track (the lane) runs past a farmyard. Behind it, left of centre, the great timber barn burns, flames
out of its broken thatch; right of it the farmhouse, shutters lit; between them the farmyard gate (the Glimpse: a
farm cat in the burning barn's hayloft). Beyond, wheat fields roll up to a hill with a windmill, its sails still,
and the far farmland fades to low hills under a smoke-dark dusk. Rain is a live layer.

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

BX, BY = -8.0, 22.0          # barn centre
HX, HY = 13.0, 21.0          # farmhouse centre
MX, MY = -30.0, 95.0         # windmill


def land(X, Y):
    """flat yard and track in front; fields rise gently behind to the windmill hill"""
    hill = 9.0 * np.exp(-(((X - MX) / 40.0) ** 2 + ((Y - MY) / 28.0) ** 2))
    rise = np.clip((Y - 30) / 70, 0, 1) ** 1.5 * 5.0
    n = (util.noise2(X * .05, Y * .05, 961, 3) - .5) * 0.6 * np.clip((Y - 16) / 10, 0, 1)
    return rise + hill + n


def build(quality='final', light=None, wide=False):
    light = light or 'ember_dusk'
    sc = stage.reset()
    M = library_ash()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(11)
    xw = 75 if wide else 36

    # ------------------------------------------------------------------ the track, the yard, the fields
    def track(X, Y):
        c = 6.6 + (util.noise2(X * 0.04, 3.0, 962, 2) - .5) * 1.4
        return np.exp(-((Y - c) / (4.0 + (util.noise2(X * 0.16, Y * 0.3, 963, 3) - .5) * 2.0)) ** 4)

    def ground_h(X, Y):
        ruts = np.exp(-((Y - 5.4) / 0.25) ** 2) + np.exp(-((Y - 7.8) / 0.25) ** 2)
        return land(X, Y) - track(X, Y) * (0.04 + 0.05 * ruts) + util.noise2(X * 1.1, Y * 1.1, 964, 2) * 0.04
    xs = np.arange(-xw, xw + 0.01, 0.2); ys = np.arange(-7, 40.0, 0.2)
    util.grid_mesh('yard', xs, ys, ground_h, M['grass_dry'], C['terrain'], mat2=M['mud'],
                   mat_fn=lambda X, Y: ((track(X, Y) + (util.noise2(X * .25, Y * .5, 965, 2) - .5) * 0.4) > 0.45)
                   | ((Y > 14) & (Y < 30) & (np.abs(X - 1.0) < 4.5 + (util.noise2(X * .3, Y * .3, 966, 2) - .5) * 2)))
    xs = np.concatenate([np.arange(-400, -60, 2.0), np.arange(-60, 60, 0.6), np.arange(60, 400.01, 2.0)])
    ys = np.arange(38.0, 400.01, 1.2)
    fields, _ = util.grid_mesh('fields', xs, ys, land, M['grass_dry'], C['terrain'], mat2=M['wheat'],
                               mat_fn=lambda X, Y: (np.sin(X * 0.04 + np.floor(Y / 45) * 1.7) > -0.2) & ((np.floor(X / 38) + np.floor(Y / 45)) % 3 != 0))
    xs2 = np.arange(-3000, 3000.01, 12); ys2 = np.arange(390, 6000.01, 14)
    far, _ = util.grid_mesh('farmland', xs2, ys2, lambda X, Y: farmland(X, Y, 390.0, float(land(np.array([0.0]), np.array([390.0]))[0])),
                            M['grass_dry'], C['far'])
    # standing wheat near the yard: rows of thin stalks in the fields just behind the fence
    mb = util.MeshBuilder(); rw = util.rng(967)
    for i in range(3200 if wide else 1800):
        x = rw.uniform(-xw, xw); y = rw.uniform(33.0, 60.0)
        if abs(x - MX) < 6: continue
        z = float(land(np.array([x]), np.array([y]))[0]); L = rw.uniform(0.8, 1.2)
        arch.add_box(mb, (x, y, z + L / 2), (0.05, 0.05, L), M['wheat'], rz=rw.uniform(0, 3), taper=0.5)
    mb.build('wheat', C['vegetation'])

    # ------------------------------------------------------------------ the barn: big, timber, thatched, burning
    mb = util.MeshBuilder()
    bw, bd, bh = 16.0, 10.0, 6.0
    x0, x1, y0, y1 = BX - bw / 2, BX + bw / 2, BY - bd / 2, BY + bd / 2
    dw = 3.6                                                 # the doorway: a real hole with posts and a lintel (owner, 20261203-0012)
    arch.timber_frame_wall(mb, (x0, y0), (BX - dw / 2, y0), 0.0, bh, M, seed=971, windows=[(2.0, 2.8, 0.8, 0.8, True)])
    arch.timber_frame_wall(mb, (BX + dw / 2, y0), (x1, y0), 0.0, bh, M, seed=975, windows=[(x1 - BX - dw / 2 - 2.0, 2.8, 0.8, 0.8, True)])
    arch.timber_frame_wall(mb, (BX - dw / 2, y0), (BX + dw / 2, y0), 4.0, bh - 4.0, M, seed=976, windows=[], braces=False)
    for sgn in (-1, 1):
        arch.add_box(mb, (BX + sgn * (dw / 2 + 0.1), y0 - 0.1, 2.0), (0.3, 0.35, 4.0), M['timber'])
    arch.add_box(mb, (BX, y0 - 0.1, 4.1), (dw + 0.8, 0.35, 0.3), M['timber'])
    for (p0, p1) in [((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        arch.timber_frame_wall(mb, p0, p1, 0.0, bh, M, seed=972 + int(p0[0]), windows=[])
    # the two big door leaves stand open outward; inside: straw, a hay cart, stalls, all lit by the fire
    th_ = math.radians(62)
    for sgn in (-1, 1):
        hx_ = BX + sgn * dw / 2
        cx_ = hx_ + sgn * 0.9 * math.cos(th_); cy_ = y0 - 0.9 * math.sin(th_)
        arch.add_box(mb, (cx_, cy_, 1.95), (1.8, 0.1, 3.8), M['wood'], rz=-sgn * th_)
    arch.add_box(mb, (BX, BY, 0.05), (bw - 0.6, bd - 0.6, 0.1), M['mud'])
    rs = util.rng(977)
    for k in range(40):
        arch.add_box(mb, (BX + rs.uniform(-bw / 2 + 1, bw / 2 - 1), BY + rs.uniform(-bd / 2 + 1, bd / 2 - 1), 0.15), (rs.uniform(0.4, 1.0), rs.uniform(0.4, 1.0), 0.12), M['wheat'], rz=rs.uniform(0, 3))
    for k in range(4):
        arch.add_box(mb, (BX - 4.5 + k * 3.0, y1 - 2.2, 0.7), (0.12, 3.0, 1.4), M['wood'])
    arch.add_box(mb, (BX + 1.0, BY + 1.0, 1.0), (2.4, 1.4, 1.2), M['wheat'])
    # the roof: thatch on the right half, burnt through on the left (charred rafters against the flames)
    arch.gable_roof(mb, BX - 0.5, y0, x1, y1, bh, 48, M, seed=973, axis='x', over=0.5, mat='thatch', snow_cover=0.0)
    rt = math.tan(math.radians(48)) * bd / 2
    for i in range(7):
        xx = x0 + 0.4 + i * 0.9
        for sgn in (-1, 1):
            a = math.atan2(rt, bd / 2)
            arch.add_oriented_box(mb, (xx, BY + sgn * bd / 4, bh + rt / 2), (0, -sgn * math.cos(a)), (1, 0),
                                  (0.16, math.hypot(bd / 2, rt), 0.16), M['charred'])
    pass   # (no ridge beam over the breach: it read as a floating stick)
    # no modelled flames (owner, 20261203-0012): the fire is hand-animated pixel flames, a live layer over the roof breach;
    # the render carries the glowing embers in the burnt-through roof and the firelight
    arch.add_box(mb, (x0 + bw / 4, BY, bh - 0.3), (bw / 2 - 0.4, bd - 0.6, 0.6), M['ember'])
    rg = util.rng(974)
    for k in range(14):                                      # charred beams fallen across the embers
        arch.add_box(mb, (x0 + rg.uniform(0.8, bw / 2 - 0.5), BY + rg.uniform(-bd / 3, bd / 3), bh + rg.uniform(0.0, 0.6)),
                     (rg.uniform(1.5, 3.5), 0.18, 0.18), M['charred'], rz=rg.uniform(0, 3.14))
    mb.build('barn', C['architecture'])
    # the smoke: a dark plume leaning away on the wind, lit from below by the fire (a volume, so the pixel pass gets soft bands)
    import bmesh
    sm = bpy.data.materials.new('smoke'); sm.use_nodes = True; nt = sm.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); vol = nt.nodes.new('ShaderNodeVolumePrincipled')
    vol.inputs['Color'].default_value = (0.05, 0.04, 0.035, 1); vol.inputs['Density'].default_value = 0.0
    tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = 0.35; tex.inputs['Detail'].default_value = 4
    ramp = nt.nodes.new('ShaderNodeMapRange'); ramp.inputs['From Min'].default_value = 0.3; ramp.inputs['From Max'].default_value = 0.7
    ramp.inputs['To Max'].default_value = 0.6
    nt.links.new(tex.outputs['Fac'], ramp.inputs['Value']); nt.links.new(ramp.outputs['Result'], vol.inputs['Density'])
    nt.links.new(vol.outputs['Volume'], out.inputs['Volume'])
    sm.pass_index = 18
    smb = util.MeshBuilder()
    for k in range(9):
        t = k / 8.0
        c = (x0 + bw / 4 + 34.0 * t ** 1.6 + 2.0, BY + 10.0 * t, bh + 4.0 + 22.0 * t ** 0.8)
        r = 3.0 + 7.0 * t
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        smb.add_bm(bm, sm, util.mat_trs(c, (0, 0, 0), (r * 1.2, r, r * 0.9)))
    if os.environ.get('NI3D_SMOKE'): smb.build('smoke', C['far'])   # off: the plume is painted/live instead (a volume chain reads as a caterpillar)
    for (x, y, z, w) in [(BX - 3.5, BY, bh + 3.0, 9000), (BX - 1.0, BY - 1.0, bh + 1.5, 5000), (BX, BY - 2.0, 1.8, 3000),
                         (BX - 4.5, BY - bd / 2 - 1.0, 3.0, 1500)]:
        stage.point(sc, (x, y, z), w, '#ff7a2a', radius=1.2)

    # ------------------------------------------------------------------ the farmhouse: stone ground floor, timber upper
    mb = util.MeshBuilder()
    hw_, hd = 10.0, 7.0
    hx0, hx1, hy0, hy1 = HX - hw_ / 2, HX + hw_ / 2, HY - hd / 2, HY + hd / 2
    ops = [Opening(2.0, 0.0, 1.1, 2.1, 'door', arch=False, frame=0.2), Opening(4.6, 1.0, 0.9, 1.0, 'window', frame=0.16),
           Opening(7.0, 1.0, 0.9, 1.0, 'window', frame=0.16)]
    arch.masonry_wall(mb, (hx0, hy0), (hx1, hy0), 0, 2.8, 0.5, M, seed=981, openings=ops, cap=False, snow=False, stone='stone_warm')
    for (p0, p1) in [((hx1, hy0), (hx1, hy1)), ((hx1, hy1), (hx0, hy1)), ((hx0, hy1), (hx0, hy0))]:
        arch.masonry_wall(mb, p0, p1, 0, 2.8, 0.5, M, seed=982, cap=False, snow=False, stone='stone_warm')
    arch.timber_frame_wall(mb, (hx0, hy0 - 0.25), (hx1, hy0 - 0.25), 2.8, 2.6, M, seed=983, windows=[(2.4, 0.9, 0.8, 0.9, True), (6.4, 0.9, 0.8, 0.9, True)])
    for (p0, p1) in [((hx1, hy0), (hx1, hy1)), ((hx1, hy1), (hx0, hy1)), ((hx0, hy1), (hx0, hy0))]:
        arch.timber_frame_wall(mb, p0, p1, 2.8, 2.6, M, seed=984, windows=[])
    arch.gable_roof(mb, hx0, hy0 - 0.25, hx1, hy1, 5.4, 50, M, seed=985, axis='x', over=0.5, mat='thatch', snow_cover=0.0)
    arch.add_box(mb, (hx1 - 1.4, HY + 1.0, 8.6), (0.9, 0.9, 2.4), M['stone_warm'])
    props.hanging_lantern(mb, sc, (hx0 + 2.0 + 0.9, hy0 - 0.5, 2.4), M, seed=986, watts=25)
    mb.build('farmhouse', C['architecture'])
    stage.area(sc, (HX, hy0 + 0.6, 1.4), (math.radians(90), 0, 0), 6.0, 60, '#ffa050', size_y=1.2)

    # ------------------------------------------------------------------ the yard: fence and gate, well, cart, hay
    mb = util.MeshBuilder()
    gx = 1.5
    props.fence(mb, (-xw, LANE + 1.0, 0.0), (gx - 2.0, LANE + 1.0, 0.0), M, seed=991, h=1.1, post_gap=1.8)
    props.fence(mb, (gx + 2.0, LANE + 1.0, 0.0), (xw, LANE + 1.0, 0.0), M, seed=992, h=1.1, post_gap=1.8)
    for sgn in (-1, 1):
        arch.add_box(mb, (gx + sgn * 2.0, LANE + 1.0, 1.1), (0.25, 0.25, 2.2), M['wood'])
    arch.add_box(mb, (gx, LANE + 1.0, 2.3), (4.4, 0.2, 0.2), M['wood'])
    arch.add_box(mb, (gx + 2.6, LANE + 2.0, 0.6), (0.1, 2.0, 1.1), M['wood'], rz=0.0)   # the gate stands open
    props.cart(mb, (gx + 6.0, LANE + 4.0, 0.0), M, seed=993, rz=0.5)
    for i, (x, y) in enumerate([(-20.0, 20.0), (-23.5, 22.5), (20.0, 27.0), (24.0, 40.0)]):
        bm = __import__('bmesh').new(); __import__('bmesh').ops.create_cone(bm, cap_ends=True, segments=12, radius1=1.8, radius2=0.2, depth=3.2)
        mb.add_bm(bm, M['thatch'], util.mat_trs((x, y, 1.6 + land(np.array([x]), np.array([y]))[0]), (0, 0, 0), (1, 1, 1)))
    arch.round_masonry(mb, (-2.5, LANE + 4.5), 0.9, 0.9, 0, 0.9, M, seed=994, course=(0.25, 0.3))
    for sgn in (-1, 1):
        arch.add_box(mb, (-2.5 + sgn * 0.85, LANE + 4.5, 1.6), (0.12, 0.12, 1.4), M['wood'])
    arch.add_box(mb, (-2.5, LANE + 4.5, 2.35), (2.0, 1.2, 0.1), M['shingle'])
    props.wall_torch(mb, sc, (gx - 2.0, LANE + 0.85, 1.9), (0, -1), M, seed=995, watts=50)
    mb.build('yard_props', C['props'])

    # ------------------------------------------------------------------ outbuildings: a stone byre left, a granary on staddles right
    mb = util.MeshBuilder()
    for (cx, cy, w, d, h, sd) in [(-27.0, 25.0, 9.0, 6.0, 3.0, 1031), (-38.0, 31.0, 7.0, 5.0, 2.6, 1032)]:
        for (p0, p1) in [((cx - w / 2, cy - d / 2), (cx + w / 2, cy - d / 2)), ((cx + w / 2, cy - d / 2), (cx + w / 2, cy + d / 2)),
                         ((cx + w / 2, cy + d / 2), (cx - w / 2, cy + d / 2)), ((cx - w / 2, cy + d / 2), (cx - w / 2, cy - d / 2))]:
            ops = [Opening(w / 2, 0.0, 1.2, 2.0, 'door', arch=False, frame=0.18)] if p0[1] == cy - d / 2 and p1[1] == cy - d / 2 else []
            arch.masonry_wall(mb, p0, p1, 0, h, 0.5, M, seed=sd, openings=ops, cap=False, snow=False, stone='stone_warm')
        arch.gable_roof(mb, cx - w / 2, cy - d / 2, cx + w / 2, cy + d / 2, h, 45, M, seed=sd + 5, axis='x', over=0.4, mat='thatch', snow_cover=0.0)
    gx_, gy_ = 27.0, 28.0
    for sx in (-1, 1):
        for sy in (-1, 1):
            arch.add_box(mb, (gx_ + sx * 2.0, gy_ + sy * 1.6, 0.4), (0.4, 0.4, 0.8), M['stone_warm'], taper=0.4)
            arch.add_box(mb, (gx_ + sx * 2.0, gy_ + sy * 1.6, 0.85), (0.7, 0.7, 0.12), M['stone_warm'])
    arch.timber_frame_wall(mb, (gx_ - 2.5, gy_ - 2.0), (gx_ + 2.5, gy_ - 2.0), 0.9, 2.6, M, seed=1035, windows=[(2.5, 0.8, 0.7, 0.7, False)])
    for (p0, p1) in [((gx_ + 2.5, gy_ - 2.0), (gx_ + 2.5, gy_ + 2.0)), ((gx_ + 2.5, gy_ + 2.0), (gx_ - 2.5, gy_ + 2.0)), ((gx_ - 2.5, gy_ + 2.0), (gx_ - 2.5, gy_ - 2.0))]:
        arch.timber_frame_wall(mb, p0, p1, 0.9, 2.6, M, seed=1036, windows=[])
    arch.gable_roof(mb, gx_ - 2.5, gy_ - 2.0, gx_ + 2.5, gy_ + 2.0, 3.5, 50, M, seed=1037, axis='x', over=0.4, mat='thatch', snow_cover=0.0)
    mb.build('outbuildings', C['architecture'])

    # ------------------------------------------------------------------ the windmill on its hill
    mb = util.MeshBuilder()
    mz = float(land(np.array([MX]), np.array([MY]))[0])
    arch.round_masonry(mb, (MX, MY), 3.0, 2.2, mz - 0.5, 11.0, M, seed=1001, course=(0.4, 0.5), stone=None) if False else None
    arch.round_masonry(mb, (MX, MY), 3.0, 2.2, mz - 0.5, 11.0, M, seed=1001, course=(0.4, 0.5))
    arch.cone_roof(mb, (MX, MY), 2.6, mz + 10.5, 3.2, M, seed=1002, mat='thatch', snow_cover=0.0)
    # the cap's windshaft carries a round hub; four sails radiate from it, each a stock with a lattice and a cloth
    # (owner, 20261203-0012: the windmill must make sense)
    import bmesh as _bm
    hub = Vector((MX, MY - 3.2, mz + 10.2))
    bm = _bm.new(); _bm.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.35, radius2=0.35, depth=1.6)
    mb.add_bm(bm, M['wood'], util.mat_trs((MX, MY - 2.4, mz + 10.2), (math.pi / 2, 0, 0), (1, 1, 1)))
    bm = _bm.new(); _bm.ops.create_cone(bm, cap_ends=True, segments=16, radius1=0.75, radius2=0.6, depth=0.6)
    mb.add_bm(bm, M['wood'], util.mat_trs(tuple(hub), (math.pi / 2, 0, 0), (1, 1, 1)))
    def lbox(c, size, a, mat):
        mb.add_bm(util.bevel_box_bm(size, 0.01), mat, util.mat_trs(tuple(c), (0, -a, 0), (1, 1, 1)))
    for k in range(4):
        a = math.radians(25 + 90 * k)
        u = Vector((math.cos(a), 0, math.sin(a))); v = Vector((-math.sin(a), 0, math.cos(a)))
        f = hub + Vector((0, -0.35, 0))
        lbox(f + u * 4.0, (8.0, 0.22, 0.22), a, M['wood'])                       # the stock
        for side in (0.35, 1.55):                                                 # the lattice rails
            lbox(f + u * 4.7 + v * side + Vector((0, -0.05, 0)), (6.2, 0.08, 0.08), a, M['wood'])
        for j in range(11):                                                       # the bars across
            r = 1.7 + j * 0.6
            lbox(f + u * r + v * 0.8 + Vector((0, -0.05, 0)), (0.07, 0.07, 1.7), a, M['wood'])
        if k % 2 == 0:                                                            # two sails clothed, two bare
            lbox(f + u * 4.7 + v * 0.95 + Vector((0, -0.12, 0)), (6.0, 0.03, 1.2), a, M['plaster'])
    mb.build('windmill', C['far'])

    # ------------------------------------------------------------------ trees: dead elms and a few copses
    tv = [nature.bare_tree_mesh(f'elm{i}', M, H=h, seed=1010 + i, depth=4) for i, h in enumerate((9, 7, 11, 6))]
    for i, (x, y, s) in enumerate([(-28.0, 18.0, 1.1), (-33.0, 24.0, 1.3), (27.0, 18.0, 1.0), (31.0, 25.0, 1.2), (4.0, 45.0, 1.0),
                                   (40.0, 70.0, 1.2), (-55.0, 60.0, 1.3), (60.0, 40.0, 1.2)] + ([(-48.0, 17.0, 1.3), (-62.0, 22.0, 1.4),
                                   (48.0, 17.0, 1.2), (66.0, 23.0, 1.4)] if wide else [])):
        nature.instance(tv[i % 4], f'elm_{i}', (x, y, land(np.array([x]), np.array([y]))[0] - 0.2), rot_z=R.uniform(0, 6.28), scale=s,
                        collection=C['vegetation'])

    # copses and hedgerow trees across the far farmland
    far_coll = bpy.data.collections.new('tree_far_src')
    for i in range(3):
        o = bpy.data.objects.new(f'tree_far{i}', nature.bare_tree_mesh(f'tree_far{i}', M, H=8 + 2 * i, seed=1050 + i, depth=4))
        far_coll.objects.link(o)
    from lib import scatter
    scatter.scatter(far, far_coll, density=0.004, seed=9, scale=(0.9, 1.5), min_nz=0.85, noise_scale=0.003, noise_thresh=0.45, name='far_copses')
    scatter.scatter(fields, far_coll, density=0.002, seed=10, scale=(0.8, 1.2), min_nz=0.85, noise_scale=0.02, noise_thresh=0.55, name='field_trees')
    lights(sc, M, light, C)
    return sc, M


if __name__ == '__main__':
    run(build, [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('barn door', (BX, BY - 4.5, 1.9)),
                ('barn ridge', (BX, BY, 10.0)), ('breach l', (BX - 8.0 + 0.8, BY - 2.5, 6.3)), ('breach r', (BX - 0.8, BY - 2.5, 6.3)), ('house', (HX, HY, 6)), ('mill hub', (MX, MY - 2.9, 19)), ('gate', (1.5, 14.6, 1.0))],
        'out/ash_farm_preview.png')
