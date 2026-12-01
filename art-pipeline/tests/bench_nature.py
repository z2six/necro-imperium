import sys, time, math; sys.path.insert(0, '/home/claude/ni3d')
import bpy
from lib import stage, mats, nature, util, arch
sc = stage.reset(); M = mats.library()
stage.world_sky(sc, strength=0.6)
stage.render_settings(sc, 960, 600, samples=48)
C = util.coll('bench')
mb = util.MeshBuilder(); arch.add_box(mb, (0, 0, -0.1), (60, 60, 0.2), M['snow']); mb.build('ground', C)
for i, (H, R) in enumerate([(14, 3.0), (10, 2.4), (7, 1.8), (4, 1.2)]):
    me = nature.pine_mesh(f'pine{i}', M, H=H, R=R, seed=10 + i)
    nature.instance(me, f'pine{i}', (-9 + i * 6, 6, 0), rot_z=i)
me = nature.bare_tree_mesh('dead', M, H=7, seed=3)
nature.instance(me, 'dead', (13, 4, 0))
for i in range(5):
    me = nature.rock_mesh(f'rock{i}', M, size=(1.6 + i * .3, 1.2, 0.9 + (i % 2) * .5), seed=40 + i)
    ob = nature.instance(me, f'rock{i}', (-10 + i * 4.5, -2, 0), rot_z=i * 1.3)
stage.sun(sc, (math.radians(55), 0, math.radians(-35)), 2.5, '#fff1dc', angle_deg=2)
cam = stage.camera(sc, (0, -26, 9), (0, 4, 4), lens=35)
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = '/home/claude/ni3d/tests/bench_nature.png'
t = time.time(); bpy.ops.render.render(write_still=True); print('render', time.time() - t)
