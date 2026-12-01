"""The necromancer's crypt as a 3D model, rendered as the game's 'crypt' sprite (150x170, drawn at world x -64,
bottom at y 470, on top of every stage backdrop).

It is lit by its own rig (cool key, jade glow from the door, windows and runes, a rim light), with a transparent
background and no ground, so it never takes the backdrop's shadows and pops off any stage. The camera is the
backdrop camera (level44) widened to the left, so its perspective matches the stages exactly.

Layout (metres, local frame before the yaw): the facade faces -Y. The whole crypt is turned so the door faces the
battlefield (to the right and toward the camera)."""
import sys, math, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import bpy
import numpy as np
from mathutils import Vector, Matrix
from lib import stage, mats, arch, util
from lib.arch import Opening

SPRITE = dict(x=-64, w=150, bottom=470, h=170)        # game contract (atlas 'crypt', render/scene.ts)
EXTRA_L = int(os.environ.get('NI3D_EXTRA_L', 64))      # widen the backdrop frame by this many px on the left


def crypt_materials():
    mk = mats.make
    M = {}
    M['stone'] = mk('crypt_stone', [(0.2, '#4f4a5f'), (0.5, '#5f5971'), (0.8, '#565166')], 'stone_dark', scale=1.3,
                    rough=0.9, grime=(1.4, 0.3), island=0.2, island_hue=0.015)
    M['trim'] = mk('crypt_trim', [(0.25, '#79738a'), (0.6, '#8b859c'), (0.9, '#817b92')], 'stone', scale=1.6, rough=0.85,
                   island=0.12)
    M['mortar'] = mk('crypt_mortar', [(0.3, '#25282f'), (0.7, '#2d3038')], 'stone_dark', scale=2.0, rough=0.95)
    M['slate'] = mk('crypt_slate', [(0.2, '#28243a'), (0.55, '#322d46'), (0.85, '#2c283f')], 'slate', scale=2.0,
                    rough=0.55, island=0.16, island_hue=0.01)
    M['iron'] = mk('crypt_iron', [(0.3, '#1f2226'), (0.7, '#2b2f35')], 'iron', scale=3.0, rough=0.5, metallic=0.6)
    M['bone'] = mk('crypt_bone', [(0.3, '#b9b3a2'), (0.7, '#cfc8b5')], 'bone', scale=4.0, rough=0.7)
    M['jade'] = mats.emissive('crypt_jade', None, 9.0, 'glass', gradient=('#12b07c', '#a6ffe2'))
    M['jade_dim'] = mats.emissive('crypt_jade_dim', None, 3.5, 'glass', gradient=('#0d7a58', '#56f0bd'))
    M['void'] = mk('crypt_void', [(0.5, '#06110d')], 'glass', rough=1.0)
    # the door opening: a glowing plane with its own class, so the converter can cut it out for the animated portal
    M['portal'] = mats.emissive('crypt_portal', None, 9.0, 'portal', gradient=('#12b07c', '#a6ffe2'))
    # kit compatibility (opening_dressing / roofs ask for these)
    M['snow'] = M['trim']; M['glass'] = M['jade']; M['glass_dark'] = M['void']; M['wood'] = M['iron']
    M['plaster'] = M['stone']; M['stone_dark'] = M['stone']; M['timber'] = M['mortar']
    return M


def skull(mb, c, s, M, facing=(0, -1)):
    """a small carved skull (cranium, cheek block, jaw, two dark sockets) facing `facing` (XY)"""
    f = Vector((facing[0], facing[1], 0)).normalized(); side = Vector((-f.y, f.x, 0)); C = Vector(c)
    bm = util.bevel_box_bm((1, 1, 1), 0.2, 2)
    import bmesh
    bmesh.ops.subdivide_edges(bm, edges=bm.edges[:], cuts=1, use_grid_fill=True)
    for v in bm.verts:                      # round the box into a cranium
        p = v.co.normalized() * 0.5; v.co = p
    rot = Matrix((side, f, Vector((0, 0, 1)))).transposed().to_4x4()
    mb.add_bm(bm, M['bone'], Matrix.Translation(C + Vector((0, 0, s * 0.15))) @ rot @ Matrix.Diagonal((s, s * 0.95, s * 0.9, 1)))
    arch.add_oriented_box(mb, tuple(C - Vector((0, 0, s * 0.32)) + f * s * 0.12), side, f, (s * 0.62, s * 0.5, s * 0.3), M['bone'])
    for sx in (-1, 1):
        e = C + side * sx * s * 0.2 + f * s * 0.42 + Vector((0, 0, s * 0.08))
        arch.add_oriented_box(mb, tuple(e), side, f, (s * 0.24, s * 0.12, s * 0.22), M['void'])


