"""Character kit for the game's units: small 3D figures made for the sprite pipeline (pixel/sprite.py).

A figure is a posed stick skeleton (forward kinematics from a Body spec and a pose), grown into a joined, organic body
with Blender's skin modifier, plus solid parts (armour, cloth, faces, weapons) attached to its joint frames. The same
character can be built with different Body proportions (chibi: big head, short limbs; tall: about four heads), and
re-posed for animation frames by changing only the pose angles.

Local frame of a figure: +x forward (the way it faces), +y its left, +z up; the feet stand on z = 0 at the origin.
Sizes are metres; the sprite camera draws PPU pixels per metre."""
import math
import bpy, bmesh
from mathutils import Vector, Matrix
from lib import mats

PPU = 20.0
mats.CLASS.update(skin=26, flesh=27, leather=28, gold=29, hair=30, eye=31, steel=32, fur=33)


# ---------------------------------------------------------------- body spec and forward kinematics
class Body:
    """proportions. head_r: head radius; torso: pelvis->neck; neck; shoulder_w, hip_w; upper, fore (arm segments);
    thigh, shin; foot (length); r: limb radii by joint name"""
    def __init__(self, **kw):
        self.head_r = 0.36; self.head_sq = (1.0, 0.95, 0.95)
        self.torso = 0.48; self.neck = 0.06; self.shoulder_w = 0.46; self.hip_w = 0.22
        self.upper = 0.25; self.fore = 0.23; self.hand = 0.08; self.thigh = 0.26; self.shin = 0.25; self.foot = 0.2
        self.ankle_h = 0.05
        self.r = dict(pelvis=0.13, belly=0.13, chest=0.16, neck=0.06, shoulder=0.07, elbow=0.055, wrist=0.045,
                      hip=0.085, knee=0.065, ankle=0.05)
        self.__dict__.update(kw)

    def scaled(self, k):
        b = Body(**{**self.__dict__})
        for a in ('head_r', 'torso', 'neck', 'shoulder_w', 'hip_w', 'upper', 'fore', 'hand', 'thigh', 'shin', 'foot', 'ankle_h'):
            setattr(b, a, getattr(self, a) * k)
        b.r = {j: v * k for j, v in self.r.items()}
        return b


CHIBI = Body()
TALL = Body(head_r=0.235, head_sq=(1.0, 0.92, 1.05), torso=0.62, neck=0.09, shoulder_w=0.5, hip_w=0.24,
            upper=0.34, fore=0.31, hand=0.09, thigh=0.43, shin=0.42, foot=0.22,
            r=dict(pelvis=0.13, belly=0.12, chest=0.155, neck=0.055, shoulder=0.065, elbow=0.05, wrist=0.04,
                   hip=0.08, knee=0.06, ankle=0.045))


def limb_dir(pitch, abd=0.0, side=1.0):
    """direction of a segment hanging straight down, swung forward by pitch degrees (toward +x; negative = back)
    and out to the side by abd degrees (side +1 = the figure's left, -1 = its right)"""
    p, a = math.radians(pitch), math.radians(abd)
    return Vector((math.sin(p) * math.cos(a), side * math.sin(a), -math.cos(p) * math.cos(a))).normalized()


def frame(origin, z_dir, x_hint=(1, 0, 0)):
    """4x4 matrix at origin with local z along z_dir and local x as close to x_hint as possible"""
    z = Vector(z_dir).normalized(); x = Vector(x_hint)
    x = (x - z * x.dot(z))
    if x.length < 1e-6: x = Vector((0, 1, 0)) - z * z.y
    x.normalize(); y = z.cross(x)
    m = Matrix((x, y, z)).transposed().to_4x4(); m.translation = origin
    return m


DEFAULT_POSE = dict(lean=8, head_tilt=0, head_turn=0, crouch=0.0,
                    arm_R=(20, 12, 70, 6), arm_L=(30, 14, 75, 4),        # upper pitch, upper abd, fore pitch, fore abd
                    leg_R=(-14, 4, -2, 2), leg_L=(18, 4, 4, 2))           # thigh pitch, abd, shin pitch, abd


