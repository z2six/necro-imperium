"""Direction test: in-shader stylisation. Every Principled material is rewired in Eevee as
BSDF -> Shader to RGB -> HSV -> value quantised to 6 steps (dark steps tinted blue) -> Emission,
i.e. cel shading computed inside the renderer, then rendered straight at 2x native and point-sampled to native."""
import sys, time
import os; sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
import bpy

src, out, scale = sys.argv[sys.argv.index('--') + 1:][:3]
scale = int(scale)
bpy.ops.wm.open_mainfile(filepath=src)
sc = bpy.context.scene
for m in bpy.data.materials:
    if not m.node_tree: continue
    nt = m.node_tree
    bsdf = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None)
    outn = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if not bsdf or not outn: continue
    s2r = nt.nodes.new('ShaderNodeShaderToRGB'); nt.links.new(bsdf.outputs[0], s2r.inputs[0])
    sep = nt.nodes.new('ShaderNodeSeparateColor'); sep.mode = 'HSV'; nt.links.new(s2r.outputs[0], sep.inputs[0])
    # value -> 5 flat steps in a perceptual-ish (sqrt) domain
    # exposure x4 baked in before quantising, so dark moonlit stone keeps its own steps instead of collapsing to black
    ex = nt.nodes.new('ShaderNodeMath'); ex.operation = 'MULTIPLY'; ex.inputs[1].default_value = 4.0; nt.links.new(sep.outputs[2], ex.inputs[0])
    pw = nt.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 0.5; nt.links.new(ex.outputs[0], pw.inputs[0])
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 6.0; nt.links.new(pw.outputs[0], mul.inputs[0])
    fl = nt.nodes.new('ShaderNodeMath'); fl.operation = 'FLOOR'; nt.links.new(mul.outputs[0], fl.inputs[0])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'ADD'; add.inputs[1].default_value = 0.5; nt.links.new(fl.outputs[0], add.inputs[0])
    dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = 6.0; nt.links.new(add.outputs[0], dv.inputs[0])
    sq = nt.nodes.new('ShaderNodeMath'); sq.operation = 'POWER'; sq.inputs[1].default_value = 2.0; nt.links.new(dv.outputs[0], sq.inputs[0])
    com = nt.nodes.new('ShaderNodeCombineColor'); com.mode = 'HSV'
    nt.links.new(sep.outputs[0], com.inputs[0]); nt.links.new(sep.outputs[1], com.inputs[1]); nt.links.new(sq.outputs[0], com.inputs[2])
    # dark steps are tinted blue in RGB (a hue interpolation would pass through green on warm colours)
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(dv.outputs[0], inv.inputs[1])
    fk = nt.nodes.new('ShaderNodeMath'); fk.operation = 'MULTIPLY'; fk.use_clamp = True; fk.inputs[1].default_value = 0.6; nt.links.new(inv.outputs[0], fk.inputs[0])
    tint = nt.nodes.new('ShaderNodeMix'); tint.data_type = 'RGBA'; tint.blend_type = 'MULTIPLY'
    nt.links.new(fk.outputs[0], tint.inputs['Factor']); nt.links.new(com.outputs[0], tint.inputs[6]); tint.inputs[7].default_value = (0.62, 0.74, 1.0, 1.0)
    # scale back from the baked exposure
    back = nt.nodes.new('ShaderNodeMix'); back.data_type = 'RGBA'; back.blend_type = 'MULTIPLY'; back.inputs['Factor'].default_value = 1.0
    nt.links.new(tint.outputs[2], back.inputs[6]); back.inputs[7].default_value = (0.25, 0.25, 0.25, 1.0)
    em = nt.nodes.new('ShaderNodeEmission'); nt.links.new(back.outputs[2], em.inputs[0])
    # keep original emission on top (windows, fire)
    addsh = nt.nodes.new('ShaderNodeAddShader')
    nt.links.new(em.outputs[0], addsh.inputs[0])
    if bsdf.inputs['Emission Strength'].default_value > 0:
        em2 = nt.nodes.new('ShaderNodeEmission'); em2.inputs[0].default_value = bsdf.inputs['Emission Color'].default_value
        em2.inputs[1].default_value = bsdf.inputs['Emission Strength'].default_value; nt.links.new(em2.outputs[0], addsh.inputs[1])
    nt.links.new(addsh.outputs[0], outn.inputs['Surface'])
# night sky: the Cycles path darkens the zenith in the converter; here there is no converter, so dim the world
for n in sc.world.node_tree.nodes:
    if n.type == 'BACKGROUND': n.inputs['Strength'].default_value *= 0.45
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x = 520 * scale; sc.render.resolution_y = 480 * scale
sc.eevee.taa_render_samples = 8
sc.render.filter_size = 0.01
sc.render.image_settings.media_type = 'IMAGE'; sc.render.image_settings.file_format = 'PNG'
sc.render.filepath = out
sc.view_settings.view_transform = 'Standard'
sc.view_settings.exposure = 2.0
t = time.time(); bpy.ops.render.render(write_still=True); print('eevee render', round(time.time() - t, 1))
