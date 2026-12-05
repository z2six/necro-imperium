"""The far country behind the Ashen Hamlet and Greywall stages, planned so the drawn far field can replace it
(owner, 5 December: no empty far field, and the plan must show in the 3D layout).

The land beyond the stage is a set of receding ridges. Each ridge crest wanders in depth and in height, the land dips
again behind it, so from the stage camera they read as overlapping layers: exactly the bands tools/drawn_backdrop.py
repaints (one flat tone per band, a row of trees on each crest, hazier with distance). What stands on the crests here
is what the painted bands will carry: hedgerows and copses, a hamlet with its chapel, a windmill, a burning farm,
a siege camp's fires.

ridge_land(X, Y, ...)  heights, continuous with the stage ground at y0
crest(...)             the crest line of ridge i: (x, y, z) samples
hedgerow / copses / hamlet / windmill_far / camp_fires: dressing on the crests
"""
import math
import numpy as np
import bpy, bmesh
from mathutils import Vector
from lib import arch, nature, util, stage

# (depth of the crest, its height above the stage ground, how far it wanders in depth)
CRESTS = ((150.0, 5.0, 25.0), (330.0, 12.0, 50.0), (700.0, 26.0, 110.0), (1500.0, 60.0, 220.0), (3400.0, 150.0, 400.0))


def _wob(X, i, seed, scale):
    return (util.noise2(X * 0.0025 * (1 + i * 0.3), i * 7.1, seed + i, 3) - .5) * 2


def ridge_land(X, Y, y0, base=0.0, seed=2600, crests=CRESTS, near=None):
    """base + a gentle climb + one bump per crest; faded in from y0 so the stage's own ground meets it with no seam.
    near(X, Y): the stage's own height function; blended out over the first 60 m behind y0"""
    X = np.asarray(X, float); Y = np.asarray(Y, float)
    h = np.full(np.broadcast(X, Y).shape, base, float)
    fade = np.clip((Y - y0) / 80.0, 0, 1) ** 1.5
    for i, (yc, hc, wd) in enumerate(crests):
        yy = yc + _wob(X, i, seed, wd) * wd
        amp = hc * (0.55 + 0.9 * util.noise2(X * 0.004 / (1 + i), i * 3.3, seed + 50 + i, 2))
        d = (Y - yy) / (yc * 0.28)
        h = h + amp * np.where(d < 0, np.exp(-d ** 2 * 1.6), np.exp(-d ** 2 * 0.7) * 0.75 + 0.25 * np.exp(-d * 0.15))
    h = h + (util.noise2(X * 0.02, Y * 0.02, seed + 99, 3) - .5) * 1.5 * np.clip((Y - y0) / 200, 0, 1)
    h = base + (h - base) * fade
    if near is not None:
        w = np.clip((Y - y0) / 60.0, 0, 1)
        h = near(X, Y) * (1 - w) + h * w
    return h


def crest(i, xs, y0, base=0.0, seed=2600, crests=CRESTS, near=None, back=0.0):
    """samples of ridge i's crest line (back > 0: a little behind the top, where a hedge would stand)"""
    yc, hc, wd = crests[i]
    xs = np.asarray(xs, float)
    ys = yc + _wob(xs, i, seed, wd) * wd + back * yc * 0.1
    zs = ridge_land(xs, ys, y0, base, seed, crests, near)
    return xs, ys, zs


def crown_tree_mesh(name, M, H=7.0, R=3.0, seed=0, mat='leaf_dead', lobes=5):
    """a round-crowned field tree or hedge bush: a short trunk and a few lumpy blobs"""
    mb = util.MeshBuilder(); rg = util.rng(seed)
    tr = max(0.15, H * 0.04)
    arch.add_box(mb, (0, 0, H * 0.25), (tr, tr, H * 0.5), M['bark'], taper=0.3)
    for k in range(lobes):
        a = rg.uniform(0, 6.28); r = R * rg.uniform(0.2, 0.55)
        c = (math.cos(a) * r, math.sin(a) * r, H * rg.uniform(0.55, 0.8))
        s = R * rg.uniform(0.55, 0.8)
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
        for v in bm.verts:
            v.co *= 1.0 + (rg.random() - .5) * 0.35
        mb.add_bm(bm, M[mat], util.mat_trs(c, (0, 0, rg.uniform(0, 6)), (s, s, s * 0.75)))
    me = bpy.data.meshes.new(name)
    me.from_pydata(mb.v, [], mb.f)
    for m in mb.mats: me.materials.append(m)
    me.polygons.foreach_set('material_index', mb.m); me.update()
    return me