def hooded_statue(mb, base, M, rot=0.0, h=1.9):
    """a hooded mourner on a pedestal: robe (tapered octagon), hood, folded hands - reads as a silhouette at 12 px"""
    x, y, z = base
    arch.add_box(mb, (x, y, z + 0.35), (0.75, 0.75, 0.7), M['trim'], rz=rot)
    arch.add_box(mb, (x, y, z + 0.74), (0.85, 0.85, 0.1), M['trim'], rz=rot)
    seg = 8; z0 = z + 0.79
    rings = [(0.36, z0), (0.30, z0 + h * 0.45), (0.22, z0 + h * 0.78)]
    vs = []
    for r, zz in rings:
        for i in range(seg):
            a = 2 * math.pi * (i + 0.5) / seg + rot; vs.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.85, zz))
    fs = []
    for k in range(len(rings) - 1):
        for i in range(seg):
            j = (i + 1) % seg; fs.append((k * seg + i, k * seg + j, (k + 1) * seg + j, (k + 1) * seg + i))
    fs.append(tuple(range(seg - 1, -1, -1)))
    mb.add(vs, fs, M['stone'])
    # hood: a squashed, forward-leaning dome
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=0.26)
    mb.add_bm(bm, M['stone'], Matrix.Translation((x, y - 0.04, z0 + h * 0.86)) @ Matrix.Diagonal((1, 1.05, 1.15, 1)))
    # dark face opening
    arch.add_box(mb, (x, y - 0.22, z0 + h * 0.84), (0.2, 0.06, 0.2), M['void'])
    # folded hands holding a little jade lamp
    arch.add_box(mb, (x, y - 0.3, z0 + h * 0.52), (0.26, 0.12, 0.14), M['stone'])
    arch.add_box(mb, (x, y - 0.38, z0 + h * 0.47), (0.1, 0.1, 0.12), M['jade_dim'])


