"""Frostgrave Pass, stage 3 (bg_frost_2, waves 25+): the last guard's tower on a frozen lake shore.

The pass road runs along a snowy lake shore. Behind it a great frozen lake stretches to a far forested shore and the
peaks; the moon hangs low over the ice and lies in it as a long reflection. On a rock promontory at the right stands
the last guard's round tower, its beacon burning on the top; a stone stair runs from its door down onto the ice (the
Glimpse). The crypt stands on the shore at the left; foes come along the shore from the right, past the tower.

Same stage camera and game contract as bg_frost: lane y 0..13.6 at z 0 = screen rows 460..366.

Layout (metres; camera looks north, +Y):
  shore road (the battle lane)              y -6..13.6, z 0
  the shore bank, down to the ice           y 13.6..~18, to z -1.2
  the frozen lake                           y 16..900, z -1.2, snow drifts on the ice
  the tower on its promontory               centre (TX, TY), base ~z 2.4, wall top ~z 19
  the far shore, forest and ridges          y 900..2400, then the peaks 6.5-15 km
"""
import sys, math, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, mats, arch, nature, props, util
from lib.arch import Opening
from scenes.frostgrave import mountain_height, LIGHTS, setup_camera, aim_moon

LANE = 13.6
ICE_Z = -1.2
TX, TY = 22.0, 23.0          # the tower's centre
TR = 4.3                     # its radius at the foot
TH = 15.0                    # wall height above its base
WIDE = False


def shore_y(X):
    """where the bank meets the ice: wavy, curving back on the right toward the promontory"""
    return 16.5 + 2.0 * (util.noise2(X * 0.05, 7.0, 801, 3) - .5) * 2 + 4.0 * np.exp(-((X - TX) / 12.0) ** 2)


def ground_height(X, Y):
    ys = shore_y(X)
    t = np.clip((Y - LANE) / np.maximum(ys - LANE, 0.5), 0, 1); t = t * t * (3 - 2 * t)
    z = ICE_Z * t + (util.noise2(X * 0.25, Y * 0.25, 802, 3) - .5) * 0.25 * t
    # the promontory: a rock mound under the tower
    d = np.sqrt((X - TX) ** 2 + ((Y - TY) * 0.8) ** 2)
    mound = 4.2 * np.exp(-(d / 9.0) ** 2.5) + (util.noise2(X * 0.3, Y * 0.3, 803, 3) - .5) * 1.4 * np.exp(-(d / 8.0) ** 2)
    mound = np.where(Y > 11.0, mound * np.clip((Y - 11.0) / 4.0, 0, 1), 0)   # never over the lane
    return np.maximum(z, ICE_Z + mound - 0.4) if True else z


def lake_height(X, Y):
    """the ice under its snow: wind-drifted ridges of snow lying on dark clear ice"""
    n = util.noise2(X * 0.04, Y * 0.09, 811, 4)
    r = util.noise2(X * 0.012 + Y * 0.004, Y * 0.03, 812, 2)
    cov = n * 0.7 + r * 0.6 - 0.62
    return ICE_Z + np.clip(cov, 0, None) * 0.5


def lake_snow(X, Y):
    return lake_height(X, Y) > ICE_Z + 0.015


def far_height(X, Y):
    """the far shore: the ice gives way to a low forested bank, then ridges rising to the peaks"""
    t = np.clip((Y - 900) / 1500, 0, 1)
    n = util.noise2(X * .003, Y * .005, 821, 4)
    return ICE_Z - 2.0 + np.clip((Y - 880) / 40, 0, 1) * 8.0 + t * 90.0 + (n - .5) * (6 + 80 * t)


