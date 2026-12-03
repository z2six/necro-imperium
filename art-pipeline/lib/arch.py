"""Architecture generators: coursed masonry (straight and round), openings with real frames, timber framing,
shingled roofs (gable, hip, half-hip, cone, pyramid) with drifted snow, stairs, crenellations.

All geometry is real: every stone, shingle and beam is its own bevelled solid, so the renderer produces the light
catch on top edges, the shadow under each course and the occlusion in mortar joints that a pixel artist would paint.
Snow lies where it would settle: on caps, sills, steps and roof faces, thicker on flatter surfaces.
"""
import math
import numpy as np
from mathutils import Vector, Matrix
from .util import MeshBuilder, box_geo, rng as RNG, noise2, add_modifier_bevel

# ----------------------------------------------------------------------------------------------- primitives

def add_box(mb, c, s, mat, rz=0.0, taper=0.0):
    v, f = box_geo(c, s, rz, taper); mb.add(v, f, mat)

def add_oriented_box(mb, center, u, n, size, mat):
    """box with local x along unit vector u (horizontal), local y along n (horizontal normal), z up"""
    u = Vector((u[0], u[1], 0)).normalized(); n = Vector((n[0], n[1], 0)).normalized()
    sx, sy, sz = size[0] / 2, size[1] / 2, size[2] / 2
    c = Vector(center); z = Vector((0, 0, 1))
    vs = []
    for dz in (-sz, sz):
        for dx, dy in ((-sx, -sy), (sx, -sy), (sx, sy), (-sx, sy)):
            vs.append(c + u * dx + n * dy + z * dz)
    faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    mb.add(vs, faces, mat)

