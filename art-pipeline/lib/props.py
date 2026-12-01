"""Props: light sources that also cast light (torches, lanterns, braziers), graveyard pieces, village clutter.
Each light-bearing prop adds a real Blender light in the 'warm' light group, so the converter can treat warm light
separately from moonlight."""
import math
import numpy as np
from mathutils import Vector
from .util import MeshBuilder, rng as RNG
from .arch import add_box, add_oriented_box, _pillow_oriented, pillow, add_prism
from . import stage

def flame(mb, c, h, w, mat, rg):
    """a flame: a few twisted tetrahedral tongues"""
    for k in range(3):
        a = rg.uniform(0, 2 * math.pi); s = rg.uniform(0.6, 1.0)
        top = (c[0] + math.cos(a) * w * .3, c[1] + math.sin(a) * w * .3, c[2] + h * s)
        b = [(c[0] + math.cos(a + i * 2.1) * w * .5 * s, c[1] + math.sin(a + i * 2.1) * w * .5 * s, c[2]) for i in range(3)]
        mb.add(b + [top], [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)], mat)

def wall_torch(mb, sc, p, facing, M, seed=0, watts=60):
    """iron bracket on a wall, torch head with flame, warm point light just in front"""
    rg = RNG(seed); n = Vector((facing[0], facing[1], 0)).normalized()
    P = Vector(p)
    add_box(mb, tuple(P - n * 0.05), (0.12, 0.12, 0.25), M['iron'])
    arm = P + n * 0.22
    add_box(mb, tuple((P + arm) / 2 + Vector((0, 0, -0.05))), (0.06 + abs(n.x) * .4, 0.06 + abs(n.y) * .4, 0.05), M['iron'])
    add_box(mb, tuple(arm + Vector((0, 0, 0.1))), (0.09, 0.09, 0.5), M['wood'])
    flame(mb, tuple(arm + Vector((0, 0, 0.35))), 0.45, 0.22, M['fire'], rg)
    stage.point(sc, tuple(arm + n * 0.25 + Vector((0, 0, 0.6))), watts, '#ff9a48', radius=0.15)

def lantern_post(mb, sc, p, M, seed=0, h=2.6, watts=25):
    P = Vector(p)
    add_box(mb, tuple(P + Vector((0, 0, h / 2))), (0.14, 0.14, h), M['timber'])
    add_box(mb, tuple(P + Vector((0.25, 0, h - 0.1))), (0.55, 0.08, 0.08), M['timber'])
    L = P + Vector((0.45, 0, h - 0.45))
    add_box(mb, tuple(L), (0.22, 0.22, 0.32), M['lantern'])
    add_box(mb, tuple(L + Vector((0, 0, 0.2))), (0.3, 0.3, 0.06), M['iron'])
    add_box(mb, tuple(L + Vector((0, 0, 0.27))), (0.16, 0.16, 0.1), M['iron'])
    _pillow_oriented(mb, (L.x, L.y, L.z + 0.23), (1, 0), (0, 1), (0.32, 0.32, 0.06), M['snow'], seed)
    _pillow_oriented(mb, (P.x, P.y, P.z + h), (1, 0), (0, 1), (0.18, 0.18, 0.08), M['snow'], seed + 1)
    stage.point(sc, tuple(L + Vector((0, -0.1, -0.05))), watts, '#ffb060', radius=0.12)

def hanging_lantern(mb, sc, p, M, seed=0, watts=18):
    P = Vector(p)
    add_box(mb, tuple(P + Vector((0, 0, 0.3))), (0.03, 0.03, 0.4), M['iron'])
    add_box(mb, tuple(P), (0.2, 0.2, 0.28), M['lantern'])
    add_box(mb, tuple(P + Vector((0, 0, 0.17))), (0.26, 0.26, 0.05), M['iron'])
    stage.point(sc, tuple(P + Vector((0, -0.15, -0.05))), watts, '#ffb060', radius=0.1)

def brazier(mb, sc, p, M, seed=0, watts=120):
    rg = RNG(seed); P = Vector(p)
    for a in range(3):
        ang = a * 2 * math.pi / 3
        add_box(mb, tuple(P + Vector((math.cos(ang) * .25, math.sin(ang) * .25, 0.45))), (0.06, 0.06, 0.9), M['iron'])
    seg = 10; r0, r1 = 0.28, 0.42; z0, z1 = P.z + 0.8, P.z + 1.1
    vs = [(P.x + math.cos(2 * math.pi * i / seg) * r, P.y + math.sin(2 * math.pi * i / seg) * r, z) for r, z in ((r0, z0), (r1, z1)) for i in range(seg)]
    fs = [(i, (i + 1) % seg, seg + (i + 1) % seg, seg + i) for i in range(seg)] + [tuple(range(seg - 1, -1, -1))]
    mb.add(vs, fs, M['iron'])
    add_box(mb, (P.x, P.y, z1 - 0.08), (0.55, 0.55, 0.1), M['ember'])
    flame(mb, (P.x, P.y, z1 - 0.05), 0.8, 0.6, M['fire'], rg)
    flame(mb, (P.x + .1, P.y - .05, z1 - 0.05), 0.55, 0.4, M['fire'], rg)
    stage.point(sc, (P.x, P.y - 0.2, z1 + 0.6), watts, '#ff8a3a', radius=0.25)

