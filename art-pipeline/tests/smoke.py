import bpy, time, sys
eng = sys.argv[1]
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.mesh.primitive_monkey_add(location=(0,0,0))
bpy.ops.object.shade_smooth()
bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,-1))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.location=(4,-5,3); 
import mathutils
d = mathutils.Vector((0,0,0))-cam.location; cam.rotation_euler = d.to_track_quat('-Z','Y').to_euler()
sc.camera = cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN")); sc.collection.objects.link(sun); sun.rotation_euler=(0.6,0.2,0.8)
sc.world = bpy.data.worlds.new("w"); sc.world.color=(0.05,0.06,0.1)
sc.render.engine = eng
sc.render.resolution_x=480; sc.render.resolution_y=320
if eng=='CYCLES':
    sc.cycles.device='CPU'; sc.cycles.samples=32
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.refresh_devices() if hasattr(prefs,'refresh_devices') else prefs.get_devices()
    print("devices", [(d.name,d.type) for d in prefs.devices])
import os; sc.render.filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), f"smoke_{eng}.png")
t=time.time(); bpy.ops.render.render(write_still=True); print(eng,"render",time.time()-t)
