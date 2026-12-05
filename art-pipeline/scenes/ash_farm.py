"""Ashen Hamlet, stage 1 (bg_ash, waves 1-12): the burning farmstead.

A muddy farm track (the lane) wanders past a farmyard, widening into a trampled apron at the yard gate. Behind it,
left of centre, the great timber barn burns as a whole: its thatch roof scorched dark in patches and broken through in
a few holes with fire coming out, fire and light pouring from both windows and the open doors, the walls blackened in
soot plumes above every opening and broken through in one place (owner, review 20261203-0558-ashen-hamlet-layouts-rev1).
Right of it the farmhouse, shutters lit; between them the yard gate (the Glimpse: a farm cat in the hayloft).
Beyond, hedged fields roll over gentle rises (no single round hill) to the windmill; then the far country in receding
ridges, planned for the drawn far field: hedgerows and copses on each crest, the hamlet and its chapel spire to the
right, another farm burning far off to the left, woods, and low hills under a smoke-dark dusk. Rain is a live layer.
The flames themselves are hand-animated pixel flames (a live layer); tools/fx/flames_still.py draws one frame of
them on the layout still, seated from the marks this scene prints.

Same stage camera and game contract as bg_frost: lane y 0..13.6 at z 0 = screen rows 460..366.
"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, arch, nature, props, util, mats
from lib.arch import Opening, RoofFace
from scenes.ashen import LANE, library_ash, farmland, lights, run
from scenes import farfield as FF

BX, BY = -8.0, 22.0          # barn centre
BW, BD, BH = 16.0, 10.0, 6.0 # barn width, depth, wall height
PITCH = 48
HX, HY = 13.0, 21.0          # farmhouse centre
MX, MY = -52.0, 80.0         # windmill, on its own rise left of the barn
FAR_Y = 118.0                # where the far country (drawn far field) begins

# roof holes on the front slope (u along the eave from its left end, v up the slope from the eave, radius)
HOLES_F = [(3.2, 3.4, 1.15), (7.4, 2.4, 0.95), (12.6, 4.2, 1.25)]
HOLES_B = [(5.0, 5.2, 1.0)]
# openings in the front wall: (s0, s1, z0, z1) along the wall from its left end
WIN_L = (1.4, 2.6, 2.4, 3.6)
DOOR = (BW / 2 - 1.8, BW / 2 + 1.8, 0.0, 4.0)
WIN_R = (13.4, 14.6, 2.4, 3.6)
BREAK = (10.6, 12.1, 0.7, 2.3)      # a burnt-through panel


def land(X, Y):
    """flat yard and track in front; behind, several gentle rises of different sizes (owner: variation in ground
    height, not one round unnaturally high hill), the windmill on the second"""
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    g = np.clip((Y - 18) / 22, 0, 1)
    rises = (3.4 * np.exp(-(((X - MX) / 30.0) ** 2 + ((Y - MY) / 20.0) ** 2))
             + 2.0 * np.exp(-(((X - 34) / 42.0) ** 2 + ((Y - 64) / 16.0) ** 2))
             + 1.4 * np.exp(-(((X + 78) / 26.0) ** 2 + ((Y - 52) / 14.0) ** 2))
             + 2.6 * np.exp(-(((X - 92) / 40.0) ** 2 + ((Y - 100) / 22.0) ** 2))
             + 1.2 * np.exp(-(((X + 4) / 24.0) ** 2 + ((Y - 48) / 10.0) ** 2)))
    swell = np.clip((Y - 30) / 90, 0, 1) * 1.8 + (util.noise2(X * .03, Y * .03, 960, 3) - .5) * 1.6
    n = (util.noise2(X * .05, Y * .05, 961, 3) - .5) * 0.5 * np.clip((Y - 16) / 10, 0, 1)
    return g * (rises + swell) + n


def terrain(X, Y):
    """the stage land, running on into the far country's ridges with no seam"""
    return FF.ridge_land(X, Y, FAR_Y, base=2.2, seed=2600, near=land)


