"""Export a stage's baked lamp and fire lights for the game's live light effects (Main Dev's format):
bg_{name}.lights.json = [[x, y, r, '#rrggbb', strength 0..1, 'fire'|'lamp'], ...]
x, y in backdrop pixels, with x in world units (pixel x - 260 for a 1040-wide backdrop), r in pixels.
Windows (area lights) are 'lamp' at half strength; torches and braziers are 'fire'.
usage: venv/bin/python tools/export_lights.py -- <stage.blend> <out.json>"""
import sys, os, json, math
import bpy
from bpy_extras.object_utils import world_to_camera_view


def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
    sc = bpy.context.scene; cam = sc.camera
    k = sc.render.resolution_y / 480.0; WW = sc.render.resolution_x / k; left = (WW - 520) / 2
    f = WW * cam.data.lens / cam.data.sensor_width            # focal length in backdrop pixels
    out = []
    for o in bpy.data.objects:
        if o.type != 'LIGHT' or o.data.type not in ('POINT', 'AREA') or o.hide_render: continue
        v = world_to_camera_view(sc, cam, o.matrix_world.translation)
        if v.z <= 0: continue
        x, y = v.x * WW, (1 - v.y) * 480
        if not (-20 < x < WW + 20 and -20 < y < 500): continue
        c = o.data.color; hexc = '#%02x%02x%02x' % tuple(int(round(min(1.0, c[i]) ** (1 / 2.2) * 255)) for i in range(3))
        watts = o.data.energy
        if o.data.type == 'AREA':
            kind, s, rm = 'lamp', min(1.0, watts / 60) * 0.5, 0.3 * math.sqrt(watts)
        else:
            fire = int(hexc[3:5], 16) < 0xa0 and o.data.shadow_soft_size <= 0.26     # deep orange, small source: torch, brazier
            kind, s, rm = ('fire' if fire else 'lamp'), min(1.0, max(0.15, watts / 120)), 0.35 * math.sqrt(watts)
        r = max(8, min(70, rm * f / v.z))
        out.append([round(x - left, 1), round(y, 1), round(r, 1), hexc, round(s, 2), kind])
    out.sort(key=lambda l: (l[0], l[1]))
    open(a[1], 'w').write('[\n' + ',\n'.join(json.dumps(l) for l in out) + '\n]\n')
    print(len(out), 'lights;', sum(l[5] == 'fire' for l in out), 'fire')


main()
