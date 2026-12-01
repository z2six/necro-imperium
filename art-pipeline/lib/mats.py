"""Material library. Every material is a small Cycles node graph: a Principled BSDF whose base colour is a noise-driven
colour ramp (large-scale weathering variation, not fine texture - fine detail is geometry or comes from the pixel
pass), with optional snow accumulation on up-facing surfaces, ground grime, bump and emission.

`pass_index` is the material class id written to the Material Index pass; the pixel-art converter uses it to keep
material regions crisp and to choose per-class palette ramps.
"""
import bpy

CLASS = dict(snow=1, stone=2, stone_dark=3, plaster=4, timber=5, slate=6, shingle=7, wood=8, iron=9, glass=10,
             fire=11, needles=12, bark=13, rock=14, cobble=15, slush=16, cloth=17, mountain=18, ice=19, moon=20,
             lantern=21, ground=22, bone=23, sky=24, portal=25)   # portal: a cut-out for an animated layer

_cache = {}

def _n(nt, typ, loc=(0, 0), **kw):
    n = nt.nodes.new(typ); n.location = loc
    for k, v in kw.items():
        setattr(n, k, v)
    return n

def _ramp(nt, stops, loc):
    r = _n(nt, 'ShaderNodeValToRGB', loc)
    cr = r.color_ramp
    while len(cr.elements) > 1: cr.elements.remove(cr.elements[-1])
    cr.elements[0].position = stops[0][0]; cr.elements[0].color = (*stops[0][1], 1)
    for p, c in stops[1:]:
        e = cr.elements.new(p); e.color = (*c, 1)
    return r

def srgb(h):
    """'#rrggbb' -> linear rgb tuple (Blender colours are linear)"""
    h = h.lstrip('#'); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)

