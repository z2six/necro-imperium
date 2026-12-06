"""The crypt grounds in 3D, in the crypt's own frame (owner, 6 December 2026: everything in the battle scene is built in
3D like the crypt; only what plays a part in the battle stays; the borderline pieces sit on, in or next to the crypt).

The crypt is built and placed exactly as the Frostgrave production crypt (MADD 2.6: x -13.02, y 3.5, yaw 90, size 1.3,
moon 160,22.1, front 2.6). Every piece is a child of the crypt's pivot, so it is modelled in the crypt's local metres:
the door faces local -Y (screen right), local -X faces the camera, local +Y is behind the crypt (screen left).

Each piece is rendered on its own with the crypt as a holdout (so the crypt hides what stands behind it and still casts
its shadow on the piece), cropped to the piece, as multipass EXR for pixel/sprite.py; a second cheap render with a
shadow catcher gives the piece's moon shadow on the ground. Lane pieces (bone wall segments, corpse, grave mound) are
rendered without the crypt at a mid-lane spot.

usage: blender -b --factory-startup --python scenes/crypt_grounds3d.py -- --out <abs dir> [--scale 4] [--samples 128]
       [--only id,id] [--layout]   (--layout: one full-frame RGBA render of crypt + every piece, for placing)
writes <out>/<id>.exr, <out>/<id>_sh.png and <out>/manifest.json (each piece's box in backdrop pixels)"""
import sys, os, math, json, time
os.environ.setdefault('NI3D_EXTRA_L', '260')           # the frame reaches backdrop x 0 (the graveyard left of the crypt)
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy, bmesh
from mathutils import Vector, Matrix
from lib import stage, mats, arch, util
from scenes import crypt as CR

EXTRA_L = CR.EXTRA_L
W1 = 520 + EXTRA_L
BG0 = 260                       # backdrop x of world x 0 (1040-wide Frostgrave)


# ---------------------------------------------------------------- helpers
def disc_ring(mb, c, r0, r1, z0, z1, n, mat, a0=0.0, a1=2 * math.pi, gap=0.0):
    """n curved slabs between radii r0..r1, from angle a0 to a1, each a closed prism"""
    cx, cy = c
    for i in range(n):
        s0 = a0 + (a1 - a0) * i / n + gap / 2; s1 = a0 + (a1 - a0) * (i + 1) / n - gap / 2
        k = 3; ring = []
        for j in range(k + 1):
            a = s0 + (s1 - s0) * j / k; ring.append((math.cos(a), math.sin(a)))
        pts = [(cx + r1 * u, cy + r1 * v) for u, v in ring] + [(cx + r0 * u, cy + r0 * v) for u, v in ring[::-1]]
        arch.add_prism(mb, pts, z0, z1, mat)


def cyl(mb, c, r, z0, z1, mat, seg=10, r_top=None):
    x, y = c; rt = r if r_top is None else r_top
    vs = [(x + math.cos(2 * math.pi * i / seg) * r, y + math.sin(2 * math.pi * i / seg) * r, z0) for i in range(seg)]
    vs += [(x + math.cos(2 * math.pi * i / seg) * rt, y + math.sin(2 * math.pi * i / seg) * rt, z1) for i in range(seg)]
    fs = [tuple(range(seg - 1, -1, -1)), tuple(range(seg, 2 * seg))]
    fs += [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)]
    mb.add(vs, fs, mat)


def ball(mb, c, r, mat, sq=(1, 1, 1), seg=8):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2 + 1), radius=r)
    mb.add_bm(bm, mat, Matrix.Translation(c) @ Matrix.Diagonal((*sq, 1)))