def build(quality=1.0):
    sc = stage.reset()
    M = crypt_materials()
    C = util.coll('crypt')
    mb = util.MeshBuilder()
    W2, D = 2.4, 6.4            # half width, depth of the hall
    P = 0.55                    # plinth height
    H = 4.3                     # wall height above the plinth
    # --- plinth: two courses of big blocks, a projecting cornice, and the front landing
    R = util.rng(3)
    for zc, (z0, hh, inset) in enumerate(((0.0, 0.3, 0.0), (0.3, 0.25, 0.08))):
        x = -W2 - 0.7 + inset
        while x < W2 + 0.7 - inset - 0.05:
            L = min(R.uniform(0.7, 1.2), W2 + 0.7 - inset - x)
            arch.add_box(mb, (x + L / 2, -1.6 + inset - 0.0, z0 + hh / 2), (L - 0.03, 0.4, hh - 0.02), M['trim'])
            x += L
    arch.add_box(mb, (0, D / 2 - 0.6, P / 2), (2 * W2 + 1.4, D + 2.0, P), M['stone'])
    arch.add_box(mb, (0, D / 2 - 0.6, P + 0.04), (2 * W2 + 1.55, D + 2.15, 0.09), M['trim'])
    # front steps down from the landing (they reach the ground in front of the plinth)
    arch.stair(mb, (0, -3.05, 0), (0, 1), 2.6, 3, P / 3, 0.42, M, seed=5, cheek=True, cheek_w=0.4, snow=False)
    # --- walls (coursed dark masonry). Door: pointed, open, glowing; side windows: jade lancets
    door = Opening(W2, 0.0, 1.35, 1.9, 'passage', arch='pointed', frame=0.26)
    arch.masonry_wall(mb, (-W2, 0), (W2, 0), P, H, 0.7, M, seed=11, openings=[door], cap=False, snow=False,
                      course=(0.34, 0.44), slen=(0.5, 1.0))
    win = lambda s: Opening(s, 1.2, 0.5, 1.5, 'window', arch='pointed', frame=0.16, mullion=False)
    arch.masonry_wall(mb, (W2, 0), (W2, D), P, H, 0.7, M, seed=12, openings=[win(2.0), win(4.4)], cap=False, snow=False)
    arch.masonry_wall(mb, (-W2, D), (-W2, 0), P, H, 0.7, M, seed=13, openings=[win(2.0), win(4.4)], cap=False, snow=False)
    arch.masonry_wall(mb, (W2, D), (-W2, D), P, H, 0.7, M, seed=14, cap=False, snow=False)
    # door: deep jade-lit void with a carved step, a skull keystone, a rune band and a drip-moulding hood
    zt = P + door.top()
    arch.add_box(mb, (0, 0.02, P + 1.52), (1.34, 0.06, 3.14), M['portal'])
    arch.add_box(mb, (0, 0.2, P + 0.05), (1.4, 0.7, 0.1), M['trim'])
    skull(mb, (0, -0.44, zt + 0.12), 0.34, M)
    for i in range(7):                                   # rune band: short glowing dashes in a dark groove
        s = -1.55 + i * 0.52
        if i == 3: continue
        arch.add_box(mb, (s, -0.36, P + 3.45), (0.3, 0.05, 0.07 if i % 2 else 0.11), M['jade'])
    arch.add_box(mb, (0, -0.37, P + 3.45), (3.6, 0.04, 0.2), M['void'])
    # --- buttresses: stepped, at the four corners and mid-sides, crowned with pinnacles
    def buttress(x, y, dx, dy, h1, h2, pin=True):
        arch.add_box(mb, (x, y, P + h1 / 2), (0.6 + abs(dx) * 0.3, 0.6 + abs(dy) * 0.3, h1), M['stone'])
        arch.add_box(mb, (x, y, P + h1 + 0.05), (0.72 + abs(dx) * 0.3, 0.72 + abs(dy) * 0.3, 0.1), M['trim'])
        arch.add_box(mb, (x - dx * 0.08, y - dy * 0.08, P + h1 + (h2 - h1) / 2 + 0.1), (0.46, 0.46, h2 - h1), M['stone'])
        if pin:
            arch.add_box(mb, (x - dx * 0.08, y - dy * 0.08, P + h2 + 0.16), (0.56, 0.56, 0.12), M['trim'])
            arch.pyramid_roof(mb, x - dx * 0.08 - 0.2, y - dy * 0.08 - 0.2, x - dx * 0.08 + 0.2, y - dy * 0.08 + 0.2,
                              P + h2 + 0.22, 1.25, M, seed=int(x * 10 + y), mat='trim', over=0.04, snow_cover=0)
    buttress(-W2 - 0.1, -0.15, -1, -1, 3.0, 4.6)
    buttress(W2 + 0.1, -0.15, 1, -1, 3.0, 4.6)
    buttress(W2 + 0.2, D / 2 + 0.0, 1, 0, 2.6, 3.6, pin=False)
    buttress(-W2 - 0.2, D / 2 + 0.0, -1, 0, 2.6, 3.6, pin=False)
    buttress(W2 + 0.1, D + 0.15, 1, 1, 3.0, 4.2)
    # --- roof: steep dark slate gable, ridge along the depth, stone-filled front gable with a jade rose window
    rz = arch.gable_roof(mb, -W2, 0, W2, D, P + H, 57, M, seed=21, axis='y', over=0.35, mat='slate', snow_cover=0,
                         gable_fill='stone')
    rw = Vector((0, -0.38, P + H + 1.35)); seg = 16; r_in, r_out = 0.55, 0.78
    vs = [tuple(rw + Vector((math.cos(2 * math.pi * i / seg) * r_in, 0, math.sin(2 * math.pi * i / seg) * r_in))) for i in range(seg)]
    mb.add(vs + [tuple(rw)], [(i, (i + 1) % seg, seg) for i in range(seg)][::-1], M['jade'])
    for i in range(seg):
        a0 = 2 * math.pi * i / seg; a1 = 2 * math.pi * (i + 1) / seg
        vv = [tuple(rw + Vector((math.cos(a) * r, -0.05, math.sin(a) * r))) for a, r in ((a0, r_in), (a1, r_in), (a1, r_out), (a0, r_out))]
        vv += [tuple(Vector(p) + Vector((0, -0.14, 0))) for p in vv]
        mb.add(vv, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['trim'])
    for k in range(3):                                   # trefoil-like tracery: 3 bars through the centre
        a = math.pi * k / 3 + math.pi / 2
        d = Vector((math.cos(a), 0, math.sin(a))); q = Vector((-math.sin(a), 0, math.cos(a))); c0 = rw + Vector((0, -0.03, 0))
        vv = [tuple(c0 + d * sl * r_in + q * sw * 0.04 + Vector((0, dy, 0))) for dy in (-0.03, 0.03) for sl, sw in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
        mb.add(vv, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['trim'])
    # gable coping and the apex finial (a cross-less spike with a skull)
    # the coping sits ON the gable: its underside is sunk 0.1 below the roof plane (into the gable wall and the deck),
    # it covers the gable face and the roof overhang in front of it (y -0.5..0.1), and stands 0.22 proud of the slates,
    # so there is no gap between the coping, the slates and the gable wall below it
    t57 = math.tan(math.radians(57)); c57, s57 = math.cos(math.radians(57)), math.sin(math.radians(57))
    for sx in (-1, 1):
        a, b = -0.1, W2 + 0.45                       # |x| from just past the apex to just past the eave overhang
        L = (b - a) / c57; xm = (a + b) / 2
        zp = P + H + (W2 - xm) * t57                 # the roof plane above |x| = xm
        n = Vector((sx * s57, 0, c57))               # the slope's outward normal
        cen = Vector((sx * xm, -0.2, zp)) + n * 0.06
        bm = util.bevel_box_bm((L, 0.6, 0.32), 0.02)
        mb.add_bm(bm, M['trim'], Matrix.Translation(cen) @ Matrix.Rotation(sx * math.radians(57), 4, 'Y'))
        # a kneeler block where the coping meets the eave, so its foot does not end in mid-air
        arch.add_box(mb, (sx * (W2 + 0.2), -0.2, P + H - 0.05), (0.7, 0.62, 0.5), M['trim'])
    skull(mb, (0, -0.48, rz + 0.05), 0.3, M)
    # iron cresting along the ridge: a row of thin spikes (the menacing silhouette of the roofline)
    for i in range(9):
        yy = 0.5 + i * (D - 1.0) / 8
        hh = 0.55 if i % 2 == 0 else 0.35
        arch.add_box(mb, (0, yy, rz + 0.1 + hh / 2), (0.07, 0.07, hh), M['iron'], taper=0.8)
    arch.add_box(mb, (0, D / 2, rz + 0.12), (0.06, D - 0.8, 0.06), M['iron'])
    arch.add_box(mb, (0, -0.4, rz + 0.7), (0.1, 0.1, 1.1), M['iron'], taper=0.7)      # iron spike with a jade orb
    import bmesh
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=6, radius=0.14)
    mb.add_bm(bm, M['jade'], Matrix.Translation((0, -0.4, rz + 1.3)))
    # --- bell tower at the back left: square, two stages, open belfry glowing, tall spire
    tx, ty, tw = -W2 + 0.9, D - 0.9, 2.0
    T0 = P
    for (x0, y0, x1, y1) in [((tx - tw / 2, ty - tw / 2), (tx + tw / 2, ty - tw / 2), None, None)]:
        pass
    th = H + 3.2
    sides = [((tx - tw / 2, ty - tw / 2), (tx + tw / 2, ty - tw / 2)), ((tx + tw / 2, ty - tw / 2), (tx + tw / 2, ty + tw / 2)),
             ((tx + tw / 2, ty + tw / 2), (tx - tw / 2, ty + tw / 2)), ((tx - tw / 2, ty + tw / 2), (tx - tw / 2, ty - tw / 2))]
    for i, (a, b) in enumerate(sides):
        ops = [Opening(tw / 2, H + 1.2, 0.55, 1.1, 'window', arch='pointed', frame=0.14, mullion=False)]
        Mt = dict(M); Mt['glass'] = M['jade_dim']      # belfry glows softly: a bright one lights up the roof beside it
        arch.masonry_wall(mb, a, b, T0, th, 0.45, Mt, seed=40 + i, openings=ops, cap=False, snow=False, quoins=True)
    arch.add_box(mb, (tx, ty, T0 + th + 0.08), (tw + 0.3, tw + 0.3, 0.16), M['trim'])
    arch.pyramid_roof(mb, tx - tw / 2 + 0.05, ty - tw / 2 + 0.05, tx + tw / 2 - 0.05, ty + tw / 2 - 0.05, T0 + th + 0.16, 3.2, M,
                      seed=44, mat='slate', over=0.12, snow_cover=0)
    arch.add_box(mb, (tx, ty, T0 + th + 3.6), (0.07, 0.07, 0.9), M['iron'])
    # --- hooded mourners flanking the steps
    hooded_statue(mb, (-1.75, -2.2, 0), M, rot=0.0)
    hooded_statue(mb, (1.75, -2.2, 0), M, rot=0.0)
    ob = mb.build('crypt', C, pass_index=1)
    util.add_modifier_bevel(ob, 0.012)
    # --- the yaw: the door turns toward the battlefield (right) and the camera
    piv = bpy.data.objects.new('crypt_pivot', None); C.objects.link(piv)
    ob.parent = piv
    return sc, M, C, piv, ob