def make(name, cols, cls, scale=1.5, rough=0.85, detail=3.0, snow=None, grime=None, bump=0.0, bump_scale=None,
         emission=None, emit_strength=0.0, metallic=0.0, spec=0.3, coord='Object', alpha=None, transmission=0.0,
         island=0.0, island_hue=0.0):
    """cols: list of (pos, '#hex') stops driven by a noise texture. snow: (z_threshold, softness, noise_amt) or None.
    grime: (height_m, strength) darkens toward the object's local z=0."""
    key = name
    if key in _cache: return _cache[key]
    m = bpy.data.materials.new(name); m.pass_index = CLASS[cls]
    nt = m.node_tree; nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (1200, 0))
    bsdf = _n(nt, 'ShaderNodeBsdfPrincipled', (900, 0))
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metallic
    if 'Specular IOR Level' in bsdf.inputs: bsdf.inputs['Specular IOR Level'].default_value = spec
    tc = _n(nt, 'ShaderNodeTexCoord', (-900, 0))
    co = tc.outputs[coord]
    nz = _n(nt, 'ShaderNodeTexNoise', (-650, 100)); nz.inputs['Scale'].default_value = scale
    nz.inputs['Detail'].default_value = detail; nz.inputs['Roughness'].default_value = 0.55
    nt.links.new(co, nz.inputs['Vector'])
    ramp = _ramp(nt, [(p, srgb(c)) for p, c in cols], (-400, 100))
    nt.links.new(nz.outputs['Fac'], ramp.inputs['Fac'])
    col = ramp.outputs['Color']
    if island:
        # every stone / shingle / plank is its own mesh island: give each its own value and a slight hue drift
        geo0 = _n(nt, 'ShaderNodeNewGeometry', (-650, 350))
        hsv = _n(nt, 'ShaderNodeHueSaturation', (-200, 300))
        mv = _n(nt, 'ShaderNodeMapRange', (-400, 380)); mv.inputs['To Min'].default_value = 1 - island
        mv.inputs['To Max'].default_value = 1 + island
        nt.links.new(geo0.outputs['Random Per Island'], mv.inputs['Value'])
        nt.links.new(mv.outputs['Result'], hsv.inputs['Value'])
        if island_hue:
            wh = _n(nt, 'ShaderNodeTexWhiteNoise', (-650, 500)); wh.noise_dimensions = '1D'
            nt.links.new(geo0.outputs['Random Per Island'], wh.inputs['W'])
            mh = _n(nt, 'ShaderNodeMapRange', (-400, 520)); mh.inputs['To Min'].default_value = 0.5 - island_hue
            mh.inputs['To Max'].default_value = 0.5 + island_hue
            nt.links.new(wh.outputs['Value'], mh.inputs['Value']); nt.links.new(mh.outputs['Result'], hsv.inputs['Hue'])
        nt.links.new(col, hsv.inputs['Color']); col = hsv.outputs['Color']
    if grime:
        h, s = grime
        sep = _n(nt, 'ShaderNodeSeparateXYZ', (-650, -250)); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        mr = _n(nt, 'ShaderNodeMapRange', (-400, -250)); mr.inputs['From Min'].default_value = 0.0
        mr.inputs['From Max'].default_value = h; mr.inputs['To Min'].default_value = 1 - s; mr.inputs['To Max'].default_value = 1.0
        nt.links.new(sep.outputs['Z'], mr.inputs['Value'])
        mul = _n(nt, 'ShaderNodeMix', (-150, 100)); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'
        mul.inputs['Factor'].default_value = 1.0
        cmr = _n(nt, 'ShaderNodeCombineColor', (-300, -250))
        for i in range(3): nt.links.new(mr.outputs['Result'], cmr.inputs[i])
        nt.links.new(col, mul.inputs[6]); nt.links.new(cmr.outputs[0], mul.inputs[7]); col = mul.outputs[2]
    if snow:
        thr, soft, namt = snow
        geo = _n(nt, 'ShaderNodeNewGeometry', (-900, -500))
        sep = _n(nt, 'ShaderNodeSeparateXYZ', (-650, -500)); nt.links.new(geo.outputs['Normal'], sep.inputs[0])
        nz2 = _n(nt, 'ShaderNodeTexNoise', (-650, -700)); nz2.inputs['Scale'].default_value = scale * 2.5
        nt.links.new(tc.outputs['Object'], nz2.inputs['Vector'])
        add = _n(nt, 'ShaderNodeMath', (-450, -550)); add.operation = 'MULTIPLY_ADD'
        nt.links.new(nz2.outputs['Fac'], add.inputs[0]); add.inputs[1].default_value = namt
        nt.links.new(sep.outputs['Z'], add.inputs[2])
        mr = _n(nt, 'ShaderNodeMapRange', (-250, -550)); mr.inputs['From Min'].default_value = thr - soft + namt * .5
        mr.inputs['From Max'].default_value = thr + soft + namt * .5
        nt.links.new(add.outputs[0], mr.inputs['Value'])
        mix = _n(nt, 'ShaderNodeMix', (100, 0)); mix.data_type = 'RGBA'
        nt.links.new(mr.outputs['Result'], mix.inputs['Factor'])
        nt.links.new(col, mix.inputs[6]); mix.inputs[7].default_value = (*srgb('#d8e2ee'), 1)
        col = mix.outputs[2]
        # snow is smoother and a touch shinier than what it covers
        rmix = _n(nt, 'ShaderNodeMix', (100, -250)); rmix.data_type = 'FLOAT'
        nt.links.new(mr.outputs['Result'], rmix.inputs['Factor'])
        rmix.inputs[2].default_value = rough; rmix.inputs[3].default_value = 0.55
        nt.links.new(rmix.outputs[0], bsdf.inputs['Roughness'])
    nt.links.new(col, bsdf.inputs['Base Color'])
    if bump:
        bn = _n(nt, 'ShaderNodeBump', (600, -300)); bn.inputs['Strength'].default_value = bump
        if bump_scale:
            nzb = _n(nt, 'ShaderNodeTexNoise', (300, -400)); nzb.inputs['Scale'].default_value = bump_scale
            nt.links.new(co, nzb.inputs['Vector']); nt.links.new(nzb.outputs['Fac'], bn.inputs['Height'])
        else:
            nt.links.new(nz.outputs['Fac'], bn.inputs['Height'])
        nt.links.new(bn.outputs['Normal'], bsdf.inputs['Normal'])
    if emission:
        bsdf.inputs['Emission Color'].default_value = (*srgb(emission), 1)
        bsdf.inputs['Emission Strength'].default_value = emit_strength
    if transmission:
        bsdf.inputs['Transmission Weight'].default_value = transmission
    if alpha is not None:
        bsdf.inputs['Alpha'].default_value = alpha
    nt.links.new(bsdf.outputs[0], out.inputs['Surface'])
    _cache[key] = m
    return m

