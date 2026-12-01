"""Quick look at a stage widened to 1040 px (today's x 0 at pixel 260, same camera, horizon and lane rows), with the
moonlight aimed from the drawn moon's screen position so shadows agree with the sky.
usage: wide_test.py -- <blend> <out.png> <S> <samples> <moon_px_x> <moon_px_y> [key strength] [crypt 0/1]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
from lib import stage

W0, H0, WW, LEFT = 520, 480, 1040, 260
F = W0 * 40 / 36.0                       # focal length in px of the stage camera (lens 40, 520 px)


def moon_dir(px, py):
    """direction from the camera toward a sky point drawn at pixel (px, py) of the wide frame (horizon row 140)"""
    return Vector(((px - LEFT - 260) / F, 1.0, (140 - py) / F)).normalized()


def widen(sc, cam, S):
    cd = cam.data; cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36 * WW / W0
    cd.shift_x = 0.0; cd.shift_y = -0.192 * W0 / WW
    sc.render.resolution_x, sc.render.resolution_y = WW * S, H0 * S


def aim_moon(sc, d, strength=None):
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type == 'SUN':
            o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
            if strength is not None: o.data.energy = strength
    m = bpy.data.objects.get('moon_disc')
    if m: m.location = Vector((0, -33, 18.2)) + d * 20000


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    blend, out, S, samples, mx, my = a[0], a[1], int(a[2]), int(a[3]), float(a[4]), float(a[5])
    ks = float(a[6]) if len(a) > 6 and a[6] != '-' else None
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene
    stage.render_settings(sc, WW * S, H0 * S, samples=samples)
    widen(sc, sc.camera, S)
    sky_k = float(a[7]) if len(a) > 7 else 1.0
    if mx >= 0:
        d = moon_dir(mx, my); aim_moon(sc, d, ks)
        print('moon direction', tuple(round(v, 3) for v in d), 'elevation', round(math.degrees(math.asin(d.z)), 1))
    else:                                   # keep the stage's own key light, no moon disc in the sky
        m = bpy.data.objects.get('moon_disc')
        if m: m.hide_render = True
    for n in sc.world.node_tree.nodes:
        if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= sky_k
    sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