def build(quality='final', light='night'):
    sc = stage.reset()
    M = mats.library()
    M['lake_ice'] = mats.make('lake_ice', [(0.25, '#2a3a52'), (0.6, '#3a4e6a'), (0.9, '#4c6280')], 'ice', scale=0.25,
                              rough=0.06, spec=0.9, bump=0.12, bump_scale=2)
    M['cliff'] = mats.make('cliff', [(0.15, '#343a48'), (0.4, '#4b5464'), (0.62, '#5a6374'), (0.85, '#444c5b')], 'rock',
                           scale=0.11, detail=8, rough=0.92, bump=0.5, bump_scale=1.2, snow=(0.72, 0.06, 0.25))
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(3)

    # ------------------------------------------------------------------ the shore road and the bank down to the ice
    def track(X, Y):
        c = 6.4 + (util.noise2(X * 0.04, 3.0, 831, 2) - .5) * 1.6
        edge = (util.noise2(X * 0.16, Y * 0.3, 832, 3) - .5) * 2.0
        return np.exp(-((Y - c) / (4.2 + edge)) ** 4)

    def shore_h(X, Y):
        g = ground_height(X, Y)
        tr = track(X, Y)
        n = util.noise2(X * 0.18, Y * 0.45, 833, 4)
        snow = 0.10 + np.clip(n - tr * 0.45 + 0.2, 0, 1) * 0.12 + util.noise2(X * 1.3, Y * 1.3, 834, 2) * 0.03
        return g + np.where(Y < LANE + 0.5, snow, snow * 0.7)
    xw = 75 if WIDE else 36
    xs = np.arange(-xw, xw + 0.01, 0.2); ys = np.arange(-7, 24.0, 0.2)
    util.grid_mesh('shore', xs, ys, shore_h, M['snow_road'], C['terrain'], mat2=M['trampled'],
                   mat_fn=lambda X, Y: (track(X, Y) + (util.noise2(X * .25, Y * .5, 835, 2) - .5) * 0.35) > 0.5)

    # ------------------------------------------------------------------ the frozen lake, the far shore, the peaks
    xs = np.concatenate([np.arange(-600, -160, 4.0), np.arange(-160, -60, 1.0), np.arange(-60, 60, 0.4), np.arange(60, 160, 1.0), np.arange(160, 600.01, 4.0)])   # wide enough to reach the frame's edges (a gap showed at x +-160)
    ys = np.concatenate([np.arange(14.0, 70, 0.4), np.arange(70, 200.01, 1.0)])
    util.grid_mesh('lake_near', xs, ys, lake_height, M['lake_ice'], C['terrain'], mat2=M['snow'], mat_fn=lake_snow, smooth=False)
    xs = np.arange(-1600, 1600.01, 6.0); ys = np.arange(194, 900.01, 6.0)
    util.grid_mesh('lake_far', xs, ys, lake_height, M['lake_ice'], C['far'], mat2=M['snow'], mat_fn=lake_snow, smooth=False)
    xs2 = np.arange(-2500, 2500.01, 10); ys2 = np.arange(860, 2400.01, 10)
    upland, _ = util.grid_mesh('far_shore', xs2, ys2, far_height, M['rock'], C['far'])
    xs3 = np.arange(-9000, 9000.01, 28); ys3 = np.arange(6500, 15000.01, 28)
    util.grid_mesh('mountains', xs3, ys3, mountain_height, M['mountain'], C['far'])

    # ------------------------------------------------------------------ the tower: round, battlemented, the beacon on top
    mb = util.MeshBuilder()
    zb = float(ground_height(np.array([TX]), np.array([TY]))[0]) - 0.3
    a_door = math.pi + 0.45                                  # facing the lake and a little toward us
    ops = [(a_door, Opening(0, 0.0, 1.3, 2.3, 'door', arch=True, frame=0.22)),
           (a_door + 0.25, Opening(0, 5.2, 0.6, 1.3, 'window', arch=True, frame=0.16)),
           (-math.pi / 2 + 0.2, Opening(0, 3.4, 0.22, 1.1, 'slit', lit=False, frame=0.1)),
           (-math.pi / 2 - 0.35, Opening(0, 9.2, 0.65, 1.4, 'window', arch=True, frame=0.16)),
           (math.pi + 0.05, Opening(0, 12.0, 0.22, 1.1, 'slit', lit=False, frame=0.1))]
    arch.round_masonry(mb, (TX, TY), TR, TR - 0.35, zb, TH, M, seed=841, batter=0.8, openings=ops, course=(0.34, 0.44))
    zc = zb + TH
    for i in range(30):                                      # corbels under the parapet
        a = 2 * math.pi * i / 30
        arch.add_oriented_box(mb, (TX + math.cos(a) * (TR - 0.4), TY + math.sin(a) * (TR - 0.4), zc - 0.3), (-math.sin(a), math.cos(a)),
                              (math.cos(a), math.sin(a)), (0.3, 0.5, 0.6), M['stone'])
    arch.round_masonry(mb, (TX, TY), TR - 0.1, TR - 0.1, zc, 1.0, M, seed=842, course=(0.3, 0.36), slen=(0.5, 0.8), sd=0.25)
    for i in range(14):                                      # merlons
        a = 2 * math.pi * (i + 0.5) / 14
        arch.add_oriented_box(mb, (TX + math.cos(a) * (TR - 0.25), TY + math.sin(a) * (TR - 0.25), zc + 1.45), (-math.sin(a), math.cos(a)),
                              (math.cos(a), math.sin(a)), (0.85, 0.5, 0.9), M['stone'])
        arch.pillow(mb, (TX + math.cos(a) * (TR - 0.25), TY + math.sin(a) * (TR - 0.25), zc + 1.92), (0.8, 0.5, 0.07), M['snow'], r=0.12, seed=850 + i)
    arch.add_box(mb, (TX, TY, zc + 0.95), (2 * TR - 0.8, 2 * TR - 0.8, 0.1), M['stone_dark'])     # the roof platform
    # the beacon: a great iron basket on a stone plinth, its fire well above the merlons
    arch.add_box(mb, (TX, TY, zc + 1.5), (1.6, 1.6, 1.0), M['stone'])
    seg = 12; r0, r1 = 0.6, 1.05; z0, z1 = zc + 2.0, zc + 2.8
    vs = [(TX + math.cos(2 * math.pi * i / seg) * r, TY + math.sin(2 * math.pi * i / seg) * r, z) for r, z in ((r0, z0), (r1, z1)) for i in range(seg)]
    fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg - 1, -1, -1))]
    mb.add(vs, fs, M['iron'])
    arch.add_box(mb, (TX, TY, z1 - 0.15), (1.4, 1.4, 0.2), M['ember'])
    rg = util.rng(860)
    for k in range(6):
        props.flame(mb, (TX + rg.uniform(-.35, .35), TY + rg.uniform(-.35, .35), z1 - 0.1), rg.uniform(1.4, 2.4), rg.uniform(0.9, 1.4), M['fire'], rg)
    stage.point(sc, (TX, TY - 0.5, z1 + 1.2), 9000, '#ff8a3a', radius=0.6)
    # a lantern by the door and a warm glow inside it; the door stands ajar onto the stair
    dx, dy = math.cos(a_door), math.sin(a_door)
    door = Vector((TX + dx * (TR + 0.6), TY + dy * (TR + 0.6), zb))
    props.wall_torch(mb, sc, (TX + math.cos(a_door - 0.42) * (TR + 0.55), TY + math.sin(a_door - 0.42) * (TR + 0.55), zb + 2.4),
                     (math.cos(a_door - 0.42), math.sin(a_door - 0.42)), M, seed=861, watts=60)
    stage.point(sc, (TX + dx * (TR - 0.6), TY + dy * (TR - 0.6), zb + 1.2), 60, '#ff9a48', radius=0.3)
    stage.area(sc, (TX + dx * (TR - 0.9), TY + dy * (TR - 0.9), zb + 5.6), (math.radians(90), 0, a_door + math.pi / 2), 0.6, 12, '#ffa050', size_y=1.2)
    props.banner(mb, (TX + math.cos(a_door + 0.7) * (TR + 0.05), TY + math.sin(a_door + 0.7) * (TR + 0.05), zc - 0.8), 0.9, 3.0,
                 (math.cos(a_door + 0.7), math.sin(a_door + 0.7)), M, 'cloth_blue', seed=7)
    # the stair: from the door's landing down the promontory onto the ice
    arch.add_box(mb, (door.x + dx * 0.6, door.y + dy * 0.6, zb - 0.6), (2.2, 2.2, 1.4), M['stone'], rz=a_door)
    arch.pillow(mb, (door.x + dx * 0.6, door.y + dy * 0.6, zb + 0.12), (2.1, 2.1, 0.08), M['snow'], r=0.2, seed=862)
    n_st = max(4, int(round((zb - ICE_Z) / 0.3)))
    rise = (zb - ICE_Z) / n_st; run = 0.42
    bot = Vector((door.x + dx * (1.7 + n_st * run), door.y + dy * (1.7 + n_st * run), ICE_Z))
    arch.stair(mb, tuple(bot), (-dx, -dy), 1.6, n_st, rise, run, M, seed=863)
    props.firewood(mb, (TX + 4.2, TY - 3.6, float(ground_height(np.array([TX + 4.2]), np.array([TY - 3.6]))[0])), M, seed=864, w=2.0, h=1.0, rz=-0.6)
    ob = mb.build('tower', C['architecture']); util.add_modifier_bevel(ob, 0.015)

    # ------------------------------------------------------------------ out on the ice: a rocky islet with pines, pressure ridges
    IX, IY = -34.0, 150.0
    def islet(X, Y):
        d = np.sqrt(((X - IX) / 1.6) ** 2 + (Y - IY) ** 2)
        return ICE_Z - 1.0 + 9.0 * np.clip(1 - d / 16.0, 0, 1) ** 1.3 + (util.noise2(X * .2, Y * .2, 880, 3) - .5) * 2.0
    isl, _ = util.grid_mesh('islet', np.arange(IX - 30, IX + 30.01, 0.6), np.arange(IY - 18, IY + 18.01, 0.6), islet, M['cliff'], C['far'])

    # ------------------------------------------------------------------ the shore: rocks, reeds, a boat in the ice, pines
    rk = [nature.rock_mesh(f'rock{i}', M, size=(R.uniform(1.4, 2.6), R.uniform(1.0, 2.0), R.uniform(0.9, 1.8)), seed=900 + i, cuts=11) for i in range(6)]
    def zg(x, y): return float(ground_height(np.array([x]), np.array([y]))[0])
    rocks = [(-26.0, 15.5, 1.6), (-31.0, 16.8, 2.2), (-19.5, 15.0, 1.0), (15.5, 18.5, 1.6), (18.0, 21.0, 2.4), (27.5, 21.0, 2.6),
             (29.5, 27.5, 2.2), (17.5, 27.5, 1.8), (-14.0, -3.0, 0.6), (13.5, -2.6, 0.5), (34.0, 17.0, 1.8)]
    if WIDE: rocks += [(-44.0, 16.0, 2.2), (-58.0, 15.0, 2.8), (46.0, 17.0, 2.4), (60.0, 16.0, 2.6), (-40.0, 3.0, 1.2), (52.0, 4.0, 1.0)]
    for i, (x, y, s) in enumerate(rocks):
        nature.instance(rk[i % 6], f'rk{i}', (x, y, zg(x, y) - 0.3), rot_z=R.uniform(0, 6.28), scale=s, collection=C['terrain'])
    rs = util.rng(875)                                       # boulders strung along the waterline, half sunk in snow
    for i in range(70 if WIDE else 36):
        x = rs.uniform(-xw + 2, xw - 2)
        if abs(x - TX) < 9.0 or -16.0 < x < -8.0: continue
        y = float(shore_y(np.array([x]))[0]) + rs.uniform(-1.6, 0.4)
        nature.instance(rk[i % 6], f'shore_rk{i}', (x, y, zg(x, y) - 0.35), rot_z=rs.uniform(0, 6.28), scale=rs.uniform(0.35, 0.9),
                        collection=C['terrain'])
    mb = util.MeshBuilder(); rr = util.rng(870)
    for i in range(220):                                     # frozen reeds along the bank, in clumps
        cx = rr.uniform(-xw + 4, 14.0) if i < 170 else rr.uniform(32.0, xw - 4)
        x = cx; y = float(shore_y(np.array([x]))[0]) - rr.uniform(0.2, 1.8)
        if rr.random() < 0.35: continue
        for k in range(int(rr.integers(3, 7))):
            L = rr.uniform(0.5, 1.3)
            arch.add_box(mb, (x + rr.uniform(-.3, .3), y + rr.uniform(-.3, .3), zg(x, y) + L / 2 - 0.05), (0.04, 0.04, L), M['wood_grey'],
                         rz=rr.uniform(0, 3), taper=0.8)
    ob = mb.build('reeds', C['vegetation'])
    # an old rowing boat frozen into the ice off the left shore, and the ice-fishing marks of the guard
    mb = util.MeshBuilder()
    bx, by = -12.0, 24.0
    for sgn in (-1, 1):
        arch.add_box(mb, (bx, by + sgn * 0.55, ICE_Z + 0.25), (3.6, 0.1, 0.5), M['wood'], rz=0.25, taper=0.2)
    arch.add_box(mb, (bx, by, ICE_Z + 0.05), (3.4, 1.0, 0.1), M['wood'], rz=0.25)
    arch.pillow(mb, (bx, by, ICE_Z + 0.2), (3.0, 0.9, 0.12), M['snow'], r=0.25, seed=871)
    for i, (x, y) in enumerate([(6.0, 30.0), (8.5, 33.0), (4.0, 36.0)]):
        arch.add_box(mb, (x, y, ICE_Z + 0.6), (0.06, 0.06, 1.2), M['wood'])
        arch.add_box(mb, (x + 0.12, y, ICE_Z + 1.1), (0.24, 0.02, 0.16), M['cloth_red'])
        arch.add_box(mb, (x - 0.5, y + 0.3, ICE_Z + 0.005), (0.7, 0.7, 0.02), M['glass_dark'])
    ob = mb.build('lake_props', C['props'])
    pv = [nature.pine_mesh(f'pine_v{i}', M, H=hh, R=r_, seed=1000 + i, whorl_gap=g) for i, (hh, r_, g) in
          enumerate([(15, 3.2, 0.45), (12, 2.7, 0.42), (10, 2.3, 0.4), (8, 2.0, 0.38), (13, 2.5, 0.45), (6, 1.6, 0.35)])]
    pines = [(-30.0, 19.0, 1.0), (-36.0, 17.5, 1.2), (-24.0, 21.0, 0.8), (-40.0, 20.0, 1.3), (36.0, 20.0, 1.1), (40.0, 25.0, 1.3)]
    if WIDE: pines += [(-48.0, 18.0, 1.3), (-55.0, 21.0, 1.4), (-62.0, 17.0, 1.2), (-70.0, 20.0, 1.5), (47.0, 21.0, 1.2), (55.0, 18.0, 1.4),
                       (63.0, 22.0, 1.3), (70.0, 19.0, 1.5)]
    for x, y, s in pines:
        nature.instance(pv[int(R.integers(0, 6))], f'pine_{x:.0f}_{y:.0f}', (x, y, zg(x, y) - 0.4), rot_z=R.uniform(0, 6.28),
                        scale=s * R.uniform(0.9, 1.1), collection=C['vegetation'])
    far_coll = bpy.data.collections.new('pine_far_src')
    for i in range(4):
        me = nature.pine_mesh(f'pine_far{i}', M, H=11 + i, R=2.4 + i * 0.2, seed=1100 + i, whorl_gap=0.9, fronds=(4, 6), rag=0.25)
        o = bpy.data.objects.new(f'pine_far{i}', me); far_coll.objects.link(o)
    from lib import scatter
    for i in range(9):
        x = IX + util.rng(890 + i).uniform(-14, 14); y = IY + util.rng(900 + i).uniform(-6, 6)
        z = float(islet(np.array([x]), np.array([y]))[0])
        if z > ICE_Z + 1.5: nature.instance(pv[i % 6], f'isle_pine{i}', (x, y, z - 0.4), rot_z=i * 1.3, scale=1.1, collection=C['far'])
    scatter.scatter(upland, far_coll, density=0.006, seed=8, scale=(0.8, 1.4), min_nz=0.8, noise_scale=0.004, noise_thresh=0.35,
                    name='far_forest')

    # ------------------------------------------------------------------ light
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
        import bmesh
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
    ap.add_argument('--samples', type=int, default=24); ap.add_argument('--out', default='out/tower_preview.png')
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
    if a.wide:
        cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36 * WPX / 520
        cam.data.shift_x = 0.0; cam.data.shift_y = cam.data.shift_y * 520 / WPX
    if a.moon:
        mx, my = (float(v) for v in a.moon.split(','))
        aim_moon(sc, mx - (WPX - 520) / 2, my)
    for nm, p in [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('tower foot', (TX, TY, 2)),
                  ('tower top', (TX, TY, 21)), ('beacon', (TX, TY, 23)), ('far shore', (0, 900, 0))]:
        x, y, z = stage.project(sc, cam, p); k = a.scale; print(f'{nm:14s} -> 520x480 px ({x / k:6.1f}, {y / k:6.1f})')
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    if a.passes:
        stage.enable_passes(sc); sc.render.filepath = a.out
    else:
        sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')
