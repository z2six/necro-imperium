"""The Ashen Hamlet region: shared materials (no snow: mud, dry grass, wheat, thatch, wet timber), light presets,
the far rolling farmland, and the stage command line. The region's three stages build on it:
scenes/ash_farm.py (bg_ash), scenes/ash_bog.py (bg_ash_1), scenes/ash_chapel.py (bg_ash_2).
Region livery: russet and ochre (MADD section 1). Rain is a live layer, never rendered."""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector
from lib import stage, mats, util
from scenes.frostgrave import setup_camera, aim_moon

LANE = 13.6

LIGHTS_ASH = {
    # the burning farmstead: smoke-dark dusk, the last sun a red smear low behind; the fires carry the scene
    'ember_dusk': dict(zenith='#140e12', horizon='#6a3020', ground='#120c0a', sky=3.2, key=2.6, key_col='#ff8a50',
                       key_angle=2.0, warm=1.4, sun_disc='#ff7040'),
    # the bog: a sickly moon in green haze
    'bog_night': dict(zenith='#080e0c', horizon='#28382c', ground='#0c100c', sky=2.6, key=1.5, key_col='#cfe0bc',
                      key_angle=1.2, warm=1.0, sun_disc='#dfe8c8'),
    # the chapel: a russet night, the moon behind thin cloud, lanterns everywhere
    'ash_night': dict(zenith='#100c14', horizon='#4a2e2a', ground='#100c0c', sky=2.4, key=1.6, key_col='#e8c8b0',
                      key_angle=1.2, warm=1.2, sun_disc='#f0dcc8'),
    # Greywall: the crimson eclipse; a black disc in a red corona, the land lit by a weak blood-red key and fires
    'eclipse': dict(zenith='#0e0608', horizon='#4a1216', ground='#0c0808', sky=2.6, key=1.6, key_col='#ff5a48',
                    key_angle=2.5, warm=1.3, sun_disc='#140406', eclipse=True),
}


def library_ash():
    """the Frostgrave library with every snow cap switched off, plus the hamlet's own materials"""
    orig = mats.make
    def make_nosnow(*a, **kw):
        kw.pop('snow', None); return orig(*a, **kw)
    mats.make = make_nosnow
    try:
        mats._cache.clear() if hasattr(mats, '_cache') else None
        L = mats.library()
    finally:
        mats.make = orig
    mk = make_nosnow
    L['mud'] = mk('mud', [(0.25, '#2e2219'), (0.55, '#3c2d21'), (0.85, '#33271d')], 'ground', scale=0.5, rough=0.35, bump=0.3, bump_scale=3)
    L['grass_dry'] = mk('grass_dry', [(0.25, '#4a4128'), (0.55, '#5c5030'), (0.85, '#51472b')], 'ground', scale=0.3, rough=0.9, bump=0.3, bump_scale=4)
    L['wheat'] = mk('wheat', [(0.25, '#8a6a2e'), (0.55, '#a58038'), (0.85, '#977431')], 'needles', scale=0.8, rough=0.9)
    L['thatch'] = mk('thatch', [(0.25, '#5a4426'), (0.55, '#6e5530'), (0.85, '#62492a')], 'shingle', scale=2.5, rough=0.95, bump=0.5, bump_scale=8)
    L['charred'] = mk('charred', [(0.3, '#16110e'), (0.7, '#241a14')], 'timber', scale=3.0, rough=0.95)
    L['water'] = mk('water', [(0.3, '#121a14'), (0.7, '#1a241c')], 'ice', scale=0.3, rough=0.04, spec=0.8)
    L['moss'] = mk('moss', [(0.3, '#2a3420'), (0.7, '#38442a')], 'needles', scale=1.0, rough=0.95)
    L['leaf_dead'] = mk('leaf_dead', [(0.3, '#4a2e1a'), (0.7, '#6a3e20')], 'needles', scale=1.2, rough=0.9)
    L['plaster_burnt'] = mk('plaster_burnt', [(0.25, '#7a6a58'), (0.55, '#8e7e68'), (0.85, '#6e5e4e')], 'plaster', scale=0.9, rough=0.95)
    L['stubble'] = mk('stubble', [(0.25, '#5e5032'), (0.55, '#6c5c38'), (0.85, '#625434')], 'ground', scale=0.4, rough=0.95, bump=0.3, bump_scale=4)
    L['plough'] = mk('plough', [(0.25, '#3c2e22'), (0.55, '#463628'), (0.85, '#403024')], 'ground', scale=0.6, rough=0.9, bump=0.5, bump_scale=6)
    L['cloth_white'] = mk('cloth_white', [(0.3, '#c8c0ae'), (0.7, '#ddd6c4')], 'cloth', scale=2, rough=0.9)
    L['snow'] = L['moss']           # helpers that cap walls and sills with "snow" get moss instead
    L['snow_road'] = L['mud']
    return L