def rod(mb, a, b, w, mat, w2=None):
    """a square beam from point a to point b (a bone, a stake, a pole); w2 tapers it toward b"""
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if L < 1e-6: return
    n = d.normalized(); up = Vector((0, 0, 1)) if abs(n.z) < 0.95 else Vector((1, 0, 0))
    u = n.cross(up).normalized(); v = n.cross(u)
    w2 = w if w2 is None else w2
    vs = []
    for t, ww in ((0, w), (1, w2)):
        c = a + d * t
        for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1)): vs.append(tuple(c + u * su * ww / 2 + v * sv * ww / 2))
    mb.add(vs, [(0, 1, 2, 3)[::-1], (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)


def bone(mb, a, b, w, M):
    """a long bone: a shaft with two knobbed ends"""
    a, b = Vector(a), Vector(b)
    rod(mb, a, b, w, M['bone'])
    for p in (a, b): ball(mb, p, w * 0.95, M['bone'], seg=6)


def flame(mb, c, h, r, M):
    """a soul fire: three stacked tapering emissive cones, twisted, the core brightest"""
    x, y, z = c
    cyl(mb, (x, y), r, z, z + h, M['jade_flame'], seg=7, r_top=0.02)
    cyl(mb, (x + r * 0.25, y - r * 0.2), r * 0.6, z, z + h * 1.25, M['jade_flame'], seg=6, r_top=0.01)
    cyl(mb, (x - r * 0.3, y + r * 0.1), r * 0.55, z, z + h * 0.8, M['jade'], seg=6, r_top=0.01)


# ---------------------------------------------------------------- the pieces (local crypt metres)
def circle(mb, M, c):
    """the Summoning Circle: a sunken ring of dark flags round a glowing jade ring and rune marks, the necromancer at its
    heart (it lies on the ground: units walk over it)"""
    cx, cy = c
    disc_ring(mb, (cx, cy), 1.55, 2.05, 0.0, 0.07, 14, M['stone'], gap=0.05)
    disc_ring(mb, (cx, cy), 1.38, 1.55, 0.0, 0.045, 24, M['jade'], gap=0.0)
    disc_ring(mb, (cx, cy), 0.55, 1.38, 0.0, 0.05, 10, M['mortar'], gap=0.06)
    disc_ring(mb, (cx, cy), 0.42, 0.55, 0.0, 0.04, 16, M['jade_dim'])
    for i in range(8):                                    # rune dashes between the rings, glowing
        a = 2 * math.pi * (i + 0.5) / 8
        p = Vector((cx + math.cos(a) * 0.97, cy + math.sin(a) * 0.97, 0.06)); t = Vector((-math.sin(a), math.cos(a), 0))
        arch.add_oriented_box(mb, tuple(p), t, Vector((0, 0, 1)), (0.34 if i % 2 else 0.22, 0.09, 0.03), M['jade'])
    for i in range(5):                                    # a five-pointed star's spokes, faint
        a = 2 * math.pi * i / 5
        p = Vector((cx + math.cos(a) * 0.95, cy + math.sin(a) * 0.95, 0.055)); t = Vector((math.cos(a), math.sin(a), 0))
        arch.add_oriented_box(mb, tuple(p), Vector((-t.y, t.x, 0)), Vector((0, 0, 1)), (0.06, 0.8, 0.02), M['jade_dim'])


def menhir(mb, M, p, h, lean=(0.0, 0.0), seed=0, cap=False):
    """a standing stone: a rough tapering slab with a glowing rune carved in its face (toward the circle)"""
    x, y = p; R = util.rng(seed)
    w, d = 0.78 + R.uniform(-0.05, 0.1), 0.55
    segs = 4; vs = []
    for k in range(segs + 1):
        t = k / segs; s = 1 - 0.38 * t
        ox, oy = lean[0] * t * h, lean[1] * t * h
        for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
            j = R.uniform(-0.03, 0.03)
            vs.append((x + ox + sx * w / 2 * s + j, y + oy + sy * d / 2 * s - j, t * h + (R.uniform(0, 0.12) if k == segs else 0)))
    fs = [(0, 1, 2, 3)[::-1], tuple(range(4 * segs, 4 * segs + 4))]
    for k in range(segs):
        b = 4 * k; fs += [(b + i, b + (i + 1) % 4, b + 4 + (i + 1) % 4, b + 4 + i) for i in range(4)]
    mb.add(vs, fs, M['stone'])
    arch.add_box(mb, (x, y, 0.08), (w + 0.25, d + 0.2, 0.16), M['mortar'])
    # the rune on the face that looks at the camera (local -X), a little proud of the slab
    fx = x - d / 2 * 0.9 + lean[0] * 0.45 * h - 0.02
    for a, b in (((0, 0.42), (0, 0.78)), ((-0.1, 0.62), (0.1, 0.5)), ((-0.1, 0.5), (0.1, 0.62))):
        p0 = Vector((fx, y + a[0] + lean[1] * 0.5 * h, a[1] * h)); p1 = Vector((fx, y + b[0] + lean[1] * 0.5 * h, b[1] * h))
        rod(mb, p0, p1, 0.06, M['jade'])
    if cap:
        ball(mb, (x + lean[0] * h, y + lean[1] * h, h + 0.18), 0.13, M['jade'], seg=8)


def brazier(mb, M, p):
    """a jade brazier: a stone pedestal, an iron bowl on three clawed legs, a soul fire"""
    x, y = p
    arch.add_box(mb, (x, y, 0.2), (0.62, 0.62, 0.4), M['trim'])
    arch.add_box(mb, (x, y, 0.52), (0.42, 0.42, 0.26), M['stone'])
    arch.add_box(mb, (x, y, 0.68), (0.56, 0.56, 0.07), M['trim'])
    for i in range(3):
        a = 2 * math.pi * i / 3 + 0.4
        rod(mb, (x + math.cos(a) * 0.24, y + math.sin(a) * 0.24, 0.7), (x + math.cos(a) * 0.36, y + math.sin(a) * 0.36, 1.12), 0.06, M['iron'])
    cyl(mb, (x, y), 0.2, 1.0, 1.2, M['iron'], seg=10, r_top=0.42)
    cyl(mb, (x, y), 0.38, 1.18, 1.21, M['void'], seg=10)
    flame(mb, (x, y, 1.18), 0.7, 0.24, M)
    skull(mb, (x - 0.33, y, 0.52), 0.2, M, facing=(-1, 0))


def skull(mb, c, s, M, facing=(-1, 0), eyes='void'):
    Mx = dict(M); Mx['void'] = M[eyes]
    CR.skull(mb, c, s, Mx, facing=facing)


def banner(mb, M, y=3.2, z_top=4.55):
    """the crypt banner: an iron pole out of the wall above the side buttress, a long dark cloth with a jade-bordered
    skull sigil and a swallow-tail foot, hanging in front of the buttress"""
    x = -CR_W2 - 0.95                               # in front of the side buttress face (local -X faces the camera)
    rod(mb, (-CR_W2 - 0.3, y, z_top + 0.08), (x - 0.12, y, z_top + 0.08), 0.07, M['iron'])
    ball(mb, (x - 0.14, y, z_top + 0.08), 0.07, M['jade'])
    W, Ht = 0.95, 2.4; zb = z_top - Ht
    pts = [(y - W / 2, z_top), (y + W / 2, z_top), (y + W / 2, zb + 0.35), (y, zb + 0.05), (y - W / 2, zb + 0.35)]
    # a slight fold: the cloth bows forward at its middle
    vs = [(x - 0.04 * math.sin(math.pi * (py - (y - W / 2)) / W), py, pz) for py, pz in pts]
    vs += [(vx + 0.05, py, pz) for vx, py, pz in vs]
    n = len(pts)
    fs = [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    mb.add(vs, fs, M['cloth'])
    rod(mb, (x - 0.03, y - W / 2 - 0.05, z_top), (x - 0.03, y + W / 2 + 0.05, z_top), 0.08, M['iron'])
    for zz in (z_top - 0.18,):
        rod(mb, (x - 0.05, y - W / 2 + 0.06, zz), (x - 0.05, y + W / 2 - 0.06, zz), 0.04, M['jade_dim'])
    for s in (-1, 1):
        rod(mb, (x - 0.05, y + s * (W / 2 - 0.06), z_top - 0.16), (x - 0.05, y + s * (W / 2 - 0.06), zb + 0.4), 0.04, M['jade_dim'])
    skull(mb, (x - 0.08, y, z_top - 0.85), 0.36, M, facing=(-1, 0), eyes='jade')


def skull_crown(mb, M):
    """the skull crown on the bell tower: a ring of skulls with jade eyes and iron spikes round the spire's foot"""
    tx, ty, tw = -CR_W2 + 0.9, CR_D - 0.9, 2.0
    z = CR_P + CR_H + 3.2 + 0.16
    h = (tw + 0.3) / 2
    ring = []
    for k in range(4):                                # walk the square cornice, skulls on its four faces
        for t in (-0.6, 0.0, 0.6):
            if k == 0: ring.append(((tx - h - 0.05, ty + t * h), (-1, 0)))
            if k == 1: ring.append(((tx + t * h, ty - h - 0.05), (0, -1)))
            if k == 2: ring.append(((tx + h + 0.05, ty + t * h), (1, 0)))
            if k == 3: ring.append(((tx + t * h, ty + h + 0.05), (0, 1)))
    for (x, y), f in ring:
        skull(mb, (x, y, z + 0.2), 0.34, M, facing=f, eyes='jade')
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = tx + sx * h, ty + sy * h
            rod(mb, (x, y, z), (x + sx * 0.12, y + sy * 0.12, z + 1.0), 0.12, M['iron'], w2=0.01)
    arch.add_box(mb, (tx, ty, z + 0.04), (tw + 0.5, tw + 0.5, 0.08), M['iron'])


def palisade(mb, M, x0=3.2, y0=None, y1=None):
    """a bone palisade along the yard behind the graves: rib stakes curving outward, femur rails lashed with iron,
    a skull on every third stake"""
    y0 = CR_D + 0.8 if y0 is None else y0; y1 = CR_D + 7.4 if y1 is None else y1
    n = 12; R = util.rng(15)
    for i in range(n):
        y = y0 + (y1 - y0) * i / (n - 1); h = 1.6 + R.uniform(-0.15, 0.25) + (0.3 if i % 3 == 0 else 0)
        base = Vector((x0 + R.uniform(-0.08, 0.08), y, 0)); prev = base
        for k in range(1, 5):                          # a rib: curves out toward the camera (local -X) as it rises
            t = k / 4; p = base + Vector((-0.45 * t * t, 0, h * t))
            rod(mb, prev, p, 0.16 * (1 - 0.6 * t) + 0.04, M['bone']); prev = p
        if i % 3 == 0: skull(mb, tuple(prev + Vector((0.0, 0, 0.12))), 0.3, M, facing=(-1, 0), eyes='jade_dim')
    for z in (0.45, 1.05):
        rod(mb, (x0 - 0.02 - 0.05 * z, y0 - 0.2, z), (x0 - 0.02 - 0.05 * z, y1 + 0.2, z), 0.1, M['bone'])
        for i in range(n):
            y = y0 + (y1 - y0) * i / (n - 1)
            arch.add_box(mb, (x0 - 0.06 - 0.05 * z, y, z), (0.12, 0.14, 0.16), M['iron'])


def well(mb, M, c, lv):
    """the Soul Well: a round stone well head brimming with soul light. lv 1: the well head; 2: carved skull rim, two
    posts, a beam and a hanging jade lantern; 3: a four-post canopy with a slate spire like the crypt's, a skull, a
    column of soul light"""
    x, y = c
    disc_ring(mb, (x, y), 0.55, 0.85, 0.0, 0.62, 10, M['stone'], gap=0.03)
    disc_ring(mb, (x, y), 0.5, 0.92, 0.62, 0.74, 10, M['trim'], gap=0.02)
    cyl(mb, (x, y), 0.56, 0.0, 0.56, M['jade'], seg=12)
    cyl(mb, (x, y), 0.95, 0.0, 0.08, M['trim'], seg=12)
    if lv >= 2:
        for i in range(4):
            a = math.pi / 4 + i * math.pi / 2
            skull(mb, (x + math.cos(a) * 0.9, y + math.sin(a) * 0.9, 0.38), 0.24, M, facing=(math.cos(a), math.sin(a)), eyes='jade_dim')
    if lv == 2:
        for s in (-1, 1):
            arch.add_box(mb, (x, y + s * 0.85, 0.95), (0.2, 0.2, 1.9), M['trim'])
        arch.add_box(mb, (x, y, 1.95), (0.24, 2.1, 0.2), M['stone'])
        rod(mb, (x, y, 1.85), (x, y, 1.5), 0.03, M['iron'])
        arch.add_box(mb, (x, y, 1.38), (0.22, 0.22, 0.26), M['jade'])
        arch.add_box(mb, (x, y, 1.53), (0.28, 0.28, 0.05), M['iron'])
    if lv == 3:
        for sx in (-1, 1):
            for sy in (-1, 1):
                arch.add_box(mb, (x + sx * 0.82, y + sy * 0.82, 1.15), (0.22, 0.22, 2.3), M['trim'])
        arch.add_box(mb, (x, y, 2.35), (2.0, 2.0, 0.18), M['trim'])
        arch.pyramid_roof(mb, x - 0.95, y - 0.95, x + 0.95, y + 0.95, 2.44, 1.5, M, seed=71, mat='slate', over=0.12, snow_cover=0)
        skull(mb, (x - 1.0, y, 2.32), 0.3, M, facing=(-1, 0), eyes='jade')
        cyl(mb, (x, y), 0.16, 0.6, 2.2, M['jade_flame'], seg=8, r_top=0.05)
        ball(mb, (x, y, 3.12), 0.12, M['jade'])


def bone_pile(mb, M, c, size, seed, rack=False):
    """a heap of bones: a low earth mound, long bones crossing it, skulls on top"""
    x, y = c; R = util.rng(seed)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    mb.add_bm(bm, M['soil'], Matrix.Translation((x, y, -0.05)) @ Matrix.Diagonal((size, size * 1.1, size * 0.45, 1)))
    for i in range(int(14 * size * size) + 6):
        a = R.uniform(0, 2 * math.pi); r = R.uniform(0, size * 0.9)
        px, py = x + math.cos(a) * r, y + math.sin(a) * r * 1.1
        pz = max(0.04, size * 0.45 * (1 - (r / size) ** 2) ** 0.5 - 0.02)
        b = R.uniform(0, math.pi); L = R.uniform(0.35, 0.7)
        d = Vector((math.cos(b), math.sin(b), R.uniform(-0.25, 0.25))) * L / 2
        bone(mb, Vector((px, py, pz)) - d, Vector((px, py, pz)) + d, 0.07, M)
    for i in range(max(1, int(size * 3))):
        a = R.uniform(0, 2 * math.pi); r = R.uniform(0, size * 0.5)
        px, py = x + math.cos(a) * r, y + math.sin(a) * r
        pz = size * 0.45 * (1 - (r / size) ** 2) ** 0.5 + 0.08
        skull(mb, (px, py, pz), 0.26, M, facing=(-1, R.uniform(-0.6, 0.6)))
    if rack:                                           # a bone-stacking rack: two posts and a crossbar heavy with skulls
        for s in (-1, 1):
            rod(mb, (x + 0.5, y + s * size * 0.9, 0), (x + 0.5, y + s * size * 0.9, 1.8), 0.14, M['iron'])
        rod(mb, (x + 0.5, y - size * 0.95, 1.7), (x + 0.5, y + size * 0.95, 1.7), 0.12, M['iron'])
        for k in range(5):
            yy = y - size * 0.7 + k * size * 1.4 / 4
            rod(mb, (x + 0.5, yy, 1.66), (x + 0.5, yy, 1.45), 0.025, M['iron'])
            skull(mb, (x + 0.5, yy, 1.32), 0.24, M, facing=(-1, 0), eyes='jade_dim')


def grave(mb, M, c, kind, seed):
    mb0 = mb; mb = util.MeshBuilder()      # the headstone is built here, then scaled 1.4x about its foot
    """a grave: a dark earth mound with a jade crack (a corpse is ripening) and a headstone at its head"""
    x, y = c; R = util.rng(seed)
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=5, radius=1.0)
    mb.add_bm(bm, M['soil'], Matrix.Translation((x - 0.4, y, -0.04)) @ Matrix.Diagonal((0.5, 0.45, 0.24, 1)))
    rod(mb, (x - 0.65, y + R.uniform(-0.08, 0.08), 0.15), (x - 0.3, y + R.uniform(-0.08, 0.08), 0.17), 0.035, M['jade_dim'])
    n0 = len(mb.v)
    hx = x + 0.12; lean = R.uniform(-0.08, 0.08)
    if kind == 0:     # a round-topped slab
        pts = [(-0.32, 0), (0.32, 0), (0.32, 0.8)] + [(math.cos(a) * 0.32, 0.8 + math.sin(a) * 0.3) for a in (0.5, 1.0, 1.57, 2.1, 2.6)] + [(-0.32, 0.8)]
        arch.add_vprism(mb, (hx, y, 0), Vector((0, 1, 0)), Vector((-1, 0, 0)), pts, 0.14, M['trim'])
        rod(mb, (hx - 0.08, y - 0.1, 0.62), (hx - 0.08, y + 0.1, 0.62), 0.05, M['jade_dim'])
    elif kind == 1:   # a pointed slab with a skull
        pts = [(-0.3, 0), (0.3, 0), (0.3, 0.75), (0, 1.15), (-0.3, 0.75)]
        arch.add_vprism(mb, (hx, y, 0), Vector((0, 1, 0)), Vector((-1, 0, 0)), pts, 0.16, M['trim'])
        skull(mb, (hx - 0.14, y, 0.62), 0.22, M, facing=(-1, 0), eyes='jade_dim')
    else:             # a small obelisk on a step
        arch.add_box(mb, (hx, y, 0.1), (0.5, 0.5, 0.2), M['stone'])
        arch.add_box(mb, (hx, y, 0.75), (0.3, 0.3, 1.1), M['trim'], taper=0.35)
        arch.pyramid_roof(mb, hx - 0.11, y - 0.11, hx + 0.11, y + 0.11, 1.3, 0.3, M, seed=seed, mat='trim', over=0.0, snow_cover=0)
    hs = 1.0
    for i, v in enumerate(mb.v):
        mb.v[i] = (hx + (v[0] - hx) * hs, y + (v[1] - y) * hs, v[2] * hs) if i >= n0 else v
    for f, m, sm in zip(mb.f, mb.m, mb.smooth):
        mb0.add([mb.v[i] for i in f], [tuple(range(len(f)))], mb.mats[m], sm)


def wall_seg(mb, M, c, k):
    """one bone wall segment (the Bone Wall spell raises a column of eight across the lane): femurs lashed upright,
    a ribcage, skulls; k 0..2 picks the height and its dressing"""
    x, y = c; R = util.rng(40 + k); h = (1.7, 1.9, 2.1)[k]
    for i in range(5):
        yy = y - 0.45 + i * 0.225; hh = h * R.uniform(0.82, 1.0)
        bone(mb, (x + R.uniform(-0.08, 0.08), yy, 0.05), (x + R.uniform(-0.1, 0.1), yy + R.uniform(-0.06, 0.06), hh), 0.1, M)
    for z in (0.5, 1.2):
        bone(mb, (x - 0.12, y - 0.6, z + R.uniform(-0.1, 0.1)), (x - 0.12, y + 0.6, z + R.uniform(-0.1, 0.1)), 0.09, M)
        rod(mb, (x - 0.18, y - 0.2, z), (x - 0.18, y + 0.2, z), 0.05, M['jade_dim'])
    skull(mb, (x - 0.2, y + (0.15 if k == 1 else -0.1), h * 0.62), 0.3, M, facing=(-1, 0), eyes='jade')
    if k == 2: skull(mb, (x - 0.02, y + 0.2, h + 0.08), 0.28, M, facing=(-1, 0), eyes='jade')
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=8, v_segments=4, radius=1.0)
    mb.add_bm(bm, M['soil'], Matrix.Translation((x, y, -0.05)) @ Matrix.Diagonal((0.45, 0.75, 0.16, 1)))


def corpse(mb, M, c):
    """a fallen enemy waiting to be raised: a body in a torn grey cloak lying on its side, an arm out, a dropped blade,
    a soft jade wisp rising from it"""
    x, y = c
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=1.0)
    mb.add_bm(bm, M['cloth_grey'], Matrix.Translation((x, y, 0.18)) @ Matrix.Diagonal((0.32, 0.85, 0.2, 1)))
    ball(mb, (x - 0.04, y - 0.98, 0.18), 0.17, M['bone'], seg=8)
    rod(mb, (x - 0.1, y - 0.5, 0.15), (x - 0.65, y - 0.75, 0.06), 0.11, M['cloth_grey'])
    rod(mb, (x - 0.05, y + 0.75, 0.12), (x - 0.15, y + 1.35, 0.07), 0.13, M['cloth_grey'])
    rod(mb, (x + 0.1, y + 0.75, 0.12), (x + 0.2, y + 1.3, 0.07), 0.13, M['cloth_grey'])
    rod(mb, (x - 0.75, y - 0.2, 0.03), (x - 0.7, y + 0.8, 0.03), 0.07, M['iron'])
    rod(mb, (x - 0.82, y - 0.25, 0.03), (x - 0.62, y - 0.25, 0.03), 0.05, M['iron'])