field_kind, hedge_lines = FF.field_kind, FF.hedge_lines


# ---------------------------------------------------------------------------------------------- the burning barn
def holed_wall(mb, p0, p1, z0, H, holes, M, seed, braces=True):
    """a timber-framed wall with real rectangular holes in it: the wall is split into solid pieces around them"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); L = float(np.linalg.norm(p1 - p0)); u = (p1 - p0) / L
    cuts = sorted({0.0, L} | {max(0.0, min(L, v)) for h in holes for v in (h[0], h[1])})
    k = 0
    for a, b in zip(cuts[:-1], cuts[1:]):
        if b - a < 0.05: continue
        m = (a + b) / 2
        hz = sorted((h[2], h[3]) for h in holes if h[0] < m < h[1])
        zs = [z0]
        for za, zb in hz: zs += [z0 + za, z0 + zb]
        zs.append(z0 + H)
        for za, zb in zip(zs[0::2], zs[1::2]):
            if zb - za < 0.08: continue
            arch.timber_frame_wall(mb, tuple(p0 + u * a), tuple(p0 + u * b), za, zb - za, M, seed=seed + k, windows=[],
                                   braces=braces and (b - a) > 2.0 and (zb - za) > 3.0)
            k += 1


def soot(mb, p0, p1, depth, M, s0, s1, z0, z1, rg, spread=0.8, mat='charred'):
    """a soot plume on a wall face: black, widening upward from an opening (fire licking out leaves these)"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); L = float(np.linalg.norm(p1 - p0)); u = (p1 - p0) / L
    n = np.array([u[1], -u[0]])
    o = p0 - n * (depth / 2 + 0.035)
    pts = []
    for t in np.linspace(0, 1, 7):            # left edge going up, then the right edge coming down
        pts.append((s0 - spread * t * rg.uniform(0.6, 1.2), z0 + (z1 - z0) * t))
    top = [(s0 - spread + (s1 - s0 + 2 * spread) * t, z1 + rg.uniform(-0.25, 0.25)) for t in np.linspace(0.15, 0.85, 4)]
    pts += top
    for t in np.linspace(1, 0, 7):
        pts.append((s1 + spread * t * rg.uniform(0.6, 1.2), z0 + (z1 - z0) * t))
    arch.add_vprism(mb, (o[0], o[1], 0), (u[0], u[1]), (n[0], n[1]), pts, 0.03, M[mat])


def blotch(mb, p0, p1, depth, M, s, z, r, rg, mat='charred'):
    """an irregular scorch mark on a wall face"""
    p0 = np.array(p0, float); p1 = np.array(p1, float); L = float(np.linalg.norm(p1 - p0)); u = (p1 - p0) / L
    n = np.array([u[1], -u[0]]); o = p0 - n * (depth / 2 + 0.035)
    k = 11
    pts = [(s + math.cos(2 * math.pi * i / k) * r * rg.uniform(0.6, 1.2), z + math.sin(2 * math.pi * i / k) * r * rg.uniform(0.5, 1.0))
           for i in range(k)]
    arch.add_vprism(mb, (o[0], o[1], 0), (u[0], u[1]), (n[0], n[1]), pts, 0.03, M[mat])


