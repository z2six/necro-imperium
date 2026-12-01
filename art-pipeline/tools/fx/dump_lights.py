"""Dump every point and area light of a stage (position, power, colour, facing, pixel position) and the camera.
usage: venv/bin/python tools/fx/dump_lights.py -- <stage.blend> <out.json>"""
import bpy, sys, os, json
from bpy_extras.object_utils import world_to_camera_view
a=sys.argv[sys.argv.index('--')+1:]
bpy.ops.wm.open_mainfile(filepath=os.path.abspath(a[0]))
sc=bpy.context.scene; cam=sc.camera
k=sc.render.resolution_y/480.0; WW=sc.render.resolution_x/k
out=[]
for o in bpy.data.objects:
    if o.type!='LIGHT' or o.data.type not in ('POINT','AREA'): continue
    v=world_to_camera_view(sc,cam,o.matrix_world.translation)
    fwd=(o.matrix_world.to_3x3() @ __import__('mathutils').Vector((0,0,-1))).normalized()
    out.append(dict(name=o.name,type=o.data.type,energy=o.data.energy,color=list(o.data.color),radius=o.data.shadow_soft_size,
        pos=list(o.matrix_world.translation),fwd=list(fwd),size=[getattr(o.data,'size',0),getattr(o.data,'size_y',0)],
        px=[v.x*WW,(1-v.y)*480],depth=v.z,group=o.lightgroup))
cam_d=dict(loc=list(cam.matrix_world.translation),lens=cam.data.lens,sensor=cam.data.sensor_width,shift=[cam.data.shift_x,cam.data.shift_y],res=[sc.render.resolution_x,sc.render.resolution_y],
    mat=[list(r) for r in cam.matrix_world])
json.dump(dict(lights=out,camera=cam_d),open(a[1],'w'),indent=1)
print('lights',len(out))