def lights(sc, piv, key_side='left'):
    """key_side: where the key light comes from, seen from the camera. 'left' lights the front and the left side
    (right for a crypt turned toward the battlefield, which shows its left side); 'right' lights the front and the
    right side (right for the square view, which shows the right side going back into the scene)."""
    k = 1 if key_side == 'left' else -1
    stage.world_sky(sc, zenith='#121a2c', horizon='#28324a', strength=1.0, ground='#141a24')
    # key from the front, a cold rim from behind on the far side, a faint fill from the other front side
    # the square view keeps the key nearer the front, so the front stays the brightest face and the side a mid tone
    key_az = -50 if k == 1 else 12
    stage.sun(sc, (math.radians(55), 0, math.radians(key_az)), 4.5, '#d2dcf5', angle_deg=3, group='moon', name='key')
    stage.sun(sc, (math.radians(62), 0, math.radians(-150 * k)), 2.4, '#9fb6f0', angle_deg=4, group='sky', name='rim')
    stage.sun(sc, (math.radians(50), 0, math.radians(60 * k)), 0.8, '#7d8fbf', angle_deg=10, group='sky', name='fill')
    lights_points(sc, piv)


def lights_moon(sc, piv, px, py, F=520 * 40 / 36.0, horizon=140.0, key=4.5, front=1.4):
    """the crypt's own rig, but with the key coming from the stage's moon (its pixel in the 520 frame, as
    scenes/frostgrave.aim_moon), so the crypt's own shading and shadows agree with the backdrop; a soft front fill
    stands in for the sky so the camera side keeps its detail"""
    d = Vector(((px - 260) / F, 1.0, (horizon - py) / F)).normalized()
    stage.world_sky(sc, zenith='#121a2c', horizon='#28324a', strength=1.0, ground='#141a24')
    k = stage.sun(sc, (0, 0, 0), key, '#d2dcf5', angle_deg=3, group='moon', name='key')
    k.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    f = Vector((-0.35, -1.0, 0.9)).normalized()          # from the camera side, a little left and above
    fo = stage.sun(sc, (0, 0, 0), front, '#8fa3d6', angle_deg=12, group='sky', name='fill')
    fo.rotation_euler = f.to_track_quat('Z', 'Y').to_euler()
    print(f'moon key from px ({px:.0f}, {py:.0f}): direction {tuple(round(v, 3) for v in d)}')
    lights_points(sc, piv)