def farmland(X, Y, y0=60.0, base=0.0):
    """the far country: fields and copses rolling away to low blue hills (no mountains in the hamlet)"""
    t = np.clip((Y - y0) / 1600, 0, 1)
    n = util.noise2(X * .002, Y * .003, 951, 4)
    m = util.noise2(X * .0006, Y * .0008, 952, 3)
    return base + t * 60.0 + (n - .5) * (4 + 50 * t) + np.clip((Y - 2500) / 2000, 0, 1) * (m - .3) * 260


def lights(sc, M, light, C):
    LP = LIGHTS_ASH[light]
    stage.world_sky(sc, zenith=LP['zenith'], horizon=LP['horizon'], strength=LP['sky'], ground=LP['ground'])
    ms = sc.world.mist_settings; ms.start = 40; ms.depth = 9000; ms.falloff = 'QUADRATIC'
    key = stage.sun(sc, (0, 0, 0), LP['key'], LP['key_col'], angle_deg=LP['key_angle'])
    key.rotation_euler = Vector((-0.2, 1.0, 0.2)).normalized().to_track_quat('Z', 'Y').to_euler()
    for o in bpy.data.objects:
        if o.type == 'LIGHT' and o.data.type in ('POINT', 'AREA'): o.data.energy *= LP['warm']
    import bmesh
    mb = util.MeshBuilder()
    ecl = LP.get('eclipse')
    bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4 if ecl else 3, radius=1040 if ecl else 420)
    disc = (mats.make('eclipse_disc', [(0.3, '#040203'), (0.7, '#060304')], 'moon', rough=1.0) if ecl
            else mats.emissive('sun_disc_' + light, LP['sun_disc'], 12.0, 'moon'))
    mb.add_bm(bm, disc)
    o = mb.build('moon_disc', C['far'], location=tuple(Vector((0, -33, 18.2)) + Vector((-0.24, 0.96, 0.165)).normalized() * 20000))
    o.visible_shadow = False
    if LP.get('eclipse'):            # the corona: a glowing sphere just behind the black disc; run() keeps it centred
        cm = mats.emissive('corona', '#ff4a3c', 5.0, 'moon')      # the thin bright ring of the original painted eclipse
        mb = util.MeshBuilder()
        bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=4, radius=1330)
        mb.add_bm(bm, cm)
        r = mb.build('corona', C['far']); r.visible_shadow = False
    for i, o in enumerate(sorted(bpy.data.objects, key=lambda o: o.name)):
        o.pass_index = i + 1


def run(build, marks, default_out):
    """the stage command line, as frost_bridge.py's"""
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument('--cam', default='level44'); ap.add_argument('--scale', type=int, default=2)
    ap.add_argument('--samples', type=int, default=24); ap.add_argument('--out', default=default_out)
    ap.add_argument('--passes', action='store_true'); ap.add_argument('--save', default='')
    ap.add_argument('--light', default=None)
    ap.add_argument('--wide', action='store_true'); ap.add_argument('--moon', default='', help='px_x,px_y of the moon/sun in the wide frame')
    a = ap.parse_args(sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:])
    t = time.time()
    sc, M = build(light=a.light, wide=a.wide)
    print('build', round(time.time() - t, 1), 's; objects', len(bpy.data.objects))
    cam = setup_camera(sc, a.cam)
    WPX = 1040 if a.wide else 520
    stage.render_settings(sc, WPX * a.scale, 480 * a.scale, samples=a.samples)
    if a.wide:
        cam.data.sensor_fit = 'HORIZONTAL'; cam.data.sensor_width = 36 * WPX / 520
        cam.data.shift_x = 0.0; cam.data.shift_y = cam.data.shift_y * 520 / WPX
    if a.moon:
        mx, my = (float(v) for v in a.moon.split(','))
        aim_moon(sc, mx - (WPX - 520) / 2, my)
    m, r = bpy.data.objects.get('moon_disc'), bpy.data.objects.get('corona')
    if m and r:
        cam_p = Vector((0, -33.0, 18.2)); r.location = m.location + (m.location - cam_p).normalized() * 3000
    mk = {}
    for nm, p in marks:
        x, y, z = stage.project(sc, cam, p); k = a.scale; print(f'{nm:14s} -> px ({x / k:6.1f}, {y / k:6.1f})')
        mk[nm] = [round(x / k, 1), round(y / k, 1)]
    if os.environ.get('NI3D_MARKS'):          # the projected marks as json (flame seats for the layout still, fx specs)
        import json; json.dump(mk, open(os.environ['NI3D_MARKS'], 'w'), indent=1)
    if a.save: bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(a.save))
    if a.passes:
        stage.enable_passes(sc); sc.render.filepath = a.out
    else:
        sc.render.image_settings.file_format = 'PNG'; sc.render.filepath = a.out
    t = time.time(); bpy.ops.render.render(write_still=True); print('render', round(time.time() - t, 1), 's')