def mound(mb, M, c):
    """the grave mound a summon rises from: churned earth split by glowing jade cracks, a few stones"""
    x, y = c
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=5, radius=1.0)
    mb.add_bm(bm, M['soil'], Matrix.Translation((x, y, -0.06)) @ Matrix.Diagonal((0.55, 0.85, 0.22, 1)))
    for a, b in (((-0.3, -0.4), (0.0, 0.1)), ((0.0, 0.1), (-0.2, 0.55)), ((0.0, 0.1), (0.3, 0.3))):
        rod(mb, (x + a[0], y + a[1], 0.16), (x + b[0], y + b[1], 0.15), 0.07, M['jade'])
    for p in ((0.4, -0.6), (-0.45, 0.65)):
        arch.add_box(mb, (x + p[0], y + p[1], 0.05), (0.18, 0.2, 0.12), M['stone'])


# ---------------------------------------------------------------- the scene
CR_W2, CR_D, CR_P, CR_H = 2.4, 6.4, 0.55, 4.3
WELL = (3.3, -2.7)              # beside the far front buttress, behind the steps


def materials(M):
    mk = mats.make
    M['cloth'] = mk('grounds_cloth', [(0.3, '#1b1626'), (0.7, '#272033')], 'cloth', scale=3.0, rough=0.95)
    M['cloth_grey'] = mk('grounds_cloth_grey', [(0.3, '#3a3a44'), (0.7, '#4c4b55')], 'cloth', scale=3.0, rough=0.95)
    M['soil'] = mk('grounds_soil', [(0.3, '#34324a'), (0.7, '#45425a')], 'ground', scale=2.5, rough=1.0)
    M['jade_flame'] = mats.emissive('grounds_flame', None, 6.0, 'fire', gradient=('#0f9a6c', '#7dffd2'))
    return M