def add_prism(mb, pts2d, z0, z1, mat, shift=(0, 0, 0)):
    """extrude a convex 2D polygon (counter-clockwise, in a vertical plane given as (x, y) world coords? no: XY plane)"""
    n = len(pts2d)
    vs = [(p[0] + shift[0], p[1] + shift[1], z0 + shift[2]) for p in pts2d] + \
         [(p[0] + shift[0], p[1] + shift[1], z1 + shift[2]) for p in pts2d]
    faces = [tuple(range(n - 1, -1, -1)), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n; faces.append((i, j, n + j, n + i))
    mb.add(vs, faces, mat)

def add_vprism(mb, origin, u, n, poly_uz, depth, mat):
    """extrude a polygon drawn in a vertical plane (u horizontal axis, z up) by `depth` along n (centred)"""
    o = Vector(origin); u = Vector((u[0], u[1], 0)).normalized(); nn = Vector((n[0], n[1], 0)).normalized()
    k = len(poly_uz)
    front = [o + u * a + Vector((0, 0, b)) - nn * depth / 2 for a, b in poly_uz]
    back = [o + u * a + Vector((0, 0, b)) + nn * depth / 2 for a, b in poly_uz]
    faces = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
    for i in range(k):
        j = (i + 1) % k; faces.append((i, k + i, k + j, j))
    mb.add(front + back, faces, mat)

def pillow(mb, c, s, mat, r, seed=0, droop=0.0, n=6):
    """a soft snow cap: rounded slab of size s centred at c (z = bottom), corner radius ~r, irregular height"""
    R = RNG(seed)
    sx, sy, h = s
    nx = max(3, int(sx / 0.25) + 2); ny = max(3, int(sy / 0.25) + 2)
    vs = []; faces = []
    xs = np.linspace(-sx / 2 - r * .3, sx / 2 + r * .3, nx); ys = np.linspace(-sy / 2 - r * .3, sy / 2 + r * .3, ny)
    top = np.zeros((ny, nx))
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            ex = min(1, (sx / 2 + r * .3 - abs(x)) / max(r, 1e-3)); ey = min(1, (sy / 2 + r * .3 - abs(y)) / max(r, 1e-3))
            e = max(0, min(ex, ey))
            top[j, i] = h * (math.sin(e * math.pi / 2) ** .7) * (0.75 + 0.5 * R.random())
    for j, y in enumerate(ys):
        for i, x in enumerate(xs):
            edge = (i in (0, nx - 1)) or (j in (0, ny - 1))
            vs.append((c[0] + x, c[1] + y, c[2] + (top[j, i] if not edge else -droop)))
    for j in range(ny - 1):
        for i in range(nx - 1):
            a = j * nx + i; faces.append((a, a + 1, a + nx + 1, a + nx))
    mb.add(vs, faces, mat, smooth=True)

# ----------------------------------------------------------------------------------------------- masonry

def _course_heights(H, rng, cmin, cmax):
    hs = []; z = 0.0
    while z < H - 1e-6:
        h = rng.uniform(cmin, cmax)
        if H - (z + h) < cmin * .6: h = H - z
        hs.append((z, min(h, H - z))); z += h
    return hs

def _free_intervals(a, b, blocks):
    """subtract blocked intervals from [a, b]"""
    segs = [(a, b)]
    for lo, hi in blocks:
        nxt = []
        for s0, s1 in segs:
            if hi <= s0 or lo >= s1: nxt.append((s0, s1)); continue
            if lo > s0: nxt.append((s0, lo))
            if hi < s1: nxt.append((hi, s1))
        segs = nxt
    return [(s0, s1) for s0, s1 in segs if s1 - s0 > 0.02]

class Opening:
    """a hole in a wall measured along the wall: centre s, sill height z, width w, height h (to the spring of the
    arch if arch=True; then the semicircular head adds w/2; arch='pointed' gives an equilateral gothic head, w*0.87).
    kind: 'window', 'door', 'slit', 'passage'"""
    def __init__(self, s, z, w, h, kind='window', arch=False, lit=True, frame=0.16, shutters=False, mullion=True):
        self.s, self.z, self.w, self.h, self.kind, self.arch = s, z, w, h, kind, arch
        self.lit, self.frame, self.shutters, self.mullion = lit, frame, shutters, mullion
    def head(self):
        if not self.arch: return 0.0
        return self.w * math.sqrt(3) / 2 if self.arch == 'pointed' else self.w / 2
    def top(self): return self.z + self.h + self.head()
    def half_width_at(self, z):
        if z < self.z or z > self.top(): return None
        if self.arch and z > self.z + self.h:
            dz = z - (self.z + self.h)
            if self.arch == 'pointed':   # equilateral gothic arch: arcs of radius w centred on the opposite springer
                return max(0.0, math.sqrt(max(0, self.w * self.w - dz * dz)) - self.w / 2)
            r = self.w / 2
            return math.sqrt(max(0, r * r - dz * dz))
        return self.w / 2

def masonry_wall(mb, p0, p1, z0, H, T, M, seed=0, openings=(), course=(0.30, 0.42), slen=(0.45, 1.0),
                 faces=('front',), gap=0.018, protrude=0.025, cap=True, snow=True, core=True, quoins=True, stone=None):
    """A coursed stone wall from p0 to p1 (XY), base z0, height H, thickness T. 'front' is the side to the right of
    p0->p1 when looking down... concretely the normal n = (dy, -dx): walls drawn left->right face -Y (the camera).
    M: dict with 'stone', 'mortar', 'snow' (+ 'glass', 'wood', 'iron' for openings)."""
    R = RNG(seed)
    if stone: M = dict(M); M['stone'] = M[stone]
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)); u = d / L
    n = np.array([u[1], -u[0]])
    mid = (p0 + p1) / 2
    rz = math.atan2(u[1], u[0])
    if core:
        # mortar core (slightly inset) - shows through joints
        core_t = T - 2 * 0.06
        if openings:
            # build the core around openings in vertical strips; openings stacked above each other (a door with a
            # window over it) are cut together, so one never fills the other back in
            xs_ = sorted({0.0, L} | {min(L, max(0.0, v)) for o in openings for v in (o.s - o.w / 2, o.s + o.w / 2)})
            for a, b in zip(xs_[:-1], xs_[1:]):
                if b - a < 1e-6: continue
                m_ = (a + b) / 2
                holes = sorted((o.z, o.top()) for o in openings if o.s - o.w / 2 < m_ < o.s + o.w / 2)
                z = 0.0
                for hz0, hz1 in holes:
                    if hz0 > z + 0.01: _core_piece(mb, p0, u, n, a, b, z0 + z, z0 + hz0, core_t, M['mortar'])
                    z = max(z, hz1)
                if z < H: _core_piece(mb, p0, u, n, a, b, z0 + z, z0 + H, core_t, M['mortar'])
        else:
            _core_piece(mb, p0, u, n, 0, L, z0, z0 + H, core_t, M['mortar'])
    sd = 0.16  # stone depth
    for side in faces:
        sgn = 1 if side == 'front' else -1
        off = sgn * (T / 2 - sd / 2 + protrude)
        stagger = R.uniform(0, slen[1])
        for k, (cz, ch) in enumerate(_course_heights(H, R, *course)):
            zc = cz + ch / 2
            blocks = []
            for o in openings:
                ring = o.frame
                hw_lo = o.half_width_at(min(max(cz, o.z), o.top())) if (cz + ch > o.z - ring and cz < o.top() + ring) else None
                # widest extent of the opening (plus its frame ring) within this course
                ws = [o.half_width_at(z) for z in np.linspace(cz, cz + ch, 5)]
                ws = [w for w in ws if w is not None]
                if ws or (o.z - ring < cz + ch and cz < o.top() + ring):
                    w = max(ws) if ws else (0 if not o.arch else 0)
                    if not ws:
                        # course lies in the frame ring above/below the opening
                        if cz >= o.top() - 1e-6 and o.arch: continue  # arch ring handles its own head
                        w = o.w / 2
                    blocks.append((o.s - w - ring, o.s + w + ring))
            for a, b in _free_intervals(0.0, L, blocks):
                s = a
                first = True
                while s < b - 0.02:
                    ln = R.uniform(*slen)
                    if first:
                        ln = (stagger + k * 0.37 * slen[1]) % slen[1] + slen[0] * .5 if a == 0 else ln; first = False
                    if b - (s + ln) < slen[0] * .5: ln = b - s
                    ln = min(ln, b - s)
                    jit = R.uniform(-0.012, 0.012)
                    sh = ch - gap
                    c2 = p0 + u * (s + ln / 2) + n * (off + jit)
                    add_oriented_box(mb, (c2[0], c2[1], z0 + cz + ch / 2), u, n,
                                     (ln - gap, sd + R.uniform(-0.01, 0.02), sh), M['stone'])
                    s += ln
    # end faces: quoin stones wrapping the wall ends
    if quoins:
        for end, sgn in ((p0, -1), (p1, 1)):
            for k, (cz, ch) in enumerate(_course_heights(H, RNG(seed + 7), *course)):
                ln = T + 2 * protrude
                c2 = end + u * sgn * (0.12 - 0.0) * 0 + u * sgn * protrude * .5
                add_oriented_box(mb, (c2[0], c2[1], z0 + cz + ch / 2), n, u, (ln, 0.08 + 0.12 * (k % 2), ch - gap), M['stone'])
    for o in openings:
        opening_dressing(mb, p0, u, n, z0, T, o, M, R, faces)
    if cap:
        # cap stones along the top, slightly overhanging
        s = 0.0
        while s < L - 0.02:
            ln = min(R.uniform(0.6, 1.1), L - s)
            c2 = p0 + u * (s + ln / 2)
            add_oriented_box(mb, (c2[0], c2[1], z0 + H + 0.07), u, n, (ln - 0.02, T + 0.1, 0.14), M['stone'])
            s += ln
        if snow:
            pillow_strip(mb, p0, u, n, L, z0 + H + 0.14, T + 0.12, M['snow'], seed)
    return mb

def _core_piece(mb, p0, u, n, s0, s1, za, zb, t, mat):
    c = p0 + u * (s0 + s1) / 2
    add_oriented_box(mb, (c[0], c[1], (za + zb) / 2), u, n, (s1 - s0, t, zb - za), mat)

def pillow_strip(mb, p0, u, n, L, z, w, mat, seed, h=0.12):
    """snow lying along a wall top / ledge of length L and width w"""
    R = RNG(seed + 31)
    s = 0.0
    while s < L - 0.05:
        ln = min(R.uniform(1.0, 2.2), L - s)
        c = p0 + u * (s + ln / 2)
        _pillow_oriented(mb, (c[0], c[1], z), u, n, (ln + 0.05, w, h * R.uniform(0.7, 1.3)), mat, R.integers(1e6))
        s += ln

def _pillow_oriented(mb, c, u, n, s, mat, seed):
    tmp = MeshBuilder(); pillow(tmp, (0, 0, 0), s, mat, r=min(s[1], s[0]) * .45, seed=seed, droop=0.03)
    rz = math.atan2(u[1], u[0])
    cz, sz = math.cos(rz), math.sin(rz)
    vs = [(c[0] + x * cz - y * sz, c[1] + x * sz + y * cz, c[2] + zz) for x, y, zz in tmp.v]
    base = mb.add(vs, [tuple(i for i in f) for f in tmp.f], mat, smooth=True)

