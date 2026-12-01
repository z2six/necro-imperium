"""Crypt size test: build the crypt model inside a stage's 3D scene (not as a sprite), turned 90 degrees so its back is
to the left and its door faces right along the lane, and render the left part of the stage camera's frame.
A quick look render (no pixel pipeline). Several variants per call share one scene build.

Usage: venv/bin/python tools/crypt_in_scene.py -- <scene.blend> <outdir> <variants json> [S] [samples]
variants: [{"name": "s13", "size": 1.3, "door_y": 6.8, "front_px": 100}, ...]
  size      model scale (today's game sprite is 0.70)
  door_y    world depth of the door (lane: y 0 front .. 13.6 back)
  front_px  screen x (520-px backdrop) where the front of the steps should land; the model slides along x to fit
Writes <name>.png (S x the 520x480 frame, cropped to the left CROP px) and <name>.json (door and step positions in px)."""
import sys, os, json, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
from lib import stage

CROP = 300          # px of the 520-wide frame kept (the game shows 270 at the left end of its pan)
YAW = 90.0


def proj(sc, cam, p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(sc, cam, Vector(p)); return v.x * 520, (1 - v.y) * 480


def main():
    args = sys.argv[sys.argv.index('--') + 1:]
    blend, out, variants = args[0], args[1], json.loads(args[2])
    S = int(args[3]) if len(args) > 3 else 2; samples = int(args[4]) if len(args) > 4 else 48
    os.makedirs(out, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene; cam = sc.camera
    # build the crypt into this scene: stage.reset would wipe it, so hand back the open scene instead
    stage.reset = lambda: bpy.context.scene
    from scenes import crypt as CR
    _, M, C, piv, ob = CR.build()
    # its local extents (model units, door threshold at the origin, front is -y)
    xs = [v.co.x for v in ob.data.vertices]; ys = [v.co.y for v in ob.data.vertices]; zs = [v.co.z for v in ob.data.vertices]
    front, back, half = min(ys), max(ys), max(abs(min(xs)), max(xs))
    pm = [i for i, m in enumerate(ob.data.materials) if m and m.name.startswith('crypt_portal')]
    dz = [ob.data.vertices[v].co.z for p in ob.data.polygons if p.material_index in pm for v in p.vertices]
    door_h = max(dz) - min(dz)
    print(f'crypt model: front {front:.2f} back {back:.2f} half-width {half:.2f} height {max(zs):.2f} door {door_h:.2f} m')
    # scene objects standing where the crypt goes are hidden per variant (small rocks, the lamp at the wall foot)
    movable = [o for o in bpy.data.objects if o.name.startswith('rk') or (o.type == 'LIGHT' and o.name.startswith('pt'))]
    stage.render_settings(sc, 520 * S, 480 * S, samples=samples)
    sc.render.use_border = True; sc.render.use_crop_to_border = True
    sc.render.border_min_x, sc.render.border_max_x = 0.0, CROP / 520; sc.render.border_min_y, sc.render.border_max_y = 0.0, 1.0
    sc.render.image_settings.file_format = 'PNG'
    jade = []
    for V in variants:
        s, yd = V['size'], V['door_y']
        # yaw 90: model -y (front) -> world +x; model x -> world y. Slide x until the step front lands on front_px.
        xd = -10.0
        for _ in range(30):
            piv.location = (xd, yd, 0); piv.rotation_euler = (0, 0, math.radians(YAW)); piv.scale = (s, s, s)
            bpy.context.view_layer.update()
            fx, _ = proj(sc, cam, (xd - front * s, yd - half * s, 0))
            xd += (V['front_px'] - fx) / 15.0
            if abs(V['front_px'] - fx) < 0.2: break
        x0, x1 = xd - back * s - 1.0, xd - front * s + 1.0; y0, y1 = yd - half * s - 1.0, yd + half * s + 1.0
        for o in movable:
            p = o.matrix_world.translation; inside = x0 < p.x < x1 and y0 < p.y < y1
            o.hide_render = inside
        # optional: a cool moon fill from the front right that lights only the crypt (light linking), to see the detail
        lit = bpy.data.objects.get('crypt_fill')
        if V.get('lit') and lit is None:
            ld = bpy.data.lights.new('crypt_fill', 'SUN'); ld.color = (0.78, 0.84, 1.0); ld.angle = math.radians(4)
            lit = bpy.data.objects.new('crypt_fill', ld); sc.collection.objects.link(lit)
            lit.rotation_euler = Vector((0.55, -0.6, 0.58)).normalized().to_track_quat('Z', 'Y').to_euler()
            lit.light_linking.receiver_collection = C
        if lit is not None:
            lit.data.energy = V.get('lit', 0.0); lit.hide_render = not V.get('lit')
        for o in jade: bpy.data.objects.remove(o)
        n0 = set(bpy.data.objects); CR.lights_points(sc, piv); jade = [o for o in bpy.data.objects if o not in n0]
        info = dict(V, xd=round(xd, 2), door_h_m=round(door_h * s, 2),
                    door=[round(c, 1) for c in proj(sc, cam, (xd, yd, door_h * s + 0.55 * s)) + proj(sc, cam, (xd, yd, 0.55 * s))],
                    step_front=[round(c, 1) for c in proj(sc, cam, (xd - front * s, yd, 0))],
                    bbox_x=[round(proj(sc, cam, (x0 + 1, y0 + 1, 0))[0], 1), round(proj(sc, cam, (x1 - 1, y0 + 1, 0))[0], 1)],
                    top=round(min(proj(sc, cam, (xd - back * s * k, yd, max(zs) * s))[1] for k in (0, .5, 1)), 1))
        json.dump(info, open(f"{out}/{V['name']}.json", 'w'))
        sc.render.filepath = os.path.abspath(f"{out}/{V['name']}.png")
        t = time.time(); bpy.ops.render.render(write_still=True)
        print(V['name'], 'render', round(time.time() - t, 1), 's', info)
    if len(args) > 5: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(args[5]))


main()