class Dresser:
    """places instanced trees and small buildings on the far land"""
    def __init__(self, M, C, land, seed=2700):
        self.M, self.C, self.land, self.rg = M, C, land, util.rng(seed)
        self.trees = {}
        self.n = 0

    def tree(self, kind, H, R=None, seed=0):
        key = (kind, round(H), seed % 3)
        if key not in self.trees:
            if kind == 'bare':
                self.trees[key] = nature.bare_tree_mesh(f'ff_bare_{len(self.trees)}', self.M, H=H, seed=seed, depth=4)
            else:
                self.trees[key] = crown_tree_mesh(f'ff_crown_{len(self.trees)}', self.M, H=H, R=R or H * 0.42, seed=seed,
                                                  mat=kind)
        return self.trees[key]

    def put(self, me, x, y, s=1.0):
        z = float(self.land(np.array([x]), np.array([y]))[0])
        self.n += 1
        nature.instance(me, f'ff_{self.n}', (x, y, z - 0.3 * s), rot_z=self.rg.uniform(0, 6.28), scale=s, collection=self.C['far'])

    def line(self, pts, gap, kind, H, jitter=0.4, skip=0.12, seed=0):
        """a hedgerow or tree line along a polyline of (x, y) points"""
        pts = [np.array(p, float) for p in pts]
        for a, b in zip(pts[:-1], pts[1:]):
            L = float(np.linalg.norm(b - a)); n = max(1, int(L / gap))
            for k in range(n):
                if self.rg.random() < skip: continue
                p = a + (b - a) * (k + self.rg.random() * jitter) / n
                hh = H * self.rg.uniform(0.75, 1.25)
                me = self.tree(kind, hh, seed=seed + k % 3)
                self.put(me, p[0], p[1], 1.0)

    def copse(self, x, y, r, n, kind, H, seed=0):
        for k in range(n):
            a = self.rg.uniform(0, 6.28); d = r * math.sqrt(self.rg.random())
            hh = H * self.rg.uniform(0.7, 1.3)
            self.put(self.tree(kind, hh, seed=seed + k % 3), x + math.cos(a) * d, y + math.sin(a) * d * 0.6, 1.0)


def hamlet(mb, sc, M, land, x, y, n=7, spread=40.0, seed=2800, lit=0.4, spire=True, roof='thatch', k=1.0):
    """a cluster of small houses round a chapel tower; a few windows lit (lights only where people live)"""
    rg = util.rng(seed)
    for i in range(n):
        hx = x + rg.uniform(-spread, spread); hy = y + rg.uniform(-spread * 0.3, spread * 0.3)
        w, d, h = rg.uniform(5, 9) * k, rg.uniform(4, 6) * k, rg.uniform(3, 4.5) * k
        z = float(land(np.array([hx]), np.array([hy]))[0])
        arch.add_box(mb, (hx, hy, z + h / 2 - 0.5), (w, d, h + 1.0), M['stone_warm'])
        arch.gable_roof(mb, hx - w / 2, hy - d / 2, hx + w / 2, hy + d / 2, z + h, 50, M, seed=seed + i, axis='x', over=0.3,
                        mat=roof, snow_cover=0.0)
        if rg.random() < lit:
            arch.add_box(mb, (hx + rg.uniform(-w / 4, w / 4), hy - d / 2 - 0.05, z + h * 0.45), (0.9 * k, 0.1, 1.0 * k), M['glass_dim'])
    if spire:
        z = float(land(np.array([x]), np.array([y + 4]))[0])
        arch.add_box(mb, (x, y + 4, z + 7.0 * k), (4.0 * k, 4.0 * k, 14.0 * k + 1), M['stone_warm'])
        arch.pyramid_roof(mb, x - 2.2 * k, y + 4 - 2.2 * k, x + 2.2 * k, y + 4 + 2.2 * k, z + 14.0 * k, 9.0 * k, M, seed=seed + 99,
                          mat='slate', over=0.2, snow_cover=0.0)
        arch.add_box(mb, (x, y + 4 - 2.05 * k, z + 11.5 * k), (1.0 * k, 0.1, 1.6 * k), M['glass_dim'])


