"""Geometry-Nodes scattering: tens of thousands of instanced trees on a terrain mesh at almost no memory cost.
The instance source is a collection of tree variants; selection keeps trees off steep rock and thins them with noise."""
import bpy

def scatter(target, source_coll, density=0.02, seed=0, scale=(0.8, 1.3), min_nz=0.75, noise_scale=0.01,
            noise_thresh=0.45, name='scatter', zmin=None, zmax=None):
    ng = bpy.data.node_groups.new(name, 'GeometryNodeTree')
    ng.interface.new_socket('Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    ng.interface.new_socket('Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    N = ng.nodes; L = ng.links
    gi = N.new('NodeGroupInput'); go = N.new('NodeGroupOutput')
    dist = N.new('GeometryNodeDistributePointsOnFaces'); dist.distribute_method = 'RANDOM'
    dist.inputs['Density'].default_value = density; dist.inputs['Seed'].default_value = seed
    L.new(gi.outputs[0], dist.inputs['Mesh'])
    # selection: flat enough and inside a noise mask
    nrm = N.new('GeometryNodeInputNormal'); sep = N.new('ShaderNodeSeparateXYZ'); L.new(nrm.outputs[0], sep.inputs[0])
    cmp = N.new('FunctionNodeCompare'); cmp.data_type = 'FLOAT'; cmp.operation = 'GREATER_THAN'
    cmp.inputs['B'].default_value = min_nz; L.new(sep.outputs['Z'], cmp.inputs['A'])
    pos = N.new('GeometryNodeInputPosition')
    tex = N.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = noise_scale * 100; tex.inputs['Detail'].default_value = 3
    vm = N.new('ShaderNodeVectorMath'); vm.operation = 'SCALE'; vm.inputs['Scale'].default_value = 0.01
    L.new(pos.outputs[0], vm.inputs[0]); L.new(vm.outputs[0], tex.inputs['Vector'])
    cmp2 = N.new('FunctionNodeCompare'); cmp2.data_type = 'FLOAT'; cmp2.operation = 'GREATER_THAN'
    cmp2.inputs['B'].default_value = noise_thresh; L.new(tex.outputs['Fac'], cmp2.inputs['A'])
    band = N.new('FunctionNodeBooleanMath'); band.operation = 'AND'
    L.new(cmp.outputs[0], band.inputs[0]); L.new(cmp2.outputs[0], band.inputs[1])
    sel = band.outputs[0]
    if zmin is not None or zmax is not None:
        sp = N.new('ShaderNodeSeparateXYZ'); L.new(pos.outputs[0], sp.inputs[0])
        if zmin is not None:
            c3 = N.new('FunctionNodeCompare'); c3.data_type = 'FLOAT'; c3.operation = 'GREATER_THAN'; c3.inputs['B'].default_value = zmin
            L.new(sp.outputs['Z'], c3.inputs['A']); b2 = N.new('FunctionNodeBooleanMath'); b2.operation = 'AND'
            L.new(sel, b2.inputs[0]); L.new(c3.outputs[0], b2.inputs[1]); sel = b2.outputs[0]
        if zmax is not None:
            c4 = N.new('FunctionNodeCompare'); c4.data_type = 'FLOAT'; c4.operation = 'LESS_THAN'; c4.inputs['B'].default_value = zmax
            L.new(sp.outputs['Z'], c4.inputs['A']); b3 = N.new('FunctionNodeBooleanMath'); b3.operation = 'AND'
            L.new(sel, b3.inputs[0]); L.new(c4.outputs[0], b3.inputs[1]); sel = b3.outputs[0]
    L.new(sel, dist.inputs['Selection'])
    ci = N.new('GeometryNodeCollectionInfo'); ci.inputs['Collection'].default_value = source_coll
    ci.inputs['Separate Children'].default_value = True; ci.inputs['Reset Children'].default_value = True
    iop = N.new('GeometryNodeInstanceOnPoints'); iop.inputs['Pick Instance'].default_value = True
    L.new(dist.outputs['Points'], iop.inputs['Points']); L.new(ci.outputs[0], iop.inputs['Instance'])
    rnd_i = N.new('FunctionNodeRandomValue'); rnd_i.data_type = 'INT'; rnd_i.inputs['Min'].default_value = 0
    rnd_i.inputs['Max'].default_value = 99; rnd_i.inputs['Seed'].default_value = seed + 1
    L.new(rnd_i.outputs['Value'], iop.inputs['Instance Index'])
    rnd_s = N.new('FunctionNodeRandomValue'); rnd_s.data_type = 'FLOAT'
    rnd_s.inputs['Min'].default_value = scale[0]; rnd_s.inputs['Max'].default_value = scale[1]; rnd_s.inputs['Seed'].default_value = seed + 2
    L.new(rnd_s.outputs['Value'], iop.inputs['Scale'])
    rnd_r = N.new('FunctionNodeRandomValue'); rnd_r.data_type = 'FLOAT_VECTOR'
    rnd_r.inputs['Min'].default_value = (0, 0, 0); rnd_r.inputs['Max'].default_value = (0, 0, 6.283); rnd_r.inputs['Seed'].default_value = seed + 3
    L.new(rnd_r.outputs['Value'], iop.inputs['Rotation'])
    join = N.new('GeometryNodeJoinGeometry')
    L.new(gi.outputs[0], join.inputs[0]); L.new(iop.outputs[0], join.inputs[0])
    L.new(join.outputs[0], go.inputs[0])
    md = target.modifiers.new(name, 'NODES'); md.node_group = ng
    return md
