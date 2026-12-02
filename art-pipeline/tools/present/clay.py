"""Presentation renders of a saved stage before its own lighting: 'clay' (every surface one matte grey) and
'materials' (its own materials), both under a plain daylight (a grey sky and a sun from the moon's side), at native
backdrop size. For the stage pipeline presentation (docs/presentations/2026-12-stage-pipeline).
usage: venv/bin/python tools/present/clay.py -- <stage.blend> <out.png> clay|materials [samples]"""
import sys, math
import bpy

argv = sys.argv[sys.argv.index('--') + 1:]
blend, out, mode = argv[0], argv[1], argv[2]; samples = int(argv[3]) if len(argv) > 3 else 24
bpy.ops.wm.open_mainfile(filepath=blend)
sc = bpy.context.scene; r = sc.render
print('saved resolution', r.resolution_x, r.resolution_y, r.resolution_percentage)
r.resolution_percentage = max(1, int(round(100 * 1040 / r.resolution_x)))
sc.cycles.samples = samples
r.image_settings.file_format = 'PNG'; r.filepath = out
for vl in sc.view_layers:                                   # one plain image: no passes, no light groups needed
    vl.use_pass_z = vl.use_pass_mist = False
sc.use_nodes = False
for ob in sc.objects:                                       # the stage's own lights off
    if ob.type == 'LIGHT': ob.hide_render = True
for m in bpy.data.materials:                                # lamps and windows: no glow in daylight (the moon keeps its own)
    if m.use_nodes and 'moon' not in m.name.lower():
        for n in m.node_tree.nodes:
            if n.type == 'EMISSION': n.inputs['Strength'].default_value = 0.0
            if n.type == 'BSDF_PRINCIPLED' and 'Emission Strength' in n.inputs: n.inputs['Emission Strength'].default_value = 0.0
w = bpy.data.worlds.new('day'); w.use_nodes = True
bg = w.node_tree.nodes['Background']; bg.inputs['Color'].default_value = (0.62, 0.68, 0.78, 1); bg.inputs['Strength'].default_value = 0.9
sc.world = w
sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 3.0; sun.angle = math.radians(3)
so = bpy.data.objects.new('sun', sun); sc.collection.objects.link(so)
so.rotation_euler = (math.radians(50), 0, math.radians(200))
if mode == 'clay':
    mat = bpy.data.materials.new('clay'); mat.use_nodes = True
    p = mat.node_tree.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (0.55, 0.55, 0.55, 1); p.inputs['Roughness'].default_value = 1.0
    for vl in sc.view_layers: vl.material_override = mat
sc.view_settings.view_transform = 'Standard' if 'Standard' in [e.identifier for e in sc.view_settings.bl_rna.properties['view_transform'].enum_items] else sc.view_settings.view_transform
bpy.ops.render.render(write_still=True)
print('ALLDONE', out)
