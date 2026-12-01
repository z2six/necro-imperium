"""Organic generators: snow-laden conifers, bare trees, chiselled rocks, scatter helpers.

Conifers are built the way they grow: whorls of drooping branch fronds around a tapering trunk. Each frond is a
ragged tent-shaped strip (ridge up, edges down), so the snow test in the needle material (up-facing normals) leaves
white on the upper sides and dark green beneath - the layered, jagged silhouette that reads as a snowy spruce from
5 to 200 pixels tall, instead of a cone or a stack of spheres.
"""
import math
import numpy as np
import bpy
from mathutils import Vector, Matrix
from .util import MeshBuilder, rng as RNG, noise2, link

def pine_mesh(name, M, H=12.0, R=2.6, seed=0, crown_base=0.12, whorl_gap=0.42, fronds=(5, 8), droop=(0.25, 0.5),
              rag=0.35, trunk_r=None, sparse=0.0):
    """returns a mesh datablock (not linked); use instance() to place copies"""
    rg = RNG(seed)
    mb = MeshBuilder()
    tr = trunk_r or H * 0.022
    # trunk: 7-sided tapered column
    seg = 7; rings = [(0.0, tr * 1.25), (H * 0.08, tr), (H * 0.98, tr * 0.15)]
    vs = []; fs = []
    for k, (z, r) in enumerate(rings):
        for i in range(seg):
            a = 2 * math.pi * (i + 0.5 * k) / seg
            vs.append((math.cos(a) * r, math.sin(a) * r, z))
    for k in range(len(rings) - 1):
        for i in range(seg):
            a = k * seg + i; b = k * seg + (i + 1) % seg
            fs.append((a, b, b + seg, a + seg))
    mb.add(vs, fs, M['bark'])
    zb = H * crown_base
    z = H * 0.985
    whorls = []
    while z > zb:
        whorls.append(z); z -= whorl_gap * rg.uniform(0.8, 1.2) * (0.6 + 0.6 * (z / H))
    for wi, z in enumerate(whorls):
        rel = (z - zb) / (H - zb)
        rad = R * (1 - rel) ** 0.9 * rg.uniform(0.8, 1.15) + 0.12
        n = int(rg.integers(fronds[0], fronds[1] + 1))
        if rel > 0.85: n = max(3, n - 3)
        base_a = rg.uniform(0, 2 * math.pi)
        for j in range(n):
            if sparse and rg.random() < sparse: continue
            a = base_a + 2 * math.pi * j / n + rg.uniform(-0.25, 0.25)
            L = rad * rg.uniform(0.75, 1.1)
            dr = L * rg.uniform(*droop)
            _frond(mb, z, a, L, dr, rg, M['needles'], rag, tr)
    # leader at the top
    top = H
    mb.add([(0.06, 0, top - 0.6), (-0.04, 0.05, top - 0.6), (-0.04, -0.05, top - 0.6), (0, 0, top + 0.25)],
           [(0, 1, 3), (1, 2, 3), (2, 0, 3)], M['needles'])
    me = bpy.data.meshes.new(name)
    me.from_pydata(mb.v, [], mb.f)
    for m in mb.mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mb.m)
    me.polygons.foreach_set('use_smooth', [False] * len(mb.f))
    me.update()
    return me

def _frond(mb, z, a, L, droop, rg, mat, rag, tr):
    ns = 6
    ca, sa = math.cos(a), math.sin(a)
    px, py = -sa, ca  # perpendicular (horizontal)
    secs = []
    for k in range(ns + 1):
        t = k / ns
        r = tr * 0.8 + L * t
        cz = z - droop * t ** 1.6 + 0.05 * L * math.sin(math.pi * t)
        w = L * 0.42 * (1 - t) ** 0.55 * (0.35 + t) ** 0.3 + 0.03
        jl = 1 + rg.uniform(-rag, rag); jr = 1 + rg.uniform(-rag, rag)
        zl = rg.uniform(-0.08, 0.05) * L * 0.3; zr = rg.uniform(-0.08, 0.05) * L * 0.3
        ridge = w * 0.5
        c = (ca * r, sa * r)
        left = (c[0] + px * w * jl, c[1] + py * w * jl, cz - w * 0.28 + zl)
        right = (c[0] - px * w * jr, c[1] - py * w * jr, cz - w * 0.28 + zr)
        topv = (c[0], c[1], cz + ridge)
        bot = (c[0], c[1], cz - w * 0.12)
        secs.append((left, topv, right, bot))
    vs = []; fs = []
    for s in secs: vs.extend(s)
    for k in range(ns):
        a0 = k * 4; b0 = (k + 1) * 4
        fs.append((a0 + 0, a0 + 1, b0 + 1, b0 + 0))   # top-left
        fs.append((a0 + 1, a0 + 2, b0 + 2, b0 + 1))   # top-right
        fs.append((a0 + 2, a0 + 3, b0 + 3, b0 + 2))   # under-right
        fs.append((a0 + 3, a0 + 0, b0 + 0, b0 + 3))   # under-left
    # tip cap
    e = ns * 4
    fs.append((e + 0, e + 3, e + 2, e + 1))
    mb.add(vs, fs, mat)

