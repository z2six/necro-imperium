"""Scene-level setup: empty scene, render settings, passes, camera helpers, world sky, light groups."""
import os
import bpy, math
from mathutils import Vector

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    from . import mats; mats._cache.clear()
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.view_settings.view_transform = 'Standard'
    sc.view_settings.look = 'None'
    return sc

def render_settings(sc, w, h, samples=64, denoise=True, bounces=4, clamp_ind=4.0, threads=0):
    sc.render.resolution_x = w; sc.render.resolution_y = h; sc.render.resolution_percentage = 100
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True; sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = denoise
    sc.cycles.max_bounces = bounces; sc.cycles.diffuse_bounces = 3; sc.cycles.glossy_bounces = 2
    sc.cycles.transmission_bounces = 2; sc.cycles.volume_bounces = 0; sc.cycles.transparent_max_bounces = 4
    sc.cycles.sample_clamp_indirect = clamp_ind
    sc.cycles.blur_glossy = 1.0
    sc.render.film_transparent = False
    sc.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; sc.cycles.filter_width = 1.2
    if threads: sc.render.threads_mode = 'FIXED'; sc.render.threads = threads
    if os.environ.get('NI3D_GPU'):           # opt-in GPU (OPTIX/CUDA); CPU stays the default so old outputs reproduce
        pr = bpy.context.preferences.addons['cycles'].preferences
        for kind in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
            try:
                pr.compute_device_type = kind; pr.get_devices()
                gpus = [d for d in pr.devices if d.type == kind]
                if gpus:
                    for d in pr.devices: d.use = d.type == kind
                    sc.cycles.device = 'GPU'; print('render on', kind, [d.name for d in gpus]); break
            except Exception: pass

def enable_passes(sc, lightgroups=('moon', 'sky', 'warm')):
    vl = sc.view_layers[0]
    for p in ['use_pass_z', 'use_pass_mist', 'use_pass_normal', 'use_pass_diffuse_color', 'use_pass_diffuse_direct',
              'use_pass_diffuse_indirect', 'use_pass_emit', 'use_pass_ambient_occlusion', 'use_pass_object_index',
              'use_pass_material_index', 'use_pass_glossy_direct', 'use_pass_glossy_indirect', 'use_pass_glossy_color',
              'use_pass_position']:
        setattr(vl, p, True)
    vl.cycles.denoising_store_passes = False
    for g in lightgroups:
        if g not in [x.name for x in vl.lightgroups]: vl.lightgroups.add(name=g)
    sc.world.lightgroup = 'sky'
    sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'
    sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
    sc.render.image_settings.color_depth = '32'
    sc.render.image_settings.exr_codec = 'ZIP'

def camera(sc, loc, target, lens=50, ortho=None, shift=(0, 0), name='cam', clip=(0.5, 40000)):
    cd = bpy.data.cameras.new(name)
    cam = bpy.data.objects.new(name, cd); sc.collection.objects.link(cam)
    cam.location = loc
    cam.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    if ortho: cd.type = 'ORTHO'; cd.ortho_scale = ortho
    else: cd.lens = lens
    cd.sensor_fit = 'HORIZONTAL'; cd.sensor_width = 36
    cd.shift_x, cd.shift_y = shift
    cd.clip_start, cd.clip_end = clip
    sc.camera = cam
    return cam

def world_sky(sc, zenith='#0b1020', horizon='#2e3a50', strength=1.0, ground='#10141c'):
    from .mats import srgb
    w = bpy.data.worlds.new('sky'); sc.world = w
    nt = w.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputWorld')
    bg = nt.nodes.new('ShaderNodeBackground'); bg.inputs['Strength'].default_value = strength
    tc = nt.nodes.new('ShaderNodeTexCoord')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); cr = ramp.color_ramp
    cr.elements[0].position = 0.42; cr.elements[0].color = (*srgb(ground), 1)
    cr.elements[1].position = 0.5; cr.elements[1].color = (*srgb(horizon), 1)
    e = cr.elements.new(0.68); e.color = (*srgb(zenith), 1)
    # world Generated coords are the (normalised) view direction, z in -1..1; remap so the horizon sits at 0.5
    ma = nt.nodes.new('ShaderNodeMath'); ma.operation = 'MULTIPLY_ADD'; ma.inputs[1].default_value = 0.5; ma.inputs[2].default_value = 0.5
    nt.links.new(sep.outputs['Z'], ma.inputs[0]); nt.links.new(ma.outputs[0], ramp.inputs['Fac'])
    nt.links.new(ramp.outputs['Color'], bg.inputs['Color'])
    nt.links.new(bg.outputs[0], out.inputs['Surface'])
    return w

def sun(sc, direction_euler, strength, color_hex, angle_deg=1.0, group='moon', name='moon'):
    from .mats import srgb
    ld = bpy.data.lights.new(name, 'SUN'); ld.energy = strength; ld.color = srgb(color_hex); ld.angle = math.radians(angle_deg)
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob)
    ob.rotation_euler = direction_euler; ob.lightgroup = group
    return ob

WARM_GAIN = 1.5

def point(sc, loc, watts, color_hex, radius=0.1, group='warm', name='pt'):
    from .mats import srgb
    ld = bpy.data.lights.new(name, 'POINT'); ld.energy = watts * WARM_GAIN; ld.color = srgb(color_hex); ld.shadow_soft_size = radius
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc; ob.lightgroup = group
    return ob

def area(sc, loc, rot, size, watts, color_hex, group='warm', name='ar', shape='RECTANGLE', size_y=None, spread=180):
    from .mats import srgb
    ld = bpy.data.lights.new(name, 'AREA'); ld.energy = watts * WARM_GAIN; ld.color = srgb(color_hex); ld.shape = shape
    ld.size = size; ld.size_y = size_y or size; ld.spread = math.radians(spread)
    ob = bpy.data.objects.new(name, ld); sc.collection.objects.link(ob); ob.location = loc; ob.rotation_euler = rot
    ob.lightgroup = group
    return ob

def project(sc, cam, p):
    """world point -> (px, py) in render pixels, origin top-left"""
    from bpy_extras.object_utils import world_to_camera_view
    bpy.context.view_layer.update()
    v = world_to_camera_view(sc, cam, Vector(p))
    return v.x * sc.render.resolution_x, (1 - v.y) * sc.render.resolution_y, v.z