def pose_figure(B, pose=None):
    """joint positions (figure frame) for body B in pose; the lower ankle is put at ankle height"""
    P = dict(DEFAULT_POSE); P.update(pose or {})
    J = {}
    lean = math.radians(P['lean'])
    up = Vector((math.sin(lean), 0, math.cos(lean)))
    pelvis = Vector((0, 0, 0))
    J['pelvis'] = pelvis
    J['belly'] = pelvis + up * (B.torso * 0.4)
    J['chest'] = pelvis + up * (B.torso * 0.78)
    J['neck'] = pelvis + up * B.torso
    tilt = math.radians(P['head_tilt'])
    hup = Vector((math.sin(lean + tilt), 0, math.cos(lean + tilt)))
    J['head'] = J['neck'] + hup * (B.neck + B.head_r * 0.92)
    J['head_up'] = hup
    sh_y = B.shoulder_w / 2
    for side, s in (('L', 1), ('R', -1)):
        sh = J['chest'] + up * (B.torso * 0.12) + Vector((0, s * sh_y, 0))
        u_p, u_a, f_p, f_a = P['arm_' + side]
        el = sh + limb_dir(u_p, u_a, s) * B.upper
        wr = el + limb_dir(f_p, f_a, s) * B.fore
        J['shoulder_' + side], J['elbow_' + side], J['wrist_' + side] = sh, el, wr
        J['hand_' + side] = wr + limb_dir(f_p, f_a, s) * B.hand * 0.6
        J['fore_dir_' + side] = limb_dir(f_p, f_a, s)
        hp = pelvis + Vector((0, s * B.hip_w / 2, -B.r['hip'] * 0.3))
        t_p, t_a, s_p, s_a = P['leg_' + side]
        kn = hp + limb_dir(t_p, t_a, s) * B.thigh
        an = kn + limb_dir(s_p, s_a, s) * B.shin
        J['hip_' + side], J['knee_' + side], J['ankle_' + side] = hp, kn, an
    lift = B.ankle_h - min(J['ankle_L'].z, J['ankle_R'].z) - P['crouch']
    for k, v in list(J.items()):
        if k not in ('head_up',) and not k.startswith('fore_dir'): J[k] = v + Vector((0, 0, lift))
    for side in 'LR':
        J['toe_' + side] = Vector((J['ankle_' + side].x + B.foot * 0.75, J['ankle_' + side].y, 0.0))
        J['heel_' + side] = Vector((J['ankle_' + side].x - B.foot * 0.25, J['ankle_' + side].y, 0.0))
    return J


# ---------------------------------------------------------------- object helpers
class Fig:
    """collects the objects of one figure under an empty, gives each a distinct object index"""
    def __init__(self, name, coll=None):
        self.coll = coll or bpy.context.scene.collection
        self.root = bpy.data.objects.new(name, None); self.coll.objects.link(self.root)
        self.n = 0; self.objs = []

    def add(self, ob, mat=None, smooth=True, index=None):
        if mat is not None:
            ob.data.materials.clear(); ob.data.materials.append(mat)
        if smooth and ob.type == 'MESH':
            for p in ob.data.polygons: p.use_smooth = True
        self.coll.objects.link(ob); ob.parent = self.root
        self.n += 1; ob.pass_index = index if index is not None else self.n
        self.objs.append(ob)
        return ob


def _mesh_obj(name, bm):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    return bpy.data.objects.new(name, me)


def skin(F, name, verts, edges, radii, mat, subsurf=2, index=None, smooth=True):
    """a joined organic shape grown along a stick graph (skin modifier + subdivision)"""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], edges, [])
    ob = bpy.data.objects.new(name, me)
    mod = ob.modifiers.new('skin', 'SKIN'); mod.use_smooth_shade = smooth
    sv = me.skin_vertices[0].data
    for i, r in enumerate(radii):
        sv[i].radius = (r[0], r[1]) if isinstance(r, (tuple, list)) else (r, r)
    sv[0].use_root = True
    if subsurf:
        s = ob.modifiers.new('sub', 'SUBSURF'); s.levels = subsurf; s.render_levels = subsurf
    return F.add(ob, mat, smooth=False, index=index)


def tube(F, name, pts, radii, mat, subsurf=2, index=None):
    pts = [Vector(p) for p in pts]
    return skin(F, name, pts, [(i, i + 1) for i in range(len(pts) - 1)], radii, mat, subsurf, index)


def bone_seg(F, name, a, b, r, mat, knob=1.45, index=None):
    """a long bone: thin shaft, knobby ends"""
    a, b = Vector(a), Vector(b)
    return tube(F, name, [a, a.lerp(b, 0.18), a.lerp(b, 0.5), a.lerp(b, 0.82), b],
                [r * knob, r * 0.95, r * 0.8, r * 0.95, r * knob], mat, 2, index)


