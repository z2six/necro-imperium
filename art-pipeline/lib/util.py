"""Small helpers shared by every generator: mesh assembly from numpy/bmesh, object linking, seeded randomness.

Conventions (whole project): metres, Z up, the camera looks toward +Y (north). A human is 1.8 m tall.
Every generator returns Blender objects already linked into a named collection, so a scene file is just a
list of calls with positions, and the same call always builds the same thing (all randomness is seeded).
"""
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Matrix

def rng(seed):
    return np.random.default_rng(int(seed) & 0xFFFFFFFF)

def coll(name, parent=None):
    """get or create a collection (linked under the scene root or `parent`)"""
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        (parent or bpy.context.scene.collection).children.link(c)
    return c

def link(ob, collection=None):
    (collection or bpy.context.scene.collection).objects.link(ob)
    return ob

class MeshBuilder:
    """Accumulates vertices/faces (+ per-face material slot) from many parts, then becomes one object.
    Merging thousands of stones/shingles into one mesh keeps Cycles fast and the outliner sane."""
    def __init__(self):
        self.v = []; self.f = []; self.m = []; self.mats = []; self.smooth = []
    def slot(self, mat):
        if mat not in self.mats: self.mats.append(mat)
        return self.mats.index(mat)
    def add(self, verts, faces, mat, smooth=False):
        base = len(self.v); s = self.slot(mat)
        self.v.extend([tuple(map(float, p)) for p in verts])
        for fc in faces:
            self.f.append(tuple(base + i for i in fc)); self.m.append(s); self.smooth.append(smooth)
        return base
    def add_bm(self, bm, mat, matrix=None, smooth=False):
        if matrix is not None: bm.transform(matrix)
        verts = [v.co.copy() for v in bm.verts]
        faces = [[v.index for v in f.verts] for f in bm.faces]
        bm.verts.index_update()
        faces = [[v.index for v in f.verts] for f in bm.faces]
        self.add(verts, faces, mat, smooth)
    def build(self, name, collection=None, location=(0, 0, 0), pass_index=0):
        me = bpy.data.meshes.new(name)
        me.from_pydata(self.v, [], self.f)
        me.validate(clean_customdata=False)
        for m in self.mats: me.materials.append(m)
        if self.f:
            me.polygons.foreach_set('material_index', self.m[:len(me.polygons)])
            me.polygons.foreach_set('use_smooth', self.smooth[:len(me.polygons)])
        me.update()
        ob = bpy.data.objects.new(name, me); ob.location = location; ob.pass_index = pass_index
        return link(ob, collection)

def box_geo(c, s, rot_z=0.0, taper=0.0):
    """vertices/faces of a box centred at c with full size s; optional z rotation and top taper (0..1)"""
    sx, sy, sz = s[0] / 2, s[1] / 2, s[2] / 2
    tt = 1 - taper
    vs = [(-sx, -sy, -sz), (sx, -sy, -sz), (sx, sy, -sz), (-sx, sy, -sz),
          (-sx * tt, -sy * tt, sz), (sx * tt, -sy * tt, sz), (sx * tt, sy * tt, sz), (-sx * tt, sy * tt, sz)]
    cz, sz_ = math.cos(rot_z), math.sin(rot_z)
    out = [(c[0] + x * cz - y * sz_, c[1] + x * sz_ + y * cz, c[2] + z) for x, y, z in vs]
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    return out, faces

def bevel_box_bm(size, width=0.02, segments=1):
    """a bmesh cube of `size` with bevelled edges (catches a one-pixel highlight on its top edge)"""
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if width > 0:
        bmesh.ops.bevel(bm, geom=list(bm.edges), offset=width, segments=segments, affect='EDGES', profile=0.5)
    return bm

def mat_trs(loc=(0, 0, 0), rot=(0, 0, 0), scale=(1, 1, 1)):
    from mathutils import Euler
    return Matrix.LocRotScale(Vector(loc), Euler(rot, 'XYZ'), Vector(scale))

