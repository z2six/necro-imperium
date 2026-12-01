import bpy, time, mathutils
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
bpy.ops.mesh.primitive_monkey_add(location=(0,0,0)); m=bpy.context.object
mat=bpy.data.materials.new("m"); mat.pass_index=3; m.data.materials.append(mat); m.pass_index=7
bpy.ops.mesh.primitive_plane_add(size=10, location=(0,0,-1))
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam)
cam.location=(4,-5,3); cam.rotation_euler = (mathutils.Vector((0,0,0))-cam.location).to_track_quat('-Z','Y').to_euler(); sc.camera=cam
sun = bpy.data.objects.new("sun", bpy.data.lights.new("sun","SUN")); sc.collection.objects.link(sun); sun.rotation_euler=(0.6,0.2,0.8)
sun.lightgroup = "moon"
sc.world = bpy.data.worlds.new("w"); sc.world.use_nodes=True
sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.render.resolution_x=200; sc.render.resolution_y=150
vl = sc.view_layers[0]
for p in ['use_pass_z','use_pass_mist','use_pass_normal','use_pass_diffuse_color','use_pass_diffuse_direct','use_pass_diffuse_indirect','use_pass_emit','use_pass_ambient_occlusion','use_pass_object_index','use_pass_material_index','use_pass_glossy_direct','use_pass_glossy_color','use_pass_position','use_pass_shadow_catcher']:
    try: setattr(vl,p,True)
    except Exception as e: print("fail",p,e)
try:
    vl.cycles.denoising_store_passes=True
except Exception as e: print('dsp',e)
lg = vl.lightgroups.add(name="moon")
sc.render.image_settings.media_type='MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format='OPEN_EXR_MULTILAYER'
sc.render.image_settings.color_depth='32'
sc.render.filepath="/home/claude/ni3d/tests/passes.exr"
bpy.ops.render.render(write_still=True)
