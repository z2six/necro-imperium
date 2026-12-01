import sys, time, math; sys.path.insert(0, '/home/claude/ni3d')
import bpy
from lib import stage, mats, arch, util
from lib.arch import Opening
sc = stage.reset(); M = mats.library()
stage.world_sky(sc, strength=0.6)
stage.render_settings(sc, 960, 720, samples=48)
C = util.coll('bench')
# ground
mb = util.MeshBuilder(); arch.add_box(mb, (0, 0, -0.1), (40, 40, 0.2), M['snow']); mb.build('ground', C)
# a stone house ground floor with a door and window, timber upper storey, gable roof
mb = util.MeshBuilder()
x0, x1, y0, y1 = -3, 3, 0, 5
arch.masonry_wall(mb, (x0, y0), (x1, y0), 0, 3.0, 0.5, M, seed=1,
                  openings=[Opening(1.6, 0.0, 1.1, 1.8, 'door', arch=True), Opening(4.2, 1.0, 0.8, 1.0, 'window')], cap=False)
arch.masonry_wall(mb, (x1, y0), (x1, y1), 0, 3.0, 0.5, M, seed=2, openings=[Opening(2.5, 1.0, 0.7, 1.0, 'window', lit=False)], cap=False)
arch.masonry_wall(mb, (x1, y1), (x0, y1), 0, 3.0, 0.5, M, seed=3, cap=False)
arch.masonry_wall(mb, (x0, y1), (x0, y0), 0, 3.0, 0.5, M, seed=4, cap=False)
J = 0.3
arch.timber_frame_wall(mb, (x0 - J, y0 - J), (x1 + J, y0 - J), 3.0, 2.6, M, seed=5, windows=[(1.6, 0.9, 0.8, 0.9, True), (4.8, 0.9, 0.8, 0.9, True)])
arch.timber_frame_wall(mb, (x1 + J, y0 - J), (x1 + J, y1 + J), 3.0, 2.6, M, seed=6, windows=[(2.8, 0.9, 0.7, 0.9, False)])
arch.timber_frame_wall(mb, (x1 + J, y1 + J), (x0 - J, y1 + J), 3.0, 2.6, M, seed=7)
arch.timber_frame_wall(mb, (x0 - J, y1 + J), (x0 - J, y0 - J), 3.0, 2.6, M, seed=8)
arch.gable_roof(mb, x0 - J, y0 - J, x1 + J, y1 + J, 5.6, 52, M, seed=9, axis='x')
ob = mb.build('house', C); util.add_modifier_bevel(ob, 0.015)
# round tower with cone roof
mb = util.MeshBuilder()
arch.round_masonry(mb, (8, 3), 2.4, 2.2, 0, 10, M, seed=11, batter=0.5,
                   openings=[(-math.pi / 2, Opening(0, 4.0, 0.5, 1.2, 'window', arch=True)), (-math.pi / 2 - 0.6, Opening(0, 7.0, 0.16, 0.9, 'slit', lit=False, frame=0.1))])
arch.cone_roof(mb, (8, 3), 2.3, 10, 4.5, M, seed=12)
ob = mb.build('tower', C); util.add_modifier_bevel(ob, 0.015)
# hip & half-hip roofs on boxes, stairs
mb = util.MeshBuilder()
arch.masonry_wall(mb, (-10, 0), (-5, 0), 0, 3.0, 0.5, M, seed=21, openings=[Opening(2.5, 0.9, 0.8, 1.1, 'window', shutters=True)], cap=False)
for p0, p1 in (((-5, 0), (-5, 4)), ((-5, 4), (-10, 4)), ((-10, 4), (-10, 0))):
    arch.masonry_wall(mb, p0, p1, 0, 3.0, 0.5, M, seed=22, cap=False)
arch.hip_roof(mb, -10, 0, -5, 4, 3.0, 45, M, seed=23, half_hip=0.45, mat='slate')
arch.stair(mb, (0, -4.5, 0), (0, 1, 0), 1.8, 6, 0.18, 0.35, M, seed=24)
arch.masonry_wall(mb, (-4, -1.5), (4, -1.5), 0, 1.2, 0.5, M, seed=25)
arch.battlements(mb, (-4, -1.5), (4, -1.5), 1.34, 0.5, M, seed=26)
ob = mb.build('misc', C); util.add_modifier_bevel(ob, 0.015)
stage.sun(sc, (math.radians(55), 0, math.radians(-35)), 2.5, '#fff1dc', angle_deg=2)
cam = stage.camera(sc, (2, -22, 10), (0, 2, 3), lens=35)
sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = '/home/claude/ni3d/tests/bench_arch.png'
t = time.time(); bpy.ops.render.render(write_still=True); print('render', time.time() - t)
bpy.ops.wm.save_as_mainfile(filepath='/home/claude/ni3d/tests/bench_arch.blend')