def add_modifier_bevel(ob, width=0.03, segments=1, angle=math.radians(40)):
    md = ob.modifiers.new("bevel", 'BEVEL'); md.width = width; md.segments = segments
    md.limit_method = 'ANGLE'; md.angle_limit = angle
    return md

def noise2(x, y, seed=0, octaves=4, freq=1.0):
    """cheap deterministic value-noise fBm on numpy arrays (for terrain heights and edge wobbles)"""
    x = np.asarray(x, np.float64); y = np.asarray(y, np.float64)
    tot = np.zeros(np.broadcast(x, y).shape); amp = 1.0; norm = 0
    for o in range(octaves):
        f = freq * (2 ** o)
        tot += amp * _vnoise(x * f, y * f, seed + o * 101); norm += amp; amp *= 0.5
    return tot / norm

def _hash(ix, iy, seed):
    h = (ix * 374761393 + iy * 668265263 + seed * 144665) & 0xFFFFFFFF
    h = (h ^ (h >> 13)) * 1274126177 & 0xFFFFFFFF
    return ((h ^ (h >> 16)) & 0xFFFF) / 65535.0

def _vnoise(x, y, seed):
    ix = np.floor(x).astype(np.int64); iy = np.floor(y).astype(np.int64)
    fx = x - ix; fy = y - iy
    ux = fx * fx * (3 - 2 * fx); uy = fy * fy * (3 - 2 * fy)
    a = _hash(ix, iy, seed); b = _hash(ix + 1, iy, seed); c = _hash(ix, iy + 1, seed); d = _hash(ix + 1, iy + 1, seed)
    return (a + (b - a) * ux) + ((c + (d - c) * ux) - (a + (b - a) * ux)) * uy

def grid_mesh(name, xs, ys, zfun, mat, collection=None, pass_index=0, smooth=True, mat2=None, mat_fn=None, mats=None, mat_idx_fn=None):
    """a heightfield over the rectilinear grid xs × ys, z = zfun(X, Y) (numpy, vectorised).
    mat2 + mat_fn(Xc, Yc) -> bool per face assigns a second material (e.g. trampled snow along a path)"""
    X, Y = np.meshgrid(xs, ys)
    Z = zfun(X, Y)
    nx, ny = len(xs), len(ys)
    verts = np.stack([X.ravel(), Y.ravel(), Z.ravel()], 1)
    idx = np.arange(nx * ny).reshape(ny, nx)
    a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel(); c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
    faces = np.stack([a, b, c, d], 1)
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(verts)); me.vertices.foreach_set('co', verts.astype(np.float32).ravel())
    me.loops.add(faces.size); me.loops.foreach_set('vertex_index', faces.astype(np.int32).ravel())
    me.polygons.add(len(faces)); me.polygons.foreach_set('loop_start', (np.arange(len(faces)) * 4).astype(np.int32))
    me.update(); me.validate()
    me.materials.append(mat)
    if mat2 is not None:
        me.materials.append(mat2)
        Xc = (X[:-1, :-1] + X[1:, 1:]) / 2; Yc = (Y[:-1, :-1] + Y[1:, 1:]) / 2
        sel = np.asarray(mat_fn(Xc, Yc)).ravel().astype(np.int32)
        me.polygons.foreach_set('material_index', sel)
    elif mats:                       # several materials: mat_idx_fn(Xc, Yc) -> int per face (0 = mat, k = mats[k-1])
        for m_ in mats: me.materials.append(m_)
        Xc = (X[:-1, :-1] + X[1:, 1:]) / 2; Yc = (Y[:-1, :-1] + Y[1:, 1:]) / 2
        sel = np.clip(np.asarray(mat_idx_fn(Xc, Yc)).ravel(), 0, len(mats)).astype(np.int32)
        me.polygons.foreach_set('material_index', sel)
    me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons))
    ob = bpy.data.objects.new(name, me); ob.pass_index = pass_index
    return link(ob, collection), Z