def ball(F, name, c, r, mat, m=None, segs=16, index=None):
    """ellipsoid; r scalar or (rx, ry, rz) in the frame m (rotation only is used)"""
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=segs, v_segments=max(8, segs // 2), radius=1.0)
    rr = (r, r, r) if not isinstance(r, (tuple, list)) else r
    bmesh.ops.scale(bm, vec=rr, verts=bm.verts)
    ob = _mesh_obj(name, bm)
    R = (m.to_3x3().to_4x4() if m is not None else Matrix())
    ob.matrix_world = Matrix.Translation(Vector(c)) @ R
    return F.add(ob, mat, index=index)


def box(F, name, c, size, mat, m=None, bevel=0.0, index=None, taper=None):
    """box of size (x, y, z) centred at c, rotated by frame m; taper=(kx, ky) scales the +z face"""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
        if taper and v.co.z > 0: v.co.x *= taper[0]; v.co.y *= taper[1]
    ob = _mesh_obj(name, bm)
    R = (m.to_3x3().to_4x4() if m is not None else Matrix())
    ob.matrix_world = Matrix.Translation(Vector(c)) @ R
    if bevel:
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 2
    return F.add(ob, mat, smooth=bool(bevel), index=index)


def lathe(F, name, prof, mat, m, segs=20, index=None, close_top=True, jag=None, smooth=True, arc=None):
    """surface of revolution around local z of frame m. prof: [(radius, z), ...] bottom to top.
    jag: (amount, count, seed) pulls the bottom ring into ragged points (cloth hems)"""
    bm = bmesh.new(); rings = []
    import random
    rnd = random.Random(jag[2] if jag else 0)
    a0, a1 = arc if arc else (0.0, 2 * math.pi)
    closed = arc is None
    n = segs if closed else segs + 1
    for i, (r, z) in enumerate(prof):
        ring = []
        for k in range(n):
            t = a0 + (a1 - a0) * k / segs
            rr, zz = r, z
            if jag and i == 0:
                a, cnt, _ = jag
                ph = (k * cnt / segs) % 1.0
                zz = z + a * (abs(ph - 0.5) * 2 - 0.5) * (0.6 + 0.8 * rnd.random())
            ring.append(bm.verts.new((rr * math.cos(t), rr * math.sin(t), zz)))
        rings.append(ring)
    for i in range(len(rings) - 1):
        for k in range(segs):
            k1 = (k + 1) % n
            bm.faces.new((rings[i][k], rings[i][k1], rings[i + 1][k1], rings[i + 1][k]))
    if close_top and closed and prof[-1][0] > 1e-4: bm.faces.new(rings[-1])
    ob = _mesh_obj(name, bm); ob.matrix_world = m
    sol = ob.modifiers.new('sol', 'SOLIDIFY'); sol.thickness = 0.02
    return F.add(ob, mat, smooth=smooth, index=index)


def slab(F, name, pts2d, thick, mat, m, index=None, bevel=0.0):
    """flat polygon (local x, y of frame m) extruded thick along local z: shields, blades, emblems"""
    bm = bmesh.new()
    vs = [bm.verts.new((x, y, -thick / 2)) for x, y in pts2d]
    f = bm.faces.new(vs)
    ext = bmesh.ops.extrude_face_region(bm, geom=[f])
    for v in [e for e in ext['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co.z += thick
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    ob = _mesh_obj(name, bm); ob.matrix_world = m
    if bevel:
        b = ob.modifiers.new('bev', 'BEVEL'); b.width = bevel; b.segments = 1; b.limit_method = 'ANGLE'
    return F.add(ob, mat, smooth=False, index=index)


def cyl(F, name, a, b, r, mat, segs=12, index=None, r2=None):
    """cylinder (or truncated cone with r2) from point a to point b"""
    a, b = Vector(a), Vector(b); d = b - a
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=segs, radius1=r, radius2=r if r2 is None else r2, depth=d.length)
    ob = _mesh_obj(name, bm)
    ob.matrix_world = frame((a + b) / 2, d)
    return F.add(ob, mat, smooth=True, index=index)


def place(F, M):
    """put the whole figure at world matrix M (facing, position)"""
    F.root.matrix_world = M


# ---------------------------------------------------------------- materials
def mat(name, base, cls, dark=None, light=None, rough=0.8, metallic=0.0, scale=4.0, emit=None, emit_k=0.0):
    """two-tone noise material around a base colour (dark / light default to +-12% value)"""
    def shade(h, k):
        c = [int(h[i:i + 2], 16) for i in (1, 3, 5)]
        return '#%02x%02x%02x' % tuple(max(0, min(255, int(v * k))) for v in c)
    dark = dark or shade(base, 0.86); light = light or shade(base, 1.1)
    # metals stay mostly diffuse: the sprite converter reads light as shaded colour / diffuse albedo
    return mats.make('u_' + name, [(0.3, dark), (0.5, base), (0.72, light)], cls, scale=scale, rough=rough,
                     detail=2.0, metallic=min(metallic, 0.12), spec=0.5 if metallic else 0.3, emission=emit,
                     emit_strength=emit_k)


def glow(name, hexc, k=6.0, cls='lantern'):
    return mats.emissive('u_' + name, hexc, k, cls)


# ---------------------------------------------------------------- clothed bodies and faces
def body(F, J, B, m, torso_r=None, arm_r=None, leg_r=None, hands=True, legs=True, arms=True):
    """a fleshed (or clothed) body as joined skin tubes. m: dict of materials: torso, upper, fore, hand, thigh, shin.
    radii are (side, front) pairs or scalars"""
    r = B.r
    tr = torso_r or [r['pelvis'], r['belly'], r['chest'], r['neck']]
    tube(F, 'torso', [J['pelvis'], J['belly'], J['chest'], J['neck']], tr, m['torso'], 2)
    out = {}
    if arms:
        ar = arm_r or [r['shoulder'], r['elbow'], r['wrist']]
        for s in 'LR':
            tube(F, 'upper' + s, [J['shoulder_' + s], J['elbow_' + s]], ar[:2], m['upper'], 2)
            tube(F, 'fore' + s, [J['elbow_' + s], J['wrist_' + s]], ar[1:], m.get('fore', m['upper']), 2)
            if hands: ball(F, 'hand' + s, J['hand_' + s], ar[2] * 1.25, m['hand'])
    if legs:
        lr = leg_r or [r['hip'], r['knee'], r['ankle']]
        for s in 'LR':
            tube(F, 'thigh' + s, [J['hip_' + s], J['knee_' + s]], lr[:2], m['thigh'], 2)
            tube(F, 'shin' + s, [J['knee_' + s], J['ankle_' + s]], lr[1:], m.get('shin', m['thigh']), 2)
    return out


def boots(F, J, B, m, h=0.1, w=None):
    for s in 'LR':
        a, t, he = J['ankle_' + s], J['toe_' + s], J['heel_' + s]
        L = (t - he).length; c = (t + he) / 2
        ww = w or B.r['ankle'] * 2.1
        box(F, 'boot' + s, Vector((c.x, c.y, h * 0.5)), (L, ww, h), m, bevel=min(0.03, h * 0.3))
        tube(F, 'bootshaft' + s, [Vector((a.x, a.y, 0.05)), a + Vector((0, 0, 0.06))], [ww * 0.5, ww * 0.48], m, 1)


def face(F, J, B, skin_m, eye_m, white=None, scale=1.0, eye_y=0.36, eye_z=-0.05, eye_r=0.13, nose=True, brow=None):
    """a round head with simple eyes; returns the head frame and radius"""
    hr = B.head_r * scale; H = frame(J['head'], J['head_up'], (1, 0, 0))
    ball(F, 'head', J['head'], (hr, hr * 0.95, hr * 0.98), skin_m, H)
    for s in (1, -1):
        p = H @ Vector((hr * 0.86, s * hr * eye_y, hr * eye_z))
        if white is not None: ball(F, 'eyewhite', p, (hr * 0.1, eye_r * hr * 1.05, eye_r * hr * 1.25), white, H)
        ball(F, 'eye', H @ Vector((hr * 0.92, s * hr * eye_y, hr * eye_z)), (hr * 0.08, eye_r * hr * 0.7, eye_r * hr * 1.05), eye_m, H)
        if brow is not None:
            box(F, 'brow', H @ Vector((hr * 0.9, s * hr * eye_y, hr * (eye_z + 0.22))), (0.03, hr * 0.28, hr * 0.07), brow, H)
    if nose: ball(F, 'nose', H @ Vector((hr * 0.98, 0, hr * -0.22)), (hr * 0.12, hr * 0.1, hr * 0.12), skin_m, H)
    return H, hr
