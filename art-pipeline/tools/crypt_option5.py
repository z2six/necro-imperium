"""Crypt option 5 (size 1.3, door at the front of the lane, facing right), version 1: lit by the stage itself.
Two renders of the stage scene with the crypt model built into it:
  bg      the whole backdrop with the crypt invisible to the camera: its shadow and its jade light stay on the ground
  sprite  only the crypt (every other object is a holdout, the sky transparent), still lit and shadowed by the scene,
          plus a soft moon fill that lights the crypt only, so it reads like the units; rendered in the game's sprite box
Usage: venv/bin/python tools/crypt_option5.py -- <bg|sprite> <scene.blend> <out.exr> [S] [samples] [fill] [box x,top,w,h]"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector
from lib import stage

X, Y, YAW, SIZE = -13.02, 3.5, 90.0, 1.3          # option 5, from tools/crypt_in_scene.py (s13_front)
CRYPT_INDEX = 90                                   # object index of the crypt in the passes


def main():
    a = sys.argv[sys.argv.index('--') + 1:]
    mode, blend, out = a[0], a[1], a[2]
    S = int(a[3]) if len(a) > 3 else 4; samples = int(a[4]) if len(a) > 4 else 128
    fill = float(a[5]) if len(a) > 5 else 1.2
    box = [float(v) for v in a[6].split(',')] if len(a) > 6 else [-64, 150, 210, 300]
    bpy.ops.wm.open_mainfile(filepath=os.path.abspath(blend))
    sc = bpy.context.scene
    stage.reset = lambda: bpy.context.scene
    from scenes import crypt as CR
    _, M, C, piv, ob = CR.build()
    ob.pass_index = CRYPT_INDEX
    CR.place(piv, X, Y, YAW, SIZE)
    CR.lights_points(sc, piv)
    for o in bpy.data.objects:      # small rocks under the crypt
        if o.name.startswith('rk'):
            p = o.matrix_world.translation
            if -24 < p.x < -8 and -2 < p.y < 9: o.hide_render = True
    stage.enable_passes(sc)
    if os.environ.get('NI3D_MOON'):     # re-aim the moon and the moonlight: px,py in the wide frame
        from scenes.frostgrave import aim_moon
        WW0 = sc.render.resolution_x // max(1, sc.render.resolution_y // 480)
        mx, my = (float(v) for v in os.environ['NI3D_MOON'].split(','))
        aim_moon(sc, mx - (WW0 - 520) / 2, my)
    if os.environ.get('NI3D_KEYK') or os.environ.get('NI3D_SKYK'):     # light balance tests
        kk = float(os.environ.get('NI3D_KEYK', 1)); sk = float(os.environ.get('NI3D_SKYK', 1))
        for o in bpy.data.objects:
            if o.type == 'LIGHT' and o.data.type == 'SUN': o.data.energy *= kk
        for n in sc.world.node_tree.nodes:
            if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= sk
        print('key x', kk, 'sky x', sk)
    if mode == 'testwide':  # quick look at the whole wide frame with the crypt in it
        WW = sc.render.resolution_x // max(1, sc.render.resolution_y // 480)
        stage.render_settings(sc, WW * S, 480 * S, samples=samples)
    elif mode == 'bg':
        ob.visible_camera = False
        stage.render_settings(sc, 520 * S, 480 * S, samples=samples)
    elif mode == 'bgwide':      # the wide stage blend keeps its own frame; render only the region the crypt can touch
        ob.visible_camera = False
        WW = sc.render.resolution_x // max(1, sc.render.resolution_y // 480)
        stage.render_settings(sc, WW * S, 480 * S, samples=samples)
        bx, top, bw, bh = box
        sc.render.use_border = True; sc.render.use_crop_to_border = False
        sc.render.border_min_x, sc.render.border_max_x = bx / WW, (bx + bw) / WW
        sc.render.border_min_y, sc.render.border_max_y = 1 - (top + bh) / 480, 1 - top / 480
    else:
        for o in bpy.data.objects:
            if o.type in ('MESH', 'CURVE', 'SURFACE', 'META', 'FONT') and o is not ob: o.is_holdout = True
        for lc in bpy.context.view_layer.layer_collection.children:
            if lc.name != C.name: lc.holdout = True
        sc.render.film_transparent = True
        if fill > 0:
            ld = bpy.data.lights.new('crypt_fill', 'SUN'); ld.color = (0.78, 0.84, 1.0); ld.angle = math.radians(4); ld.energy = fill
            lo = bpy.data.objects.new('crypt_fill', ld); sc.collection.objects.link(lo); lo.lightgroup = 'moon'
            lo.rotation_euler = Vector((0.55, -0.6, 0.58)).normalized().to_track_quat('Z', 'Y').to_euler()
            lo.light_linking.receiver_collection = C
        CR.camera(sc, S, 'level44')          # the stage camera, widened EXTRA_L px to the left like the crypt sprites
        stage.render_settings(sc, (520 + CR.EXTRA_L) * S, 480 * S, samples=samples)
        W1 = 520 + CR.EXTRA_L; bx, top, bw, bh = box
        sc.render.use_border = True; sc.render.use_crop_to_border = True
        sc.render.border_min_x, sc.render.border_max_x = (bx + CR.EXTRA_L) / W1, (bx + bw + CR.EXTRA_L) / W1
        sc.render.border_min_y, sc.render.border_max_y = 1 - (top + bh) / 480, 1 - top / 480
        x0, x1, y0, y1 = CR.project_bbox(sc, sc.camera, ob, S)
        print(f'crypt bbox in world px: x {x0:.0f}..{x1:.0f}  y {y0:.0f}..{y1:.0f}; box {box}')
    sc.render.filepath = os.path.abspath(out)
    t = time.time(); bpy.ops.render.render(write_still=True); print(mode, 'render', round(time.time() - t, 1), 's')


main()