def lights_points(sc, piv):
    bpy.context.view_layer.update()
    m = piv.matrix_world; k = piv.scale[0] ** 2          # light falloff: watts scale with the model's size squared
    for loc, w, r in (((0, 0.25, 1.5), 120, 0.4), ((0, -1.1, 1.0), 40, 0.5), ((0, -3.2, 0.8), 16, 0.6)):
        stage.point(sc, tuple(m @ Vector(loc)), w * k, '#3cffbe', radius=r * piv.scale[0], group='warm', name='jade')


# Camera presets for the crypt. 'level44' is the stage camera every 3D backdrop uses (level, verticals stay vertical,
# horizon at screen row ~140, vanishing point x 260). The others are there to compare: an eye-level camera, the
# HD-2D pitched one, a high one, and a true orthographic view at 30 degrees (pixel-art "isometric").
CAMS = {
    'low':     dict(loc=(0, -24.0, 9.0), target=(0, 100, 9.0), lens=34, shift=(0.0, 0.058)),
    'level44': dict(loc=(0, -33.0, 18.2), target=(0, 100, 18.2), lens=40, shift=(0.0, -0.192)),
    'pitched': dict(loc=(0, -42.0, 34.0), lens=56, pitch_for_lane=True),
    'high':    dict(loc=(0, -34.0, 52.0), lens=56, pitch_for_lane=True),
    'iso30':   dict(ortho_elev=30.0),
}