def instance(me, name, loc, rot_z=0.0, scale=1.0, collection=None, tilt=(0.0, 0.0), pass_index=0):
    ob = bpy.data.objects.new(name, me)
    ob.location = loc; ob.rotation_euler = (tilt[0], tilt[1], rot_z); ob.scale = (scale, scale, scale * 1.0)
    ob.pass_index = pass_index
    return link(ob, collection)

def rock_bm(size=(1.0, 0.8, 0.6), seed=0, cuts=6, subdiv=3, rough=0.18):
    """a chiselled boulder: noisy ellipsoid, then flattened against random planes so it has facets and edges"""
    import bmesh
    rg = RNG(seed)
    bm = bmesh.new()
    bmesh.ops.create_icosphere(bm, subdivisions=subdiv, radius=0.5)
    sx, sy, sz = size
    off = rg.uniform(0, 100, 3)
    for v in bm.verts:
        p = v.co
        n = noise2(p.x * 2.2 + off[0], p.y * 2.2 + p.z * 1.7 + off[1], seed, 3) - 0.5
        v.co = Vector((p.x * sx, p.y * sy, p.z * sz)) * (1 + n * rough * 2)
    planes = []
    for _ in range(cuts):
        d = Vector(rg.normal(size=3)); d.z = abs(d.z) * 0.6 + (0.4 if rg.random() < .5 else -0.2); d.normalize()
        planes.append((d, rg.uniform(0.25, 0.42) * (sx + sy + sz) / 3 * 1.0))
    for v in bm.verts:
        for d, k in planes:
            dist = v.co.dot(d) - k
            if dist > 0: v.co -= d * dist
    # sit it on the ground
    zmin = min(v.co.z for v in bm.verts)
    for v in bm.verts: v.co.z -= zmin + sz * 0.12
    return bm

def rock_mesh(name, M, size=(1.0, 0.8, 0.6), seed=0, cuts=6, mat='rock'):
    import bmesh
    bm = rock_bm(size, seed, cuts)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(M[mat])
    return me

def bare_tree_mesh(name, M, H=6.0, seed=0, depth=4, branches=(2, 3), r0=None, spread=0.7, gnarl=0.25):
    """a dead, wind-bent tree: tapered tubes branching recursively with a slight upward bias"""
    rg = RNG(seed)
    mb = MeshBuilder()
    r0 = r0 or H * 0.035
    def tube(pts, rads):
        seg = 6; vs = []; fs = []
        for k, (p, r) in enumerate(zip(pts, rads)):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            ax = d.cross(Vector((0, 0, 1)))
            if ax.length < 1e-3: ax = Vector((1, 0, 0))
            ax.normalize(); ay = d.cross(ax).normalized()
            for i in range(seg):
                a = 2 * math.pi * i / seg
                vs.append(tuple(p + (ax * math.cos(a) + ay * math.sin(a)) * r))
        for k in range(len(pts) - 1):
            for i in range(seg):
                a = k * seg + i; b = k * seg + (i + 1) % seg
                fs.append((a, b, b + seg, a + seg))
        mb.add(vs, fs, M['bark'])
    def grow(p, d, L, r, lvl):
        n = 5
        pts = [p.copy()]; rads = [r]
        cur = p.copy(); dd = d.copy()
        for k in range(n):
            dd = (dd + Vector(rg.normal(size=3)) * gnarl + Vector((0, 0, 0.12))).normalized()
            cur = cur + dd * (L / n)
            pts.append(cur.copy()); rads.append(r * (1 - (k + 1) / n * 0.65))
        tube(pts, rads)
        if lvl < depth:
            nb = int(rg.integers(branches[0], branches[1] + 1))
            for b in range(nb):
                k = int(rg.integers(2, n + 1))
                q = pts[k]
                nd = (dd + Vector(rg.normal(size=3)) * spread).normalized()
                if nd.z < -0.2: nd.z = -nd.z * 0.5
                grow(q, nd.normalized(), L * rg.uniform(0.5, 0.72), rads[k] * 0.8, lvl + 1)
    grow(Vector((0, 0, -0.2)), Vector((rg.normal() * .15, rg.normal() * .15, 1)).normalized(), H * 0.45, r0, 1)
    me = bpy.data.meshes.new(name)
    me.from_pydata(mb.v, [], mb.f)
    for m in mb.mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mb.m)
    me.polygons.foreach_set('use_smooth', [True] * len(mb.f))
    me.update()
    return me

def poisson(rg, xr, yr, rmin, n_try, accept=lambda x, y: True):
    """dart-throwing blue-noise scatter in a rectangle"""
    pts = []
    for _ in range(n_try):
        x = rg.uniform(*xr); y = rg.uniform(*yr)
        if not accept(x, y): continue
        ok = True
        for px, py in pts[-400:]:
            if (px - x) ** 2 + (py - y) ** 2 < rmin * rmin: ok = False; break
        if ok: pts.append((x, y))
    return pts