def barrel(mb, p, M, seed=0, r=0.32, h=0.85, snow=True):
    P = Vector(p); seg = 12
    rings = [(0, r * .88), (h * .25, r), (h * .5, r * 1.05), (h * .75, r), (h, r * .88)]
    vs = []; fs = []
    for z, rr in rings:
        for i in range(seg):
            a = 2 * math.pi * i / seg; vs.append((P.x + math.cos(a) * rr, P.y + math.sin(a) * rr, P.z + z))
    for k in range(len(rings) - 1):
        for i in range(seg):
            a = k * seg + i; b = k * seg + (i + 1) % seg; fs.append((a, b, b + seg, a + seg))
    fs.append(tuple(range(len(rings) * seg - 1, (len(rings) - 1) * seg - 1, -1))[::-1])
    mb.add(vs, fs, M['wood'], smooth=True)
    for z in (h * .2, h * .8):
        add_box(mb, (P.x, P.y, P.z + z), (2 * r * 1.02, 2 * r * 1.02, 0.04), M['iron'])
    if snow:
        pillow(mb, (P.x, P.y, P.z + h), (r * 1.6, r * 1.6, 0.08), M['snow'], r=0.2, seed=seed)

def crate(mb, p, M, seed=0, s=0.7, rz=0.0, snow=True):
    P = Vector(p)
    add_box(mb, (P.x, P.y, P.z + s / 2), (s, s, s), M['wood_grey'], rz=rz)
    for dz in (0.08, s - 0.08):
        add_box(mb, (P.x, P.y, P.z + dz), (s + 0.03, s + 0.03, 0.08), M['timber'], rz=rz)
    if snow:
        pillow(mb, (P.x, P.y, P.z + s), (s * .95, s * .95, 0.1), M['snow'], r=0.15, seed=seed)

def gravestone(mb, p, M, seed=0, kind=0, rz=0.0, lean=0.0):
    rg = RNG(seed); P = Vector(p)
    if kind == 0:   # round-topped slab
        w, h, t = rg.uniform(.45, .6), rg.uniform(.7, 1.0), .14
        pts = [(-w / 2, 0), (w / 2, 0), (w / 2, h - w / 2)] + [(math.cos(a) * w / 2, h - w / 2 + math.sin(a) * w / 2) for a in np.linspace(0.3, math.pi - 0.3, 6)] + [(-w / 2, h - w / 2)]
        u = (math.cos(rz), math.sin(rz)); n = (-math.sin(rz), math.cos(rz))
        from .arch import add_vprism
        add_vprism(mb, (P.x, P.y, P.z - 0.1), u, n, [(a, b + lean * a) for a, b in pts], t, M['stone'])
        _pillow_oriented(mb, (P.x, P.y, P.z + h - 0.12), u, n, (w * .7, t + .04, 0.06), M['snow'], seed)
    elif kind == 1:  # cross
        add_box(mb, (P.x, P.y, P.z + 0.55), (0.14, 0.14, 1.2), M['stone'], rz=rz)
        add_box(mb, (P.x, P.y, P.z + 0.85), (0.6, 0.14, 0.14), M['stone'], rz=rz)
        _pillow_oriented(mb, (P.x, P.y, P.z + 0.92), (math.cos(rz), math.sin(rz)), (-math.sin(rz), math.cos(rz)), (0.6, 0.16, 0.05), M['snow'], seed)
    else:            # obelisk
        add_box(mb, (P.x, P.y, P.z + 0.15), (0.6, 0.6, 0.3), M['stone_dark'], rz=rz)
        add_box(mb, (P.x, P.y, P.z + 0.95), (0.36, 0.36, 1.3), M['stone_dark'], rz=rz, taper=0.35)
        pillow(mb, (P.x, P.y, P.z + 0.3), (0.62, 0.62, 0.06), M['snow'], r=0.15, seed=seed)

