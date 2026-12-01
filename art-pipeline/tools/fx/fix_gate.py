"""Frostgrave scene fixes (Shingan's review of 0.16.1), applied to the saved wide stage, then a region re-render:
1. the lantern post standing right in front of the left gate torch is removed, with its light (pt.012)
2. the gatehouse passage gets a closed double door filling its arch (seen from the left, the passage's inner wall
   used to read as a single door with a gap beside it); the light inside the passage (pt.002) goes, it is now shut
Writes blend/frostgrave_wide_v2.blend and an EXR of the region only (x0,y0,x1,y1 in backdrop px, cropped).
usage: venv/bin/python tools/fx/fix_gate.py -- <in.blend> <out.blend> <out.exr> x0,y0,x1,y1 [S] [samples]"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
import bpy, bmesh
from mathutils import Vector
from lib import stage, util, arch

a = sys.argv[sys.argv.index('--') + 1:]
src, out_blend, out_exr = a[0], a[1], a[2]
x0, y0, x1, y1 = (int(v) for v in a[3].split(','))
S = int(a[4]) if len(a) > 4 else 4; samples = int(a[5]) if len(a) > 5 else 128
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(src))
sc = bpy.context.scene

# 1. the lantern post at (14.2, 12.1): delete its vertices from the yard props, and its light
ob = bpy.data.objects['yard_props']; me = ob.data
bm = bmesh.new(); bm.from_mesh(me)
mw = ob.matrix_world
kill = [v for v in bm.verts if 13.95 <= (mw @ v.co).x <= 14.95 and 11.7 <= (mw @ v.co).y <= 12.5 and -0.05 <= (mw @ v.co).z <= 2.95]
print('lantern post verts removed:', len(kill))
bmesh.ops.delete(bm, geom=kill, context='VERTS'); bm.to_mesh(me); bm.free(); me.update()
for n in ('pt.012', 'pt.002'):
    o = bpy.data.objects[n]; print('light removed:', n, tuple(round(c, 2) for c in o.location)); bpy.data.objects.remove(o)

# 1b. what read as "a single door with a gap" was the wall's mortar core: masonry_wall's core loop steps back when
# the window above shares the passage's centre (window core column x 16.55-17.45 from z 0, then a full-height core
# from x 17.45), so a flat core slab stood in the right 60% of the arch. Replace those two core blocks with the
# pieces the wall should have had (column under the window from the arch's crown up; right of the arch, full height).
ob_g = bpy.data.objects['gatehouse'].data
bm = bmesh.new(); bm.from_mesh(ob_g)
gw = bpy.data.objects['gatehouse'].matrix_world
mi = [m.name for m in ob_g.materials].index('mortar')
bm.faces.ensure_lookup_table(); seen = set(); dead = []
for f in bm.faces:
    if f.index in seen or f.material_index != mi: continue
    isl, stack = set(), [f]
    while stack:
        g = stack.pop()
        if g.index in isl: continue
        isl.add(g.index); stack += [h for e in g.edges for h in e.link_faces if h.material_index == mi and h.index not in isl]
    seen |= isl
    vs = [gw @ v.co for i in isl for v in bm.faces[i].verts]
    bx = (min(v.x for v in vs), max(v.x for v in vs), min(v.y for v in vs), max(v.y for v in vs), min(v.z for v in vs), max(v.z for v in vs))
    if 12.4 < bx[2] and bx[3] < 13.6 and bx[4] < 0.05 and ((abs(bx[0] - 16.55) < 0.03 and abs(bx[1] - 17.45) < 0.03) or
                                                         (abs(bx[0] - 17.45) < 0.03 and abs(bx[1] - 20.5) < 0.03)):
        print('core block removed: x %.2f-%.2f z %.2f-%.2f' % (bx[0], bx[1], bx[4], bx[5])); dead += [bm.faces[i] for i in isl]
assert len(dead) >= 10, 'core blocks not found'
bmesh.ops.delete(bm, geom=dead, context='FACES')
inv = gw.inverted()
for (xa_, xb_, za_, zb_) in ((16.55, 17.45, 4.6, 7.0), (18.6, 20.5, 0.0, 11.5)):
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']:
        w_ = Vector(((xa_ + xb_) / 2 + v.co.x * (xb_ - xa_), 13.0 + v.co.y * 1.08, (za_ + zb_) / 2 + v.co.z * (zb_ - za_)))
        v.co = inv @ w_
    for f in {f for v in r['verts'] for f in v.link_faces}: f.material_index = mi
bm.to_mesh(ob_g); bm.free(); ob_g.update()

# 2. a closed double door set in the front of the gatehouse arch, filling the whole opening
Mt = {n: bpy.data.materials[n] for n in ('wood', 'iron', 'mortar')}
xc, yd, R, ZS = 17.0, 12.72, 1.58, 3.0               # passage centre, door plane (just behind the arch's frame stones), arch radius, springline
mb = util.MeshBuilder()
def top(x): return ZS + math.sqrt(max(0.0, R * R - (x - xc) ** 2)) - 0.03
for side in (-1, 1):
    xa, xb = (xc - R, xc - 0.012) if side < 0 else (xc + 0.012, xc + R)
    xs = [xa + (xb - xa) * i / 12 for i in range(13)]
    poly = [(xa - xc, 0.0), (xb - xc, 0.0)] + [(x - xc, top(x)) for x in reversed(xs)]
    if side > 0: poly = [(xa - xc, 0.0), (xb - xc, 0.0)] + [(x - xc, top(x)) for x in reversed(xs)]
    arch.add_vprism(mb, (xc, yd, 0.0), (1, 0), (0, 1), poly, 0.12, Mt['wood'])
    # plank seams
    for k in range(1, 8):
        x = xa + (xb - xa) * k / 8
        arch.add_box(mb, (x, yd - 0.065, top(x) / 2), (0.018, 0.02, top(x) - 0.06), Mt['mortar'])
    # iron straps and studs, a ring handle by the meeting edge
    for zz in (0.55, 1.55, 2.55):
        arch.add_box(mb, ((xa + xb) / 2, yd - 0.075, zz), (abs(xb - xa) - 0.08, 0.025, 0.1), Mt['iron'])
        for k in range(5):
            arch.add_box(mb, (xa + (xb - xa) * (k + 0.5) / 5, yd - 0.09, zz), (0.045, 0.02, 0.045), Mt['iron'])
    arch.add_box(mb, (xc + side * 0.26, yd - 0.09, 1.25), (0.1, 0.03, 0.16), Mt['iron'])
arch.add_box(mb, (xc, yd - 0.08, 2.28), (0.1, 0.03, 4.46), Mt['iron'])           # the meeting stile's iron edge (wide enough to read as two leaves)
door = mb.build('gate_doors', bpy.data.collections.get('architecture') or None, pass_index=240)
util.add_modifier_bevel(door, 0.01)

# 3. render the region with every pass the converter needs
stage.enable_passes(sc)
WW = sc.render.resolution_x // max(1, sc.render.resolution_y // 480)
stage.render_settings(sc, WW * S, 480 * S, samples=samples)
sc.render.use_border = True; sc.render.use_crop_to_border = True
sc.render.border_min_x, sc.render.border_max_x = x0 / WW, x1 / WW
sc.render.border_min_y, sc.render.border_max_y = 1 - y1 / 480, 1 - y0 / 480
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(out_blend))
sc.render.filepath = os.path.abspath(out_exr)
t = time.time(); bpy.ops.render.render(write_still=True); print('region render', round(time.time() - t, 1), 's')