def camera(sc, scale, name='level44'):
    """a stage camera, with the frame widened EXTRA_L px to the left at the same pixel scale"""
    W0, H0 = 520, 480; W1 = W0 + EXTRA_L
    c = CAMS[name]
    if 'ortho_elev' in c:
        e = math.radians(c['ortho_elev']); ppu = 16.8               # level44's pixels per metre at the crypt
        lane = Vector((0, 6.8, 0)); back = Vector((0, -math.cos(e), math.sin(e))); up = Vector((0, math.sin(e), math.cos(e)))
        aim = lane + up * ((413 - H0 / 2) / ppu)                    # puts the lane centre on screen row 413
        cam = stage.camera(sc, tuple(aim + back * 90), tuple(aim), ortho=W0 / ppu, shift=(0, 0))
        sy = 0.0
    elif c.get('pitch_for_lane'):
        f = W0 * c['lens'] / 36.0
        lx, ly, lz = c['loc']; dist = 6.8 - ly
        theta = math.atan2(lz, dist) - math.atan((413 - H0 / 2) / f)
        cam = stage.camera(sc, c['loc'], (0, ly + 100 * math.cos(theta), lz - 100 * math.sin(theta)), lens=c['lens'])
        sy = 0.0
    else:
        cam = stage.camera(sc, c['loc'], c['target'], lens=c['lens'], shift=c['shift'])
        sy = c['shift'][1]
    cd = cam.data
    if cd.type == 'ORTHO': cd.ortho_scale *= W1 / W0
    else: cd.sensor_width = 36 * W1 / W0
    cd.shift_x = -(EXTRA_L / 2) / W1; cd.shift_y = sy * W0 / W1
    sc.render.resolution_x = W1 * scale; sc.render.resolution_y = H0 * scale
    return cam


def place(piv, x, y, yaw_deg, scale=1.0):
    piv.location = (x, y, 0); piv.rotation_euler = (0, 0, math.radians(yaw_deg)); piv.scale = (scale, scale, scale)
    bpy.context.view_layer.update()


def project_bbox(sc, cam, ob, scale):
    from bpy_extras.object_utils import world_to_camera_view
    W1 = (520 + EXTRA_L); xs = []; ys = []
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); me = eo.to_mesh()
    mw = ob.matrix_world
    for v in list(me.vertices)[::7]:
        p = world_to_camera_view(sc, cam, mw @ v.co); xs.append(p.x * W1 - EXTRA_L); ys.append((1 - p.y) * 480)
    eo.to_mesh_clear()
    return min(xs), max(xs), min(ys), max(ys)