def roof_face(mb, face, M, holes, seed, row=0.24):
    """a thatch roof face with burnt-through holes: the deck and the thatch skip each hole; thatch darkens to charred
    in a ragged ring round each hole and in scattered scorch patches; charred rafters run under it all, so through
    every hole you see the rafters against the fire"""
    rg = util.rng(seed)
    def hole_r(u, v):
        best = 9.0
        for hu, hv, hr in holes:
            a = math.atan2(v - hv, u - hu)
            rr = hr * (1 + 0.28 * math.sin(3 * a + hu) + 0.18 * math.sin(5 * a + hv))
            best = min(best, math.hypot(u - hu, v - hv) / rr)
        return best
    def scorched(u, v):
        hr = hole_r(u, v)
        if hr < 2.0 + 0.4 * util.noise2(np.array([u * 0.8]), np.array([v * 0.8]), seed, 2)[0]: return True
        return util.noise2(np.array([u * 0.35]), np.array([v * 0.5]), seed + 7, 3)[0] > 0.66
    umax = max(p[0] for p in face.poly); vmax = face.vmax
    # the deck: small tiles, none inside a hole
    st = 0.3
    for iu in range(int(umax / st)):
        for iv in range(int(vmax / st)):
            u0, v0 = iu * st, iv * st
            if hole_r(u0 + st / 2, v0 + st / 2) < 1.08: continue
            q = [face.P(u0, v0, -0.03), face.P(u0 + st, v0, -0.03), face.P(u0 + st, v0 + st, -0.03), face.P(u0, v0 + st, -0.03)]
            mb.add([tuple(p) for p in q] + [tuple(p - face.nrm * 0.1) for p in q],
                   [(0, 1, 2, 3), (7, 6, 5, 4), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], M['timber'])
    # rafters under the deck, every 0.9 m, charred
    u = 0.45
    while u < umax:
        c = face.P(u, vmax / 2, -0.28)
        mb.add_bm(util.bevel_box_bm((0.16, vmax, 0.2), 0.01), M['charred'],
                  _frame(c, face.eu, face.ev, face.nrm))
        u += 0.9 + rg.uniform(-0.1, 0.1)
    # the thatch, row by row
    v = 0.0; k = 0
    while v < vmax - 0.02:
        u = 0.0 if k % 2 == 0 else -0.12
        while u < umax - 0.03:
            w = rg.uniform(0.22, 0.42); ul, ur = max(0.0, u), min(umax, u + w)
            uc, vc = (ul + ur) / 2, v + row * 0.8
            hr = hole_r(uc, vc)
            if hr < 1.0 + rg.uniform(0.0, 0.25):
                u += w; continue
            mat = M['charred'] if scorched(uc, vc) else M['thatch']
            drop = rg.uniform(0, 0.03) + (0.12 * rg.random() if hr < 1.5 else 0.0)      # ragged, sagging edge near holes
            vtop = min(v + row * 1.6, vmax)
            p = [face.P(ul + 0.01, v - drop, 0.045), face.P(ur - 0.01, v - drop, 0.045), face.P(ur - 0.01, vtop, 0.0), face.P(ul + 0.01, vtop, 0.0)]
            nrm = face.nrm * 0.02
            mb.add([tuple(q) for q in p] + [tuple(q - nrm) for q in p],
                   [(0, 1, 2, 3), (4, 7, 6, 5), (0, 4, 5, 1), (1, 5, 6, 2), (2, 6, 7, 3), (3, 7, 4, 0)], mat)
            u += w
        v += row; k += 1


def _frame(c, eu, ev, nrm):
    from mathutils import Matrix
    m = Matrix.Identity(4)
    for r in range(3):
        m[r][0], m[r][1], m[r][2], m[r][3] = eu[r], ev[r], nrm[r], c[r]
    return m