def ground_local(sc, cam, piv, px, py):
    """the local crypt point on the ground (z 0) under backdrop pixel (px, py)"""
    from bpy_extras.object_utils import world_to_camera_view
    W = W1; ndc = ((px - BG0 + EXTRA_L) / W, 1 - py / 480)
    # walk the ground plane with a small Newton loop on world_to_camera_view
    bpy.context.view_layer.update(); p = Vector((-8.0, 0.0, 0.0))
    for _ in range(40):
        q = world_to_camera_view(sc, cam, p)
        e = Vector((ndc[0] - q.x, ndc[1] - q.y))
        if e.length < 1e-7: break
        dx = world_to_camera_view(sc, cam, p + Vector((0.01, 0, 0))); dy = world_to_camera_view(sc, cam, p + Vector((0, 0.01, 0)))
        J = [[(dx.x - q.x) / 0.01, (dy.x - q.x) / 0.01], [(dx.y - q.y) / 0.01, (dy.y - q.y) / 0.01]]
        det = J[0][0] * J[1][1] - J[0][1] * J[1][0]
        p += Vector(((e.x * J[1][1] - J[0][1] * e.y) / det, (J[0][0] * e.y - e.x * J[1][0]) / det, 0))
    l = piv.matrix_world.inverted() @ p
    return (l.x, l.y)