if __name__ == '__main__':
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--scale', type=int, default=4); ap.add_argument('--samples', type=int, default=64)
    ap.add_argument('--out', default='out/crypt.exr'); ap.add_argument('--passes', action='store_true')
    ap.add_argument('--x', type=float, default=-17.5); ap.add_argument('--y', type=float, default=-1.0)
    ap.add_argument('--yaw', type=float, default=40.0); ap.add_argument('--save', default='')
    ap.add_argument('--size', type=float, default=0.62, help='model scale: the sprite box is fixed at 150x170 px')
    ap.add_argument('--full', action='store_true', help='render the whole widened frame, not just the sprite box')
    ap.add_argument('--fit', action='store_true'); ap.add_argument('--right', type=float, default=84)
    ap.add_argument('--foot', type=float, default=469)
    ap.add_argument('--cam', default='level44', choices=sorted(CAMS))
    ap.add_argument('--key', default='auto', choices=('auto', 'left', 'right'), help='key light side; auto: right below 20 deg of turn')
    ap.add_argument('--height', type=float, default=0, help='with --fit: resize the model to this bbox height in px')
    ap.add_argument('--box', default='', help='sprite box x,top,w,h in world px (default: the game sprite box)')
    ap.add_argument('--moon', default='', help='px,py of the stage moon in the 520 frame: aim the key light from it')
    ap.add_argument('--key-strength', type=float, default=4.5); ap.add_argument('--front', type=float, default=1.4)
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    t = time.time()
    sc, M, C, piv, ob = build()
    place(piv, a.x, a.y, a.yaw, a.size)
    if a.moon:
        mx, my = (float(v) for v in a.moon.split(',')); lights_moon(sc, piv, mx, my, key=a.key_strength, front=a.front)
    else:
        lights(sc, piv, a.key if a.key != 'auto' else ('right' if a.yaw < 20 else 'left'))
    cam = camera(sc, a.scale, a.cam)
    stage.render_settings(sc, (520 + EXTRA_L) * a.scale, 480 * a.scale, samples=a.samples)
    sc.render.film_transparent = True
    if a.fit:   # move (and optionally resize) the model so its right edge and its foot land on the requested pixels
        size = a.size
        for _ in range(10):
            x0, x1, y0, y1 = project_bbox(sc, cam, ob, a.scale)
            if a.height: size *= (a.height / max(1.0, y1 - y0)) ** 0.9
            px, py = piv.location.x, piv.location.y
            place(piv, px, py, a.yaw, size); r0 = project_bbox(sc, cam, ob, a.scale)
            place(piv, px + 0.25, py, a.yaw, size); rx = project_bbox(sc, cam, ob, a.scale)
            place(piv, px, py + 0.25, a.yaw, size); ry = project_bbox(sc, cam, ob, a.scale)
            J = [[(rx[1] - r0[1]) / 0.25, (ry[1] - r0[1]) / 0.25], [(rx[3] - r0[3]) / 0.25, (ry[3] - r0[3]) / 0.25]]
            ex, ey = a.right - r0[1], a.foot - r0[3]
            det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
            dx = (ex * J[1][1] - J[0][1] * ey) / det; dy = (J[0][0] * ey - ex * J[1][0]) / det
            place(piv, px + dx, py + dy, a.yaw, size)
        print(f'fitted pivot at x {piv.location.x:.2f}  y {piv.location.y:.2f}  size {size:.3f}')
        for o in [o for o in sc.objects if o.type == 'LIGHT' and o.data.type == 'POINT']: bpy.data.objects.remove(o)
        lights_points(sc, piv)
    x0, x1, y0, y1 = project_bbox(sc, cam, ob, a.scale)
    print(f'build {time.time() - t:.1f}s; crypt bbox in world px: x {x0:.0f}..{x1:.0f}  y {y0:.0f}..{y1:.0f}'
          f'  (sprite box x {SPRITE["x"]}..{SPRITE["x"] + SPRITE["w"]}, y {SPRITE["bottom"] - SPRITE["h"]}..{SPRITE["bottom"]})')
    if not a.full:   # render only the sprite box
        W1 = 520 + EXTRA_L
        bx = dict(SPRITE)
        if a.box:
            X, T, Wb, Hb = (float(v) for v in a.box.split(',')); bx = dict(x=X, w=Wb, bottom=T + Hb, h=Hb)
        sx0 = (bx['x'] + EXTRA_L) / W1; sx1 = (bx['x'] + bx['w'] + EXTRA_L) / W1
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = sx0, sx1
        sc.render.border_min_y = 1 - bx['bottom'] / 480; sc.render.border_max_y = 1 - (bx['bottom'] - bx['h']) / 480
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    if a.passes:
        stage.enable_passes(sc); sc.render.filepath = a.out
    else:
        sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')