def barn(sc, M, C):
    """the great barn, burning as a whole; returns its flame seats as marks"""
    mb = util.MeshBuilder(); rg = util.rng(970)
    x0, x1, y0, y1 = BX - BW / 2, BX + BW / 2, BY - BD / 2, BY + BD / 2
    MC = dict(M); MC['plaster'] = M['plaster_burnt']
    # the front wall: both windows and the doorway are real holes, and one panel is burnt through
    holed_wall(mb, (x0, y0), (x1, y0), 0.0, BH, [WIN_L, DOOR, WIN_R, BREAK], MC, seed=971)
    for sgn in (-1, 1):                                        # door posts and lintel
        arch.add_box(mb, (BX + sgn * 1.9, y0 - 0.1, 2.0), (0.3, 0.35, 4.0), M['timber'])
    arch.add_box(mb, (BX, y0 - 0.1, 4.1), (4.4, 0.35, 0.3), M['charred'])
    for (s0, s1, za, zb) in (WIN_L, WIN_R):                    # window frames, the shutters burnt away
        for (ds, dz, ww, hh) in ((s0 - 0.06, (za + zb) / 2, 0.12, zb - za + 0.2), (s1 + 0.06, (za + zb) / 2, 0.12, zb - za + 0.2),
                                 ((s0 + s1) / 2, za - 0.06, s1 - s0 + 0.3, 0.12), ((s0 + s1) / 2, zb + 0.06, s1 - s0 + 0.3, 0.12)):
            arch.add_box(mb, (x0 + ds, y0 - 0.12, dz), (ww, 0.1, hh), M['charred'])
        arch.add_box(mb, (x0 + s0 - 0.3, y0 - 0.2, za + 0.2), (0.35, 0.05, 0.9), M['charred'], rz=0.3)   # a hanging burnt shutter
    # the burnt-through panel: splintered lath and charred stumps round the hole
    s0, s1, za, zb = BREAK
    for k in range(7):
        ss = rg.uniform(s0, s1); top = rg.random() < 0.5
        zz = zb - rg.uniform(0, 0.35) if top else za + rg.uniform(0, 0.35)
        arch.add_box(mb, (x0 + ss, y0 - 0.05, zz), (0.05, 0.06, rg.uniform(0.3, 0.7)), M['charred'], rz=rg.uniform(-.4, .4))
    # soot plumes above every opening, scorch blotches, and the charcoal ring round the break
    for (s0, s1, za, zb) in (WIN_L, WIN_R):
        soot(mb, (x0, y0), (x1, y0), 0.2, M, s0, s1, zb, BH, rg, spread=0.9)
    soot(mb, (x0, y0), (x1, y0), 0.2, M, DOOR[0] + 0.3, DOOR[1] - 0.3, DOOR[3], BH, rg, spread=1.2)
    soot(mb, (x0, y0), (x1, y0), 0.2, M, BREAK[0], BREAK[1], BREAK[3], BH, rg, spread=1.0)
    for (s, z, r) in ((5.2, 1.0, 0.7), (4.4, 4.6, 0.6), (15.1, 1.6, 0.5), (0.6, 0.8, 0.5), (10.9, 4.9, 0.7)):
        blotch(mb, (x0, y0), (x1, y0), 0.2, M, s, z, r, rg)
    # the side and back walls; the right side (we see it) is burnt through near the back and sooted
    holed_wall(mb, (x1, y0), (x1, y1), 0.0, BH, [(5.6, 7.2, 1.2, 3.0)], MC, seed=972)
    soot(mb, (x1, y0), (x1, y1), 0.2, M, 5.6, 7.2, 3.0, BH, rg, spread=1.0)
    blotch(mb, (x1, y0), (x1, y1), 0.2, M, 2.0, 2.2, 0.8, rg)
    for (p0, p1) in [((x1, y1), (x0, y1)), ((x0, y1), (x0, y0))]:
        arch.timber_frame_wall(mb, p0, p1, 0.0, BH, MC, seed=973 + int(p0[0]), windows=[])
    # the two big door leaves stand open outward, one hanging off its upper hinge
    th_ = math.radians(62)
    for sgn in (-1, 1):
        hx_ = BX + sgn * 1.8
        cx_ = hx_ + sgn * 0.9 * math.cos(th_); cy_ = y0 - 0.9 * math.sin(th_)
        arch.add_box(mb, (cx_, cy_, 1.95 if sgn > 0 else 1.6), (1.8, 0.1, 3.8), M['charred'] if sgn < 0 else M['wood'], rz=-sgn * th_)
    # inside: mud floor, straw, stalls, a loft over the back half, burning hay heaps (the fire's bed)
    arch.add_box(mb, (BX, BY, 0.05), (BW - 0.6, BD - 0.6, 0.1), M['mud'])
    rs = util.rng(977)
    for k in range(40):
        arch.add_box(mb, (BX + rs.uniform(-BW / 2 + 1, BW / 2 - 1), BY + rs.uniform(-BD / 2 + 1, BD / 2 - 1), 0.15),
                     (rs.uniform(0.4, 1.0), rs.uniform(0.4, 1.0), 0.12), M['wheat'], rz=rs.uniform(0, 3))
    for k in range(4):
        arch.add_box(mb, (BX - 4.5 + k * 3.0, y1 - 2.2, 0.7), (0.12, 3.0, 1.4), M['charred'])
    arch.add_box(mb, (BX, BY + 2.0, BH - 0.1), (BW - 0.6, BD / 2 - 0.4, 0.2), M['charred'])      # the loft floor
    for (hx_, hy_, w_, d_, h_) in ((BX - 1.0, BY + 0.6, 2.6, 1.6, 0.9), (BX + 1.5, BY + 1.8, 2.2, 1.8, 1.2),
                                   (x0 + 1.6, BY - 2.0, 1.6, 1.4, 0.7), (x1 - 1.8, BY - 1.5, 1.8, 1.4, 0.8)):
        arch.add_box(mb, (hx_, hy_, h_ / 2), (w_, d_, h_), M['ember'])
    for (u_, v_, r_) in HOLES_F:                               # burning hay on the loft under the roof holes
        lx = x0 - 0.5 + u_; ly = y0 + 1.5
        arch.add_box(mb, (lx, max(ly, BY + 0.3), BH + 0.25), (r_ * 1.6, 1.6, 0.5), M['ember'])
    mb.build('barn', C['architecture'])
    # the roof: whole, thatched, scorched and holed
    mb = util.MeshBuilder()
    t = math.tan(math.radians(PITCH)); half = BD / 2; over = 0.5; yc = BY
    slope = math.hypot(half + over, (half + over) * t)
    for sgn, holes in ((-1, HOLES_F), (1, HOLES_B)):
        o = Vector((x0 - over, yc + sgn * (half + over), BH - over * t))
        eu = Vector((1, 0, 0)); ev = Vector((0, -sgn * (half + over), (half + over) * t)).normalized()
        face = RoofFace(o, eu, ev, [(0, 0), (BW + 2 * over, 0), (BW + 2 * over, slope), (0, slope)])
        roof_face(mb, face, M, holes, seed=978 + sgn)
    ridge_z = BH + half * t
    arch.add_box(mb, (BX, yc, ridge_z + 0.02), (BW + 2 * over, 0.22, 0.14), M['charred'])
    for xx in (x0, x1):
        arch._gable_tri(mb, xx, [(y0, BH), (y1, BH), (yc, ridge_z)], 0.25, M['plaster_burnt'], axis='x')
    mb.build('barn_roof', C['architecture'])
    # the fire's light: inside, low by the door, under each roof hole and out of each window
    for (x, y, z, w) in [(BX, BY, 2.0, 5000), (BX, y0 + 1.2, 1.4, 4000), (BX - 4.0, BY, 3.0, 3000), (BX + 4.0, BY, 3.0, 3000)]:
        stage.point(sc, (x, y, z), w, '#ff7a2a', radius=1.0)
    face_pts = []
    o = Vector((x0 - over, yc - (half + over), BH - over * t)); ev = Vector((0, half + over, (half + over) * t)).normalized()
    for (u_, v_, r_) in HOLES_F:
        p = o + Vector((u_, 0, 0)) + ev * v_
        stage.point(sc, (p.x, p.y + 0.8, p.z + 0.4), 2500, '#ff7a2a', radius=0.8)
        face_pts.append((p, r_))
    for (s0, s1, za, zb) in (WIN_L, WIN_R):
        stage.point(sc, (x0 + (s0 + s1) / 2, y0 + 0.6, (za + zb) / 2), 900, '#ff8a3a', radius=0.4)
    stage.point(sc, (x0 + (BREAK[0] + BREAK[1]) / 2, y0 + 0.6, 1.5), 600, '#ff8a3a', radius=0.4)
    stage.point(sc, (x1 + 0.6, y0 + 6.4, 2.0), 500, '#ff8a3a', radius=0.4)
    # flame seats for the drawn flames: (name, left point, right point) in world space
    marks = []
    for i, (p, r_) in enumerate(face_pts):
        marks += [(f'roof{i} l', (p.x - r_ * 0.8, p.y, p.z)), (f'roof{i} r', (p.x + r_ * 0.8, p.y, p.z))]
    o2 = Vector((x0 - over, yc + (half + over), BH - over * t)); ev2 = Vector((0, -(half + over), (half + over) * t)).normalized()
    for i, (u_, v_, r_) in enumerate(HOLES_B):
        p = o2 + Vector((u_, 0, 0)) + ev2 * v_
        marks += [(f'roofb{i} l', (p.x - r_ * 0.7, p.y, p.z)), (f'roofb{i} r', (p.x + r_ * 0.7, p.y, p.z))]
        stage.point(sc, (p.x, p.y - 0.8, p.z + 0.4), 2000, '#ff7a2a', radius=0.8)
    for nm, (s0, s1, za, zb) in (('winl', WIN_L), ('winr', WIN_R)):
        marks += [(f'{nm} l', (x0 + s0 + 0.15, y0 - 0.1, za + 0.25)), (f'{nm} r', (x0 + s1 - 0.15, y0 - 0.1, za + 0.25)),
                  (f'{nm} top', (x0 + (s0 + s1) / 2, y0 - 0.1, zb))]
    marks += [('door l', (BX - 1.5, y0 + 1.2, 0.3)), ('door r', (BX + 1.5, y0 + 1.2, 0.3)), ('door top', (BX, y0, 4.0)),
              ('break l', (x0 + BREAK[0] + 0.2, y0 - 0.1, BREAK[2] + 0.15)), ('break r', (x0 + BREAK[1] - 0.2, y0 - 0.1, BREAK[2] + 0.15)),
              ('break top', (x0 + (BREAK[0] + BREAK[1]) / 2, y0 - 0.1, BREAK[3])),
              ('side l', (x1, y0 + 5.8, 1.4)), ('side r', (x1, y0 + 7.0, 1.4)), ('side top', (x1, y0 + 6.4, 3.0))]
    return marks


