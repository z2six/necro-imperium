"""Re-render a saved scene with one sample, writing only object/material index and an 'island' AOV (a random value per
mesh island = per stone, flagstone, plank). The converter turns changes of that value into drawn joint lines.
Usage: blender-python tools/aov_island.py <scene.blend> <out.exr>"""
import sys, bpy
blend, out = sys.argv[sys.argv.index('--') + 1:][:2] if '--' in sys.argv else sys.argv[1:3]
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene
for m in bpy.data.materials:
    if not m.use_nodes or not m.node_tree: continue
    nt = m.node_tree
    if any(n.type == 'OUTPUT_AOV' for n in nt.nodes): continue
    g = nt.nodes.new('ShaderNodeNewGeometry'); a = nt.nodes.new('ShaderNodeOutputAOV'); a.aov_name = 'island'
    nt.links.new(g.outputs['Random Per Island'], a.inputs['Value'])
vl = sc.view_layers[0]
if 'island' not in [x.name for x in vl.aovs]:
    x = vl.aovs.add(); x.name = 'island'; x.type = 'VALUE'
for p in dir(vl):
    if p.startswith('use_pass_'):
        try: setattr(vl, p, p in ('use_pass_object_index', 'use_pass_material_index', 'use_pass_z'))
        except Exception: pass
vl.cycles.denoising_store_passes = False
for lg in list(vl.lightgroups): vl.lightgroups.remove(lg)
sc.cycles.samples = 1; sc.cycles.use_denoising = False; sc.cycles.filter_width = 0.01
sc.cycles.max_bounces = 0
sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'; sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'; sc.render.image_settings.color_depth = '32'
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print('aov done', sc.render.resolution_x, sc.render.resolution_y)
