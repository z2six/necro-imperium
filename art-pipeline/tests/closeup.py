import sys; sys.path.insert(0, '/home/claude/ni3d')
import bpy, math
from lib import stage
bpy.ops.wm.open_mainfile(filepath='/home/claude/ni3d/tests/bench_arch.blend')
sc = bpy.context.scene
sc.render.resolution_x = 640; sc.render.resolution_y = 480; sc.cycles.samples = 24
for i, (loc, tgt) in enumerate([((-1, -9, 7), (-7.5, 2, 3.5)), ((-14, 8, 8), (-7.5, 2, 3.5))]):
    cam = stage.camera(sc, loc, tgt, lens=35, name=f'c{i}')
    sc.render.filepath = f'/home/claude/ni3d/tests/closeup{i}.png'
    bpy.ops.render.render(write_still=True)
