"""The Mausoleum hall (day 7; MGDD 24 "Mausoleum Hall", ART_INVENTORY section 8): the inside of the crypt grounds'
Mausoleum, a screen of its own where the player's named creations, best relics and conquest milestones are shown.

Layout (Art 6, 6 December 2026). Assumed screen: portrait 270x480, the game's portrait view at its 4x pixel density
(scene.ts: vw 270, vh 480), so a raised champion in a niche is drawn at its battle size. A one-point view down a
short vaulted hall of the crypt's indigo slate, lit by jade soul fire and the cold moon through a rose window:
- the end wall: a great pointed niche on a stepped dais for the first champion (Sir Aldren raised), a wide round
  niche either side (wide enough for a beast, the raised hound), small relic niches above them (best relics), and
  four banner poles flanking the rose window (conquest milestones: Frostgrave, Ashen Hamlet, Greywall, a bare hook);
- the side walls: plain, with a soul sconce each (they are barely in view at this lens);
- the floor: dark flags, a dark jade runner to the dais, two soul-fire braziers in the foreground (fire beds only:
  the flames are a live layer, never modelled cones).
Champions, relics and banners are game layers placed at the projected marks (written as json), not baked.

usage: blender -b --factory-startup --python scenes/mausoleum_hall.py -- [--scale 1] [--samples 32] [--out x.png]
       [--passes] [--save x.blend] [--marks marks.json]
"""
import sys, os, math, time, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, arch, mats, util, props
from lib.arch import Opening

W2 = 5.6          # half width of the hall
Y1 = 12.0         # the end wall's face
H = 10.2           # the side walls' height (the vault springs here)
T = 1.4           # wall thickness (deep niches)
RZ = 6.4          # the relic niches' sill
RS = (-4.4, -3.2, 3.2, 4.4)
BY = (7.2, 10.2)  # banners down each side wall
VW, VH = 270, 480
OX = W2 + T / 2    # masonry_wall measures openings from the wall's left end (x = -OX): world x + OX
GW, SW, SX = 2.8, 2.9, 3.65   # great niche width, side niche width, side niche centre (all three fit between the shafts)


def library_hall():
    M = mats.library()
    M['stone'] = mats.make('slate_stone', [(0.2, '#262c48'), (0.5, '#353f62'), (0.8, '#2e3656')], 'stone', scale=1.2,
                           rough=0.9, grime=(1.6, 0.4), island=0.18, island_hue=0.015)
    M['stone_lt'] = mats.make('slate_dressed', [(0.2, '#3a4670'), (0.6, '#4a5a86')], 'stone', scale=1.4, rough=0.85, island=0.12)
    M['mortar'] = mats.make('slate_mortar', [(0.3, '#12152a'), (0.7, '#191d34')], 'stone_dark', scale=2.0, rough=0.95)
    M['floor'] = mats.make('slate_flag', [(0.2, '#1e2238'), (0.6, '#2a3050'), (0.9, '#242a46')], 'cobble', scale=1.5,
                           rough=0.55, island=0.2, island_hue=0.01)
    M['vault'] = mats.make('vault', [(0.3, '#1c2140'), (0.7, '#242a4c')], 'stone_dark', scale=0.8, rough=0.95)
    M['soul'] = mats.emissive('soulfire', None, 12.0, 'fire', gradient=('#14a88e', '#a8ffec'))
    M['soul_ember'] = mats.emissive('soul_ember', '#1fd0b0', 4.0, 'fire')
    M['rose'] = mats.emissive('rose_glass', None, 2.2, 'glass', gradient=('#4a6cb0', '#a8c4f0'))
    M['runner'] = mats.make('runner', [(0.3, '#0c2422'), (0.7, '#12302c')], 'cloth', scale=2, rough=0.95)
    M['cloth_grey'] = mats.make('cloth_grey', [(0.3, '#4a5460'), (0.7, '#5e6a78')], 'cloth', scale=2, rough=0.9)
    M['cloth_russet'] = mats.make('cloth_russet', [(0.3, '#6a3418'), (0.7, '#84461e')], 'cloth', scale=2, rough=0.9)
    M['cloth_crimson'] = mats.make('cloth_crimson', [(0.3, '#5e0f1a'), (0.7, '#7a1622')], 'cloth', scale=2, rough=0.9)
    return M