def opening_dressing(mb, p0, u, n, z0, T, o, M, R, faces=('front',)):
    """frame stones (jambs, lintel or voussoir ring, sill), recessed glass or door, mullions, shutters"""
    fr = o.frame; sd = 0.2
    def P(s, dn): c = p0 + u * s + n * dn; return c
    for side in faces:
        sgn = 1 if side == 'front' else -1
        fo = sgn * (T / 2 - sd / 2 + 0.04)
        # jambs: alternating long/short stones up the sides
        zt = o.z + o.h
        k = 0; z = o.z
        while z < zt - 0.05:
            h = min(R.uniform(0.3, 0.45), zt - z)
            wj = fr + (0.08 if k % 2 == 0 else 0)
            for sx in (-1, 1):
                c = P(o.s + sx * (o.w / 2 + wj / 2), fo)
                add_oriented_box(mb, (c[0], c[1], z0 + z + h / 2), u, n, (wj - 0.02, sd, h - 0.02), M['stone'])
            z += h; k += 1
        if o.arch == 'pointed':
            t = fr + 0.04; w = o.w; nv = max(3, int(w * 1.05 / 0.22))
            th_in = math.pi / 3; th_out = math.acos((w / 2) / (w + t))
            for sx in (1, -1):            # right half (centre on the left springer), then the mirrored left half
                cxs = o.s - sx * w / 2
                for i in range(nv):
                    a0, a1 = i / nv, (i + 1) / nv
                    g = 0.012 / w
                    pts = [(a0 * th_in + g, w), (a1 * th_in - g, w), (a1 * th_out - g, w + t), (a0 * th_out + g, w + t)]
                    poly = [(cxs + sx * math.cos(a) * r, zt + math.sin(a) * r) for a, r in pts]
                    if sx < 0: poly = poly[::-1]
                    c = P(0, fo)
                    add_vprism(mb, (c[0], c[1], z0), u, n, poly, sd, M['stone'])
        elif o.arch:
            r0 = o.w / 2; r1 = r0 + fr + 0.04
            nv = max(5, int(math.pi * (r0 + r1) / 2 / 0.22)) | 1
            for i in range(nv):
                a0 = math.pi * i / nv; a1 = math.pi * (i + 1) / nv
                gap = 0.012 / r1
                poly = []
                for a, r in ((a0 + gap, r0), (a1 - gap, r0), (a1 - gap, r1 + (0.06 if i == nv // 2 else 0)), (a0 + gap, r1 + (0.06 if i == nv // 2 else 0))):
                    poly.append((o.s + math.cos(math.pi - a) * r * -1 * -1 if False else o.s - math.cos(a) * r, zt + math.sin(a) * r))
                c = P(0, fo)
                add_vprism(mb, (c[0], c[1], z0), u, n, [(a, b) for a, b in poly], sd, M['stone'])
        else:
            c = P(o.s, fo)
            add_oriented_box(mb, (c[0], c[1], z0 + zt + 0.13), u, n, (o.w + 2 * fr + 0.1, sd, 0.26), M['stone'])
        if o.kind == 'window':
            c = P(o.s, fo - sgn * 0.0)
            add_oriented_box(mb, (c[0], c[1], z0 + o.z - 0.05), u, n, (o.w + 2 * fr + 0.08, sd + 0.08, 0.1), M['stone'])
            # snow on the sill
            c2 = P(o.s - o.w / 2 - fr, fo + sgn * 0.02)
            _pillow_oriented(mb, (c[0] + n[0] * sgn * 0.03, c[1] + n[1] * sgn * 0.03, z0 + o.z), u, n,
                             (o.w + 2 * fr, sd + 0.06, 0.07), M['snow'], R.integers(1e6))
        # the recessed fill: glass (lit or dark), door planks, or nothing for a passage
        rec = sgn * (T / 2 - 0.2)
        if o.kind in ('window', 'slit'):
            gmat = M['glass'] if o.lit else M.get('glass_dark', M['mortar'])
            poly = _opening_poly(o)
            c = P(0, rec)
            add_vprism(mb, (c[0], c[1], z0), u, n, poly, 0.04, gmat)
            if o.mullion and o.kind == 'window' and o.w > 0.5:
                c = P(o.s, rec + sgn * 0.04)
                add_oriented_box(mb, (c[0], c[1], z0 + o.z + o.h / 2 + o.head() / 2), u, n,
                                 (0.06, 0.06, o.h + o.head()), M['iron'])
                add_oriented_box(mb, (c[0], c[1], z0 + o.z + o.h * .55), u, n, (o.w, 0.06, 0.05), M['iron'])
            if o.shutters:
                for sx in (-1, 1):
                    c = P(o.s + sx * (o.w / 2 + fr + o.w / 4 + 0.04), sgn * (T / 2 + 0.08))
                    add_oriented_box(mb, (c[0], c[1], z0 + o.z + o.h / 2), u, n, (o.w / 2, 0.05, o.h), M['wood'])
        elif o.kind == 'door':
            poly = _opening_poly(o)
            c = P(0, rec)
            add_vprism(mb, (c[0], c[1], z0), u, n, poly, 0.08, M['wood'])
            # planks seams and iron straps
            nplank = max(3, int(o.w / 0.18))
            for i in range(1, nplank):
                s = o.s - o.w / 2 + o.w * i / nplank
                c = P(s, rec + sgn * 0.045)
                add_oriented_box(mb, (c[0], c[1], z0 + o.z + o.h / 2), u, n, (0.015, 0.02, o.h), M['mortar'])
            for zz in (0.25, 0.75):
                c = P(o.s, rec + sgn * 0.055)
                add_oriented_box(mb, (c[0], c[1], z0 + o.z + o.h * zz), u, n, (o.w * .92, 0.025, 0.07), M['iron'])
            # threshold step
            c = P(o.s, sgn * (T / 2 + 0.15))
            add_oriented_box(mb, (c[0], c[1], z0 + o.z - 0.08), u, n, (o.w + 0.5, 0.45, 0.16), M['stone'])

def _opening_poly(o):
    pts = [(o.s - o.w / 2, o.z), (o.s + o.w / 2, o.z), (o.s + o.w / 2, o.z + o.h)]
    if o.arch == 'pointed':
        w = o.w; zt = o.z + o.h
        for i in range(1, 9):
            a = math.pi / 3 * i / 8; pts.append((o.s - w / 2 + math.cos(a) * w, zt + math.sin(a) * w))
        for i in range(1, 8):
            a = math.pi - math.pi / 3 + math.pi / 3 * i / 8; pts.append((o.s + w / 2 + math.cos(a) * w, zt + math.sin(a) * w))
    elif o.arch:
        r = o.w / 2
        for i in range(1, 12):
            a = math.pi * i / 12
            pts.append((o.s + math.cos(a) * r, o.z + o.h + math.sin(a) * r))
    pts.append((o.s - o.w / 2, o.z + o.h))
    return pts

def round_masonry(mb, c, r0, r1, z0, H, M, seed=0, course=(0.32, 0.42), slen=(0.5, 0.9), gap=0.018, openings=(),
                  batter=0.0, sd=0.18):
    """a round tower shell: radius r0 at the base -> r1 at the top, plus an optional batter (flared foot, metres).
    openings: list of (angle_rad, Opening) - the Opening's s is ignored, angle places it."""
    R = RNG(seed)
    cx, cy = c
    # core cylinder
    seg = 48
    vs = []; fs = []
    for k, zz in enumerate((z0, z0 + H)):
        rr = (r0 if k == 0 else r1) - sd * .7
        for i in range(seg):
            a = 2 * math.pi * i / seg; vs.append((cx + math.cos(a) * rr, cy + math.sin(a) * rr, zz))
    for i in range(seg):
        j = (i + 1) % seg; fs.append((i, j, seg + j, seg + i))
    fs.append(tuple(range(seg - 1, -1, -1))); fs.append(tuple(range(seg, 2 * seg)))
    mb.add(vs, fs, M['mortar'])
    for k, (cz, ch) in enumerate(_course_heights(H, R, *course)):
        zc = cz + ch / 2; t = zc / H
        rr = r0 + (r1 - r0) * t + batter * max(0, 1 - zc / 2.5) ** 2
        circ = 2 * math.pi * rr
        blocks = []
        for ang, o in openings:
            ws = [o.half_width_at(z) for z in np.linspace(cz, cz + ch, 5)]
            ws = [w for w in ws if w is not None]
            if ws or (o.z - o.frame < cz + ch and cz < o.top() + o.frame):
                w = max(ws) if ws else o.w / 2
                sc = ang * rr
                blocks.append((sc - w - o.frame, sc + w + o.frame))
        a0 = R.uniform(0, 2 * math.pi) * rr
        # walk around the circle from a0; stones that run into an opening's frame are trimmed, not dropped
        s = 0.0
        while s < circ - 0.05:
            ln = min(R.uniform(*slen), circ - s)
            if circ - (s + ln) < slen[0] * .5: ln = circ - s
            pieces = [((a0 + s) , (a0 + s + ln))]
            for lo, hi in blocks:
                nxt = []
                for p0_, p1_ in pieces:
                    for off in (-2 * circ, -circ, 0, circ, 2 * circ):
                        lo2, hi2 = lo + off, hi + off
                        if hi2 <= p0_ or lo2 >= p1_: continue
                        parts = []
                        if lo2 > p0_: parts.append((p0_, lo2))
                        if hi2 < p1_: parts.append((hi2, p1_))
                        p0_, p1_ = (parts[0] if parts else (0, 0))
                        if len(parts) == 2: nxt.append(parts[1])
                    if p1_ - p0_ > 0.1: nxt.append((p0_, p1_))
                pieces = nxt
            for p0_, p1_ in pieces:
                ln2 = p1_ - p0_; sm = (p0_ + p1_) / 2
                a = sm / rr
                ctr = (cx + math.cos(a) * (rr - sd / 2 + 0.03), cy + math.sin(a) * (rr - sd / 2 + 0.03), z0 + cz + ch / 2)
                uu = (-math.sin(a), math.cos(a)); nn = (math.cos(a), math.sin(a))
                add_oriented_box(mb, ctr, uu, nn, (ln2 - gap, sd + R.uniform(-0.01, 0.02), ch - gap), M['stone'])
            s += ln
    for ang, o in openings:
        rr = r0 + (r1 - r0) * ((o.z + o.h / 2) / H)
        p_center = np.array([cx + math.cos(ang) * rr, cy + math.sin(ang) * rr])
        u = np.array([-math.sin(ang), math.cos(ang)]); n = np.array([math.cos(ang), math.sin(ang)])
        # local opening with s=0 at the tangent point; the wall "thickness" is 2*sd centred on the radius
        o2 = Opening(0.0, o.z, o.w, o.h, o.kind, o.arch, o.lit, o.frame, o.shutters, o.mullion)
        opening_dressing(mb, p_center - n * 0.0, u, n, z0, 2 * sd, o2, M, R)

# ----------------------------------------------------------------------------------------------- roofs

class RoofFace:
    """a planar roof face: origin o (world), unit axes eu (along the eave), ev (up the slope), and its outline as a
    convex polygon in (u, v) coordinates"""
    def __init__(self, o, eu, ev, poly):
        self.o = Vector(o); self.eu = Vector(eu).normalized(); self.ev = Vector(ev).normalized()
        self.nrm = self.eu.cross(self.ev).normalized()
        if self.nrm.z < 0: self.nrm = -self.nrm
        self.poly = poly
    def P(self, u, v, h=0.0): return self.o + self.eu * u + self.ev * v + self.nrm * h
    def urange(self, v):
        """intersection of the horizontal line v with the convex outline"""
        xs = []
        pts = self.poly; k = len(pts)
        for i in range(k):
            (u0, v0), (u1, v1) = pts[i], pts[(i + 1) % k]
            if (v0 - v) * (v1 - v) <= 0 and v0 != v1:
                xs.append(u0 + (v - v0) / (v1 - v0) * (u1 - u0))
        if len(xs) < 2: return None
        return min(xs), max(xs)
    @property
    def vmax(self): return max(p[1] for p in self.poly)
    @property
    def vmin(self): return min(p[1] for p in self.poly)

def shingles(mb, face, mat, seed=0, row=0.24, wmin=0.22, wmax=0.42, th=0.045, lift=0.0, ragged=0.03):
    """overlapping rows of shingles/slates; each row tilts so its lower edge stands proud of the row below"""
    R = RNG(seed)
    v = face.vmin
    k = 0
    while v < face.vmax - 0.02:
        r = face.urange(v + row * .5) or face.urange(v + 0.01)
        if r is None: v += row; k += 1; continue
        u0, u1 = r
        u = u0 + (R.uniform(0, wmax) if k % 2 else 0) * 0 + ((k % 2) * wmin * .5)
        u = u0
        first = True
        while u < u1 - 0.03:
            w = R.uniform(wmin, wmax)
            if first and k % 2: w *= .5
            first = False
            if u1 - (u + w) < wmin * .4: w = u1 - u
            w = min(w, u1 - u)
            # clip to the outline at this row's lower and upper v
            ra = face.urange(v + 0.01); rb = face.urange(min(v + row * 1.6, face.vmax - 0.01))
            ul, ur = u, u + w
            drop = R.uniform(0, ragged)
            p = [face.P(ul + 0.01, v - drop, th + lift), face.P(ur - 0.01, v - drop, th + lift),
                 face.P(ur - 0.01, v + row * 1.6, lift), face.P(ul + 0.01, v + row * 1.6, lift)]
            # clip hips: shrink the corners into the outline
            if rb is not None:
                p[3] = face.P(max(ul + 0.01, rb[0]), v + row * 1.6, lift) if ul < rb[0] else p[3]
                p[2] = face.P(min(ur - 0.01, rb[1]), v + row * 1.6, lift) if ur > rb[1] else p[2]
            nrm = face.nrm * 0.02
            vs = p + [q - nrm for q in p]
            fs = [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)]
            mb.add(vs, fs, mat)
            u += w
        v += row; k += 1

def roof_snow(mb, face, mat, seed=0, cover=0.55, thick=0.26, res=0.22, lip=0.32, ice=None):
    """drifted snow on a roof face. Coverage = streaky low-frequency noise (snow slides down the slope, so streaks run
    along v) biased toward the ridge; where coverage is 0 the sheet sinks under the shingles, leaving bare ragged
    patches. At the eave the sheet curls into a rounded roll that overhangs; icicles hang under thick parts."""
    R = RNG(seed)
    def smooth(e0, e1, x):
        t = np.clip((x - e0) / (e1 - e0), 0, 1); return t * t * (3 - 2 * t)
    umin = min(p[0] for p in face.poly); umax = max(p[0] for p in face.poly)
    us = np.arange(umin - res, umax + res * 1.01, res)
    vs_ = np.concatenate([np.linspace(face.vmin - lip, face.vmin, 4)[:-1], np.arange(face.vmin, face.vmax, res), [face.vmax]])
    off = R.uniform(0, 100)
    def thickness(u, v):
        t = (v - face.vmin) / max(face.vmax - face.vmin, 1e-3)
        nz = noise2(u * 0.45 + off, v * 0.22, seed, 3) * 0.88 + noise2(u * 1.6, v * 1.6 + off, seed + 1, 2) * 0.12
        cov = nz + (t - 0.45) * 0.35 + (cover - 0.5)
        return thick * smooth(0.40, 0.52, cov)
    verts = []; idx = {}
    eave_T = {}
    for j, v in enumerate(vs_):
        vv = min(max(v, face.vmin + 1e-3), face.vmax - 1e-3)
        r = face.urange(vv)
        if r is None: continue
        for i, u in enumerate(us):
            uu = min(max(u, r[0] + 0.02), r[1] - 0.02)
            T = thickness(uu, max(v, face.vmin))
            if v < face.vmin:
                d = (face.vmin - v) / lip                       # 0 at the eave, 1 at the tip of the roll
                ang = d * math.pi * 0.75
                rad = max(T, 0.02) * 0.6
                p = face.P(uu, face.vmin + math.sin(ang) * rad * 0.6 - rad * 0.2 * d, -0.05 + (T + 0.02) * math.cos(ang) * 0.9)
                p = p - Vector((0, 0, rad * 0.9 * d * d))
            else:
                p = face.P(uu, v, -0.06 + T + 0.07 * (T > 0.02))
            if abs(v - face.vmin) < 1e-6: eave_T[i] = (T, uu)
            idx[(i, j)] = len(verts); verts.append(tuple(p))
    fs = []
    for (i, j), a in idx.items():
        if (i + 1, j) in idx and (i + 1, j + 1) in idx and (i, j + 1) in idx:
            fs.append((a, idx[(i + 1, j)], idx[(i + 1, j + 1)], idx[(i, j + 1)]))
    mb.add(verts, fs, mat, smooth=True)
    if ice is not None:
        # icicles hang from the eave wherever the snow is thick
        for i, (T, uu) in eave_T.items():
            if T > thick * 0.6 and R.random() < 0.55:
                ln = R.uniform(0.08, 0.45) * (T / thick)
                top = face.P(uu + R.uniform(-.08, .08), face.vmin - 0.05, -0.1)
                w = 0.035 + ln * 0.08
                vs = [top + Vector((-w, -w * .5, 0)), top + Vector((w, -w * .5, 0)), top + Vector((0, w, 0)), top - Vector((0, 0, ln))]
                mb.add([tuple(q) for q in vs], [(0, 1, 2), (0, 3, 1), (1, 3, 2), (2, 3, 0)], ice)

def gable_roof(mb, x0, y0, x1, y1, z_eave, pitch_deg, M, seed=0, axis='x', over=0.35, mat='shingle', snow_cover=0.55,
               ridge_cap=True, gable_fill='plaster'):
    """a gable roof over the rectangle [x0,x1]x[y0,y1]; the ridge runs along `axis`. Returns ridge height."""
    t = math.tan(math.radians(pitch_deg))
    if axis == 'x':
        half = (y1 - y0) / 2; L = x1 - x0; ridge_z = z_eave + half * t
        yc = (y0 + y1) / 2
        slope = math.hypot(half + over, (half + over) * t)
        for sgn in (-1, 1):
            o = Vector((x0 - over, yc + sgn * (half + over), z_eave - over * t))
            eu = Vector((1, 0, 0)); ev = Vector((0, -sgn * (half + over), (half + over) * t)).normalized()
            face = RoofFace(o, eu, ev, [(0, 0), (L + 2 * over, 0), (L + 2 * over, slope), (0, slope)])
            _roof_face_build(mb, face, M, mat, seed + (sgn + 1) * 17, snow_cover)
        if ridge_cap:
            add_box(mb, ((x0 + x1) / 2, yc, ridge_z + 0.02), (L + 2 * over, 0.22, 0.14), M['timber'])
        # gable end walls (triangles) in front/back of the ridge axis
        for xx, sgn in ((x0, -1), (x1, 1)):
            tri = [(y0, z_eave), (y1, z_eave), (yc, ridge_z)]
            _gable_tri(mb, xx, tri, 0.25, M[gable_fill], axis='x')
        return ridge_z
    else:
        half = (x1 - x0) / 2; L = y1 - y0; ridge_z = z_eave + half * t
        xc = (x0 + x1) / 2
        slope = math.hypot(half + over, (half + over) * t)
        for sgn in (-1, 1):
            o = Vector((xc + sgn * (half + over), y0 - over, z_eave - over * t))
            eu = Vector((0, 1, 0)); ev = Vector((-sgn * (half + over), 0, (half + over) * t)).normalized()
            face = RoofFace(o, eu, ev, [(0, 0), (L + 2 * over, 0), (L + 2 * over, slope), (0, slope)])
            _roof_face_build(mb, face, M, mat, seed + (sgn + 1) * 17, snow_cover)
        if ridge_cap:
            add_box(mb, (xc, (y0 + y1) / 2, ridge_z + 0.02), (0.22, L + 2 * over, 0.14), M['timber'])
        for yy in (y0, y1):
            tri = [(x0, z_eave), (x1, z_eave), (xc, ridge_z)]
            _gable_tri(mb, yy, tri, 0.25, M[gable_fill], axis='y')
        return ridge_z

def _gable_tri(mb, pos, tri, depth, mat, axis):
    if axis == 'x':   # triangle in the YZ plane at x = pos
        vs = [(pos - depth / 2, a, b) for a, b in tri] + [(pos + depth / 2, a, b) for a, b in tri]
    else:
        vs = [(a, pos - depth / 2, b) for a, b in tri] + [(a, pos + depth / 2, b) for a, b in tri]
    fs = [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)]
    mb.add(vs, fs, mat)

def _roof_face_build(mb, face, M, mat, seed, snow_cover):
    # the deck under the shingles (so gaps never show sky)
    k = len(face.poly)
    deck = [face.P(u, v, -0.03) for u, v in face.poly]
    deck2 = [face.P(u, v, -0.15) for u, v in face.poly]
    fs = [tuple(range(k)), tuple(range(2 * k - 1, k - 1, -1))]
    for i in range(k):
        j = (i + 1) % k; fs.append((i, k + i, k + j, j))
    mb.add([tuple(p) for p in deck + deck2], fs, M['timber'])
    shingles(mb, face, M[mat], seed)
    if snow_cover > 0:
        roof_snow(mb, face, M['snow'], seed + 3, cover=snow_cover, ice=M.get('ice'))

def hip_roof(mb, x0, y0, x1, y1, z_eave, pitch_deg, M, seed=0, over=0.35, mat='slate', snow_cover=0.55, half_hip=0.0):
    """hip roof (all four sides slope). The ridge runs along the longer side. half_hip in 0..1 cuts the hip ends
    short (a jerkinhead): the end triangles then stop below the ridge and a small gable wall rises above them."""
    t = math.tan(math.radians(pitch_deg))
    X0, Y0, X1, Y1 = x0 - over, y0 - over, x1 + over, y1 + over
    W = X1 - X0; D = Y1 - Y0
    zE = z_eave - over * t
    along_x = W >= D
    if not along_x:
        # rotate the problem: build with swapped axes through a transform
        raise NotImplementedError("hip_roof: make the long side along x")
    half = D / 2; rise = half * t; ridge_z = zE + rise
    inset = half  # ridge ends inset by half the depth (45° hips in plan)
    slope = math.hypot(half, rise)
    hh = half_hip
    # long faces (trapezoids)
    for sgn in (-1, 1):
        o = Vector((X0, (Y0 + Y1) / 2 + sgn * half, zE))
        eu = Vector((1, 0, 0)); ev = Vector((0, -sgn * half, rise)).normalized()
        a = inset * (1 - hh)
        if hh > 0:
            b = slope * (1 - hh)
            poly = [(0, 0), (W, 0), (W - a, b), (W - a, slope), (a, slope), (a, b)]
        else:
            poly = [(0, 0), (W, 0), (W - a, slope), (a, slope)]
        face = RoofFace(o, eu, ev, poly)
        _roof_face_build(mb, face, M, mat, seed + (sgn + 1) * 13, snow_cover)
    # hip ends (triangles; truncated for a half-hip)
    for sgn in (-1, 1):
        xe = X0 if sgn < 0 else X1
        o = Vector((xe, (Y0 + Y1) / 2 + half * sgn * -1 * -1, zE))
        # local frame: eu along -y..+y (eave), ev up toward the ridge end
        eu = Vector((0, -sgn, 0)) * -1 if sgn < 0 else Vector((0, 1, 0)) * -1
        eu = Vector((0, 1, 0)) if sgn > 0 else Vector((0, -1, 0))
        o = Vector((xe, (Y0 + Y1) / 2 - eu.y * half, zE))
        ev = Vector((-sgn * inset, 0, rise)).normalized()
        sl = math.hypot(inset, rise)
        vt = sl * (1 - hh) if hh > 0 else sl
        wt = (D) * hh / 2
        if hh > 0:
            poly = [(0, 0), (D, 0), (D / 2 + D / 2 * hh, vt), (D / 2 - D / 2 * hh, vt)]
        else:
            poly = [(0, 0), (D, 0), (D / 2, sl)]
        face = RoofFace(o, eu, ev, poly)
        _roof_face_build(mb, face, M, mat, seed + 40 + (sgn + 1) * 7, snow_cover)
        if hh > 0:
            # little gable wall above the truncated hip
            zg = zE + rise * (1 - hh)
            xg = xe - sgn * inset * (1 - hh)
            yc = (Y0 + Y1) / 2
            tri = [(yc - D / 2 * hh, zg), (yc + D / 2 * hh, zg), (yc, ridge_z)]
            _gable_tri(mb, xg + sgn * 0.0, tri, 0.12, M['timber'], 'x')
    # ridge cap
    add_box(mb, ((X0 + X1) / 2, (Y0 + Y1) / 2, ridge_z + 0.03), (W - 2 * inset * (1 - hh) + 0.2, 0.2, 0.14), M['timber'])
    return ridge_z

def cone_roof(mb, c, r, z_base, h, M, seed=0, mat='slate', over=0.4, snow_cover=0.55, rows=None, finial=True):
    """conical roof with rings of tapered slates, a snow cap and a finial"""
    R = RNG(seed)
    cx, cy = c
    rb = r + over
    zb = z_base - over * (h / r)
    slant = math.hypot(rb, h + over * h / r)
    row = 0.26
    n_rows = int(slant / row)
    th = 0.05
    for k in range(n_rows):
        t0 = k / n_rows; t1 = min(1, (k + 1.6) / n_rows)
        r0 = rb * (1 - t0); r1 = rb * (1 - t1)
        z0 = zb + (h + over * h / r) * t0; z1 = zb + (h + over * h / r) * t1
        if r0 < 0.08: break
        nseg = max(6, int(2 * math.pi * r0 / R.uniform(0.28, 0.4)))
        a_off = R.uniform(0, 2 * math.pi)
        for i in range(nseg):
            a0 = a_off + 2 * math.pi * i / nseg + 0.01; a1 = a_off + 2 * math.pi * (i + 1) / nseg - 0.01
            drop = R.uniform(0, 0.03)
            p = [(cx + math.cos(a0) * (r0 + th), cy + math.sin(a0) * (r0 + th), z0 - drop),
                 (cx + math.cos(a1) * (r0 + th), cy + math.sin(a1) * (r0 + th), z0 - drop),
                 (cx + math.cos(a1) * r1, cy + math.sin(a1) * r1, z1),
                 (cx + math.cos(a0) * r1, cy + math.sin(a0) * r1, z1)]
            q = [(x * 1, y, z - 0.03) for x, y, z in p]
            q = [(cx + (x - cx) * 0.97, cy + (y - cy) * 0.97, z - 0.02) for x, y, z in p]
            mb.add(p + q, [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M[mat])
    # deck
    seg = 40
    vs = [(cx + math.cos(2 * math.pi * i / seg) * (rb - 0.05), cy + math.sin(2 * math.pi * i / seg) * (rb - 0.05), zb + 0.02) for i in range(seg)]
    vs.append((cx, cy, z_base + h - 0.05))
    fs = [(i, (i + 1) % seg, seg) for i in range(seg)] + [tuple(range(seg - 1, -1, -1))]
    mb.add(vs, fs, M['timber'])
    if snow_cover > 0:
        # snow: patchy shell on the upper cone, thicker toward the top, sliding off the eave
        segs = 64; rings = 18
        verts = []; faces = []
        off = R.uniform(0, 50)
        for j in range(rings + 1):
            t = j / rings
            for i in range(segs):
                a = 2 * math.pi * i / segs
                rr = rb * (1 - t); zz = zb + (h + over * h / r) * t
                nz = noise2(math.cos(a) * 2 + off, math.sin(a) * 2 + t * 3, seed, 3)
                cov = nz + (t - .3) * .6 + (snow_cover - .5) * 1.4
                d = 0.2 * np.clip((cov - 0.45) * 3, -0.5, 1) + 0.06
                nrm = Vector((math.cos(a) * h, math.sin(a) * h, rb)).normalized()
                verts.append((cx + math.cos(a) * rr + nrm.x * d, cy + math.sin(a) * rr + nrm.y * d, zz + nrm.z * d))
        for j in range(rings):
            for i in range(segs):
                a = j * segs + i; b = j * segs + (i + 1) % segs
                faces.append((a, b, b + segs, a + segs))
        mb.add(verts, faces, M['snow'], smooth=True)
    if finial:
        add_box(mb, (cx, cy, z_base + h + 0.35), (0.08, 0.08, 0.9), M['iron'])
        add_box(mb, (cx, cy, z_base + h + 0.6), (0.4, 0.06, 0.06), M['iron'])

def pyramid_roof(mb, x0, y0, x1, y1, z_eave, h, M, seed=0, mat='slate', over=0.3, snow_cover=0.55):
    """square pyramid (spire-like when h is large)"""
    X0, Y0, X1, Y1 = x0 - over, y0 - over, x1 + over, y1 + over
    cx, cy = (X0 + X1) / 2, (Y0 + Y1) / 2
    W = X1 - X0; D = Y1 - Y0
    zE = z_eave - over * h / ((x1 - x0) / 2)
    apex = Vector((cx, cy, z_eave + h))
    corners = [Vector((X0, Y0, zE)), Vector((X1, Y0, zE)), Vector((X1, Y1, zE)), Vector((X0, Y1, zE))]
    for i in range(4):
        a, b = corners[i], corners[(i + 1) % 4]
        eu = (b - a).normalized(); L = (b - a).length
        mid = (a + b) / 2
        ev = (apex - mid).normalized(); sl = (apex - mid).length
        face = RoofFace(a, eu, ev, [(0, 0), (L, 0), (L / 2, sl)])
        _roof_face_build(mb, face, M, mat, seed + i * 11, snow_cover)
    add_box(mb, (cx, cy, z_eave + h + 0.3), (0.08, 0.08, 0.8), M['iron'])
    return z_eave + h

# ----------------------------------------------------------------------------------------------- timber framing

def timber_frame_wall(mb, p0, p1, z0, H, M, seed=0, windows=(), braces=True, post=0.18, depth=0.2, gable=None):
    """a jettied upper storey wall: plaster infill between oak beams (sill, plate, posts, mid rail, braces).
    windows: list of (s, z, w, h, lit)"""
    R = RNG(seed)
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)); u = d / L
    n = np.array([u[1], -u[0]])
    # plaster infill panel (slightly recessed)
    c = (p0 + p1) / 2 - n * 0.0
    add_oriented_box(mb, (c[0], c[1], z0 + H / 2), u, n, (L, depth - 0.06, H), M['plaster'])
    fo = depth / 2  # beams stand proud on the front face
    def beam(s0, s1, za, zb, w=post):
        cc = p0 + u * (s0 + s1) / 2 + n * (fo - 0.02)
        add_oriented_box(mb, (cc[0], cc[1], (za + zb) / 2), u, n, (max(s1 - s0, w), 0.08, max(zb - za, w)), M['timber'])
    beam(0, L, z0, z0 + post)              # sill
    beam(0, L, z0 + H - post, z0 + H)      # plate
    n_bays = max(2, int(round(L / 1.4)))
    xs = [L * i / n_bays for i in range(n_bays + 1)]
    for i, x in enumerate(xs):
        x = min(max(x, post / 2), L - post / 2)
        beam(x - post / 2, x + post / 2, z0, z0 + H)
    rail = z0 + H * 0.45
    win_spans = [(s - w / 2 - 0.1, s + w / 2 + 0.1) for s, z, w, h, lit in windows]
    for i in range(n_bays):
        a, b = xs[i] + post / 2, xs[i + 1] - post / 2
        occupied = any(not (hi < a or lo > b) for lo, hi in win_spans)
        beam(a, b, rail - 0.07, rail + 0.07, 0.14)
        if braces and not occupied:
            # a diagonal brace (as a thin rotated box) in the lower or upper panel
            up = (i % 2 == 0)
            za, zb = (z0 + post, rail - 0.07) if R.random() < .5 else (rail + 0.07, z0 + H - post)
            sa, sb = (a, b) if up else (b, a)
            pa = p0 + u * sa + n * (fo - 0.02); pb = p0 + u * sb + n * (fo - 0.02)
            mid = (pa + pb) / 2; ln = math.hypot(b - a, zb - za)
            ang = math.atan2(zb - za, sb - sa)
            _rot_beam(mb, (mid[0], mid[1], (za + zb) / 2), u, n, ln, 0.12, ang, M['timber'])
    for s, z, w, h, lit in windows:
        cc = p0 + u * s + n * (fo - 0.05)
        add_oriented_box(mb, (cc[0], cc[1], z0 + z + h / 2), u, n, (w, 0.04, h), M['glass'] if lit else M['glass_dark'])
        # frame + mullion cross
        for (ds, dz, ww, hh) in ((-w / 2 - 0.05, h / 2, 0.1, h + 0.2), (w / 2 + 0.05, h / 2, 0.1, h + 0.2),
                                 (0, -0.05, w + 0.2, 0.1), (0, h + 0.05, w + 0.2, 0.1), (0, h / 2, 0.05, h), (0, h * .5, w, 0.05)):
            c2 = p0 + u * (s + ds) + n * (fo)
            add_oriented_box(mb, (c2[0], c2[1], z0 + z + dz), u, n, (ww, 0.07, hh), M['timber'])
        # sill snow
        c3 = p0 + u * s + n * (fo + 0.04)
        _pillow_oriented(mb, (c3[0], c3[1], z0 + z - 0.02), u, n, (w + 0.25, 0.16, 0.06), M['snow'], R.integers(1e6))
        # shutters
        if R.random() < .6:
            for sx in (-1, 1):
                c4 = p0 + u * (s + sx * (w / 2 + 0.12 + w / 4)) + n * (fo + 0.03)
                add_oriented_box(mb, (c4[0], c4[1], z0 + z + h / 2), u, n, (w / 2, 0.04, h + 0.1), M['wood'])