def fence(mb, p0, p1, M, seed=0, h=1.0, post_gap=1.6, iron=False):
    rg = RNG(seed); A = Vector(p0); B = Vector(p1); d = B - A; L = d.length; u = d.normalized()
    n = int(L / post_gap) + 1
    mat = M['iron'] if iron else M['wood_grey']
    for i in range(n + 1):
        P = A + u * (L * i / n)
        hh = h * rg.uniform(.9, 1.1)
        add_box(mb, (P.x, P.y, P.z + hh / 2), (0.12, 0.12, hh), mat)
        pillow(mb, (P.x, P.y, P.z + hh), (0.16, 0.16, 0.06), M['snow'], r=0.06, seed=seed + i)
    for zz in (h * .35, h * .8):
        c = A + d / 2
        rz = math.atan2(u.y, u.x)
        add_box(mb, (c.x, c.y, c.z + zz), (L, 0.06, 0.08), mat, rz=rz)
    if iron:
        m = int(L / 0.18)
        for i in range(m):
            P = A + u * (L * (i + .5) / m)
            add_box(mb, (P.x, P.y, P.z + h * .5), (0.025, 0.025, h * .95), mat)

def banner(mb, top, width, length, facing, M, mat='cloth_red', seed=0):
    """a hanging banner with a slight wave and a swallow-tail end"""
    rg = RNG(seed); T = Vector(top); n = Vector((facing[0], facing[1], 0)).normalized(); u = Vector((n.y, -n.x, 0))
    add_box(mb, tuple(T + n * 0.1), (abs(u.x) * (width + .3) + 0.06, abs(u.y) * (width + .3) + 0.06, 0.06), M['iron'])
    rows = 8; vs = []; fs = []
    for j in range(rows + 1):
        t = j / rows
        for i, s in enumerate((-.5, 0, .5)):
            zz = -length * t
            if j == rows and i == 1: zz += length * 0.15
            wav = math.sin(t * 3 + s * 2 + seed) * 0.04
            p = T + n * (0.12 + wav) + u * s * width + Vector((0, 0, zz))
            vs.append(tuple(p))
    for j in range(rows):
        for i in range(2):
            a = j * 3 + i; fs.append((a, a + 1, a + 4, a + 3))
    mb.add(vs, fs, M[mat], smooth=True)

def firewood(mb, p, M, seed=0, w=1.6, h=0.9, rz=0.0):
    rg = RNG(seed); P = Vector(p)
    rows = int(h / 0.16)
    for r in range(rows):
        k = int(w / 0.17)
        for i in range(k):
            x = -w / 2 + (i + 0.5 + (r % 2) * .5) * w / k
            if x > w / 2: continue
            c = Vector((x * math.cos(rz), x * math.sin(rz), 0)) + P + Vector((0, 0, 0.08 + r * 0.155))
            seg = 6; rr = rg.uniform(.06, .085); L = 0.5
            ax = Vector((-math.sin(rz), math.cos(rz), 0))
            vs = []
            for s in (-1, 1):
                for q in range(seg):
                    a = 2 * math.pi * q / seg
                    off = Vector((math.cos(rz), math.sin(rz), 0)) * math.cos(a) * rr + Vector((0, 0, math.sin(a) * rr))
                    vs.append(tuple(c + ax * s * L / 2 + off))
            fs = [(q, (q + 1) % seg, seg + (q + 1) % seg, seg + q) for q in range(seg)] + [tuple(range(seg)), tuple(range(2 * seg - 1, seg - 1, -1))]
            mb.add(vs, fs, M['wood'])
    pillow(mb, (P.x, P.y, P.z + rows * 0.155 + 0.05), (w * abs(math.cos(rz)) + .5 * abs(math.sin(rz)), .5 * abs(math.cos(rz)) + w * abs(math.sin(rz)), 0.1), M['snow'], r=0.15, seed=seed)

def cart(mb, p, M, seed=0, rz=0.0):
    P = Vector(p); u = Vector((math.cos(rz), math.sin(rz), 0)); n = Vector((-math.sin(rz), math.cos(rz), 0))
    add_oriented_box(mb, tuple(P + Vector((0, 0, 0.75))), u, n, (2.2, 1.2, 0.1), M['wood'])
    for s in (-1, 1):
        add_oriented_box(mb, tuple(P + n * s * 0.6 + Vector((0, 0, 0.95))), u, n, (2.2, 0.06, 0.35), M['wood'])
        # wheel
        c = P + n * s * 0.72 + Vector((0, 0, 0.5)); seg = 14
        vs = []
        for d in (-0.04, 0.04):
            for q in range(seg):
                a = 2 * math.pi * q / seg; vs.append(tuple(c + u * math.cos(a) * .5 + Vector((0, 0, math.sin(a) * .5)) + n * d))
        fs = [tuple(range(seg)), tuple(range(2 * seg - 1, seg - 1, -1))] + [(q, (q + 1) % seg, seg + (q + 1) % seg, seg + q) for q in range(seg)]
        mb.add(vs, fs, M['timber'])
    add_oriented_box(mb, tuple(P + u * 1.7 + Vector((0, 0, 0.55))), u, n, (1.4, 0.08, 0.08), M['wood'])
    pillow(mb, tuple(P + Vector((0, 0, 0.8))), (2.0, 1.1, 0.15), M['snow'], r=0.2, seed=seed)