def seg_box(mb, p, q, w, t, mat, up=(0, 0, 1)):
    """a beam from p to q, w wide (across, horizontal) and t thick"""
    p, q = Vector(p), Vector(q); d = (q - p); L = d.length; d.normalize()
    side = d.cross(Vector(up)); side = side.normalized() if side.length > 1e-6 else Vector((1, 0, 0))
    nrm = side.cross(d).normalized()
    vs = []
    for a in (p, q):
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            vs.append(a + side * sx * w / 2 + nrm * sy * t / 2)
    mb.add(vs, [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)


def pointed_profile(n=10):
    """the vault's pointed (equilateral) arch across the hall, as (x, z) points from left springer to right"""
    r = 2 * W2
    left = [(W2 - r * math.cos(math.radians(60) * i / n), H + r * math.sin(math.radians(60) * i / n)) for i in range(n + 1)]
    # centre of the left arc is the right springer (W2, H): x = W2 - r cos a, runs -W2 .. 0
    right = [(-x, z) for x, z in reversed(left[:-1])]
    return left + right


def niche(mb, sc, M, centre, u, n, w, h, sill, depth, seed, lamp=True, plinth=True, kind='champion'):
    """the recess behind a wall opening: back slab, floor, a plinth and a soul lamp hung in the head"""
    c = Vector(centre); u = Vector((u[0], u[1], 0)).normalized(); nn = Vector((n[0], n[1], 0)).normalized()
    back = c - nn * (T / 2 + depth)
    arch.add_oriented_box(mb, tuple(back + Vector((0, 0, sill + (h + w) / 2))), u, nn, (w + 0.6, 0.3, h + w + 0.6), M['stone'])
    for sx in (-1, 1):   # the niche's own side walls, in dressed stone
        sp = c + u * sx * (w / 2 + 0.15) - nn * (T / 2 + depth / 2)
        arch.add_oriented_box(mb, tuple(sp + Vector((0, 0, sill + (h + w) / 2))), u, nn, (0.3, depth + 0.2, h + w), M['stone'])
    fl = c - nn * (T / 4 + depth / 2)
    arch.add_oriented_box(mb, tuple(fl + Vector((0, 0, sill - 0.1))), u, nn, (w, T / 2 + depth + 0.2, 0.2), M['stone_lt'])
    if plinth:
        pc = c - nn * (T / 2 + depth * 0.45)
        ph = 0.35 if kind == 'champion' else 0.0
        if ph:
            arch.add_oriented_box(mb, tuple(pc + Vector((0, 0, sill + ph / 2))), u, nn, (w * 0.7, depth * 0.7, ph), M['stone_lt'])
            # the name plaque below the niche, on the wall face
            pq = c + nn * (T / 2 + 0.03) + Vector((0, 0, max(sill - 0.25, 0.12)))
            arch.add_oriented_box(mb, tuple(pq), u, nn, (w * 0.55, 0.06, 0.2), M['bone'])
    if lamp:
        lp = c - nn * (T / 2 + depth * 0.2) + Vector((0, 0, sill + h + w * 0.25))
        arch.add_box(mb, tuple(lp + Vector((0, 0, 0.25))), (0.03, 0.03, 0.4), M['iron'])
        arch.add_box(mb, tuple(lp), (0.16, 0.16, 0.2), M['soul'])
        stage.point(sc, tuple(lp + nn * 0.5 - Vector((0, 0, 0.2))), 150 if kind == 'champion' else 6, '#5cffd8', radius=0.1)


def build(quality='final', light=None, wide=False):
    sc = stage.reset()
    M = library_hall()
    C = {k: util.coll(k) for k in ('architecture', 'props', 'cloth')}
    marks = {}

    # ------------------------------------------------------------------ the floor: flags, the dais, the runner
    mb = util.MeshBuilder(); rg = util.rng(7001)
    y = -2.0
    while y < Y1 + 0.5:
        ln = rg.uniform(0.6, 1.0); x = -W2 - rg.uniform(0, 0.6)
        while x < W2:
            lw = rg.uniform(0.6, 1.2)
            arch.add_box(mb, (x + lw / 2, y + ln / 2, -0.06 + rg.uniform(-0.01, 0.01)), (lw - 0.03, ln - 0.03, 0.12), M['floor'])
            x += lw
        y += ln
    arch.add_box(mb, (0, Y1 / 2 - 2.0, -0.12), (2 * W2 + 2, Y1 + 6, 0.1), M['mortar'])
    arch.add_box(mb, (0, (Y1 - 3.2) / 2 - 1.0, 0.012), (2.0, Y1 - 1.2, 0.024), M['iron'])
    arch.add_box(mb, (0, (Y1 - 3.2) / 2 - 1.0, 0.02), (1.7, Y1 - 1.2, 0.03), M['runner'])          # the runner
    for k, (d, h_) in enumerate(((3.2, 0.2), (2.6, 0.4), (2.0, 0.6))):                                     # the dais steps
        arch.add_box(mb, (0, Y1 - d / 2 + 0.1, h_ / 2), (6.6 - k * 0.8, d, h_), M['stone_lt'])
    mb.build('floor', C['architecture'])

    # ------------------------------------------------------------------ the end wall and its niches
    mb = util.MeshBuilder()
    # review 1303: every opening is placed in world x + OX, so the great niche is centred and the sills sit under
    # their openings (they were all 0.7 m to the left, which clipped the left niche and showed its side wall)
    big = Opening(OX, 0.6, GW, 4.6, 'passage', arch='pointed', frame=0.3)
    side = [Opening(OX + sx * SX, 0.25, SW, 2.6, 'passage', arch=True, frame=0.2) for sx in (-1, 1)]   # wide: beasts too
    relic = [Opening(OX + s, RZ, 0.8, 0.6, 'passage', arch=True, frame=0.14) for s in RS]
    arch.masonry_wall(mb, (-W2 - T / 2, Y1 + T / 2), (W2 + T / 2, Y1 + T / 2), 0, H, T, M, seed=7010,
                      openings=[big] + side + relic, cap=False, snow=False, quoins=False)
    nn = (0, -1)
    niche(mb, sc, M, (0, Y1 + T / 2, 0), (1, 0), nn, GW, 4.6, 0.6, 1.4, 7011, kind='champion')
    marks['niche_great'] = (0, Y1 + T + 1.4 * 0.45, 0.6 + 0.35)          # the plinth top, inside the niche
    for sx in (-1, 1):
        niche(mb, sc, M, (sx * SX, Y1 + T / 2, 0), (1, 0), nn, SW, 2.6, 0.25, 1.2, 7012 + sx, kind='champion')
        marks['niche_end_' + ('l' if sx < 0 else 'r')] = (sx * SX, Y1 + T + 1.2 * 0.45, 0.25 + 0.35)
    for i, s in enumerate(RS):
        niche(mb, sc, M, (s, Y1 + T / 2, 0), (1, 0), nn, 0.8, 0.6, RZ, 0.5, 7020 + i, lamp=False, plinth=False, kind='relic')
        arch.add_box(mb, (s, Y1 - 0.1, RZ - 0.1), (1.05, 0.35, 0.12), M['stone_lt'])                    # its little sill
        stage.point(sc, (s, Y1 - 0.2, RZ + 0.6), 5, '#5cffd8', radius=0.05)
        marks[f'relic_{i}'] = (s, Y1 + 0.1, RZ)
    # the tympanum above the cornice, filling the vault's pointed end, with the rose window
    prof = pointed_profile(12)
    arch.add_vprism(mb, (0, Y1 + T / 2, 0), (1, 0), (0, 1), [(x, z) for x, z in prof], T, M['stone'])
    rz, rr = H + 3.0, 1.7
    seg = 24
    vs = [(0, Y1 - 0.02, rz)] + [(math.cos(2 * math.pi * i / seg) * rr, Y1 - 0.02, rz + math.sin(2 * math.pi * i / seg) * rr) for i in range(seg)]
    mb.add(vs, [(0, i + 1, (i + 1) % seg + 1) for i in range(seg)], M['rose'])
    for i in range(8):                                                                                     # tracery
        a = 2 * math.pi * i / 8
        seg_box(mb, (0, Y1 - 0.08, rz), (math.cos(a) * rr, Y1 - 0.08, rz + math.sin(a) * rr), 0.09, 0.09, M['stone_lt'], up=(0, 1, 0))
    for i in range(seg):
        a0, a1 = 2 * math.pi * i / seg, 2 * math.pi * (i + 1) / seg
        seg_box(mb, (math.cos(a0) * rr, Y1 - 0.1, rz + math.sin(a0) * rr), (math.cos(a1) * rr, Y1 - 0.1, rz + math.sin(a1) * rr), 0.22, 0.2, M['stone_lt'], up=(0, 1, 0))
        seg_box(mb, (math.cos(a0) * rr * .4, Y1 - 0.08, rz + math.sin(a0) * rr * .4), (math.cos(a1) * rr * .4, Y1 - 0.08, rz + math.sin(a1) * rr * .4), 0.08, 0.08, M['stone_lt'], up=(0, 1, 0))
    mbc = util.MeshBuilder()
    for k, (bx, cl) in enumerate(zip((-4.5, -2.8, 2.8, 4.5), ('cloth_grey', 'cloth_russet', 'cloth_crimson', None))):
        top = (bx, Y1 - 0.15, 11.4)
        arch.add_box(mb, (bx, Y1 - 0.1, 11.45), (1.5, 0.08, 0.08), M['iron'])                               # the banner pole
        arch.add_box(mb, (bx, Y1 + 0.05, 11.7), (0.12, 0.3, 0.5), M['iron'])                                # its wall bracket
        if cl: props.banner(mbc, top, 1.2, 3.0, (0, -1), M, mat=cl, seed=7050 + k)
        marks[f'banner_{k}'] = (bx, Y1 - 0.25, 11.4)
    mbc.build('banners', C['cloth'])
    stage.area(sc, (0, Y1 + 0.6, rz), (math.radians(90), 0, 0), 3.0, 260, '#9ab8f0', group='moon', name='rose_light', spread=70)
    mb.build('end_wall', C['architecture'])

    # ------------------------------------------------------------------ the side walls: champion niches, banners
    mb = util.MeshBuilder()
    for sx in (-1, 1):
        p0, p1 = ((-W2 - T / 2, -3.0), (-W2 - T / 2, Y1 + T)) if sx < 0 else ((W2 + T / 2, Y1 + T), (W2 + T / 2, -3.0))
        arch.masonry_wall(mb, p0, p1, 0, H, T, M, seed=7030 + sx, cap=False, snow=False, quoins=False)
        # cornice and wall shafts (the vault's ribs come down onto them)
        arch.add_box(mb, (sx * (W2 - 0.1), Y1 / 2 - 1.5, H + 0.12), (0.5, Y1 + 3.0, 0.24), M['stone_lt'])
        for yy in (5.7, 8.7, Y1 - 0.25):
            arch.add_box(mb, (sx * (W2 - 0.12), yy, H / 2), (0.36, 0.42, H), M['stone_lt'])
            arch.add_box(mb, (sx * (W2 - 0.18), yy, 0.2), (0.6, 0.6, 0.4), M['stone_lt'])
        # a soul sconce on each side wall near the end
        sp = Vector((sx * (W2 - 0.05), 10.4, 3.6)); nrm = Vector((-sx, 0, 0))
        arch.add_box(mb, tuple(sp), (0.12, 0.2, 0.3), M['iron'])
        arch.add_box(mb, tuple(sp + nrm * 0.25 + Vector((0, 0, 0.1))), (0.1, 0.1, 0.4), M['iron'])
        arch.add_box(mb, tuple(sp + nrm * 0.25 + Vector((0, 0, 0.32))), (0.14, 0.14, 0.1), M['soul'])
        stage.point(sc, tuple(sp + nrm * 0.6 + Vector((0, 0, 0.6))), 50, '#3cf0c8', radius=0.12)
    mb.build('side_walls', C['architecture'])

    # ------------------------------------------------------------------ the vault: web and transverse ribs
    mb = util.MeshBuilder()
    prof = pointed_profile(14)
    y0, y1 = -3.0, Y1 + 0.2
    vs = []; fs = []
    for x, z in prof: vs += [(x, y0, z), (x, y1, z)]
    for i in range(len(prof) - 1): fs.append((2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1))
    mb.add(vs, fs, M['vault'])
    for yy in (2.7, 5.7, 8.7, Y1 - 0.25):
        for (xa, za), (xb, zb) in zip(prof[:-1], prof[1:]):
            seg_box(mb, (xa * 0.97, yy, za - 0.15), (xb * 0.97, yy, zb - 0.15), 0.4, 0.35, M['stone_lt'], up=(0, 1, 0))
    mb.build('vault', C['architecture'])

    # ------------------------------------------------------------------ soul-fire braziers and hanging censers
    mb = util.MeshBuilder(); rgf = util.rng(7060)
    for sx in (-1, 1):
        P = Vector((sx * 2.0, 5.0, 0.0))
        for a in range(3):
            ang = a * 2 * math.pi / 3
            arch.add_box(mb, tuple(P + Vector((math.cos(ang) * .22, math.sin(ang) * .22, 0.5))), (0.07, 0.07, 1.0), M['iron'])
        segn = 12; r0, r1 = 0.25, 0.42; z0, z1 = 0.9, 1.2
        vs = [(P.x + math.cos(2 * math.pi * i / segn) * r, P.y + math.sin(2 * math.pi * i / segn) * r, z) for r, z in ((r0, z0), (r1, z1)) for i in range(segn)]
        mb.add(vs, [(i, (i + 1) % segn, segn + (i + 1) % segn, segn + i) for i in range(segn)] + [tuple(range(segn - 1, -1, -1))], M['iron'])
        arch.add_box(mb, (P.x, P.y, z1 - 0.08), (0.55, 0.55, 0.1), M['soul_ember'])
        arch.add_box(mb, (P.x, P.y, z1 + 0.02), (0.5, 0.5, 0.12), M['soul'])          # the soul fire's bed; flames are a live layer
        stage.point(sc, (P.x, P.y - 0.3, z1 + 0.6), 140, '#3cf0c8', radius=0.25)
        marks['brazier_' + ('l' if sx < 0 else 'r')] = (P.x, P.y, z1 + 0.3)
    mb.build('braziers', C['props'])

    # world: near black, a faint cold fill
    # a faint cold fill from the moon through high windows behind the viewer, so the end wall reads
    stage.area(sc, (0, 1.0, 12.0), (math.radians(62), 0, 0), 6.0, 450, '#8aa4e0', group='moon', name='fill', spread=90)
    stage.world_sky(sc, zenith='#05060c', horizon='#080a14', strength=0.4, ground='#05060a')
    for i, o in enumerate(sorted(bpy.data.objects, key=lambda o: o.name)):
        o.pass_index = i + 1
    global OPENINGS
    OPENINGS = {'niche_great': big, 'niche_end_l': side[0], 'niche_end_r': side[1]}
    return sc, M, marks


def run():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--scale', type=int, default=1); ap.add_argument('--samples', type=int, default=32)
    ap.add_argument('--out', default='out/mausoleum_hall.png'); ap.add_argument('--passes', action='store_true')
    ap.add_argument('--save', default=''); ap.add_argument('--marks', default='')
    ap.add_argument('--cam', default='0,1.2,2.2,0.17')       # x, y, z, shift_y
    ap.add_argument('--lens', type=float, default=24.0)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    t = time.time()
    sc, M, marks = build()
    cx, cy, cz, shy = (float(v) for v in a.cam.split(','))
    cam = stage.camera(sc, (cx, cy, cz), (cx, cy + 10, cz), lens=a.lens)
    cam.data.sensor_fit = 'HORIZONTAL'
    cam.data.sensor_width = 36; cam.data.shift_y = shy
    stage.render_settings(sc, VW * a.scale, VH * a.scale, samples=a.samples)
    print('build', round(time.time() - t, 1), 's')
    mk = {}
    for nm, p in marks.items():
        x, y, z = stage.project(sc, cam, p); mk[nm] = [round(x / a.scale, 1), round(y / a.scale, 1)]
        print(f'{nm:14s} -> px ({mk[nm][0]:6.1f}, {mk[nm][1]:6.1f})')
    # review 1303: a champion is drawn only where its niche's opening shows (the wall clips it). The outline of each
    # opening's front face goes into the marks json as a polygon; tools/hall_clip.py turns it into the clip mask.
    for nm, o in OPENINGS.items():
        zs = [o.z + (o.top() - o.z) * i / 64 for i in range(65)]
        pts = [(o.s - OX + o.half_width_at(z), z) for z in zs] + [(o.s - OX - o.half_width_at(z), z) for z in reversed(zs)]
        mk[nm + '_poly'] = [[round(c / a.scale, 2) for c in stage.project(sc, cam, (x, Y1, z))[:2]] for x, z in pts]
    if a.marks: json.dump(mk, open(a.marks, 'w'), indent=1)
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    if a.passes:
        stage.enable_passes(sc); sc.render.filepath = a.out
    else:
        sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')


if __name__ == '__main__':
    run()