def bbox_px(sc, cam, ob):
    from bpy_extras.object_utils import world_to_camera_view
    dg = bpy.context.evaluated_depsgraph_get(); eo = ob.evaluated_get(dg); me = eo.to_mesh(); mw = ob.matrix_world
    xs, ys = [], []
    for v in me.vertices:
        p = world_to_camera_view(sc, cam, mw @ v.co); xs.append(p.x * W1 - EXTRA_L + BG0); ys.append((1 - p.y) * 480)
    eo.to_mesh_clear()
    return min(xs), max(xs), min(ys), max(ys)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--out', required=True); ap.add_argument('--scale', type=int, default=4)
    ap.add_argument('--samples', type=int, default=128); ap.add_argument('--only', default='')
    ap.add_argument('--layout', action='store_true')
    ap.add_argument('--save', default='', help='save the built scene (.blend, absolute path)')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:])
    os.makedirs(a.out, exist_ok=True)
    sc, M, C, piv, crypt_ob = CR.build()
    CR.place(piv, -13.02, 3.5, 90, 1.3)
    cam = CR.camera(sc, a.scale, 'level44')
    materials(M)
    # anchors from the game: the circle under the necromancer (world 96, 418 = backdrop 356, 418); the lane pieces mid-lane
    circ = ground_local(sc, cam, piv, 356, 420)
    lane = ground_local(sc, cam, piv, 560, 414)
    print('circle at local', tuple(round(v, 2) for v in circ), ' lane at', tuple(round(v, 2) for v in lane))
    circ = (0.0, -5.2)                 # in front of the steps, on the door's axis (the game's circle sits on the steps)
    cx, cy = circ
    pol = lambda ang, r: (cx + math.cos(math.radians(ang)) * r, cy + math.sin(math.radians(ang)) * r)
    P = {}          # id -> (builder, kind) ; kind 'crypt' (with the crypt as holdout) or 'lane' (no crypt)
    P['circle'] = (lambda mb: circle(mb, M, circ), 'crypt')
    P['stones_5'] = (lambda mb: [menhir(mb, M, pol(45, 2.6), 1.7, (0.02, 0.03), 1), menhir(mb, M, pol(-45, 2.6), 1.9, (0.02, -0.04), 2)], 'crypt')
    P['stones_10'] = (lambda mb: [menhir(mb, M, pol(0, 2.7), 2.4, (0.03, 0.0), 3, cap=True), menhir(mb, M, pol(-95, 2.6), 2.3, (0.0, -0.05), 4, cap=True)], 'crypt')
    P['brazier_3'] = (lambda mb: brazier(mb, M, (-1.25, -1.0)), 'crypt')
    P['brazier_10'] = (lambda mb: brazier(mb, M, (1.25, -1.0)), 'crypt')
    P['banner_6'] = (lambda mb: banner(mb, M), 'crypt')
    P['crown_20'] = (lambda mb: skull_crown(mb, M), 'crypt')
    P['palisade_15'] = (lambda mb: palisade(mb, M), 'crypt')
    for lv in (1, 2, 3):
        P[f'well_{lv}'] = (lambda mb, lv=lv: well(mb, M, WELL, lv), 'crypt')
    P['bones_1'] = (lambda mb: bone_pile(mb, M, (-1.6, CR_D + 1.5), 0.7, 51), 'crypt')
    P['bones_5'] = (lambda mb: bone_pile(mb, M, (0.4, CR_D + 1.6), 0.95, 52), 'crypt')
    P['bones_10'] = (lambda mb: bone_pile(mb, M, (1.6, CR_D + 3.2), 1.15, 53, rack=True), 'crypt')
    gpos = [(-1.3, CR_D + 4.2), (0.3, CR_D + 4.6), (-1.3, CR_D + 5.3), (0.3, CR_D + 5.7),
            (-1.3, CR_D + 6.4), (0.3, CR_D + 6.8), (1.9, CR_D + 5.0), (1.9, CR_D + 6.2)]
    for i, gp in enumerate(gpos):
        P[f'grave_{i + 1}'] = (lambda mb, gp=gp, i=i: grave(mb, M, gp, i % 3, 60 + i), 'crypt')
    lx, ly = lane
    for k in range(3):
        P[f'wseg{k}'] = (lambda mb, k=k: wall_seg(mb, M, (lx, ly), k), 'lane')
    P['corpse'] = (lambda mb: corpse(mb, M, (lx, ly)), 'lane')
    P['mound'] = (lambda mb: mound(mb, M, (lx, ly)), 'lane')
    only = [s for s in a.only.split(',') if s]
    obs = {}
    for i, (pid, (fn, kind)) in enumerate(P.items()):
        mb = util.MeshBuilder(); fn(mb)
        ob = mb.build(pid, C, pass_index=2 + i); ob.parent = piv
        util.add_modifier_bevel(ob, 0.01)
        if pid.startswith('brazier'): ob.location = (0, 0, CR_P)     # on the landing, flanking the door
        obs[pid] = (ob, kind)
    bpy.context.view_layer.update()
    CR.lights_moon(sc, piv, 160, 22.1, key=4.5, front=2.6)
    # the braziers and the well light their surroundings a little (jade)
    for pid, loc, w in (('brazier_3', (-1.25, -1.0, 2.2), 30), ('brazier_10', (1.25, -1.0, 2.2), 30), ('well_1', (WELL[0], WELL[1], 0.9), 14)):
        L = stage.point(sc, tuple(piv.matrix_world @ Vector(loc)), w * 1.69, '#3cffbe', radius=0.3, group='warm', name='pl_' + pid)
        obs[pid][0]['light'] = L.name
    stage.render_settings(sc, W1 * a.scale, 480 * a.scale, samples=a.samples)
    sc.render.film_transparent = True
    man = {}
    for pid, (ob, kind) in obs.items():
        x0, x1, y0, y1 = bbox_px(sc, cam, ob)
        man[pid] = dict(kind=kind, bbox=[round(x0, 1), round(y0, 1), round(x1, 1), round(y1, 1)], obj=ob.pass_index)
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=a.save)
    if a.layout:
        for o in [o for o in sc.objects if o.type == 'LIGHT' and o.name.startswith('pl_')]: o.hide_render = False
        for pid, (ob, kind) in obs.items(): ob.hide_render = kind == 'lane'
        sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
        sc.render.filepath = os.path.join(a.out, 'layout.png'); bpy.ops.render.render(write_still=True)
        json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1); return
    # a shadow catcher on the ground for the shadow renders
    gm = util.MeshBuilder(); gm.add([(-60, -60, 0), (60, -60, 0), (60, 60, 0), (-60, 60, 0)], [(0, 1, 2, 3)], M['soil'])
    ground = gm.build('catcher', C, pass_index=0); ground.is_shadow_catcher = True; ground.hide_render = True
    for pid, (ob, kind) in obs.items():
        if only and pid not in only: continue
        t = time.time()
        for q, (o2, _) in obs.items(): o2.hide_render = q != pid
        for o in [o for o in sc.objects if o.type == 'LIGHT' and o.name.startswith('pl_')]:
            o.hide_render = o.name != ob.get('light', '')
        crypt_ob.hide_render = kind == 'lane'; crypt_ob.is_holdout = True; crypt_ob.visible_shadow = True
        x0, y0, x1, y1 = man[pid]['bbox']
        bx0, bx1 = math.floor(x0) - 3, math.ceil(x1) + 3
        by0, by1 = math.floor(y0) - 3, min(480, math.ceil(y1) + 4)
        box = [bx0, by0, bx1, by1]; man[pid]['box'] = box
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x = (bx0 - BG0 + EXTRA_L) / W1; sc.render.border_max_x = (bx1 - BG0 + EXTRA_L) / W1
        sc.render.border_min_y = 1 - by1 / 480; sc.render.border_max_y = 1 - by0 / 480
        stage.enable_passes(sc); sc.render.filepath = os.path.join(a.out, pid + '.exr')
        ground.hide_render = True
        bpy.ops.render.render(write_still=True)
        # the shadow: the ground catcher alone sees the piece's shadow (the crypt holds out, casts nothing here)
        ground.hide_render = False; crypt_ob.visible_shadow = False
        sb = [bx0, by0, bx1, min(480, by1 + 14)]; man[pid]['sbox'] = sb
        sc.render.border_min_y = 1 - sb[3] / 480
        sc.render.image_settings.media_type = 'IMAGE'
        sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.image_settings.color_depth = '8'
        sc.render.filepath = os.path.join(a.out, pid + '_sh.png')
        smp = sc.cycles.samples; sc.cycles.samples = 32
        bpy.ops.render.render(write_still=True); sc.cycles.samples = smp
        ground.hide_render = True; crypt_ob.visible_shadow = True
        print(f'{pid}: box {box}  {time.time() - t:.1f}s', flush=True)
        json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1)
    json.dump(man, open(os.path.join(a.out, 'manifest.json'), 'w'), indent=1)
    print('ALLDONE')


if __name__ == '__main__':
    main()