BARN_MARKS = []


def build(quality='final', light=None, wide=False):
    light = light or 'ember_dusk'
    sc = stage.reset()
    M = library_ash()
    C = {k: util.coll(k) for k in ('terrain', 'architecture', 'vegetation', 'props', 'far')}
    R = util.rng(11)
    xw = 75 if wide else 36

    # ------------------------------------------------------------------ the track (wandering, widening at the gate), the yard
    def track(X, Y):
        c = 6.6 + (util.noise2(X * 0.025, 3.0, 962, 2) - .5) * 3.4
        w = 3.6 + (util.noise2(X * 0.16, Y * 0.3, 963, 3) - .5) * 2.0 + 3.0 * np.exp(-((X - 1.5) / 7.0) ** 2)
        return np.exp(-((Y - c) / w) ** 4)

    def ground_h(X, Y):
        ruts = np.exp(-((Y - 5.4) / 0.25) ** 2) + np.exp(-((Y - 7.8) / 0.25) ** 2)
        return land(X, Y) - track(X, Y) * (0.04 + 0.05 * ruts) + util.noise2(X * 1.1, Y * 1.1, 964, 2) * 0.04

    def yard_mat(X, Y):
        mud = ((track(X, Y) + (util.noise2(X * .25, Y * .5, 965, 2) - .5) * 0.4) > 0.45) | \
              ((Y > 14) & (Y < 30) & (np.abs(X - 1.0) < 4.5 + (util.noise2(X * .3, Y * .3, 966, 2) - .5) * 2))
        puddle = mud & (util.noise2(X * .35, Y * .7, 968, 2) > 0.74) & (Y > 1) & (Y < 12)
        return np.where(puddle, 2, np.where(mud, 1, 0))
    xs = np.arange(-xw, xw + 0.01, 0.2); ys = np.arange(-7, 40.0, 0.2)
    util.grid_mesh('yard', xs, ys, ground_h, M['grass_dry'], C['terrain'], mats=[M['mud'], M['water']], mat_idx_fn=yard_mat)
    # the fields: a hedged patchwork over the rises, running on into the far country's ridges
    xs = np.concatenate([np.arange(-1600, -200, 8.0), np.arange(-200, -60, 1.5), np.arange(-60, 60, 0.6), np.arange(60, 200, 1.5),
                         np.arange(200, 1600.01, 8.0)])
    ys = np.concatenate([np.arange(38.0, 200, 1.0), np.arange(200, 800, 4.0)])
    fields, _ = util.grid_mesh('fields', xs, ys, terrain, M['grass_dry'], C['terrain'],
                               mats=[M['wheat'], M['stubble'], M['plough']], mat_idx_fn=field_kind)
    xs2 = np.arange(-6000, 6000.01, 24); ys2 = np.arange(796, 9000.01, 24)
    far, _ = util.grid_mesh('farmland', xs2, ys2, terrain, M['grass_dry'], C['far'])
    # standing wheat near the yard, only in the wheat fields
    mb = util.MeshBuilder(); rw = util.rng(967)
    for i in range(5200 if wide else 2600):
        x = rw.uniform(-xw, xw); y = rw.uniform(34.0, 62.0)
        if abs(x - MX) < 6 or field_kind(np.array([x]), np.array([y]))[0] != 1: continue
        z = float(terrain(np.array([x]), np.array([y]))[0]); L = rw.uniform(0.8, 1.2)
        arch.add_box(mb, (x, y, z + L / 2), (0.05, 0.05, L), M['wheat'], rz=rw.uniform(0, 3), taper=0.5)
    mb.build('wheat', C['vegetation'])

    BARN_MARKS[:] = barn(sc, M, C)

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


    # ------------------------------------------------------------------ the track's edges: what the fleeing farmhands dropped
    mb = util.MeshBuilder(); rp = util.rng(1060)
    for (x, y, kind) in [(-30.0, 12.6, 'bale'), (-27.6, 13.0, 'bale'), (-16.0, -1.6, 'sack'), (-15.2, -2.2, 'sack'), (22.0, 12.4, 'barrow'),
                         (34.0, -2.0, 'bucket'), (-44.0, -1.2, 'bale'), (46.0, 12.8, 'sacks'), (9.0, -2.6, 'fork'), (-6.0, 12.9, 'bucket')]:
        z = float(land(np.array([x]), np.array([y]))[0])
        if kind == 'bale':
            arch.add_box(mb, (x, y, z + 0.4), (1.3, 0.8, 0.8), M['wheat'], rz=rp.uniform(-.4, .4))
            arch.add_box(mb, (x, y, z + 0.4), (0.06, 0.82, 0.82), M['wood'], rz=rp.uniform(-.4, .4))
        elif kind in ('sack', 'sacks'):
            for k in range(1 if kind == 'sack' else 3):
                arch.pillow(mb, (x + k * 0.6, y + rp.uniform(-.2, .2), z + 0.25 + (0.4 if k == 2 else 0)), (0.7, 0.5, 0.45), M['plaster_burnt'], 0.18, seed=1061 + k)
        elif kind == 'bucket':
            arch.add_box(mb, (x, y, z + 0.12), (0.4, 0.4, 0.3), M['wood'], rz=1.2, taper=-0.15)
        elif kind == 'barrow':
            arch.add_box(mb, (x, y, z + 0.55), (1.3, 0.8, 0.45), M['wood'], rz=0.4, taper=0.2)
            arch.add_box(mb, (x + 1.0, y - 0.4, z + 0.45), (1.4, 0.07, 0.07), M['wood'], rz=0.4)
            arch.add_box(mb, (x - 0.7, y + 0.3, z + 0.3), (0.6, 0.08, 0.6), M['wood'], rz=0.4)
        elif kind == 'fork':
            arch.add_box(mb, (x, y, z + 0.04), (2.0, 0.06, 0.06), M['wood'], rz=0.3)
            for t in (-0.1, 0, 0.1): arch.add_box(mb, (x + 1.15, y + 0.35 + t, z + 0.04), (0.35, 0.03, 0.03), M['iron'], rz=0.3)
    mb.build('track_props', C['props'])

    # ------------------------------------------------------------------ hedgerows on the field boundaries, the far country
    D = FF.Dresser(M, C, terrain, seed=2700)
    for ln in hedge_lines((-170 if wide else -90, 170 if wide else 90)):
        ln = [(x, y) for (x, y) in ln if not (abs(x - MX) < 8 and abs(y - MY) < 8) and not (BX - 14 < x < HX + 9 and y < 40)]
        if len(ln) > 2: D.line(ln, 1.5, 'moss', 2.4, skip=0.04, seed=2710)
    for (x, y) in [(-62.0, 70.0), (58.0, 82.0), (12.0, 104.0), (-96.0, 98.0), (120.0, 60.0)]:
        D.copse(x, y, 7.0, 6, 'leaf_dead', 8.0, seed=2720)
    xr = 1.2 if wide else 0.7
    for i, (gap, kind, H) in enumerate(((5.0, 'moss', 3.5), (9.0, 'leaf_dead', 9.0), (16.0, 'leaf_dead', 16.0))):
        yc = FF.CRESTS[i][0]
        xs_ = np.arange(-yc * xr - 40, yc * xr + 40, gap)
        cx, cy, cz = FF.crest(i, xs_, FAR_Y, 2.2, near=land, back=0.6)
        keep = util.noise2(cx * 0.01, i * 3.0, 2730 + i, 2) > 0.36            # broken lines, not a wall of trees
        pts = [(x, y) for x, y, k in zip(cx, cy, keep) if k]
        for (x, y) in pts:
            D.put(D.tree(kind, H * D.rg.uniform(0.8, 1.25), seed=2740 + i), x, y)
        for x, y in zip(cx[::7], cy[::7]):                                     # copses behind the crest
            D.copse(x + D.rg.uniform(-gap, gap), y + yc * 0.06, gap * 1.6, 5, kind, H * 1.2, seed=2750 + i)
    for i in (3, 4):                                                           # woods on the far ridges
        yc = FF.CRESTS[i][0]
        xs_ = np.arange(-yc * xr, yc * xr, 70.0 if i == 3 else 160.0)
        cx, cy, cz = FF.crest(i, xs_, FAR_Y, 2.2, near=land, back=0.5)
        for x, y in zip(cx, cy):
            if util.noise2(np.array([x * 0.004]), np.array([i * 2.0]), 2760, 2)[0] > 0.42:
                D.copse(x, y, 60.0 if i == 3 else 140.0, 9, 'leaf_dead', 30.0 if i == 3 else 60.0, seed=2770 + i)
    mb = util.MeshBuilder()
    # the hamlet with its chapel spire on the second ridge, right (bg_ash_2's chapel); a farm burning far off, left
    cx, cy, cz = FF.crest(1, np.array([150.0]), FAR_Y, 2.2, near=land)
    FF.hamlet(mb, sc, M, terrain, float(cx[0]), float(cy[0]) + 12, n=8, spread=34, seed=2800, k=1.2)
    cx, cy, cz = FF.crest(2, np.array([-330.0]), FAR_Y, 2.2, near=land)
    FF.burning_farm(mb, sc, M, terrain, float(cx[0]), float(cy[0]) - 10, k=1.6)
    mb.build('far_country', C['far'])
    lights(sc, M, light, C)
    return sc, M


MARKS = [('lane front', (0, 0, 0)), ('lane back', (0, LANE, 0)), ('barn door', (BX, BY - 4.5, 1.9)), ('barn ridge', (BX, BY, 10.0)),
         ('house', (HX, HY, 6)), ('mill hub', (MX, MY - 2.9, 15)), ('gate', (1.5, 14.6, 1.0))]


def build_marked(light=None, wide=False):
    sc, M = build(light=light, wide=wide)
    MARKS.extend(BARN_MARKS)
    return sc, M


if __name__ == '__main__':
    run(build_marked, MARKS, 'out/ash_farm_preview.png')