def _rot_beam(mb, c, u, n, ln, w, ang, mat):
    u3 = Vector((u[0], u[1], 0)).normalized(); n3 = Vector((n[0], n[1], 0)).normalized(); z3 = Vector((0, 0, 1))
    ax = u3 * math.cos(ang) + z3 * math.sin(ang); up = -u3 * math.sin(ang) + z3 * math.cos(ang)
    C = Vector(c); vs = []
    for dz in (-w / 2, w / 2):
        for dx, dy in ((-ln / 2, -0.04), (ln / 2, -0.04), (ln / 2, 0.04), (-ln / 2, 0.04)):
            vs.append(C + ax * dx + n3 * dy + up * dz)
    mb.add(vs, [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], mat)

# ----------------------------------------------------------------------------------------------- stairs & battlements

def stair(mb, p0, direction, width, n_steps, rise, run, M, seed=0, cheek=True, cheek_w=0.45, snow=True):
    """a straight stone stair starting at p0 (bottom front centre, z included), climbing along `direction` (XY).
    Each tread is one or two long stones; cheek walls step with the flight. Snow lies on the back of each tread."""
    R = RNG(seed)
    d = Vector((direction[0], direction[1], 0)).normalized(); side = Vector((d.y, -d.x, 0))
    P0 = Vector(p0)
    for i in range(n_steps):
        z = P0.z + rise * i
        c = P0 + d * (run * i + run / 2)
        # step block runs down to the ground so the stair is solid, not floating
        h = rise * (i + 1)
        parts = 1 if width < 2.2 else 2
        for k in range(parts):
            w = width / parts
            cc = c + side * (-width / 2 + w * (k + .5))
            add_oriented_box(mb, (cc.x, cc.y, P0.z + h / 2), side, d, (w - 0.02, run - 0.01 + 0.04, h), M['stone'])
        if snow:
            cs = c + d * (run * .18)
            _pillow_oriented(mb, (cs.x, cs.y, P0.z + h), side, d, (width * R.uniform(.7, .95), run * .55, 0.07),
                             M['snow'], R.integers(1e6))
    if cheek:
        # a stepped cheek wall each side, top following the pitch line
        for sgn in (-1, 1):
            for i in range(n_steps):
                c = P0 + d * (run * i + run / 2) + side * sgn * (width / 2 + cheek_w / 2)
                h = rise * (i + 1) + 0.45
                add_oriented_box(mb, (c.x, c.y, P0.z + h / 2), side, d, (cheek_w, run + 0.005, h), M['stone'])
                _pillow_oriented(mb, (c.x, c.y, P0.z + h), side, d, (cheek_w + 0.05, run + 0.02, 0.06), M['snow'], R.integers(1e6))
    return P0 + d * run * n_steps + Vector((0, 0, rise * n_steps))

def battlements(mb, p0, p1, z, T, M, seed=0, merlon=0.7, crenel=0.5, mh=0.9, face_n=None):
    """merlons (each its own block with a cap) along a wall top from p0 to p1 at height z"""
    R = RNG(seed)
    p0 = np.array(p0, float); p1 = np.array(p1, float); d = p1 - p0; L = float(np.linalg.norm(d)); u = d / L
    n = np.array([u[1], -u[0]])
    s = 0.0
    period = merlon + crenel
    k = int((L + crenel) / period)
    start = (L - (k * period - crenel)) / 2
    for i in range(k):
        a = start + i * period
        c = p0 + u * (a + merlon / 2)
        add_oriented_box(mb, (c[0], c[1], z + mh / 2), u, n, (merlon, T, mh), M['stone'])
        add_oriented_box(mb, (c[0], c[1], z + mh + 0.05), u, n, (merlon + 0.08, T + 0.08, 0.1), M['stone'])
        _pillow_oriented(mb, (c[0], c[1], z + mh + 0.1), u, n, (merlon + 0.06, T + 0.06, 0.12 * R.uniform(.7, 1.3)), M['snow'], R.integers(1e6))