def windmill_far(mb, M, land, x, y, k=1.0, seed=2900):
    """a small far windmill: tower, cap, hub and four bare lattice sails (reads as a cross on the crest)"""
    z = float(land(np.array([x]), np.array([y]))[0])
    arch.add_box(mb, (x, y, z + 4.5 * k), (3.0 * k, 3.0 * k, 9.0 * k), M['stone_warm'], taper=0.25)
    arch.add_box(mb, (x, y, z + 9.6 * k), (3.0 * k, 3.0 * k, 1.6 * k), M['thatch'], taper=0.6)
    hub = Vector((x, y - 2.0 * k, z + 9.4 * k))
    for j in range(4):
        a = math.radians(10 + 90 * j)
        u = Vector((math.cos(a), 0, math.sin(a)))
        c = hub + u * 3.6 * k
        mb.add_bm(util.bevel_box_bm((7.0 * k, 0.25 * k, 1.1 * k), 0.01), M['wood'], util.mat_trs(tuple(c), (0, -a, 0), (1, 1, 1)))


def burning_farm(mb, sc, M, land, x, y, k=1.0, watts=60000):
    """a farm burning far off: dark buildings, an ember-lit roof gap and a big warm light (the flames are drawn)"""
    z = float(land(np.array([x]), np.array([y]))[0])
    for (dx, w, h) in ((-6 * k, 9 * k, 5 * k), (5 * k, 7 * k, 4 * k)):
        arch.add_box(mb, (x + dx, y, z + h / 2 - 0.5), (w, 6 * k, h + 1), M['charred'])
        arch.add_box(mb, (x + dx, y, z + h + 0.4 * k), (w * 0.8, 5 * k, 0.8 * k), M['ember'])
    stage.point(sc, (x, y - 8 * k, z + 8 * k), watts, '#ff6a20', radius=4.0 * k)


def camp_fires(mb, sc, M, land, pts, watts=4000, k=1.0):
    """a siege camp's watch fires and tents along a crest (each fire a small ember mound and a warm light)"""
    for i, (x, y) in enumerate(pts):
        z = float(land(np.array([x]), np.array([y]))[0])
        arch.add_box(mb, (x, y, z + 0.3 * k), (1.6 * k, 1.6 * k, 0.6 * k), M['ember'])
        for sgn in (-1, 1):
            tx = x + sgn * 5 * k
            tz = float(land(np.array([tx]), np.array([y + 3]))[0])
            bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=4, radius1=2.4 * k, radius2=0.05, depth=3.2 * k)
            mb.add_bm(bm, M['cloth_red'] if (i + sgn) % 2 else M['wood_grey'], util.mat_trs((tx, y + 3, tz + 1.6 * k), (0, 0, 0.785), (1, 1, 1)))
        stage.point(sc, (x, y - 1.5 * k, z + 1.5 * k), watts, '#ff7a30', radius=0.8 * k)


# ---------------------------------------------------------------------------------------------- the field system
FSX, FSY = 46.0, 30.0
def _fu(X, Y): return X + 14.0 * (util.noise2(Y * 0.02, 5.0, 940, 2) - .5) * 2
def _fv(X, Y): return Y + 7.0 * (util.noise2(X * 0.015, 9.0, 941, 2) - .5) * 2


def field_kind(X, Y):
    """irregular fields of a warped lattice: 0 dry grass, 1 standing wheat, 2 stubble, 3 ploughed earth. Neighbours
    take close tones; ploughed fields carry faint furrows along the field, never alternating strips"""
    i = np.floor(_fu(X, Y) / FSX); j = np.floor(_fv(X, Y) / FSY)
    h = (np.sin(i * 12.9898 + j * 78.233) * 43758.5453) % 1.0
    k = np.where(h < 0.38, 0, np.where(h < 0.55, 1, np.where(h < 0.8, 2, 3)))
    k = np.where((Y < 34) | (np.abs(X) > 260), 0, k)
    return k


def hedge_lines(xr=(-160, 160), yr=(34, 128)):
    """the hedgerows on the field boundaries (not every boundary has one), as polylines of (x, y)"""
    lines = []; rg = util.rng(942)
    for i in range(int(xr[0] // FSX) - 1, int(xr[1] // FSX) + 2):
        if rg.random() < 0.3: continue
        ys = np.arange(yr[0], yr[1], 3.0)
        xs = i * FSX - 14.0 * (util.noise2(ys * 0.02, 5.0, 940, 2) - .5) * 2
        lines.append(list(zip(xs, ys)))
    for j in range(int(yr[0] // FSY), int(yr[1] // FSY) + 2):
        if rg.random() < 0.25: continue
        xs = np.arange(xr[0], xr[1], 3.0)
        ys = j * FSY - 7.0 * (util.noise2(xs * 0.015, 9.0, 941, 2) - .5) * 2
        keep = (ys > yr[0]) & (ys < yr[1])
        if keep.sum() > 4: lines.append(list(zip(xs[keep], ys[keep])))
    return lines