def emissive(name, hex_col, strength, cls='glass', gradient=None):
    """pure emitter (window glow, flame, moon). gradient=(hex_low, hex_high) runs along object local Z."""
    if name in _cache: return _cache[name]
    m = bpy.data.materials.new(name); m.pass_index = CLASS[cls]
    nt = m.node_tree; nt.nodes.clear()
    out = _n(nt, 'ShaderNodeOutputMaterial', (600, 0))
    em = _n(nt, 'ShaderNodeEmission', (300, 0)); em.inputs['Strength'].default_value = strength
    if gradient:
        tc = _n(nt, 'ShaderNodeTexCoord', (-600, 0))
        nz = _n(nt, 'ShaderNodeTexNoise', (-350, 0)); nz.inputs['Scale'].default_value = 3.0
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        r = _ramp(nt, [(0.3, srgb(gradient[0])), (0.7, srgb(gradient[1]))], (-100, 0))
        nt.links.new(nz.outputs['Fac'], r.inputs['Fac']); nt.links.new(r.outputs['Color'], em.inputs['Color'])
    else:
        em.inputs['Color'].default_value = (*srgb(hex_col), 1)
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    _cache[name] = m
    return m

def library():
    """the shared palette of materials for the Frostgrave set (cold stone, dark timber, snow, warm lights)"""
    L = {}
    L['snow'] = make('snow', [(0.3, '#c6d1e0'), (0.7, '#dbe4ef')], 'snow', scale=0.6, rough=0.55, bump=0.15, bump_scale=6)
    L['snow_road'] = make('snow_road', [(0.35, '#b4bfcc'), (0.65, '#ccd6e2')], 'snow', scale=0.8, rough=0.6, bump=0.2, bump_scale=4)
    L['stone'] = make('stone', [(0.2, '#6c7078'), (0.5, '#868a92'), (0.8, '#787b82')], 'stone', scale=1.2, rough=0.9,
                      snow=(0.72, 0.06, 0.2), grime=(1.2, 0.35), island=0.16, island_hue=0.012)
    L['stone_warm'] = make('stone_warm', [(0.2, '#7d6f62'), (0.5, '#9a8b7b'), (0.8, '#867868')], 'stone', scale=1.2, rough=0.9,
                           snow=(0.72, 0.06, 0.2), grime=(1.2, 0.35), island=0.16, island_hue=0.012)
    L['stone_dark'] = make('stone_dark', [(0.2, '#4a4f59'), (0.6, '#5d626c')], 'stone_dark', scale=1.5, rough=0.92,
                           snow=(0.72, 0.06, 0.2), island=0.15)
    L['mortar'] = make('mortar', [(0.3, '#3a3d44'), (0.7, '#464a52')], 'stone_dark', scale=2.0, rough=0.95)
    L['plaster'] = make('plaster', [(0.25, '#b8ab96'), (0.55, '#cbbfaa'), (0.85, '#a99c88')], 'plaster', scale=0.9, rough=0.95,
                        grime=(1.0, 0.3))
    L['timber'] = make('timber', [(0.3, '#3a2a22'), (0.7, '#4c382c')], 'timber', scale=3.0, rough=0.85,
                       snow=(0.8, 0.05, 0.15), island=0.1)
    L['wood'] = make('wood', [(0.25, '#5a4030'), (0.6, '#70523c'), (0.9, '#5e4433')], 'wood', scale=2.5, rough=0.8,
                     snow=(0.8, 0.05, 0.15), island=0.12)
    L['wood_grey'] = make('wood_grey', [(0.3, '#5c5650'), (0.7, '#726a62')], 'wood', scale=2.5, rough=0.85, snow=(0.8, 0.05, 0.15))
    L['slate'] = make('slate', [(0.2, '#3c4250'), (0.55, '#4a5262'), (0.85, '#424858')], 'slate', scale=2.0, rough=0.6,
                      snow=(0.55, 0.08, 0.25), island=0.14, island_hue=0.01)
    L['shingle'] = make('shingle', [(0.2, '#4e3a30'), (0.55, '#62483a'), (0.85, '#56403a')], 'shingle', scale=2.0, rough=0.8,
                        snow=(0.55, 0.08, 0.25), island=0.18, island_hue=0.01)
    L['iron'] = make('iron', [(0.3, '#2a2c30'), (0.7, '#383a40')], 'iron', scale=4, rough=0.5, metallic=0.7)
    L['glass'] = emissive('glass_warm', None, 6.0, 'glass', gradient=('#ff8a2a', '#ffc870'))
    L['glass_dim'] = emissive('glass_dim', None, 2.5, 'glass', gradient=('#d0601a', '#ffa050'))
    L['glass_dark'] = make('glass_dark', [(0.3, '#1a1e26'), (0.7, '#232835')], 'iron', scale=2, rough=0.15, spec=0.6)
    L['fire'] = emissive('fire', None, 14.0, 'fire', gradient=('#ff5a10', '#ffd060'))
    L['ember'] = emissive('ember', '#ff6a1a', 4.0, 'fire')
    L['lantern'] = emissive('lantern', None, 8.0, 'lantern', gradient=('#ff9a3a', '#ffe0a0'))
    L['needles'] = make('needles', [(0.25, '#16302a'), (0.55, '#1d3d32'), (0.85, '#26473a')], 'needles', scale=1.2, rough=0.9,
                        snow=(0.74, 0.08, 0.6), island=0.0)
    L['bark'] = make('bark', [(0.3, '#2e241f'), (0.7, '#3d2f27')], 'bark', scale=4, rough=0.95, snow=(0.75, 0.06, 0.2))
    L['rock'] = make('rock', [(0.2, '#4c5260'), (0.5, '#5e6573'), (0.8, '#535a68')], 'rock', scale=0.8, rough=0.9,
                     snow=(0.55, 0.1, 0.35), bump=0.4, bump_scale=3.0)
    L['cobble'] = make('cobble', [(0.3, '#55575e'), (0.7, '#686a72')], 'cobble', scale=2.0, rough=0.7)
    L['slush'] = make('slush', [(0.3, '#7d848f'), (0.7, '#98a0ab')], 'slush', scale=1.5, rough=0.5)
    L['trampled'] = make('trampled', [(0.25, '#7f8796'), (0.55, '#8d95a3'), (0.85, '#858d9b')], 'slush', scale=0.35, rough=0.6, bump=0.15, bump_scale=2)
    L['ground'] = make('ground', [(0.3, '#c5cfdb'), (0.7, '#dbe3ec')], 'snow', scale=0.4, rough=0.6, bump=0.25, bump_scale=2.5)
    L['cloth_blue'] = make('cloth_blue', [(0.3, '#1e2c50'), (0.7, '#263868')], 'cloth', scale=2, rough=0.9)
    L['cloth_red'] = make('cloth_red', [(0.3, '#5a1a1e'), (0.7, '#702228')], 'cloth', scale=2, rough=0.9)
    L['cloth_jade'] = make('cloth_jade', [(0.3, '#123c34'), (0.7, '#1a4c42')], 'cloth', scale=2, rough=0.9)
    L['mountain'] = make('mountain', [(0.3, '#3a4150'), (0.7, '#4a5262')], 'mountain', scale=0.02, rough=0.9,
                         snow=(0.80, 0.06, 0.35), bump=0.6, bump_scale=0.05)
    L['ice'] = make('ice', [(0.3, '#a8c4dc'), (0.7, '#c8dcec')], 'ice', scale=3, rough=0.15, spec=0.7)
    L['moon'] = emissive('moon', '#dfe6f0', 12.0, 'moon')
    L['bone'] = make('bone', [(0.3, '#b8ae98'), (0.7, '#cfc6b0')], 'bone', scale=4, rough=0.8)
    return L
