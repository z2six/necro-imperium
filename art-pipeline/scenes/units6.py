"""Game units in six art directions. Every direction has its own proportions, shape language and palette, and every
unit is designed anew for each one (lib/chars.py kit); the matching sprite converters are in pixel/unitstyles.py.

  toybox  round mascot shapes, about 2 heads tall, candy colours
  gothic  tall and gaunt (7 heads), sharp and ragged, bone, rust and dried blood
  snes    classic 16-bit JRPG sprites, about 3 heads tall
  8bit    chunky 2x pixels, iconic blocky shapes
  hd2d    realistic, about 5 heads tall, rich materials (Octopath-like)
  ink     shadow-puppet figures with masks and glowing accents

usage: venv/bin/python scenes/units6.py -- <unit> <direction> <out.exr> [S 4] [samples 64]"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
import numpy as np
from mathutils import Vector as V, Matrix
from lib import stage, mats
from lib import chars as K
from scenes import units as U

BODY = {
    'toybox': K.Body(head_r=0.42, head_sq=(1, 1, 0.96), torso=0.36, neck=0.03, shoulder_w=0.44, hip_w=0.24, upper=0.19, fore=0.17,
                     hand=0.08, thigh=0.17, shin=0.16, foot=0.2, ankle_h=0.07,
                     r=dict(pelvis=0.17, belly=0.19, chest=0.19, neck=0.08, shoulder=0.08, elbow=0.075, wrist=0.07,
                            hip=0.1, knee=0.09, ankle=0.085)),
    'gothic': K.Body(head_r=0.17, head_sq=(1, 0.9, 1.1), torso=0.78, neck=0.11, shoulder_w=0.5, hip_w=0.24, upper=0.44, fore=0.42,
                     hand=0.11, thigh=0.58, shin=0.56, foot=0.24, ankle_h=0.04,
                     r=dict(pelvis=0.11, belly=0.1, chest=0.14, neck=0.045, shoulder=0.055, elbow=0.04, wrist=0.035,
                            hip=0.07, knee=0.05, ankle=0.04)),
    'snes': K.Body(head_r=0.3, torso=0.5, neck=0.05, shoulder_w=0.46, hip_w=0.24, upper=0.27, fore=0.25, hand=0.08,
                   thigh=0.3, shin=0.29, foot=0.21,
                   r=dict(pelvis=0.13, belly=0.13, chest=0.16, neck=0.06, shoulder=0.07, elbow=0.06, wrist=0.05,
                          hip=0.085, knee=0.07, ankle=0.06)),
    '8bit': K.Body(head_r=0.36, torso=0.46, neck=0.03, shoulder_w=0.5, hip_w=0.28, upper=0.25, fore=0.23, hand=0.1,
                   thigh=0.25, shin=0.24, foot=0.24, ankle_h=0.08,
                   r=dict(pelvis=0.17, belly=0.17, chest=0.2, neck=0.08, shoulder=0.09, elbow=0.085, wrist=0.08,
                          hip=0.11, knee=0.1, ankle=0.09)),
    'hd2d': K.Body(head_r=0.205, head_sq=(1, 0.9, 1.05), torso=0.66, neck=0.09, shoulder_w=0.5, hip_w=0.24, upper=0.36, fore=0.33,
                   hand=0.09, thigh=0.47, shin=0.45, foot=0.22,
                   r=dict(pelvis=0.13, belly=0.12, chest=0.155, neck=0.055, shoulder=0.065, elbow=0.05, wrist=0.04,
                          hip=0.08, knee=0.06, ankle=0.045)),
    'ink': K.Body(head_r=0.26, head_sq=(1, 0.9, 1.0), torso=0.55, neck=0.08, shoulder_w=0.44, hip_w=0.2, upper=0.33, fore=0.31,
                  hand=0.07, thigh=0.42, shin=0.42, foot=0.18,
                  r=dict(pelvis=0.1, belly=0.09, chest=0.12, neck=0.04, shoulder=0.055, elbow=0.045, wrist=0.038,
                         hip=0.065, knee=0.05, ankle=0.04)),
}
DIRS = {   # converter, pixel scale, camera yaw (turn toward the camera) and elevation, light balance (key, rim, fill)
    'toybox': dict(k=1.0, yaw=42, elev=20, light=(4.6, 1.8, 1.4)),
    'gothic': dict(k=1.0, yaw=32, elev=16, light=(5.0, 3.2, 0.25)),
    'snes':   dict(k=1.0, yaw=40, elev=20, light=(4.2, 2.4, 0.8)),
    '8bit':   dict(k=0.5, yaw=40, elev=16, light=(4.2, 1.6, 1.0)),
    'hd2d':   dict(k=1.05, yaw=45, elev=22, light=(4.2, 3.0, 0.7)),
    'ink':    dict(k=1.0, yaw=18, elev=12, light=(4.2, 2.6, 0.6)),
}


def lights(sc, key, rim, fill):
    stage.world_sky(sc, zenith='#1a2236', horizon='#2c3650', strength=0.8, ground='#161b24')
    def sun(d, e, col, name, group, ang):
        o = stage.sun(sc, (0, 0, 0), e, col, angle_deg=ang, group=group, name=name)
        o.rotation_euler = V(d).normalized().to_track_quat('Z', 'Y').to_euler()
    sun((-0.55, -0.85, 0.95), key, '#dfe6f8', 'key', 'moon', 3)
    sun((0.7, 1.0, 0.55), rim, '#a8bff2', 'rim', 'sky', 4)
    sun((0.8, -0.9, 0.15), fill, '#8494c4', 'fill', 'sky', 10)


def camera(sc, w, h, cx, foot, S, k, elev):
    e = math.radians(elev); PPU = K.PPU * k
    v = V((0, math.cos(e), -math.sin(e))); right = V((1, 0, 0)); up = V((0, math.sin(e), math.cos(e)))
    C = right * ((w / 2 - cx) / PPU) + up * ((foot - h / 2) / PPU) - v * 30
    stage.camera(sc, tuple(C), tuple(C + v), ortho=w / PPU)


# ---------------------------------------------------------------- shared pieces
def M(name, base, cls, **kw): return K.mat(name, base, cls, **kw)


def skeleton(F, J, B, bone, bk=1.0, ribs=3, rib_r=0.042, spine_r=0.05, feet=True, pelvis=True):
    """bare bones of a figure posed in J"""
    T = K.frame(J['chest'], J['neck'] - J['pelvis'], (1, 0, 0))
    K.tube(F, 'spine', [J['pelvis'], J['belly'], J['chest'], J['neck']], [spine_r * bk] * 4, bone, subsurf=1)
    ca, cb = B.r['chest'] * 1.0, B.r['chest'] * 1.22
    for i in range(ribs):
        z = 0.06 * (B.torso / 0.5) - i * B.torso * (0.5 / max(ribs, 1)) * 0.62; kk = 1.0 - i * 0.08
        for s in (1, -1):
            pts = [T @ V((ca * kk * math.cos(math.radians(180 - t * 30)), s * cb * kk * math.sin(math.radians(180 - t * 30)),
                          z - 0.04 * t / 5)) for t in range(6)]
            K.tube(F, 'rib', pts, [rib_r * bk] * 6, bone, subsurf=1)
    K.box(F, 'sternum', T @ V((ca * 0.95, 0, -B.torso * 0.12)), (0.05, 0.08, B.torso * 0.34), bone, T, bevel=0.015)
    if pelvis:
        Pm = K.frame(J['pelvis'], J['neck'] - J['pelvis'], (1, 0, 0))
        K.ball(F, 'pelvis', J['pelvis'], (B.r['pelvis'] * 0.85, B.r['pelvis'] * 1.3, B.r['pelvis'] * 0.62), bone, Pm)
    for s in 'LR':
        K.ball(F, 'shoulder' + s, J['shoulder_' + s], 0.07 * bk, bone)
        K.bone_seg(F, 'humerus' + s, J['shoulder_' + s], J['elbow_' + s], 0.04 * bk, bone)
        K.bone_seg(F, 'radius' + s, J['elbow_' + s], J['wrist_' + s], 0.036 * bk, bone)
        K.ball(F, 'fist' + s, J['hand_' + s], 0.055 * bk, bone)
        K.bone_seg(F, 'femur' + s, J['hip_' + s], J['knee_' + s], 0.044 * bk, bone)
        K.ball(F, 'kneecap' + s, J['knee_' + s] + V((0.03, 0, 0)), 0.05 * bk, bone)
        K.bone_seg(F, 'tibia' + s, J['knee_' + s], J['ankle_' + s], 0.04 * bk, bone)
        if feet: U.bony_foot(F, J, s, B, bone)


def cape(F, top, r_top, r_bot, length, mat, arc=(math.radians(100), math.radians(260)), jag=(0.12, 6, 1), lean=0.0):
    """an open cloak hanging behind a figure: a partial cone from the shoulders down"""
    Mc = K.frame(top - V((0, 0, length)), (lean, 0, 1), (1, 0, 0))
    return K.lathe(F, 'cape', [(r_bot, 0.0), (r_top * 1.1, length * 0.7), (r_top, length)], mat, Mc, segs=14, arc=arc, jag=jag,
                   close_top=False)


def blade(F, hand, d, L, w, mat, guard=None, grip=None, plane=(1, 0, 0), tip=0.3, curve=0.0):
    """a flat blade from a grip at hand along d; plane: the blade's broad side faces across this direction"""
    d = V(d).normalized(); Mb = K.frame(hand, d, plane)
    pts = [(-w / 2, 0.06), (w / 2, 0.06)]
    for t in np.linspace(0.15, 1.0, 6):
        cx_ = curve * t * t
        pts.append((w / 2 * (1 - max(0, (t - (1 - tip)) / tip) * 0.98) + cx_, 0.06 + L * t))
    for t in np.linspace(1.0, 0.15, 6)[1:]:
        cx_ = curve * t * t
        pts.append((-w / 2 + cx_, 0.06 + L * t))
    K.slab(F, 'blade', pts, w * 0.22, mat, Mb @ Matrix.Rotation(math.radians(90), 4, 'X'))
    if guard is not None: K.box(F, 'guard', Mb @ V((0, 0, 0.05)), (w * 2.6, w * 0.6, w * 0.45), guard, Mb, bevel=0.01)
    if grip is not None: K.cyl(F, 'grip', hand - d * 0.08, hand + d * 0.05, w * 0.28, grip)


def horn(F, base, out, up_, L, r, mat, curl=0.5):
    pts = [base, base + out * L * 0.4 + up_ * L * 0.15, base + out * L * 0.7 + up_ * L * 0.55,
           base + out * L * (0.75 - curl * 0.2) + up_ * L * (0.95)]
    K.tube(F, 'horn', pts, [r, r * 0.75, r * 0.45, 0.01], mat, 2)


def chain(F, pts, mat, link=0.07, r=0.018):
    """a chain of alternating links along a polyline"""
    pts = [V(p) for p in pts]; k = 0
    for a, b in zip(pts, pts[1:]):
        n = max(1, int((b - a).length / (link * 0.8)))
        for i in range(n):
            c = a.lerp(b, (i + 0.5) / n); d = (b - a).normalized()
            Mf = K.frame(c, d, (1, 0, 0) if k % 2 else (0, 1, 0))
            K.lathe(F, 'link', [(link * 0.32, -r), (link * 0.32, r)], mat, Mf @ Matrix.Rotation(math.radians(90), 4, 'X'),
                    segs=8, close_top=False)
            k += 1


def hook(F, top, mat, size=0.3, r=0.03, turn=(1, 0, 0)):
    """a meat hook hanging from top: shank down, then a J curling toward turn"""
    t = V(turn).normalized(); top = V(top)
    pts = [top, top - V((0, 0, size * 0.6)), top - V((0, 0, size * 0.9)) + t * size * 0.12,
           top - V((0, 0, size * 0.95)) + t * size * 0.32, top - V((0, 0, size * 0.7)) + t * size * 0.42]
    K.tube(F, 'hook', pts, [r, r, r, r * 0.8, r * 0.3], mat, 1)


def scythe(F, hand, d, fwd, up_len, down_len, L, w, shaft_m, blade_m, droop=0.35):
    """a shaft through hand along d (up_len above, down_len below) with a crescent blade at the top pointing along fwd"""
    d = V(d).normalized(); f = V(fwd); f = (f - d * f.dot(d)).normalized(); hand = V(hand)
    top = hand + d * up_len
    K.cyl(F, 'shaft', hand - d * down_len, top + d * 0.04, w * 0.18, shaft_m)
    Mb = K.frame(top, f.cross(d), f)
    pts = [(L * t, -droop * L * t * t) for t in np.linspace(0, 1, 8)]
    pts += [(L * t * 0.98, -droop * L * t * t - w * (1 - t) ** 0.7) for t in np.linspace(1, 0, 8)[1:]]
    K.slab(F, 'scythe', pts, w * 0.12, blade_m, Mb)
    return top


CUR = dict(facing='right', yaw=40.0)


def camdir():
    """the direction toward the camera in the figure's own frame (to face halos and discs at the viewer)"""
    t = math.radians(-CUR['yaw'] if CUR['facing'] == 'right' else 180 + CUR['yaw'])
    return V((-math.sin(t), -math.cos(t), 0.0))


def flame(F, base, size, mat):
    K.ball(F, 'flame', V(base) + V((0, 0, size * 0.55)), (size * 0.45, size * 0.45, size), mat)


def lantern(F, top, size, metal, light):
    top = V(top)
    K.lathe(F, 'handle', [(size * 0.35, -0.012), (size * 0.35, 0.012)], metal, K.frame(top, (1, 0, 0)), segs=10, close_top=False)
    c = top - V((0, 0, size * 0.75))
    K.cyl(F, 'cap', c + V((0, 0, size * 0.42)), c + V((0, 0, size * 0.6)), size * 0.35, metal, r2=size * 0.12)
    K.box(F, 'glass', c, (size * 0.5, size * 0.5, size * 0.75), light)
    for dx, dy in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
        K.cyl(F, 'post', c + V((dx * size * 0.27, dy * size * 0.27, -size * 0.4)), c + V((dx * size * 0.27, dy * size * 0.27, size * 0.42)), size * 0.04, metal)
    K.cyl(F, 'base', c - V((0, 0, size * 0.48)), c - V((0, 0, size * 0.38)), size * 0.36, metal)
    return c


def fat(B, k=1.0, rk=1.0, **kw):
    b = B.scaled(k); b.r = {j: v * rk for j, v in b.r.items()}; b.__dict__.update(kw); return b


# ---------------------------------------------------------------- skeleton warrior
def warrior(F, d, B):
    eye = K.glow('jade_eye', '#46ffc4', 10.0)
    sock = M('socket', '#121218', 'eye', rough=0.9)
    if d == 'toybox':
        J = K.pose_figure(B, dict(lean=0, head_tilt=-4, arm_R=(35, 40, 75, 0), arm_L=(55, 26, 95, -6),
                                  leg_L=(16, 8, 2, 4), leg_R=(-12, 8, -2, 4)))
        bone = M('t_bone', '#fff3d6', 'bone', dark='#f0dfba', light='#fffaea', rough=0.6)
        skeleton(F, J, B, bone, bk=1.55, ribs=2, rib_r=0.05)
        H, hr = U.skull(F, J, B, bone, sock, eye)
        for k in range(4):
            K.box(F, 'tooth', H @ V((hr * 0.78, (k - 1.5) * hr * 0.17, -hr * 0.6)), (0.04, hr * 0.12, hr * 0.14), bone, H)
        steel = M('t_helm', '#8fa3c0', 'steel', dark='#7489a8', light='#aabcd6', metallic=0.3, rough=0.4)
        K.lathe(F, 'helm', [(hr * 1.05, 0.2 * hr), (hr * 1.0, 0.5 * hr), (hr * 0.75, 0.86 * hr), (0, 1.04 * hr)], steel,
                H @ Matrix.Translation(V((-0.05 * hr, 0, 0))), segs=20)
        horn_m = M('t_horn', '#fff0c8', 'bone', dark='#eedcae', light='#fffae6')
        for s in (1, -1):
            horn(F, H @ V((-0.05 * hr, s * hr * 0.85, hr * 0.55)), H.to_3x3() @ V((0, s, 0)), H.to_3x3() @ V((0, 0, 1)), hr * 0.85,
                 hr * 0.2, horn_m)
        red = M('t_shield', '#e04848', 'wood', dark='#c83a3a', light='#f06060', scale=2)
        yel = M('t_rim', '#ffcc4a', 'gold', dark='#f0b830', light='#ffe07a')
        U.round_shield(F, J['wrist_L'] + V((0.07, 0, 0)), V((1, -0.45, 0.05)), 0.24, red, yel, yel)
        wood = M('t_sword', '#c08a50', 'wood', dark='#a87440', light='#d49c60', scale=2)
        blade(F, J['hand_R'], (0.7, -0.2, 0.68), 0.38, 0.14, wood, guard=yel, grip=wood, tip=0.25)
    elif d == 'gothic':
        J = K.pose_figure(B, dict(lean=6, head_tilt=-12, arm_R=(32, 6, 62, -38), arm_L=(32, 6, 62, -38),
                                  leg_L=(6, 6, 2, 3), leg_R=(-6, 6, -2, 3)))
        bone = M('g_bone', '#b9ad92', 'bone', dark='#93866c', light='#cbbfa4', rough=0.8)
        skeleton(F, J, B, bone, bk=0.72, ribs=5, rib_r=0.03)
        H, hr = U.skull(F, J, B, bone, sock, K.glow('jade_pin', '#46ffc4', 14.0), scale=1.05)
        K.box(F, 'crack', H @ V((hr * 0.1, hr * 0.2, hr * 0.78)), (hr * 0.9, 0.02, 0.03), sock, H @ Matrix.Rotation(0.5, 4, 'Y'))
        cloth = M('g_cloak', '#3a2626', 'cloth', dark='#2a1a1c', light='#4a3030', scale=6)
        K.ball(F, 'hood', H @ V((-hr * 0.35, 0, hr * 0.25)), (hr * 1.05, hr * 1.1, hr * 1.05), cloth, H)
        cape(F, J['neck'] + V((-0.02, 0, 0.02)), 0.2, 0.42, J['neck'].z - 0.35, cloth, jag=(0.3, 7, 4), lean=-0.1)
        mail = M('g_mail', '#5a5a5e', 'iron', dark='#46464a', light='#6c6c72', scale=14, metallic=0.3, rough=0.5)
        K.lathe(F, 'mailskirt', [(B.r['pelvis'] * 1.9, -0.36), (B.r['pelvis'] * 1.4, 0.06)], mail,
                K.frame(J['pelvis'], (0, 0, 1)), segs=16, jag=(0.08, 8, 2), close_top=False)
        rust = M('g_rust', '#5e4a3c', 'iron', dark='#46362a', light='#6e5846', rough=0.7)
        sp = J['shoulder_L'] + V((0, 0, 0.05))
        K.ball(F, 'pauldron', sp, (0.13, 0.13, 0.09), rust)
        for k in range(3):
            t = math.radians(-40 + k * 40)
            K.cyl(F, 'spike', sp + V((0.06 * math.cos(t), 0.08, 0.05)), sp + V((0.1 * math.cos(t), 0.14, 0.26 - k * 0.04)), 0.025, rust, r2=0.003)
        hm = (J['hand_L'] + J['hand_R']) / 2
        steel = M('g_steel', '#70747c', 'steel', dark='#585c64', light='#8a8e96', metallic=0.4, rough=0.45)
        blade(F, hm + V((0.0, 0, 0.0)), (0.08, 0, -1), hm.z - 0.03, 0.12, steel, guard=rust, plane=(1, 0, 0), tip=0.15)
        K.cyl(F, 'grip', hm - V((0, 0, 0.02)), hm + V((0, 0, 0.18)), 0.025, rust)
        K.ball(F, 'pommel', hm + V((0, 0, 0.2)), 0.04, rust)
    elif d == 'snes':     # JRPG skeleton buccaneer: bandana, laughing jaw, scimitar raised, sash, gold earring
        J = K.pose_figure(B, dict(lean=6, head_tilt=4, arm_R=(150, 30, 175, 16), arm_L=(40, 30, 100, -8),
                                  leg_L=(24, 8, 6, 3), leg_R=(-18, 8, -6, 3)))
        bone = M('s_bone', '#eae2c8', 'bone', dark='#cfc4a6', light='#f6f0dc', rough=0.65)
        skeleton(F, J, B, bone, bk=1.15, ribs=3)
        H, hr = U.skull(F, J, B, bone, sock, eye, jaw_open=1.0)
        red = M('s_bandana', '#c8342e', 'cloth', dark='#a82a26', light='#e04a40')
        K.ball(F, 'bandana', H @ V((-0.12 * hr, 0, 0.28 * hr)), (hr * 1.04, hr * 0.97, hr * 0.8), red, H)
        kn = H @ V((-hr * 1.0, hr * 0.1, hr * 0.25))
        K.tube(F, 'knot', [kn, kn + V((-0.12, 0.02, -0.06)), kn + V((-0.2, 0.04, -0.2))], [0.05, 0.04, 0.02], red, 1)
        K.tube(F, 'knot', [kn, kn + V((-0.14, -0.04, 0.0)), kn + V((-0.26, -0.06, -0.08))], [0.05, 0.04, 0.02], red, 1)
        gold = M('s_gold', '#f0c040', 'gold', dark='#c89a28', light='#ffe07a')
        K.lathe(F, 'earring', [(0.05, -0.012), (0.05, 0.012)], gold, K.frame(H @ V((0, -hr * 0.95, -hr * 0.45)), (0, 1, 0)), segs=10,
                close_top=False)
        sash = M('s_sash', '#3a52a8', 'cloth', dark='#2c4090', light='#4a66c0')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'sash', [(B.r['pelvis'] * 1.5, -0.06), (B.r['pelvis'] * 1.5, 0.08)], sash, K.frame(J['pelvis'] + up * 0.05, up),
                segs=16, close_top=False)
        K.tube(F, 'sashtail', [J['pelvis'] + V((0.05, -0.18, 0.05)), J['pelvis'] + V((0.1, -0.22, -0.15)), J['pelvis'] + V((0.08, -0.22, -0.3))],
               [0.05, 0.045, 0.03], sash, 1)
        K.lathe(F, 'pants', [(B.r['pelvis'] * 1.55, -0.28), (B.r['pelvis'] * 1.45, 0.0)], M('s_pants', '#5a4630', 'cloth', scale=4),
                K.frame(J['pelvis'], up), segs=14, jag=(0.06, 6, 3), close_top=False)
        steel = M('s_blade', '#d0d4dc', 'steel', dark='#a6aab4', light='#e6e9ee', metallic=0.4, rough=0.35)
        blade(F, J['hand_R'], (-0.2, -0.05, 0.98), 0.55, 0.13, steel, guard=gold, grip=M('s_grip', '#4a3020', 'leather'), curve=-0.12, tip=0.35)
    elif d == '8bit':     # iconic NES skeleton: striped ribs on a dark core, box feet, sword straight up, kite shield
        J = K.pose_figure(B, dict(lean=0, head_tilt=0, arm_R=(150, 34, 170, 10), arm_L=(55, 30, 90, -6),
                                  leg_L=(14, 10, 0, 4), leg_R=(-14, 10, 0, 4)))
        bone = M('e_bone', '#f2ead2', 'bone', dark='#ddd2b2', light='#fbf6e8')
        dark = M('e_core', '#202028', 'eye', rough=0.9)
        T = K.frame(J['chest'], J['neck'] - J['pelvis'], (1, 0, 0))
        K.box(F, 'core', T @ V((0.0, 0, -0.08)), (0.3, 0.34, 0.44), dark, T)
        for i in range(2):
            K.box(F, 'rib', T @ V((0.04, 0, 0.1 - i * 0.24)), (0.3, 0.44, 0.09), bone, T)
        K.box(F, 'pelvis', J['pelvis'], (0.22, 0.34, 0.12), bone)
        K.box(F, 'spine', T @ V((-0.06, 0, -0.3)), (0.08, 0.08, 0.3), bone, T)
        for s_ in 'LR':
            K.ball(F, 'shoulder', J['shoulder_' + s_], 0.1, bone)
            K.bone_seg(F, 'arm', J['shoulder_' + s_], J['elbow_' + s_], 0.055, bone)
            K.bone_seg(F, 'arm', J['elbow_' + s_], J['wrist_' + s_], 0.055, bone)
            K.ball(F, 'fist', J['hand_' + s_], 0.085, bone)
            K.bone_seg(F, 'leg', J['hip_' + s_], J['knee_' + s_], 0.06, bone)
            K.bone_seg(F, 'leg', J['knee_' + s_], J['ankle_' + s_], 0.06, bone)
            a_ = J['ankle_' + s_]; K.box(F, 'foot', V((a_.x + 0.07, a_.y, 0.06)), (0.28, 0.14, 0.12), bone)
        H, hr = U.skull(F, J, B, bone, M('e_sock', '#202028', 'eye', rough=0.9), eye)
        steel = M('e_blade', '#aab4c8', 'steel', dark='#8e98ae', light='#c4cce0')
        blade(F, J['hand_R'], (0.2, 0, 1), 0.62, 0.17, steel, guard=M('e_guard', '#b07a2a', 'gold'), tip=0.2)
        red = M('e_shield', '#b8322c', 'wood', dark='#a02a26', light='#c84038')
        Ms = K.frame(J['wrist_L'] + V((0.12, 0, 0.02)), (1, -0.35, 0), (0, 0, 1))
        K.slab(F, 'kite', [(0.24, -0.2), (0.24, 0.2), (-0.05, 0.19), (-0.32, 0.0), (-0.05, -0.19)], 0.06, red, Ms)
        K.box(F, 'cross', Ms @ V((0.0, 0.0, 0.035)), (0.4, 0.07, 0.02), bone, Ms)
    elif d == 'hd2d':
        J = K.pose_figure(B, dict(lean=5, head_tilt=-6, arm_R=(40, 18, 80, 6), arm_L=(50, 28, 90, -10),
                                  leg_L=(20, 5, 3, 3), leg_R=(-16, 5, -4, 3)))
        bone = M('h_bone', '#d8ceb4', 'bone', dark='#b8ad92', light='#e8e0ca', rough=0.75)
        skeleton(F, J, B, bone, bk=0.9, ribs=4, rib_r=0.034)
        H, hr = U.skull(F, J, B, bone, sock, eye)
        iron = M('h_lorica', '#6f6660', 'iron', dark='#554c46', light='#857c74', metallic=0.3, rough=0.55, scale=8)
        bronze = M('h_bronze', '#a0743c', 'gold', dark='#80582c', light='#b8884c', metallic=0.4, rough=0.45)
        up = (J['neck'] - J['pelvis']).normalized()
        for k in range(4):
            c = J['belly'].lerp(J['chest'], k / 3.0) + up * 0.02
            rr = B.r['chest'] * (1.25 + 0.05 * k)
            K.lathe(F, 'band', [(rr, -0.045), (rr * 1.03, 0.045)], iron, K.frame(c, up), segs=18, close_top=False)
        for s in 'LR':
            sp = J['shoulder_' + s]
            K.lathe(F, 'shoulderplate', [(0.13, -0.08), (0.11, 0.02), (0.06, 0.07)], iron, K.frame(sp + V((0, 0, 0.02)), (0, 0, 1)), segs=14)
        helm = K.lathe(F, 'galea', [(hr * 1.08, 0.05 * hr), (hr * 1.05, 0.45 * hr), (hr * 0.8, 0.85 * hr), (0, 1.06 * hr)], iron,
                       H @ Matrix.Translation(V((-0.08 * hr, 0, 0))), segs=20)
        for s in (1, -1):
            K.slab(F, 'cheek', [(-0.05, 0), (0.06, 0), (0.05, -0.16), (-0.03, -0.14)], 0.02, bronze,
                   K.frame(H @ V((hr * 0.35, s * hr * 1.0, -0.0)), H.to_3x3() @ V((0, s, 0)), H.to_3x3() @ V((1, 0, 0))))
        red = M('h_red', '#8a2a26', 'cloth', dark='#6a1e1e', light='#9e3630')
        crest = [(-hr * 0.95 + 1.9 * hr * t, hr * (1.0 + 0.5 * math.sin(math.pi * t))) for t in np.linspace(0, 1, 9)] + \
                [(-hr * 0.85 + 1.7 * hr * t, hr * 0.98) for t in np.linspace(1, 0, 5)]
        K.slab(F, 'crest', crest, 0.05, red, H @ Matrix.Rotation(math.radians(90), 4, 'Z') @ Matrix.Rotation(math.radians(90), 4, 'X'))
        Ms = K.frame(J['wrist_L'] + V((0.1, 0.04, 0.02)), V((1, -0.4, 0.0)), (0, 0, 1))
        sw, shh = 0.26, 0.48
        K.slab(F, 'scutum', [(-shh, -sw), (shh, -sw), (shh, sw), (-shh, sw)], 0.04, red, Ms, bevel=0.01)
        K.slab(F, 'scutum_rim', [(-shh * 1.04, -sw * 1.06), (shh * 1.04, -sw * 1.06), (shh * 1.04, sw * 1.06), (-shh * 1.04, sw * 1.06)],
               0.03, bronze, Ms @ Matrix.Translation(V((0, 0, -0.012))))
        K.ball(F, 'boss', Ms @ V((0, 0, 0.03)), (0.08, 0.08, 0.05), bronze, Ms)
        steel = M('h_blade', '#a8acb4', 'steel', dark='#868a94', light='#c2c6cc', metallic=0.4, rough=0.4)
        blade(F, J['hand_R'], (0.85, -0.05, 0.5), 0.42, 0.1, steel, guard=bronze, grip=M('h_grip', '#4a3424', 'leather'))
        cape(F, J['neck'] + V((-0.04, 0, 0)), 0.18, 0.32, 0.75, red, jag=(0.16, 6, 9), lean=-0.15)
    elif d == 'ink':      # a skeleton ronin: straw hat, bone face, tattered hakama, glowing blade
        J = K.pose_figure(B, dict(lean=16, head_tilt=-8, arm_R=(70, 16, 90, 6), arm_L=(-10, 24, 20, 10),
                                  leg_L=(40, 6, 10, 3), leg_R=(-30, 6, -30, 3), crouch=0.06))
        ink = M('i_ink', '#262c3a', 'cloth', dark='#1e2430', light='#2e3646')
        bone = M('i_mask', '#e8e2d2', 'bone', dark='#d6cfbd', light='#f4efe2')
        K.body(F, J, B, dict(torso=ink, upper=ink, fore=ink, hand=bone, thigh=ink, shin=ink),
               torso_r=[(0.12, 0.1), 0.1, (0.15, 0.12), 0.05])
        for s_ in 'LR':
            a, t = J['ankle_' + s_], J['toe_' + s_]
            K.tube(F, 'foot', [a, V((t.x, t.y, 0.03))], [0.045, 0.025], ink, 1)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'hakama', [(0.34, -0.62), (0.26, -0.36), (0.17, -0.05), (0.14, 0.12)], ink,
                K.frame(J['pelvis'], up, (1, 0, 0)), segs=16, jag=(0.12, 7, 5), close_top=False)
        K.lathe(F, 'haori', [(0.2, -0.12), (0.19, 0.2), (0.12, 0.34)], ink, K.frame(J['belly'], up, (1, 0, 0)), segs=14,
                close_top=False)
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        U.skull(F, J, B, bone, M('i_sock', '#121218', 'eye', rough=0.9), eye, scale=0.92)
        straw = M('i_hat', '#2a3040', 'cloth', dark='#222838', light='#343c50')
        K.lathe(F, 'kasa', [(hr * 2.3, -0.02), (hr * 1.2, hr * 0.42), (0.02, hr * 0.78)], straw,
                H @ Matrix.Translation(V((0, 0, hr * 0.45))) @ Matrix.Rotation(math.radians(-8), 4, 'Y'), segs=24, close_top=True)
        sc = J['neck'] + V((-0.05, 0, -0.02))
        K.tube(F, 'scarf', [sc, sc + V((-0.3, 0.02, 0.1)), sc + V((-0.62, 0.06, 0.02)), sc + V((-0.95, 0.04, 0.16))],
               [0.08, 0.07, 0.05, 0.015], ink, 2)
        glow = K.glow('i_blade', '#7affd8', 6.0)
        blade(F, J['hand_R'], (0.9, -0.05, -0.2), 0.8, 0.07, glow, curve=0.08, tip=0.3)
        K.cyl(F, 'tsuka', J['hand_R'] - V((0.9, -0.05, -0.2)).normalized() * 0.14, J['hand_R'] + V((0.9, -0.05, -0.2)).normalized() * 0.05,
              0.03, ink)
    return J


# ---------------------------------------------------------------- corpse hulk
def hulk(F, d, B):
    eye = K.glow('jade_eye', '#46ffc4', 10.0)
    seam = K.glow('jade_seam', '#3cffbe', 5.0)
    sock = M('socket', '#121218', 'eye', rough=0.9)
    if d == 'toybox':     # a stitched-up teddy ogre: one button eye, zigzag mouth, patchwork, a toy mallet
        lav = M('t_plush', '#a796c4', 'skin', dark='#9888b6', light='#b4a4d0', scale=10)
        mint = M('t_patch', '#8ed8b4', 'cloth', dark='#7ecaa6', light='#9ee4c0', scale=10)
        pink = M('t_pink', '#f08aa8', 'cloth', dark='#e07898', light='#f8a0ba', scale=10)
        thread = M('t_thread', '#3a2e4a', 'leather')
        tc = V((0, 0, 0.98))
        K.ball(F, 'torso', tc, (0.6, 0.7, 0.68), lav)
        pc = tc + V((0.46, -0.18, -0.12))
        K.ball(F, 'patch', pc, (0.18, 0.3, 0.3), mint, K.frame(pc, (1, -0.4, 0)))
        stitch_ring = U.stitch_ring
        stitch_ring(F, pc + V((0.08, -0.03, 0)), V((1, -0.4, 0)), 0.27, thread, None, count=10, w=0.04)
        K.ball(F, 'patch2', tc + V((0.0, 0.5, 0.3)), (0.28, 0.2, 0.26), pink)
        hc = V((0.14, 0, 1.78)); hr = 0.4; H = K.frame(hc, (0.05, 0, 1))
        K.ball(F, 'head', hc, (hr * 0.95, hr * 1.02, hr * 0.92), lav, H)
        for s_ in (1, -1):
            K.ball(F, 'ear', H @ V((-hr * 0.1, s_ * hr * 0.78, hr * 0.72)), (0.1, 0.13, 0.14), lav)
            K.ball(F, 'ear_in', H @ V((-hr * 0.02, s_ * hr * 0.78, hr * 0.72)), (0.06, 0.08, 0.09), pink)
        be = H @ V((hr * 0.9, -hr * 0.36, hr * 0.1))
        K.cyl(F, 'button', be - V((0.02, -0.01, 0)), be + V((0.05, -0.02, 0)), 0.11, pink)
        for k in (-1, 1): K.ball(F, 'hole', be + V((0.06, -0.02, k * 0.035)), 0.022, thread)
        K.ball(F, 'eye', H @ V((hr * 0.88, hr * 0.38, hr * 0.12)), (0.05, 0.08, 0.1), eye, H)
        zz = [H @ V((hr * 0.93, (-0.42 + 0.12 * i) * hr * 1.0, hr * (-0.36 + (0.08 if i % 2 else -0.06)))) for i in range(8)]
        K.tube(F, 'mouth', zz, [0.022] * 8, thread, 1)
        K.ball(F, 'snout', H @ V((hr * 0.78, 0, -hr * 0.2)), (hr * 0.32, hr * 0.5, hr * 0.32), lav, H)
        for s_, side in ((-1, 'R'), (1, 'L')):
            sh = V((0.05, s_ * 0.62, 1.32))
            hd = V((0.5, s_ * 0.72, 0.78)) if side == 'R' else V((0.42, s_ * 0.72, 1.62))
            K.tube(F, 'arm' + side, [sh, sh.lerp(hd, 0.5) + V((0, s_ * 0.06, 0)), hd], [0.2, 0.18, 0.16], lav, 2)
            K.ball(F, 'paw' + side, hd + (hd - sh).normalized() * 0.1, 0.19, lav)
            K.tube(F, 'leg' + side, [V((0.0, s_ * 0.32, 0.5)), V((0.04, s_ * 0.36, 0.16))], [0.2, 0.18], lav, 2)
            K.ball(F, 'foot' + side, V((0.12, s_ * 0.36, 0.1)), (0.26, 0.19, 0.11), lav)
            K.ball(F, 'sole' + side, V((0.3, s_ * 0.36, 0.1)), (0.06, 0.12, 0.08), pink)
        U.stitch_ring(F, V((0.05, 0.62 + 0.13, 1.28)), V((0.0, 1, -0.4)), 0.2, thread, seam, count=8, w=0.035)
        wood = M('t_mallet', '#e0a868', 'wood', dark='#d09858', light='#ecb878', scale=2)
        hd = V((0.5, -0.72, 0.78)); dd = V((0.35, -0.15, 0.92)).normalized()
        K.cyl(F, 'handle', hd - dd * 0.15, hd + dd * 0.75, 0.05, wood)
        top = hd + dd * 0.82
        K.cyl(F, 'malletL', top - V((0.3, 0, 0)), top + V((0.3, 0, 0)), 0.2, wood)
        for e_ in (-0.31, 0.31): K.cyl(F, 'band', top + V((e_ - 0.03, 0, 0)), top + V((e_ + 0.03, 0, 0)), 0.215, pink)
        J = dict(pelvis=V((0, 0, 0.6)))
    elif d == 'gothic':   # a towering abomination: sack hood, a second pair of arms with hooks, bloody apron, chains
        Bh = K.Body(head_r=0.2, head_sq=(1, 1, 1.1), torso=0.95, neck=0.06, shoulder_w=1.0, hip_w=0.42, upper=0.6, fore=0.62,
                    hand=0.16, thigh=0.56, shin=0.56, foot=0.32, ankle_h=0.08,
                    r=dict(pelvis=0.3, belly=0.34, chest=0.42, neck=0.13, shoulder=0.17, elbow=0.12, wrist=0.1,
                           hip=0.17, knee=0.12, ankle=0.1))
        J = K.pose_figure(Bh, dict(lean=34, head_tilt=-20, arm_R=(18, 16, 14, 6), arm_L=(24, 18, 22, 4),
                                   leg_L=(18, 7, 0, 3), leg_R=(-6, 7, -6, 3)))
        flesh = M('g_flesh', '#867e70', 'flesh', dark='#6a6256', light='#968e7e', scale=7)
        grey = M('g_flesh2', '#6c7068', 'flesh', dark='#575b54', light='#7a7e76', scale=7)
        K.body(F, J, Bh, dict(torso=flesh, upper=flesh, fore=grey, hand=grey, thigh=grey, shin=flesh),
               torso_r=[0.36, 0.46, 0.52, 0.16], arm_r=[0.21, 0.15, 0.13], leg_r=[0.2, 0.15, 0.12])
        K.ball(F, 'hump', J['chest'] + V((-0.22, 0, 0.18)), (0.46, 0.52, 0.4), flesh)
        sack = M('g_sack', '#6e5c42', 'cloth', dark='#5a4a34', light='#7e6a4e', scale=12)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = 0.27
        K.ball(F, 'sack', J['head'], (hr, hr * 0.92, hr * 1.12), sack, H)
        K.lathe(F, 'sacktie', [(0.17, -0.03), (0.17, 0.03)], M('g_rope', '#4a3c2a', 'leather'), K.frame(H @ V((0, 0, -hr * 0.9)), J['head_up']),
                segs=12, close_top=False)
        for s_ in (1, -1):
            K.ball(F, 'hole', H @ V((hr * 0.9, s_ * hr * 0.32, hr * 0.15)), (0.03, 0.06, 0.06), sock, H)
            K.ball(F, 'eye', H @ V((hr * 0.94, s_ * hr * 0.32, hr * 0.15)), 0.035, eye)
        iron = M('g_iron', '#5a5450', 'iron', dark='#463c36', light='#6c645e', metallic=0.3, rough=0.6)
        blood = M('g_apron', '#4a2e28', 'leather', dark='#3e1414', light='#5a4034', scale=3)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'apron', [(0.5, -0.9), (0.48, -0.4), (0.5, 0.15), (0.5, 0.45)], blood,
                K.frame(J['pelvis'] + V((0.22, 0, 0)), (0, 0, 1), (1, 0, 0)),
                segs=12, arc=(math.radians(-75), math.radians(75)), jag=(0.12, 5, 3), close_top=False)
        iron = M('g_iron', '#5a5450', 'iron', dark='#463c36', light='#6c645e', metallic=0.3, rough=0.6)
        for k, (yy, tilt) in enumerate(((-0.3, -0.5), (0.0, 0.0), (0.3, 0.5))):   # hooks driven through the hump, chains sagging
            base = J['chest'] + V((-0.42, yy, 0.42))
            tip = base + V((-0.1, tilt * 0.4, 0.55))
            K.tube(F, 'spike', [base, base.lerp(tip, 0.6), tip, tip + V((0.16, 0, -0.02))], [0.045, 0.04, 0.03, 0.008], iron, 1)
        chain(F, [J['chest'] + V((-0.5, -0.3, 0.7)), J['chest'] + V((-0.62, -0.1, 0.45)), J['chest'] + V((-0.5, 0.25, 0.7))], iron)
        K.lathe(F, 'chainring', [(0.47, -0.03), (0.47, 0.03)], iron, K.frame(J['belly'] + up * 0.05, up), segs=20, close_top=False)
        chain(F, [J['pelvis'] + V((0.3, -0.3, 0.1)), J['pelvis'] + V((0.35, -0.34, -0.4)), J['pelvis'] + V((0.2, -0.32, -0.75))], iron)
        hr_ = J['hand_R']
        chain(F, [hr_, hr_ + V((0.2, -0.02, -0.4)), V((hr_.x + 0.55, hr_.y, 0.05))], iron)
        K.ball(F, 'ball', V((hr_.x + 0.62, hr_.y, 0.16)), 0.16, iron)
        for s_ in 'LR':
            for k in range(3):
                h0 = J['hand_' + s_]; K.cyl(F, 'claw', h0, h0 + V((0.1 + 0.04 * k, (k - 1) * 0.05, -0.14)), 0.025, M('g_nail', '#3a3430', 'bone'), r2=0.004)
            U.stitch_ring(F, J['shoulder_' + s_].lerp(J['elbow_' + s_], 0.3), (J['elbow_' + s_] - J['shoulder_' + s_]).normalized(),
                          0.15, M('g_thread', '#221a1a', 'leather'), seam, count=8, w=0.03)
            a = J['ankle_' + s_]; K.ball(F, 'foot', V((a.x + 0.12, a.y, 0.08)), (0.22, 0.13, 0.08), grey)
    elif d == 'snes':     # the classic flat-headed brute: bolts in the neck, scars, shackles, a tree-trunk club
        Bs = K.Body(head_r=0.27, head_sq=(1, 1, 1), torso=0.78, neck=0.05, shoulder_w=1.02, hip_w=0.44, upper=0.42, fore=0.42,
                    hand=0.16, thigh=0.4, shin=0.4, foot=0.32, ankle_h=0.08,
                    r=dict(pelvis=0.3, belly=0.32, chest=0.4, neck=0.15, shoulder=0.17, elbow=0.14, wrist=0.13,
                           hip=0.17, knee=0.14, ankle=0.12))
        J = K.pose_figure(Bs, dict(lean=10, head_tilt=-6, arm_R=(-30, 40, 120, -40), arm_L=(30, 20, 60, 0),
                                   leg_L=(18, 8, 2, 3), leg_R=(-12, 8, -4, 3)))
        green = M('s_green', '#8cb86e', 'skin', dark='#78a45c', light='#9ec880', scale=6)
        coat = M('s_coat', '#4c3c6a', 'cloth', dark='#3c2e58', light='#5c4c7c', scale=5)
        pants = M('s_pants', '#3a3a44', 'cloth', scale=5)
        K.body(F, J, Bs, dict(torso=coat, upper=coat, fore=green, hand=green, thigh=pants, shin=pants),
               torso_r=[0.32, 0.36, 0.44, 0.16], arm_r=[0.19, 0.15, 0.13], leg_r=[0.18, 0.15, 0.13])
        up = (J['neck'] - J['pelvis']).normalized()
        K.box(F, 'chestskin', J['chest'] + V((0.3, 0, 0.0)), (0.1, 0.34, 0.42), green, K.frame(J['chest'], up), bevel=0.04)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = Bs.head_r
        K.box(F, 'head', J['head'], (hr * 1.7, hr * 1.7, hr * 2.0), green, H, bevel=0.06)
        hair = M('s_hair', '#1e1e26', 'hair', scale=8)
        K.box(F, 'hair', H @ V((-0.02, 0, hr * 0.92)), (hr * 1.84, hr * 1.84, hr * 0.32), hair, H, bevel=0.02)
        K.lathe(F, 'fringe', [(hr * 1.12, -0.12), (hr * 1.12, 0.0)], hair, H @ Matrix.Translation(V((0.02, 0, hr * 0.8))), segs=4,
                jag=(0.12, 4, 2), close_top=False)
        K.box(F, 'brow', H @ V((hr * 0.86, 0, hr * 0.3)), (hr * 0.26, hr * 1.6, hr * 0.2), green, H, bevel=0.02)
        for s_ in (1, -1):
            K.ball(F, 'eye', H @ V((hr * 0.86, s_ * hr * 0.38, hr * 0.08)), (0.03, 0.05, 0.04), eye, H)
            iron = M('s_bolt', '#a4a8b0', 'steel', dark='#868a94', light='#c0c4cc', metallic=0.3)
            K.cyl(F, 'bolt', J['neck'] + V((0, s_ * 0.12, 0.02)), J['neck'] + V((0, s_ * 0.3, 0.02)), 0.045, iron)
        thread = M('s_thread', '#1e1e24', 'leather')
        K.box(F, 'scar', H @ V((hr * 0.86, 0, hr * 0.56)), (0.03, hr * 1.2, 0.025), thread, H)
        for k in range(5): K.box(F, 'stitch', H @ V((hr * 0.87, (k - 2) * hr * 0.25, hr * 0.56)), (0.03, 0.02, 0.1), thread, H)
        K.box(F, 'mouth', H @ V((hr * 0.86, 0, -hr * 0.45)), (0.03, hr * 0.8, 0.03), thread, H)
        iron = M('s_iron', '#6a6e78', 'iron', metallic=0.3, rough=0.5)
        for s_ in 'LR':
            w = J['wrist_' + s_]; K.lathe(F, 'shackle', [(0.16, -0.06), (0.16, 0.06)], iron, K.frame(w, J['fore_dir_' + s_]), segs=12)
        chain(F, [J['wrist_L'], J['wrist_L'] + V((0.05, 0.05, -0.3)), J['wrist_L'] + V((-0.05, 0.05, -0.55))], iron, link=0.09, r=0.022)
        a = J['ankle_R']; K.lathe(F, 'shackle', [(0.15, -0.05), (0.15, 0.05)], iron, K.frame(a + V((0, 0, 0.05)), (0, 0, 1)), segs=12)
        K.boots(F, J, Bs, M('s_boot', '#3a2c20', 'leather'), h=0.16, w=0.26)
        wood = M('s_club', '#7a5a38', 'wood', dark='#62462a', light='#8e6c46', scale=5)
        hrr = J['hand_R']; dd = V((-0.45, 0.1, 0.89)).normalized()
        K.cyl(F, 'club', hrr - dd * 0.12, hrr + dd * 1.05, 0.08, wood, r2=0.2)
        for k in range(3):
            p = hrr + dd * (0.6 + 0.16 * k); K.cyl(F, 'knot', p, p + V((0.1, -0.12, 0.04 * k)), 0.05, wood, r2=0.01)
    elif d == '8bit':     # block brute: big box torso, tiny head, huge fists
        green = M('e_green', '#7cae5c', 'skin', dark='#6a9a4e', light='#8ec06c')
        pants = M('e_pants', '#7a4e2c', 'cloth')
        dark = M('e_dark', '#26222a', 'eye')
        K.box(F, 'torso', V((0, 0, 1.25)), (0.75, 1.05, 0.95), green, bevel=0.06)
        K.box(F, 'belt', V((0.0, 0, 0.8)), (0.78, 1.0, 0.16), dark)
        K.box(F, 'scar', V((0.38, -0.1, 1.3)), (0.02, 0.5, 0.08), dark, K.frame(V((0, 0, 0)), (1, 0, 0), (0, 0, 1)) @ Matrix.Rotation(0.6, 4, 'Z'))
        K.box(F, 'head', V((0.24, 0, 1.92)), (0.42, 0.46, 0.4), green, bevel=0.04)
        K.box(F, 'brow', V((0.45, 0, 2.02)), (0.06, 0.48, 0.1), dark)
        K.box(F, 'eye', V((0.46, -0.1, 1.94)), (0.04, 0.1, 0.08), eye)
        K.box(F, 'eye', V((0.46, 0.12, 1.94)), (0.04, 0.1, 0.08), eye)
        for s_ in (1, -1):
            K.box(F, 'arm', V((0.12, s_ * 0.68, 1.3)), (0.3, 0.3, 0.6), green, bevel=0.04)
            K.box(F, 'fist', V((0.3, s_ * 0.74, 0.76)), (0.5, 0.46, 0.5), green, bevel=0.06)
            K.box(F, 'leg', V((0.0, s_ * 0.3, 0.42)), (0.36, 0.34, 0.6), pants, bevel=0.03)
            K.box(F, 'foot', V((0.1, s_ * 0.3, 0.08)), (0.56, 0.38, 0.16), dark, bevel=0.02)
        K.box(F, 'bolt', V((0.2, -0.3, 1.78)), (0.12, 0.12, 0.08), M('e_bolt', '#a8b0bc', 'steel'))
        J = dict(pelvis=V((0, 0, 0.8)))
    elif d == 'hd2d':     # a bloated butcher: rubber apron, cleaver and meat hook, glowing seams, a jaw strapped shut
        Bh = K.Body(head_r=0.2, head_sq=(1, 0.95, 1.08), torso=0.86, neck=0.08, shoulder_w=0.86, hip_w=0.42, upper=0.48, fore=0.46,
                    hand=0.13, thigh=0.52, shin=0.5, foot=0.3, ankle_h=0.06,
                    r=dict(pelvis=0.3, belly=0.38, chest=0.36, neck=0.13, shoulder=0.15, elbow=0.12, wrist=0.1,
                           hip=0.17, knee=0.13, ankle=0.1))
        J = K.pose_figure(Bh, dict(lean=12, head_tilt=-4, arm_R=(30, 22, 80, 8), arm_L=(16, 26, 24, 6),
                                   leg_L=(16, 7, 2, 3), leg_R=(-12, 7, -4, 3)))
        skin_ = M('h_skin', '#a89a88', 'flesh', dark='#8c7c6c', light='#b8ac9a', scale=9)
        blue = M('h_skin2', '#7e8890', 'flesh', dark='#68707a', light='#8e98a0', scale=9)
        K.body(F, J, Bh, dict(torso=skin_, upper=skin_, fore=blue, hand=blue, thigh=skin_, shin=skin_),
               torso_r=[0.32, 0.44, 0.38, 0.14], arm_r=[0.21, 0.17, 0.13], leg_r=[0.19, 0.15, 0.12])
        K.ball(F, 'gut', J['belly'] + V((0.18, 0, -0.04)), (0.44, 0.48, 0.46), skin_)
        K.ball(F, 'chestmass', J['chest'] + V((0.02, 0, 0.0)), (0.36, 0.48, 0.34), skin_)
        up = (J['neck'] - J['pelvis']).normalized()
        apron = M('h_apron', '#5a4436', 'leather', dark='#5a1c18', light='#6a5444', scale=3, rough=0.35)
        K.lathe(F, 'apron', [(0.5, -0.72), (0.5, -0.3), (0.56, 0.0), (0.4, 0.5)], apron, K.frame(J['pelvis'] + V((0.12, 0, 0)), (0, 0, 1), (1, 0, 0)),
                segs=12, arc=(math.radians(-50), math.radians(50)), jag=(0.05, 4, 2), close_top=False)
        leather = M('h_strap', '#3c2c20', 'leather')
        K.lathe(F, 'strap', [(0.47, -0.03), (0.47, 0.03)], leather, K.frame(J['belly'] + up * 0.1, up), segs=18, close_top=False)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = Bh.head_r
        K.ball(F, 'head', J['head'], (hr, hr * 0.95, hr * 1.08), skin_, H)
        K.ball(F, 'jaw', H @ V((hr * 0.4, 0, -hr * 0.62)), (hr * 0.6, hr * 0.85, hr * 0.42), skin_, H)
        K.lathe(F, 'jawstrap', [(hr * 1.0, -0.025), (hr * 1.0, 0.025)], leather, H @ Matrix.Translation(V((0.0, 0, -hr * 0.3))) @
                Matrix.Rotation(math.radians(70), 4, 'Y'), segs=16, close_top=False)
        K.ball(F, 'eye', H @ V((hr * 0.9, -hr * 0.36, hr * 0.12)), hr * 0.15, eye, H)
        thread = M('h_thread', '#201a1a', 'leather')
        K.box(F, 'shut', H @ V((hr * 0.92, hr * 0.36, hr * 0.12)), (0.02, hr * 0.4, 0.02), thread, H)
        for s_ in 'LR':
            U.stitch_ring(F, J['shoulder_' + s_].lerp(J['elbow_' + s_], 0.25), (J['elbow_' + s_] - J['shoulder_' + s_]).normalized(),
                          0.15, thread, seam, count=8, w=0.028)
        U.stitch_ring(F, J['neck'] + up * 0.03, up, 0.16, thread, seam, count=10, w=0.028)
        K.tube(F, 'seam', [J['chest'] + V((0.33, -0.02, 0.12)), J['belly'] + V((0.55, -0.05, 0.0)), J['pelvis'] + V((0.46, -0.06, 0.12))],
               [0.018] * 3, seam, 1)
        K.boots(F, J, Bh, M('h_boot', '#2e241c', 'leather'), h=0.18, w=0.24)
        steel = M('h_cleaver', '#9ea2a8', 'steel', dark='#7a7e86', light='#babec4', metallic=0.4, rough=0.45)
        hrr = J['hand_R']; dd = V((0.55, -0.1, 0.83)).normalized()
        K.cyl(F, 'handle', hrr - dd * 0.1, hrr + dd * 0.16, 0.04, M('h_wood', '#4a3424', 'wood'))
        Mc = K.frame(hrr + dd * 0.16, dd, (1, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, 'X')
        K.slab(F, 'cleaver', [(-0.06, 0.0), (0.36, 0.0), (0.42, 0.46), (-0.04, 0.5)], 0.03, steel, Mc)
        iron = M('h_iron', '#5e5852', 'iron', metallic=0.3, rough=0.6)
        hl = J['hand_L']
        chain(F, [hl, hl + V((0.05, 0, -0.35))], iron)
        hook(F, hl + V((0.05, 0, -0.38)), iron, size=0.3, r=0.03, turn=(1, 0, 0))
    elif d == 'ink':      # a hunched ink mass, one great eye in a bone mask, glowing sutures, dragging an anchor
        ink = M('i_ink', '#262c3a', 'cloth', dark='#1e2430', light='#2e3646')
        bone = M('i_mask', '#e8e2d2', 'bone', dark='#d6cfbd', light='#f4efe2')
        tc = V((0.0, 0, 1.2)); T = K.frame(tc, (0.6, 0, 1))
        K.ball(F, 'mass', tc, (0.62, 0.7, 0.85), ink, T)
        K.ball(F, 'hump', tc + V((-0.3, 0, 0.45)), (0.5, 0.55, 0.45), ink)
        hc = tc + V((0.62, 0, 0.42)); H = K.frame(hc, (0.3, 0, 1)); hr = 0.26
        K.ball(F, 'mask', hc, (hr * 0.7, hr * 1.0, hr * 1.15), bone, H)
        K.ball(F, 'eyehole', H @ V((hr * 0.5, 0, hr * 0.15)), (0.08, 0.15, 0.15), sock, H)
        K.ball(F, 'eye', H @ V((hr * 0.62, 0, hr * 0.15)), (0.05, 0.11, 0.11), eye, H)
        for k in range(3):
            a = T @ V((0.5, -0.45 + k * 0.4, 0.4 - k * 0.15)); b = T @ V((0.58, -0.3 + k * 0.4, -0.35 - k * 0.1))
            K.tube(F, 'suture', [a, a.lerp(b, 0.5) + V((0.08, 0, 0)), b], [0.022] * 3, seam, 1)
            for t in (0.25, 0.5, 0.75):
                c = a.lerp(b, t) + V((0.06, 0, 0)); K.box(F, 'stitch', c, (0.04, 0.16, 0.03), ink)
        for s_, side in ((-1, 'R'), (1, 'L')):
            sh = tc + V((0.2, s_ * 0.62, 0.45)); el = sh + V((0.25, s_ * 0.2, -0.6)); wr = el + V((0.2, 0.0, -0.55))
            K.tube(F, 'arm', [sh, el, wr], [0.2, 0.15, 0.12], ink, 2)
            for k in range(3): K.cyl(F, 'claw', wr, wr + V((0.12, (k - 1) * 0.07, -0.2)), 0.03, ink, r2=0.005)
            K.tube(F, 'leg', [V((-0.05, s_ * 0.3, 0.7)), V((0.1, s_ * 0.34, 0.35)), V((0.0, s_ * 0.36, 0.06))], [0.2, 0.17, 0.14], ink, 2)
            K.ball(F, 'foot', V((0.12, s_ * 0.36, 0.06)), (0.22, 0.14, 0.07), ink)
        glow = K.glow('i_anchor', '#7affd8', 4.0)
        top = tc + V((0.65, -0.82, -0.6)) + V((0.2, 0.0, -0.55))    # the right claw holds the ring
        base = V((top.x + 0.55, top.y - 0.05, 0.2))
        K.lathe(F, 'ring', [(0.1, -0.025), (0.1, 0.025)], ink, K.frame(top + V((0, 0, 0.04)), (0, 1, 0)), segs=12, close_top=False)
        K.cyl(F, 'shank', top, base, 0.055, ink)
        K.cyl(F, 'stock', top + (base - top) * 0.15 + V((0, -0.25, 0)), top + (base - top) * 0.15 + V((0, 0.25, 0)), 0.035, ink)
        dd = (base - top).normalized(); side = V((dd.z, 0, -dd.x))
        arc = [base + side * (0.4 * math.sin(t)) + dd * (-0.4 * math.cos(t) + 0.0) for t in np.linspace(math.radians(-80), math.radians(80), 9)]
        K.tube(F, 'flukes', arc, [0.06] * 9, ink, 1)
        for e_, sg in ((arc[0], -1), (arc[-1], 1)):
            K.cyl(F, 'fluke', e_, e_ + side * sg * 0.06 - dd * 0.2, 0.08, glow, r2=0.005)
        J = dict(pelvis=V((0, 0, 0.7)))
    return J


# ---------------------------------------------------------------- wraith
def wraith(F, d, B):
    eye = K.glow('jade_eye', '#46ffc4', 10.0)
    sock = M('socket', '#121218', 'eye', rough=0.9)
    if d == 'toybox':     # a bedsheet ghost with a tiny scythe
        sheet = M('t_sheet', '#ece6fa', 'cloth', dark='#ddd4f2', light='#f6f2ff', scale=8)
        c = V((0, 0, 1.25)); H = K.frame(c, (0.1, 0, 1))
        K.ball(F, 'dome', c, (0.48, 0.5, 0.5), sheet, H)
        K.lathe(F, 'sheet', [(0.6, -1.0), (0.54, -0.6), (0.5, -0.2), (0.47, 0.05)], sheet, K.frame(c + V((-0.04, 0, 0)), (0.05, 0, 1)),
                segs=24, jag=(0.14, 6, 2), close_top=False)
        K.lathe(F, 'inside', [(0.55, -0.96), (0.45, -0.5)], M('t_in', '#8a7eb0', 'cloth'), K.frame(c, (0.05, 0, 1)), segs=20, close_top=False)
        for s_ in (1, -1):
            K.ball(F, 'eye', H @ V((0.42, s_ * 0.18, 0.02)), (0.07, 0.1, 0.15), M('t_eye', '#2a2238', 'eye'), H)
            K.ball(F, 'shine', H @ V((0.48, s_ * 0.18 + 0.03, 0.07)), 0.035, eye)
            K.ball(F, 'blush', H @ V((0.4, s_ * 0.3, -0.12)), (0.03, 0.06, 0.04), M('t_blush', '#f4a0c0', 'cloth'), H)
        K.ball(F, 'mouth', H @ V((0.47, 0, -0.14)), (0.03, 0.06, 0.05), M('t_eye', '#2a2238', 'eye'), H)
        for s_ in (1, -1):
            K.tube(F, 'nub', [c + V((0.1, s_ * 0.45, -0.3)), c + V((0.3, s_ * 0.6, -0.36))], [0.13, 0.1], sheet, 2)
        wood = M('t_stick', '#b08050', 'wood'); blade = M('t_scy', '#cfd8e8', 'steel', dark='#b8c2d6', light='#e6ecf6')
        scythe(F, c + V((0.32, -0.62, -0.36)), (0.15, -0.1, 1), (1, 0, 0), 0.5, 0.35, 0.4, 0.14, wood, blade, droop=0.4)
        J = dict(pelvis=V((0, 0, 0.6)))
    elif d == 'gothic':   # a towering mourner: veiled, crown of thorns, endless rags, long bone arms reaching
        Bg = fat(B, 1.0, 1.0)
        J = K.pose_figure(Bg, dict(lean=14, head_tilt=-16, arm_R=(70, 18, 80, 6), arm_L=(55, 22, 70, 4),
                                   leg_L=(4, 4, 2, 2), leg_R=(-4, 4, -2, 2), crouch=-0.25))
        rag = M('g_rag', '#2e2a30', 'cloth', dark='#221e24', light='#3c3640', scale=7)
        veil = M('g_veil', '#3a3440', 'cloth', dark='#2c2832', light='#4a4250', scale=9)
        bone = M('g_bone', '#bfb49c', 'bone', dark='#9c907a', light='#d0c6ae')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.5, -1.5), (0.34, -0.9), (0.22, -0.2), (0.2, 0.4), (0.16, 0.75), (0.08, 0.82)], rag,
                K.frame(J['pelvis'], (0.12, 0, 1)), segs=20, jag=(0.38, 9, 6), close_top=False)
        K.lathe(F, 'mantle', [(0.36, -0.05), (0.3, 0.12), (0.12, 0.22)], rag, K.frame(J['chest'], up), segs=16, jag=(0.2, 7, 2),
                close_top=False)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = Bg.head_r
        K.ball(F, 'skull', J['head'], (hr * 0.9, hr * 0.85, hr), bone, H)
        K.lathe(F, 'veil', [(hr * 1.5, -hr * 2.6), (hr * 1.2, -hr * 1.2), (hr * 1.15, 0.0), (hr * 0.9, hr * 0.8), (0.0, hr * 1.12)], veil,
                H @ Matrix.Translation(V((0.02, 0, 0))), segs=20, jag=(0.12, 7, 3), close_top=True)
        for s_ in (1, -1): K.ball(F, 'eye', H @ V((hr * 1.18, s_ * hr * 0.34, -hr * 0.05)), 0.028, eye)
        thorn = M('g_thorn', '#3a2a22', 'wood', dark='#2a1c16', light='#4a3a30')
        Hc = H @ Matrix.Translation(V((0, 0, hr * 0.88)))
        K.lathe(F, 'crown', [(hr * 1.0, -0.025), (hr * 1.0, 0.025)], thorn, Hc, segs=16, close_top=False)
        for k in range(9):
            t = 2 * math.pi * k / 9; p0 = Hc @ V((hr * math.cos(t), hr * math.sin(t), 0))
            K.cyl(F, 'thorn', p0, Hc @ V((hr * 1.25 * math.cos(t), hr * 1.25 * math.sin(t), hr * (0.5 + 0.15 * (k % 2)))), 0.018, thorn, r2=0.002)
        for s_ in 'LR':
            K.bone_seg(F, 'arm', J['shoulder_' + s_], J['elbow_' + s_], 0.03, bone)
            K.bone_seg(F, 'fore', J['elbow_' + s_], J['wrist_' + s_], 0.026, bone)
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_] + V((0, 0, -0.08))], [0.09, 0.14], rag, 1)
            w = J['wrist_' + s_]; fd = J['fore_dir_' + s_]
            for k in range(4):
                tip = w + fd * 0.26 + V((0, (k - 1.5) * 0.04, -0.06 - 0.03 * abs(k - 1.5)))
                K.tube(F, 'finger', [w, w + fd * 0.12 + V((0, (k - 1.5) * 0.025, 0)), tip], [0.018, 0.014, 0.006], bone, 1)
    elif d == 'snes':     # the classic reaper: purple hood, grinning skull, a great scythe overhead
        J = K.pose_figure(B, dict(lean=6, head_tilt=-6, arm_R=(120, 26, 150, 10), arm_L=(60, 24, 90, -4),
                                  leg_L=(4, 4, 2, 2), leg_R=(-4, 4, -2, 2), crouch=-0.3))
        robe = M('s_robe', '#4a3478', 'cloth', dark='#3a2864', light='#5c448c', scale=5)
        bone = M('s_bone', '#eee6cc', 'bone', dark='#d2c8aa', light='#f8f2e0')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.42, -0.95), (0.3, -0.5), (0.2, 0.0), (0.2, 0.42), (0.1, 0.52)], robe, K.frame(J['pelvis'], (0.08, 0, 1)),
                segs=20, jag=(0.22, 7, 4), close_top=False)
        H, hr = U.skull(F, J, B, bone, sock, eye, jaw_open=0.4, scale=0.82)
        K.lathe(F, 'hood', [(hr * 1.5, -hr * 1.2), (hr * 1.38, 0.0), (hr * 1.05, hr * 0.95), (0.0, hr * 1.3)], robe,
                H @ Matrix.Translation(V((-hr * 0.3, 0, 0))), segs=20, arc=(math.radians(55), math.radians(305)))
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_] - J['fore_dir_' + s_] * 0.05],
                   [0.1, 0.12, 0.15], robe, 1)
            K.ball(F, 'hand', J['hand_' + s_], 0.06, bone)
        wood = M('s_shaft', '#5a4030', 'wood'); steel = M('s_scy', '#c8ccd6', 'steel', dark='#9ea4b0', light='#e2e6ee', metallic=0.4)
        scythe(F, J['hand_R'], (0.25, -0.05, 1), (1, 0, 0), 0.55, 1.0, 0.85, 0.2, wood, steel, droop=0.45)
    elif d == '8bit':     # hood and scythe, nothing else: two eyes in the dark
        robe = M('e_robe', '#3c4c9c', 'cloth', dark='#34428a', light='#4a5cb4')
        dark = M('e_face', '#14141c', 'eye')
        K.lathe(F, 'robe', [(0.56, 0.2), (0.42, 0.8), (0.34, 1.4), (0.36, 1.85), (0.2, 2.2), (0.0, 2.28)], robe,
                K.frame(V((0, 0, 0)), (0, 0, 1)), segs=6, jag=(0.18, 3, 1), close_top=True, smooth=False)
        K.ball(F, 'face', V((0.3, 0, 1.74)), (0.16, 0.24, 0.26), dark)
        for s_ in (1, -1): K.box(F, 'eye', V((0.45, s_ * 0.1, 1.76)), (0.04, 0.1, 0.1), eye)
        K.box(F, 'hand', V((0.62, -0.38, 1.1)), (0.16, 0.16, 0.16), M('e_bone', '#f0ead4', 'bone'))
        wood = M('e_shaft', '#8a5a2c', 'wood'); steel = M('e_scy', '#d4dae6', 'steel')
        scythe(F, V((0.7, -0.45, 1.1)), (0, 0, 1), (1, 0, 0), 1.4, 1.0, 0.75, 0.22, wood, steel, droop=0.3)
        J = dict(pelvis=V((0, 0, 0.8)))
    elif d == 'hd2d':     # a spectral knight: armoured torso and helm, the rest fades into smoke; a halberd-scythe
        J = K.pose_figure(B, dict(lean=12, head_tilt=-4, arm_R=(40, 22, 75, 6), arm_L=(40, 24, 80, -6), crouch=-0.5))
        steel = M('h_armour', '#5e6878', 'steel', dark='#4a5262', light='#788294', metallic=0.4, rough=0.4, scale=6)
        dark = M('h_under', '#2a2e3a', 'cloth')
        smoke = K.glow('h_smoke', '#2a8c78', 1.4, cls='lantern')
        up = (J['neck'] - J['pelvis']).normalized()
        K.tube(F, 'torso', [J['pelvis'], J['belly'], J['chest'], J['neck']], [0.12, 0.13, 0.17, 0.06], dark, 2)
        K.lathe(F, 'cuirass', [(0.16, -0.05), (0.2, 0.25), (0.22, 0.45), (0.12, 0.6)], steel, K.frame(J['belly'] - up * 0.15, up), segs=18)
        for s_ in 'LR':
            sp = J['shoulder_' + s_]
            for k in range(3):
                K.lathe(F, 'pauldron', [(0.16 - k * 0.025, -0.06), (0.13 - k * 0.025, 0.03), (0.05, 0.08)], steel,
                        K.frame(sp + V((0, 0, 0.06 - k * 0.07)), (0, 0, 1)), segs=14)
            K.tube(F, 'arm', [sp, J['elbow_' + s_], J['wrist_' + s_]], [0.07, 0.06, 0.05], steel, 2)
            K.ball(F, 'gauntlet', J['hand_' + s_], 0.07, steel)
        pts = [J['pelvis'] + up * 0.05, J['pelvis'] - V((0.1, 0, 0.35)), J['pelvis'] - V((0.35, 0.05, 0.62)), J['pelvis'] - V((0.7, -0.05, 0.6)),
               J['pelvis'] - V((0.95, 0.0, 0.4))]
        K.tube(F, 'smoke', pts, [0.2, 0.18, 0.13, 0.08, 0.02], smoke, 2)
        K.lathe(F, 'tassets', [(0.22, -0.25), (0.17, 0.05)], steel, K.frame(J['pelvis'], up), segs=10, jag=(0.1, 5, 2), close_top=False)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = B.head_r
        K.lathe(F, 'helm', [(hr * 0.95, -hr * 1.0), (hr * 1.05, -hr * 0.2), (hr * 1.0, hr * 0.5), (hr * 0.6, hr * 1.0), (0, hr * 1.1)], steel, H, segs=20)
        K.box(F, 'visor', H @ V((hr * 0.95, 0, 0.0)), (0.03, hr * 1.3, hr * 0.16), dark, H)
        K.box(F, 'eyes', H @ V((hr * 0.98, 0, 0.0)), (0.02, hr * 1.0, hr * 0.07), eye, H)
        K.slab(F, 'plume', [(0, 0), (-0.1, 0.18), (-0.38, 0.3), (-0.55, 0.12), (-0.3, 0.1)], 0.04, M('h_plume', '#1e2a30', 'cloth'),
               H @ Matrix.Translation(V((0, 0, hr * 0.95))) @ Matrix.Rotation(math.radians(90), 4, 'X'))
        wood = M('h_pole', '#3a3028', 'wood'); blade = M('h_blade', '#9aa4b4', 'steel', dark='#7a8494', light='#b4bcc8', metallic=0.4)
        top = scythe(F, J['hand_R'], (0.1, -0.05, 1), (1, 0, 0), 0.75, 0.8, 0.6, 0.2, wood, blade, droop=0.3)
        K.cyl(F, 'spike', top, top + V((0.02, 0, 0.3)), 0.03, blade, r2=0.003)
    elif d == 'ink':      # an ink cloak that frays into tendrils, a bone mask, a glowing scythe
        J = K.pose_figure(B, dict(lean=22, head_tilt=-6, arm_R=(85, 20, 110, 6), arm_L=(-30, 30, -20, 10), crouch=-0.35))
        ink = M('i_ink', '#262c3a', 'cloth', dark='#1e2430', light='#2e3646')
        bone = M('i_mask', '#e8e2d2', 'bone', dark='#d6cfbd', light='#f4efe2')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'cloak', [(0.42, -0.75), (0.3, -0.3), (0.2, 0.3), (0.16, 0.55)], ink, K.frame(J['pelvis'], up), segs=20, jag=(0.25, 6, 8),
                close_top=False)
        for k in range(5):
            a0 = J['pelvis'] + V((-0.15 - 0.05 * k, (k - 2) * 0.12, -0.6))
            K.tube(F, 'tendril', [a0, a0 + V((-0.3, 0.02 * k, -0.15)), a0 + V((-0.6, 0.0, 0.0 + 0.06 * k)), a0 + V((-0.85, 0, 0.2 + 0.05 * k))],
                   [0.07, 0.05, 0.03, 0.008], ink, 2)
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        K.lathe(F, 'hood', [(hr * 1.3, -hr * 1.0), (hr * 1.25, 0.1), (hr * 0.9, hr * 0.9), (0, hr * 1.25)], ink,
                H @ Matrix.Translation(V((-hr * 0.25, 0, 0))), segs=20, arc=(math.radians(60), math.radians(300)))
        K.lathe(F, 'tip', [(hr * 0.3, 0), (0.0, hr * 1.2)], ink, K.frame(H @ V((-hr * 0.6, 0, hr * 0.9)), (-1, 0, 0.6)), segs=10)
        K.ball(F, 'mask', H @ V((hr * 0.4, 0, -hr * 0.1)), (hr * 0.5, hr * 0.7, hr * 0.85), bone, H)
        for s_ in (1, -1):
            K.ball(F, 'eye', H @ V((hr * 0.86, s_ * hr * 0.26, 0.0)), (0.02, 0.035, 0.05), eye, H)
        for s_ in 'LR':
            K.tube(F, 'arm', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.07, 0.06, 0.05], ink, 2)
        glow = K.glow('i_scy', '#7affd8', 6.0)
        scythe(F, J['hand_R'], (0.35, -0.05, 1), (1, 0, 0), 0.7, 0.75, 0.75, 0.14, ink, glow, droop=0.5)
    return J


# ---------------------------------------------------------------- living: shared bits
SKIN = dict(toybox='#f6c8a4', gothic='#c8b4a2', snes='#f0c090', **{'8bit': '#f4b888'}, hd2d='#d8a888', ink='#d8a888')


def head(F, J, B, d, skin_m, hair=None, eyes='#2a2232', big=False):
    eye_m = M('eye_' + d, eyes, 'eye', rough=0.5)
    if big:
        H, hr = K.face(F, J, B, skin_m, eye_m, white=M('white', '#fbf8f2', 'eye'), eye_y=0.34, eye_z=-0.08, eye_r=0.2, nose=False)
        for s_ in (1, -1): K.ball(F, 'blush', H @ V((hr * 0.8, s_ * hr * 0.55, -hr * 0.32)), (0.03, hr * 0.14, hr * 0.08),
                                  M('blush', '#f49a9a', 'skin'), H)
    else:
        H, hr = K.face(F, J, B, skin_m, eye_m, eye_r=0.1, eye_y=0.34)
    return H, hr


def tabard(F, J, B, m, front=0.0, length=0.55, w=0.26, jag=None):
    up = (J['neck'] - J['pelvis']).normalized()
    K.lathe(F, 'tabard', [(w * 1.15, -length), (w, -0.1), (w * 0.95, B.torso * 0.6), (w * 0.55, B.torso * 0.95)], m,
            K.frame(J['pelvis'], up), segs=18, jag=jag, close_top=False)


# ---------------------------------------------------------------- frost paladin
def paladin(F, d, B):
    gold = M('gold', '#e8b850', 'gold', dark='#c8963a', light='#f8d070', metallic=0.4, rough=0.35)
    if d == 'toybox':     # a round little knight: bucket helm with a slit, sun-smiley shield, stubby sword
        J = K.pose_figure(B, dict(lean=0, head_tilt=-2, arm_R=(60, 30, 110, 10), arm_L=(55, 30, 90, -8),
                                  leg_L=(16, 8, 2, 4), leg_R=(-12, 8, -2, 4)))
        steel = M('t_steel', '#b8c8e0', 'steel', dark='#a4b6d0', light='#d0dcee', metallic=0.3, rough=0.35)
        blue = M('t_blue', '#4a7ae0', 'cloth', dark='#3c68cc', light='#5c8cf0')
        K.body(F, J, B, dict(torso=steel, upper=steel, fore=steel, hand=steel, thigh=steel, shin=steel),
               torso_r=[0.2, 0.21, 0.22, 0.09])
        tabard(F, J, B, blue, length=0.2, w=0.22)
        K.boots(F, J, B, M('t_boot', '#5a6a8a', 'leather'), h=0.12)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = B.head_r
        K.lathe(F, 'bucket', [(hr * 0.92, -hr * 0.9), (hr * 0.98, hr * 0.5), (hr * 0.9, hr * 0.85), (0.0, hr * 0.92)], steel, H, segs=24)
        dark = M('t_slit', '#1e2230', 'eye')
        K.box(F, 'slit', H @ V((hr * 0.94, 0, hr * 0.02)), (0.06, hr * 1.1, hr * 0.14), dark, H)
        K.box(F, 'vent', H @ V((hr * 0.95, 0, -hr * 0.4)), (0.05, hr * 0.12, hr * 0.5), dark, H)
        K.lathe(F, 'trim', [(hr * 1.0, -0.03), (hr * 1.0, 0.03)], gold, H @ Matrix.Translation(V((0, 0, hr * 0.5))), segs=24, close_top=False)
        K.tube(F, 'plume', [H @ V((0, 0, hr * 0.9)), H @ V((-hr * 0.3, 0, hr * 1.4)), H @ V((-hr * 0.8, 0, hr * 1.5))], [0.1, 0.08, 0.03],
               M('t_plume', '#ff6a6a', 'cloth'), 2)
        Ms = U.round_shield(F, J['wrist_L'] + V((0.08, 0.04, 0)), V((1, 0.5, 0.05)), 0.3, gold, M('t_rim', '#4a7ae0', 'steel'), gold)
        dk = M('t_face', '#8a5a1a', 'eye')
        for s_ in (1, -1): K.ball(F, 'sun_eye', Ms @ V((s_ * 0.08, 0.06, 0.08)), (0.03, 0.04, 0.02), dk, Ms)
        sm = [Ms @ V((0.13 * math.cos(t), -0.02 + 0.1 * math.sin(t), 0.08)) for t in np.linspace(math.radians(200), math.radians(340), 6)]
        K.tube(F, 'smile', sm, [0.018] * 6, dk, 1)
        for k in range(8):
            t = 2 * math.pi * k / 8 + 0.4
            K.cyl(F, 'ray', Ms @ V((0.3 * math.cos(t), 0.3 * math.sin(t), 0.0)), Ms @ V((0.42 * math.cos(t), 0.42 * math.sin(t), 0.0)), 0.05, gold, r2=0.005)
        blade(F, J['hand_R'], (0.5, 0, 0.86), 0.36, 0.13, steel, guard=gold, grip=blue, tip=0.3)
    elif d == 'gothic':   # an iron zealot: spiked plate, a halo of iron rays behind the great helm, scarred white cloak, flail
        J = K.pose_figure(B, dict(lean=6, head_tilt=-4, arm_R=(60, 30, 80, 8), arm_L=(30, 22, 70, -6),
                                  leg_L=(12, 6, 2, 3), leg_R=(-10, 6, -2, 3)))
        iron = M('g_plate', '#7a7880', 'iron', dark='#5e5c64', light='#908e96', metallic=0.4, rough=0.45, scale=8)
        cloak = M('g_cloak', '#e2dccc', 'cloth', dark='#a89484', light='#eee8da', scale=5)
        K.body(F, J, B, dict(torso=iron, upper=iron, fore=iron, hand=iron, thigh=iron, shin=iron),
               torso_r=[0.15, 0.13, 0.17, 0.06], arm_r=[0.07, 0.055, 0.05], leg_r=[0.08, 0.06, 0.055])
        K.boots(F, J, B, iron, h=0.1)
        cape(F, J['neck'] + V((-0.03, 0, 0.0)), 0.2, 0.46, J['neck'].z - 0.05, cloak, jag=(0.25, 8, 11), lean=-0.06)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'faulds', [(0.24, -0.42), (0.17, 0.05)], iron, K.frame(J['pelvis'], up), segs=16, jag=(0.06, 8, 3), close_top=False)
        for s_ in 'LR':
            sp = J['shoulder_' + s_] + V((0, 0, 0.04))
            K.ball(F, 'pauldron', sp, (0.12, 0.12, 0.09), iron)
            for k in range(3): K.cyl(F, 'spike', sp + V((0.0, 0, 0.05)), sp + V((-0.05 + 0.05 * k, 0, 0.2)), 0.022, iron, r2=0.003)
        H = K.frame(J['head'], J['head_up'], (1, 0, 0)); hr = B.head_r
        K.lathe(F, 'greathelm', [(hr * 1.1, -hr * 1.15), (hr * 1.15, 0.0), (hr * 1.05, hr * 0.8), (0, hr * 1.1)], iron, H, segs=18)
        K.box(F, 'slit', H @ V((hr * 1.1, 0, hr * 0.1)), (0.03, hr * 1.4, 0.025), M('g_slit', '#0e0e12', 'eye'), H)
        K.box(F, 'cross', H @ V((hr * 1.12, 0, -hr * 0.3)), (0.03, 0.025, hr * 0.8), gold, H)
        Hh = K.frame(J['head'] - camdir() * hr * 0.9 + V((0, 0, hr * 0.2)), camdir(), (0, 0, 1))
        K.lathe(F, 'halo', [(hr * 1.6, -0.03), (hr * 1.6, 0.03)], gold, Hh, segs=24, close_top=False)
        for k in range(12):
            t = 2 * math.pi * k / 12
            K.cyl(F, 'ray', Hh @ V((hr * 1.6 * math.cos(t), hr * 1.6 * math.sin(t), 0)),
                  Hh @ V((hr * (2.3 + 0.5 * (k % 2)) * math.cos(t), hr * (2.3 + 0.5 * (k % 2)) * math.sin(t), 0)), 0.035, gold, r2=0.004)
        hrr = J['hand_R']; dd = V((0.9, 0, 0.45)).normalized()
        K.cyl(F, 'haft', hrr - dd * 0.12, hrr + dd * 0.3, 0.03, M('g_wood', '#3a2a20', 'wood'))
        tip = hrr + dd * 0.3
        chain(F, [tip, tip + V((0.14, 0, -0.18)), tip + V((0.2, 0, -0.4))], iron, link=0.07, r=0.016)
        bc = tip + V((0.22, 0, -0.5)); K.ball(F, 'flailball', bc, 0.12, iron)
        for k in range(8):
            t = 2 * math.pi * k / 8; dv = V((math.cos(t), 0.3 * math.sin(t * 2), math.sin(t))).normalized()
            K.cyl(F, 'stud', bc + dv * 0.08, bc + dv * 0.17, 0.025, iron, r2=0.003)
    elif d == 'snes':     # the hero knight of a 16-bit cover: winged helm, blue cape, kite shield, sword held high
        J = K.pose_figure(B, dict(lean=4, head_tilt=-4, arm_R=(140, 26, 175, 14), arm_L=(55, 26, 92, -8),
                                  leg_L=(22, 6, 3, 3), leg_R=(-18, 6, -4, 3)))
        steel = M('s_steel', '#c4ccd8', 'steel', dark='#9ea8b8', light='#dce2ea', metallic=0.3, rough=0.35)
        blue = M('s_blue', '#2a5ac8', 'cloth', dark='#2048a8', light='#3c70e0')
        K.body(F, J, B, dict(torso=steel, upper=steel, fore=steel, hand=steel, thigh=blue, shin=steel), torso_r=[0.15, 0.14, 0.18, 0.07])
        tabard(F, J, B, blue, length=0.3, w=0.18)
        K.boots(F, J, B, steel, h=0.14)
        cape(F, J['neck'] + V((-0.04, 0, 0)), 0.2, 0.38, J['neck'].z - 0.1, blue, jag=(0.08, 5, 5), lean=-0.25)
        skin_ = M('s_skin', SKIN['snes'], 'skin')
        H, hr = head(F, J, B, d, skin_)
        K.lathe(F, 'helm', [(hr * 1.06, -hr * 0.05), (hr * 1.04, hr * 0.4), (hr * 0.8, hr * 0.85), (0, hr * 1.06)], steel,
                H @ Matrix.Translation(V((-0.05 * hr, 0, 0))), segs=20)
        K.box(F, 'nasal', H @ V((hr * 1.0, 0, hr * 0.0)), (0.03, 0.04, hr * 0.5), steel, H)
        white = M('s_wing', '#f4f6fa', 'cloth', dark='#dde2ec', light='#ffffff')
        for s_ in (1, -1):
            wp = [(0, 0), (-0.12, 0.08), (-0.26, 0.24), (-0.34, 0.4), (-0.22, 0.32), (-0.24, 0.24), (-0.12, 0.2), (-0.14, 0.12), (-0.02, 0.1)]
            K.slab(F, 'wing', [(x * 1.2, y * 1.2) for x, y in wp], 0.03, white,
                   H @ Matrix.Translation(V((0, s_ * hr * 1.0, hr * 0.3))) @ Matrix.Rotation(math.radians(90), 4, 'X') @ Matrix.Rotation(math.radians(-s_ * 15), 4, 'Y'))
        Ms = K.frame(J['wrist_L'] + V((0.1, 0.06, 0.0)), V((1, 0.5, 0.0)), (0, 0, 1))
        K.slab(F, 'kite', [(0.3, -0.2), (0.3, 0.2), (0.0, 0.21), (-0.42, 0.0), (0.0, -0.21)], 0.04, white, Ms)
        K.slab(F, 'kite_rim', [(0.32, -0.22), (0.32, 0.22), (0.0, 0.23), (-0.45, 0.0), (0.0, -0.23)], 0.03, gold, Ms @ Matrix.Translation(V((0, 0, -0.012))))
        K.box(F, 'cross', Ms @ V((0.0, 0, 0.03)), (0.5, 0.07, 0.02), blue, Ms); K.box(F, 'cross', Ms @ V((0.1, 0, 0.03)), (0.07, 0.3, 0.02), blue, Ms)
        blade(F, J['hand_R'], (-0.2, 0, 0.98), 0.55, 0.11, M('s_blade', '#e4e8f0', 'steel', light='#ffffff'), guard=gold, grip=blue)
    elif d == '8bit':     # block knight: T-visor helm, a tower shield in front, sword up
        steel = M('e_steel', '#b4bccc', 'steel', dark='#9ca4b6', light='#ccd2de')
        blue = M('e_blue', '#2c5cd8', 'cloth')
        J = K.pose_figure(B, dict(lean=0, head_tilt=0, arm_R=(150, 30, 170, 10), arm_L=(50, 30, 90, -6),
                                  leg_L=(14, 10, 0, 4), leg_R=(-14, 10, 0, 4)))
        T = K.frame(J['chest'], (0, 0, 1))
        K.box(F, 'torso', J['belly'].lerp(J['chest'], 0.5), (0.4, 0.5, 0.5), blue, bevel=0.03)
        for s_ in 'LR':
            K.box(F, 'arm', J['shoulder_' + s_].lerp(J['wrist_' + s_], 0.5), (0.18, 0.18, (J['shoulder_' + s_] - J['wrist_' + s_]).length), steel,
                  K.frame(V((0, 0, 0)), J['wrist_' + s_] - J['shoulder_' + s_]))
            K.box(F, 'leg', J['hip_' + s_].lerp(J['ankle_' + s_], 0.5), (0.2, 0.2, (J['hip_' + s_] - J['ankle_' + s_]).length), steel,
                  K.frame(V((0, 0, 0)), J['ankle_' + s_] - J['hip_' + s_]))
            a_ = J['ankle_' + s_]; K.box(F, 'foot', V((a_.x + 0.07, a_.y, 0.06)), (0.28, 0.18, 0.12), M('e_boot', '#4a4a5a', 'leather'))
        hc = J['head']; K.box(F, 'helm', hc, (0.6, 0.6, 0.62), steel, bevel=0.04)
        dark = M('e_dark', '#1a1a24', 'eye')
        K.box(F, 'visor', hc + V((0.3, 0, 0.04)), (0.04, 0.42, 0.08), dark); K.box(F, 'visor', hc + V((0.3, 0, -0.1)), (0.04, 0.08, 0.26), dark)
        K.box(F, 'crest', hc + V((-0.05, 0, 0.38)), (0.4, 0.08, 0.16), M('e_red', '#d83a3a', 'cloth'))
        Ms = K.frame(J['wrist_L'] + V((0.16, 0.04, 0.05)), (1, 0.45, 0), (0, 0, 1))
        K.box(F, 'tower', Ms @ V((0, 0, 0)), (0.7, 0.42, 0.06), M('e_shield', '#f0f0f4', 'cloth'), Ms)
        K.box(F, 'cross', Ms @ V((0, 0, 0.04)), (0.56, 0.08, 0.02), blue, Ms); K.box(F, 'cross', Ms @ V((0.1, 0, 0.04)), (0.08, 0.32, 0.02), blue, Ms)
        blade(F, J['hand_R'], (0.15, 0, 1), 0.6, 0.17, M('e_blade', '#e6ecf6', 'steel'), guard=gold, tip=0.2)
    elif d == 'hd2d':     # a frost-enamel knight: pale blue plate rimed with frost, white fur mantle, bare-faced, warhammer
        J = K.pose_figure(B, dict(lean=5, head_tilt=-4, arm_R=(70, 20, 120, -10), arm_L=(60, 30, 110, 14),
                                  leg_L=(18, 6, 3, 3), leg_R=(-14, 6, -4, 3)))
        enamel = M('h_enamel', '#a8c0dc', 'steel', dark='#8aa2c2', light='#d4e2f2', metallic=0.4, rough=0.3, scale=10)
        dark = M('h_under', '#34405a', 'cloth', scale=6)
        fur = M('h_fur', '#e4e2dc', 'fur', dark='#c4c0b8', light='#f6f4f0', scale=24)
        K.body(F, J, B, dict(torso=enamel, upper=enamel, fore=enamel, hand=dark, thigh=dark, shin=enamel),
               torso_r=[0.15, 0.14, 0.18, 0.07], arm_r=[0.075, 0.06, 0.05], leg_r=[0.085, 0.065, 0.055])
        K.boots(F, J, B, enamel, h=0.12)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'skirt', [(0.27, -0.42), (0.2, -0.05), (0.17, 0.08)], M('h_skirt', '#2c3a5a', 'cloth', scale=6), K.frame(J['pelvis'], up), segs=16,
                jag=(0.06, 6, 2), close_top=False)
        K.lathe(F, 'mantle', [(0.32, -0.12), (0.3, 0.05), (0.14, 0.16)], fur, K.frame(J['chest'] + up * 0.04, up), segs=18, jag=(0.08, 12, 4))
        cape(F, J['neck'] + V((-0.05, 0, -0.02)), 0.22, 0.34, J['neck'].z - 0.15, M('h_cape', '#2a3a66', 'cloth', scale=5), jag=(0.06, 5, 6), lean=-0.1)
        skin_ = M('h_skin', SKIN['hd2d'], 'skin', scale=8)
        H, hr = head(F, J, B, d, skin_)
        K.ball(F, 'beard', H @ V((hr * 0.6, 0, -hr * 0.55)), (hr * 0.55, hr * 0.78, hr * 0.55), M('h_beard', '#c8c4bc', 'hair', scale=16), H)
        K.lathe(F, 'helm', [(hr * 1.08, hr * 0.05), (hr * 1.06, hr * 0.5), (hr * 0.8, hr * 0.88), (0, hr * 1.08)], enamel,
                H @ Matrix.Translation(V((-0.08 * hr, 0, 0))), segs=20)
        for s_ in (1, -1):
            K.slab(F, 'cheek', [(-0.06, 0), (0.07, 0), (0.05, -0.17), (-0.04, -0.15)], 0.02, enamel,
                   K.frame(H @ V((hr * 0.25, s_ * hr * 1.0, 0.0)), H.to_3x3() @ V((0, s_, 0)), H.to_3x3() @ V((1, 0, 0))))
        rime = M('h_rime', '#eef6ff', 'steel', light='#ffffff', rough=0.2)
        for p_ in (J['shoulder_L'], J['shoulder_R']):
            K.lathe(F, 'pauldron', [(0.15, -0.08), (0.13, 0.02), (0.06, 0.08)], enamel, K.frame(p_ + V((0, 0, 0.03)), (0, 0, 1)), segs=14)
            K.ball(F, 'rime', p_ + V((0.02, 0, 0.1)), (0.08, 0.06, 0.025), rime)
        mid = J['hand_R'].lerp(J['hand_L'], 0.5); dd = V((0.5, 0, 0.86)).normalized()
        K.cyl(F, 'haft', mid - dd * 0.55, mid + dd * 0.45, 0.03, M('h_haft', '#4a3a2c', 'wood'))
        top = mid + dd * 0.45
        K.box(F, 'hammer', top, (0.18, 0.16, 0.3), M('h_head', '#8a96a8', 'steel', metallic=0.4), K.frame(top, (1, 0, -0.5), (0, 0, 1)), bevel=0.02)
        K.cyl(F, 'beak', top, top + V((-0.32, 0, 0.1)), 0.05, gold, r2=0.005)
        K.ball(F, 'sun', J['chest'] + V((0.19, 0, 0.0)), (0.03, 0.08, 0.08), gold)
    elif d == 'ink':      # a pale shadow-puppet knight with a gold sun on the chest and a shining blade
        J = K.pose_figure(B, dict(lean=10, head_tilt=-6, arm_R=(95, 20, 115, 6), arm_L=(30, 24, 70, -6),
                                  leg_L=(34, 6, 6, 3), leg_R=(-24, 6, -24, 3), crouch=0.04))
        ink = M('i_pale', '#e6e1d4', 'cloth')
        K.body(F, J, B, dict(torso=ink, upper=ink, fore=ink, hand=ink, thigh=ink, shin=ink), torso_r=[(0.13, 0.1), 0.1, (0.16, 0.12), 0.05])
        for s_ in 'LR':
            a, t = J['ankle_' + s_], J['toe_' + s_]
            K.tube(F, 'foot', [a, V((t.x, t.y, 0.03))], [0.045, 0.025], ink, 1)
        cape(F, J['neck'] + V((-0.04, 0, 0)), 0.16, 0.42, J['neck'].z - 0.3, ink, jag=(0.2, 6, 8), lean=-0.5)
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        K.lathe(F, 'helm', [(hr * 0.85, -hr * 1.0), (hr * 1.0, 0.0), (hr * 0.85, hr * 0.7), (0, hr * 1.0)], ink, H, segs=20)
        K.box(F, 'slit', H @ V((hr * 0.92, 0, hr * 0.05)), (0.04, hr * 1.2, 0.04), M('i_skin', '#232838', 'skin'), H)
        K.tube(F, 'crest', [H @ V((hr * 0.5, 0, hr * 0.9)), H @ V((-hr * 0.4, 0, hr * 1.3)), H @ V((-hr * 1.6, 0, hr * 0.9))], [0.05, 0.06, 0.01], ink, 2)
        sun = J['chest'] + V((0.15, 0, 0.0))
        K.ball(F, 'sun', sun, (0.04, 0.07, 0.07), gold)
        for k in range(8):
            t = 2 * math.pi * k / 8; K.cyl(F, 'ray', sun + V((0.02, 0.08 * math.cos(t), 0.08 * math.sin(t))),
                                           sun + V((0.02, 0.14 * math.cos(t), 0.14 * math.sin(t))), 0.015, gold, r2=0.003)
        glow = K.glow('i_sword', '#fff2c0', 6.0)
        blade(F, J['hand_R'], (0.95, 0, 0.3), 0.75, 0.08, glow, tip=0.2)
    return J


# ---------------------------------------------------------------- holy sister
def sister(F, d, B):
    gold = M('gold', '#e8b850', 'gold', dark='#c8963a', light='#f8d070', metallic=0.4, rough=0.35)
    warm = K.glow('candle', '#ffc860', 7.0)
    if d == 'toybox':     # a round little nun with rosy cheeks and a candle lantern
        J = K.pose_figure(B, dict(lean=0, head_tilt=4, arm_R=(30, 24, 60, 4), arm_L=(70, 26, 100, -6),
                                  leg_L=(6, 6, 2, 4), leg_R=(-6, 6, -2, 4)))
        black = M('t_habit', '#3a3a58', 'cloth', dark='#323250', light='#46466a', scale=6)
        white = M('t_white', '#fbf8f2', 'cloth', dark='#eeeae2', light='#ffffff')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'habit', [(0.36, -0.55), (0.3, -0.2), (0.24, 0.2), (0.12, 0.38)], black, K.frame(J['pelvis'], up), segs=24)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.09, 0.1, 0.11], black, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.07, M('t_skin', SKIN['toybox'], 'skin'))
        H, hr = head(F, J, B, d, M('t_skin', SKIN['toybox'], 'skin'), big=True)
        K.lathe(F, 'veil', [(hr * 1.12, -hr * 1.25), (hr * 1.15, -hr * 0.2), (hr * 1.1, hr * 0.5), (hr * 0.7, hr * 1.0), (0, hr * 1.12)], black,
                H @ Matrix.Translation(V((-hr * 0.12, 0, 0))), segs=24, arc=(math.radians(50), math.radians(310)))
        K.lathe(F, 'band', [(hr * 1.06, -0.05), (hr * 1.06, 0.05)], white, H @ Matrix.Translation(V((-hr * 0.05, 0, hr * 0.62))), segs=24,
                arc=(math.radians(-80), math.radians(80)), close_top=False)
        K.lathe(F, 'collar', [(0.2, -0.04), (0.17, 0.05)], white, K.frame(J['neck'], up), segs=18, close_top=False)
        K.ball(F, 'cross', J['chest'] + V((0.2, 0, -0.04)), (0.02, 0.03, 0.06), gold)
        c = lantern(F, J['hand_L'] + V((0.02, 0, -0.02)), 0.24, gold, warm)
    elif d == 'gothic':   # a blindfolded penitent bearing a processional candelabrum, chains about her
        J = K.pose_figure(B, dict(lean=4, head_tilt=8, arm_R=(40, 18, 120, 4), arm_L=(30, 22, 60, -6),
                                  leg_L=(6, 4, 2, 2), leg_R=(-4, 4, -2, 2)))
        robe = M('g_robe', '#b8b0a2', 'cloth', dark='#8e8476', light='#c8c0b2', scale=6)
        under = M('g_under', '#4a4440', 'cloth', scale=6)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.36, -1.22), (0.24, -0.6), (0.15, 0.0), (0.15, 0.55), (0.08, 0.76)], robe, K.frame(J['pelvis'], up), segs=20,
                jag=(0.16, 7, 4), close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.06, 0.07, 0.09], robe, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.045, M('g_skin', SKIN['gothic'], 'skin'))
        H, hr = head(F, J, B, d, M('g_skin', SKIN['gothic'], 'skin'))
        K.lathe(F, 'hood', [(hr * 1.4, -hr * 1.7), (hr * 1.25, -hr * 0.3), (hr * 1.15, hr * 0.5), (hr * 0.7, hr * 1.05), (0, hr * 1.2)], robe,
                H @ Matrix.Translation(V((-hr * 0.2, 0, 0))), segs=20, arc=(math.radians(45), math.radians(315)), jag=(0.06, 5, 2))
        K.lathe(F, 'blindfold', [(hr * 1.03, -0.035), (hr * 1.03, 0.035)], M('g_blind', '#5a1a1a', 'cloth'),
                H @ Matrix.Translation(V((0, 0, -hr * 0.02))), segs=18, close_top=False)
        iron = M('g_chain', '#4a4646', 'iron', metallic=0.3, rough=0.6)
        chain(F, [J['pelvis'] + V((0.2, -0.22, 0.12)), J['pelvis'] + V((0.24, 0.0, 0.0)), J['pelvis'] + V((0.2, 0.22, 0.12))], iron, link=0.06, r=0.012)
        chain(F, [J['pelvis'] + V((0.22, 0.05, 0.0)), J['pelvis'] + V((0.26, 0.08, -0.4)), J['pelvis'] + V((0.2, 0.1, -0.7))], iron, link=0.06, r=0.012)
        chain(F, [J['wrist_L'], J['wrist_L'] + V((0.0, 0.05, -0.35))], iron, link=0.06, r=0.012)
        hrr = J['hand_R']; pole = M('g_pole', '#3a2c22', 'wood')
        K.cyl(F, 'pole', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 0.9)), 0.025, pole)
        top = hrr + V((0, 0, 0.9))
        K.cyl(F, 'bar', top + V((0, -0.24, 0)), top + V((0, 0.24, 0)), 0.02, iron)
        for k, yy in enumerate((-0.24, 0.0, 0.24)):
            b = top + V((0, yy, 0.02 + (0.12 if k == 1 else 0)))
            if k != 1: K.cyl(F, 'arm', top + V((0, yy, 0)), b, 0.018, iron)
            else: K.cyl(F, 'arm', top, b, 0.02, iron)
            K.cyl(F, 'candle', b, b + V((0, 0, 0.14)), 0.03, M('g_wax', '#e8e0c8', 'cloth'))
            flame(F, b + V((0, 0, 0.15)), 0.06, warm)
            K.cyl(F, 'drip', b + V((0.02, 0, 0.12)), b + V((0.03, 0, -0.05)), 0.012, M('g_wax', '#e8e0c8', 'cloth'))
    elif d == 'snes':     # a white mage: white hooded robe with a red sawtooth hem, sun staff
        J = K.pose_figure(B, dict(lean=2, head_tilt=0, arm_R=(30, 18, 90, 4), arm_L=(90, 26, 150, -10),
                                  leg_L=(8, 5, 2, 3), leg_R=(-6, 5, -2, 3)))
        white = M('s_white', '#f4f2ee', 'cloth', dark='#dcd8d2', light='#ffffff', scale=4)
        red = M('s_red', '#d0303a', 'cloth', dark='#b02430', light='#e84450')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.36, -0.62), (0.26, -0.2), (0.17, 0.2), (0.15, 0.45)], white, K.frame(J['pelvis'], up), segs=20, close_top=False)
        Mh = K.frame(J['pelvis'], up)
        for k in range(14):
            t = 2 * math.pi * k / 14
            K.lathe(F, 'tooth', [(0.07, 0.0), (0.0, 0.14)], red, K.frame(Mh @ V((0.355 * math.cos(t), 0.355 * math.sin(t), -0.6)), (0, 0, 1)), segs=3)
        K.lathe(F, 'hemband', [(0.362, -0.62), (0.355, -0.58)], red, Mh, segs=24, close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.07, 0.08, 0.11], white, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.05, M('s_skin', SKIN['snes'], 'skin'))
        H, hr = head(F, J, B, d, M('s_skin', SKIN['snes'], 'skin'), big=True)
        K.lathe(F, 'hood', [(hr * 1.2, -hr * 1.3), (hr * 1.18, -hr * 0.1), (hr * 1.08, hr * 0.6), (hr * 0.6, hr * 1.05), (0, hr * 1.15)], white,
                H @ Matrix.Translation(V((-hr * 0.12, 0, 0))), segs=22, arc=(math.radians(48), math.radians(312)))
        for s_ in (1, -1):
            K.lathe(F, 'ear', [(hr * 0.22, 0), (0.0, hr * 0.42)], white, K.frame(H @ V((-hr * 0.1, s_ * hr * 0.55, hr * 0.9)), (0, s_ * 0.3, 1)), segs=8)
        K.box(F, 'trim', H @ V((hr * 0.88, 0, hr * 0.62)), (0.04, hr * 1.4, 0.04), red, H)
        hrr = J['hand_R']; K.cyl(F, 'staff', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 0.62)), 0.025, M('s_wood', '#8a5a30', 'wood'))
        sc = hrr + V((0, 0, 0.74)); cd = camdir()
        Md = K.frame(sc, cd, (0, 0, 1))
        K.lathe(F, 'sun', [(0.1, -0.02), (0.1, 0.02), (0.0, 0.03)], gold, Md, segs=16)
        for k in range(8):
            t = 2 * math.pi * k / 8; K.cyl(F, 'ray', Md @ V((0.1 * math.cos(t), 0.1 * math.sin(t), 0)), Md @ V((0.2 * math.cos(t), 0.2 * math.sin(t), 0)),
                                           0.03, gold, r2=0.004)
        K.ball(F, 'spark', J['hand_L'] + V((0.05, 0, 0.1)), 0.05, K.glow('s_spark', '#fff4b0', 6.0))
    elif d == '8bit':     # a triangle of a robe, a halo, a lantern
        white = M('e_white', '#f0eee8', 'cloth', dark='#dedad2', light='#ffffff')
        K.lathe(F, 'robe', [(0.5, 0.0), (0.32, 0.6), (0.14, 1.25)], M('e_robe', '#3a3a8a', 'cloth'), K.frame(V((0, 0, 0)), (0, 0, 1)), segs=4,
                smooth=False)
        K.box(F, 'bib', V((0.2, 0, 1.05)), (0.12, 0.34, 0.3), white)
        hc = V((0.06, 0, 1.52))
        K.box(F, 'face', hc + V((0.08, 0, 0)), (0.36, 0.38, 0.4), M('e_skin', SKIN['8bit'], 'skin'))
        K.box(F, 'veil', hc + V((-0.08, 0, 0.06)), (0.42, 0.5, 0.56), M('e_robe', '#3a3a8a', 'cloth'))
        K.box(F, 'coif', hc + V((0.2, 0, 0.18)), (0.1, 0.42, 0.1), white)
        for s_ in (1, -1): K.box(F, 'eye', hc + V((0.27, s_ * 0.09, -0.02)), (0.04, 0.06, 0.08), M('e_eye', '#20202a', 'eye'))
        K.lathe(F, 'halo', [(0.26, -0.03), (0.26, 0.03)], gold, K.frame(hc + V((0, 0, 0.42)), (0, 0, 1)), segs=8, close_top=False)
        K.box(F, 'arm', V((0.34, 0.24, 0.95)), (0.4, 0.14, 0.14), M('e_robe', '#3a3a8a', 'cloth'))
        lantern(F, V((0.56, 0.26, 0.95)), 0.3, gold, warm)
        J = dict(pelvis=V((0, 0, 0.6)))
    elif d == 'hd2d':     # a layered habit: coif, veil and scapular, an open book, a lantern throwing light
        J = K.pose_figure(B, dict(lean=4, head_tilt=10, arm_R=(30, 16, 70, 4), arm_L=(55, 22, 95, -10),
                                  leg_L=(8, 4, 2, 3), leg_R=(-6, 4, -2, 3)))
        habit = M('h_habit', '#2c3044', 'cloth', dark='#22263a', light='#383c52', scale=6)
        cream = M('h_cream', '#e8e2d2', 'cloth', dark='#cfc8b6', light='#f4f0e4', scale=6)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'habit', [(0.34, -0.98), (0.26, -0.5), (0.17, 0.05), (0.16, 0.5), (0.08, 0.66)], habit, K.frame(J['pelvis'], up), segs=22,
                close_top=False)
        K.slab(F, 'scapular', [(-0.1, -0.9), (0.1, -0.9), (0.09, 0.55), (-0.09, 0.55)], 0.02, cream,
               K.frame(J['pelvis'] + V((0.19, 0, 0)), (1, 0, 0.0), (0, 1, 0)))
        K.lathe(F, 'cord', [(0.2, -0.02), (0.2, 0.02)], cream, K.frame(J['belly'] - up * 0.1, up), segs=16, close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.065, 0.075, 0.1], habit, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.045, M('h_skin', SKIN['hd2d'], 'skin'))
        H, hr = head(F, J, B, d, M('h_skin', SKIN['hd2d'], 'skin'))
        K.lathe(F, 'coif', [(hr * 1.05, -hr * 1.1), (hr * 1.08, -hr * 0.2), (hr * 1.04, hr * 0.5), (hr * 0.6, hr * 0.98), (0, hr * 1.06)], cream,
                H @ Matrix.Translation(V((-hr * 0.08, 0, 0))), segs=22, arc=(math.radians(55), math.radians(305)))
        K.lathe(F, 'veil', [(hr * 1.5, -hr * 2.6), (hr * 1.25, -hr * 0.6), (hr * 1.15, hr * 0.5), (hr * 0.7, hr * 1.1), (0, hr * 1.18)], habit,
                H @ Matrix.Translation(V((-hr * 0.22, 0, 0))), segs=22, arc=(math.radians(75), math.radians(285)))
        K.lathe(F, 'gimp', [(0.17, -0.06), (0.16, 0.08)], cream, K.frame(J['neck'], up), segs=16, close_top=False)
        hl = J['hand_L'] + V((0.06, 0, 0.04)); Mb = K.frame(hl, (0.3, 0, 1), (1, 0, 0))
        for s_ in (1, -1):
            K.slab(F, 'page', [(-0.1, 0), (0.1, 0), (0.1, s_ * 0.17), (-0.1, s_ * 0.17)], 0.02, M('h_page', '#f2ead4', 'cloth'),
                   Mb @ Matrix.Rotation(math.radians(s_ * -12), 4, 'X'))
        K.box(F, 'cover', Mb @ V((0, 0, -0.02)), (0.22, 0.36, 0.02), M('h_book', '#6a2a24', 'leather'), Mb)
        c = lantern(F, J['hand_R'] + V((0.0, 0, -0.02)), 0.2, M('h_brass', '#a8823a', 'gold', metallic=0.4), warm)
        K.ball(F, 'rosary', J['belly'] + V((0.18, -0.12, -0.2)), (0.02, 0.025, 0.05), gold)
    elif d == 'ink':      # a pale shadow-puppet nun with a gold halo and a candle
        J = K.pose_figure(B, dict(lean=6, head_tilt=10, arm_R=(60, 16, 100, 4), arm_L=(30, 20, 60, -6),
                                  leg_L=(8, 4, 2, 3), leg_R=(-6, 4, -2, 3)))
        ink = M('i_pale', '#e6e1d4', 'cloth')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.4, -0.85), (0.22, -0.4), (0.13, 0.1), (0.12, 0.5), (0.06, 0.6)], ink, K.frame(J['pelvis'], up), segs=20,
                jag=(0.1, 5, 7), close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.05, 0.06, 0.08], ink, 2)
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        K.ball(F, 'face', J['head'] + J['head_up'] * 0.0, (hr * 0.85, hr * 0.8, hr * 0.95), M('i_skin', '#232838', 'skin'), H)
        K.lathe(F, 'veil', [(hr * 1.5, -hr * 2.8), (hr * 1.2, -hr * 0.5), (hr * 1.1, hr * 0.4), (0, hr * 1.15)], ink,
                H @ Matrix.Translation(V((-hr * 0.2, 0, 0))), segs=20, arc=(math.radians(55), math.radians(305)), jag=(0.15, 4, 2))
        tail = H @ V((-hr * 1.2, 0, -hr * 1.5))
        K.tube(F, 'veiltail', [tail, tail + V((-0.3, 0.02, -0.05)), tail + V((-0.55, 0.0, 0.1))], [0.1, 0.07, 0.01], ink, 2)
        cd = camdir(); Hh = K.frame(J['head'] - cd * hr * 1.0 + V((0, 0, hr * 0.3)), cd, (0, 0, 1))
        K.lathe(F, 'halo', [(hr * 1.45, -0.03), (hr * 1.45, 0.03)], gold, Hh, segs=28, close_top=False)
        hrr = J['hand_R']; K.cyl(F, 'candle', hrr, hrr + V((0, 0, 0.16)), 0.035, ink)
        flame(F, hrr + V((0, 0, 0.17)), 0.08, warm)
    return J


# ---------------------------------------------------------------- militia recruit
def recruit(F, d, B):
    warm = K.glow('fire', '#ffa040', 7.0)
    wood = M('wood', '#8a6038', 'wood', dark='#74502e', light='#9c7044', scale=4)
    iron = M('iron', '#7c8088', 'iron', dark='#646870', light='#94989e', metallic=0.3, rough=0.5)
    if d == 'toybox':     # a farm kid with a cooking-pot helmet, big eyes and a pitchfork
        J = K.pose_figure(B, dict(lean=0, head_tilt=-4, arm_R=(40, 26, 80, 6), arm_L=(60, 26, 100, -6),
                                  leg_L=(16, 8, 2, 4), leg_R=(-12, 8, -2, 4)))
        green = M('t_tunic', '#6cc060', 'cloth', dark='#5cae52', light='#80d472', scale=4)
        brown = M('t_pants', '#a06a3a', 'cloth')
        skin_ = M('t_skin', SKIN['toybox'], 'skin')
        K.body(F, J, B, dict(torso=green, upper=green, fore=skin_, hand=skin_, thigh=brown, shin=brown), torso_r=[0.2, 0.2, 0.2, 0.09])
        K.boots(F, J, B, M('t_boot', '#6a4426', 'leather'), h=0.12)
        K.lathe(F, 'belt', [(0.21, -0.03), (0.21, 0.03)], M('t_belt', '#5a3a20', 'leather'), K.frame(J['pelvis'] + V((0, 0, 0.06)), (0, 0, 1)), segs=16, close_top=False)
        H, hr = head(F, J, B, d, skin_, big=True)
        K.ball(F, 'hair', H @ V((-hr * 0.15, 0, hr * 0.25)), (hr * 0.95, hr * 1.0, hr * 0.85), M('t_hair', '#d88a3a', 'hair'), H)
        pot = M('t_pot', '#8a94a4', 'iron', dark='#76808e', light='#a2acba', metallic=0.3)
        K.lathe(F, 'pot', [(hr * 1.02, hr * 0.25), (hr * 1.02, hr * 0.9), (0, hr * 0.92)], pot, H @ Matrix.Translation(V((-hr * 0.05, 0, 0))), segs=22)
        K.lathe(F, 'potrim', [(hr * 1.1, hr * 0.22), (hr * 1.1, hr * 0.3)], pot, H @ Matrix.Translation(V((-hr * 0.05, 0, 0))), segs=22, close_top=False)
        K.cyl(F, 'pothandle', H @ V((-hr * 1.0, 0, hr * 0.6)), H @ V((-hr * 1.6, 0, hr * 0.7)), 0.035, pot)
        mid = J['hand_R'].lerp(J['hand_L'], 0.5); dd = V((0.45, 0, 0.89)).normalized()
        K.cyl(F, 'pole', mid - dd * 0.4, mid + dd * 0.6, 0.03, wood)
        top = mid + dd * 0.6; Mp = K.frame(top, dd, camdir())
        K.cyl(F, 'yoke', Mp @ V((0, -0.13, 0)), Mp @ V((0, 0.13, 0)), 0.025, iron)
        for k in (-1, 0, 1): K.cyl(F, 'tine', Mp @ V((0, k * 0.12, 0)), Mp @ V((0, k * 0.12, 0.26)), 0.022, iron, r2=0.006)
    elif d == 'gothic':   # a gaunt hooded villager: torch held high, a sickle low
        J = K.pose_figure(B, dict(lean=10, head_tilt=-8, arm_R=(150, 24, 170, 6), arm_L=(20, 20, 50, -6),
                                  leg_L=(14, 6, 2, 3), leg_R=(-10, 6, -4, 3)))
        rag = M('g_rag', '#5a4a3a', 'cloth', dark='#46382a', light='#6a5a48', scale=6)
        dark = M('g_cloth', '#3a3430', 'cloth', scale=6)
        skin_ = M('g_skin', SKIN['gothic'], 'skin')
        K.body(F, J, B, dict(torso=dark, upper=rag, fore=skin_, hand=skin_, thigh=dark, shin=dark), torso_r=[0.12, 0.11, 0.14, 0.05],
               arm_r=[0.055, 0.04, 0.035], leg_r=[0.07, 0.05, 0.04])
        K.boots(F, J, B, M('g_boot', '#2e2620', 'leather'), h=0.08)
        cape(F, J['neck'] + V((-0.03, 0, 0)), 0.18, 0.36, J['neck'].z - 0.45, rag, jag=(0.25, 7, 12), lean=-0.05)
        H, hr = head(F, J, B, d, skin_)
        K.lathe(F, 'hood', [(hr * 1.4, -hr * 1.6), (hr * 1.3, -hr * 0.2), (hr * 1.15, hr * 0.6), (hr * 0.5, hr * 1.15), (0, hr * 1.25)], rag,
                H @ Matrix.Translation(V((-hr * 0.25, 0, 0))), segs=20, arc=(math.radians(50), math.radians(310)), jag=(0.05, 5, 3))
        K.box(F, 'shadow', H @ V((hr * 0.75, 0, hr * 0.35)), (0.06, hr * 1.6, hr * 0.5), M('g_shadow', '#1a1614', 'eye'), H)
        hrr = J['hand_R']; dd = V((0.1, 0, 1)).normalized()
        K.cyl(F, 'torch', hrr - dd * 0.25, hrr + dd * 0.22, 0.03, wood)
        K.cyl(F, 'rags', hrr + dd * 0.16, hrr + dd * 0.28, 0.05, M('g_pitch', '#2a2018', 'cloth'))
        flame(F, hrr + dd * 0.26, 0.16, warm)
        hl = J['hand_L']; K.cyl(F, 'sickle_h', hl - V((0, 0, 0.05)), hl + V((0.06, 0, 0.1)), 0.025, wood)
        top = hl + V((0.06, 0, 0.1))
        arc = [top + V((0.14 * math.sin(t), 0, 0.14 * (1 - math.cos(t)))) for t in np.linspace(0, math.radians(220), 8)]
        K.tube(F, 'sickle', arc, [0.025, 0.028, 0.03, 0.03, 0.026, 0.02, 0.014, 0.004], iron, 1)
    elif d == 'snes':     # a village spearman: red cap, brown tunic, round buckler, spear
        J = K.pose_figure(B, dict(lean=4, head_tilt=-2, arm_R=(60, 20, 70, 6), arm_L=(55, 26, 90, -8),
                                  leg_L=(22, 6, 3, 3), leg_R=(-18, 6, -4, 3)))
        tunic = M('s_tunic', '#a8743e', 'cloth', dark='#8e602e', light='#bc8650', scale=4)
        green = M('s_pants', '#4a6a3a', 'cloth')
        skin_ = M('s_skin', SKIN['snes'], 'skin')
        K.body(F, J, B, dict(torso=tunic, upper=tunic, fore=skin_, hand=skin_, thigh=green, shin=green), torso_r=[0.15, 0.14, 0.16, 0.07])
        tabard(F, J, B, tunic, length=0.24, w=0.17, jag=(0.05, 6, 2))
        K.lathe(F, 'belt', [(0.17, -0.03), (0.17, 0.03)], M('s_belt', '#4a3020', 'leather'), K.frame(J['pelvis'] + V((0, 0, 0.08)), (0, 0, 1)), segs=16, close_top=False)
        K.boots(F, J, B, M('s_boot', '#5a3a22', 'leather'), h=0.14)
        H, hr = head(F, J, B, d, skin_)
        K.ball(F, 'hair', H @ V((-hr * 0.2, 0, hr * 0.15)), (hr * 0.95, hr * 1.02, hr * 0.9), M('s_hair', '#6a3a1e', 'hair'), H)
        red = M('s_cap', '#c83a32', 'cloth', dark='#a82e28', light='#e04a40')
        K.ball(F, 'cap', H @ V((-hr * 0.15, 0, hr * 0.55)), (hr * 1.05, hr * 1.05, hr * 0.55), red, H)
        K.box(F, 'brim', H @ V((hr * 0.85, 0, hr * 0.42)), (hr * 0.55, hr * 1.1, 0.03), red, H)
        K.slab(F, 'feather', [(0, 0), (0.05, 0.1), (0.02, 0.32), (-0.03, 0.1)], 0.02, M('s_feather', '#f4f0e0', 'cloth'),
               K.frame(H @ V((-hr * 0.5, hr * 0.7, hr * 0.7)), camdir(), (0, 0, 1)) @ Matrix.Rotation(math.radians(-30), 4, 'Z'))
        U.round_shield(F, J['wrist_L'] + V((0.08, 0.04, 0)), V((1, 0.5, 0.05)), 0.22, wood, iron, iron)
        hrr = J['hand_R']; dd = V((0.35, 0, 0.94)).normalized()
        K.cyl(F, 'spear', hrr - dd * 0.5, hrr + dd * 0.95, 0.025, wood)
        K.lathe(F, 'tip', [(0.05, 0), (0.0, 0.22)], M('s_tip', '#d4d8e0', 'steel', light='#eef0f4'), K.frame(hrr + dd * 0.95, dd), segs=4)
    elif d == '8bit':     # block peasant: straw hat, green tunic, spear
        J = K.pose_figure(B, dict(lean=0, head_tilt=0, arm_R=(60, 30, 90, 10), arm_L=(30, 30, 70, -6),
                                  leg_L=(14, 10, 0, 4), leg_R=(-14, 10, 0, 4)))
        green = M('e_tunic', '#4caa4c', 'cloth'); brown = M('e_pants', '#7a5030', 'cloth'); skin_ = M('e_skin', SKIN['8bit'], 'skin')
        K.box(F, 'torso', J['belly'].lerp(J['chest'], 0.5), (0.36, 0.48, 0.5), green, bevel=0.03)
        for s_ in 'LR':
            K.box(F, 'arm', J['shoulder_' + s_].lerp(J['wrist_' + s_], 0.5), (0.16, 0.16, (J['shoulder_' + s_] - J['wrist_' + s_]).length), green,
                  K.frame(V((0, 0, 0)), J['wrist_' + s_] - J['shoulder_' + s_]))
            K.box(F, 'hand', J['hand_' + s_], (0.14, 0.14, 0.14), skin_)
            K.box(F, 'leg', J['hip_' + s_].lerp(J['ankle_' + s_], 0.5), (0.18, 0.18, (J['hip_' + s_] - J['ankle_' + s_]).length), brown,
                  K.frame(V((0, 0, 0)), J['ankle_' + s_] - J['hip_' + s_]))
            a_ = J['ankle_' + s_]; K.box(F, 'foot', V((a_.x + 0.07, a_.y, 0.06)), (0.26, 0.16, 0.12), M('e_boot', '#4a3020', 'leather'))
        hc = J['head']; K.box(F, 'head', hc, (0.52, 0.52, 0.56), skin_, bevel=0.03)
        for s_ in (1, -1): K.box(F, 'eye', hc + V((0.27, s_ * 0.1, 0.0)), (0.03, 0.07, 0.1), M('e_eye', '#20202a', 'eye'))
        straw = M('e_straw', '#e8c050', 'cloth')
        K.lathe(F, 'hat', [(0.5, 0.0), (0.24, 0.08), (0.2, 0.26), (0.0, 0.28)], straw, K.frame(hc + V((0, 0, 0.22)), (0, 0, 1)), segs=8, smooth=False)
        hrr = J['hand_R']; K.cyl(F, 'spear', hrr - V((0, 0, 0.6)), hrr + V((0, 0, 1.05)), 0.04, wood)
        K.lathe(F, 'tip', [(0.08, 0), (0.0, 0.26)], M('e_tip', '#dfe4ec', 'steel'), K.frame(hrr + V((0, 0, 1.05)), (0, 0, 1)), segs=4)
    elif d == 'hd2d':     # a levy soldier: quilted gambeson, kettle hat, pitchfork held across
        J = K.pose_figure(B, dict(lean=6, head_tilt=-4, arm_R=(35, 20, 85, -6), arm_L=(55, 24, 105, 14),
                                  leg_L=(18, 6, 3, 3), leg_R=(-14, 6, -4, 3)))
        gamb = M('h_gambeson', '#b8a27a', 'cloth', dark='#9a845e', light='#cab48c', scale=14)
        hose = M('h_hose', '#5a4a3a', 'cloth', scale=6)
        skin_ = M('h_skin', SKIN['hd2d'], 'skin', scale=8)
        K.body(F, J, B, dict(torso=gamb, upper=gamb, fore=gamb, hand=skin_, thigh=hose, shin=hose),
               torso_r=[0.16, 0.15, 0.17, 0.07], arm_r=[0.075, 0.065, 0.055])
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'skirt', [(0.24, -0.32), (0.18, 0.0), (0.16, 0.1)], gamb, K.frame(J['pelvis'], up), segs=16, close_top=False)
        for k in range(4):
            K.lathe(F, 'quilt', [(0.17 + 0.005 * k, -0.01), (0.17 + 0.005 * k, 0.01)], M('h_seam', '#8a7450', 'cloth'),
                    K.frame(J['pelvis'] + up * (0.1 + 0.12 * k), up), segs=16, close_top=False)
        K.lathe(F, 'belt', [(0.175, -0.03), (0.175, 0.03)], M('h_belt', '#3e2c1e', 'leather'), K.frame(J['pelvis'] + up * 0.05, up), segs=16, close_top=False)
        K.box(F, 'pouch', J['pelvis'] + V((0.08, 0.17, 0.0)), (0.1, 0.06, 0.12), M('h_belt', '#3e2c1e', 'leather'))
        K.boots(F, J, B, M('h_boot', '#3a2a1c', 'leather'), h=0.14)
        H, hr = head(F, J, B, d, skin_)
        K.ball(F, 'hair', H @ V((-hr * 0.3, 0, hr * 0.1)), (hr * 0.85, hr * 0.98, hr * 0.9), M('h_hair', '#4a3020', 'hair', scale=12), H)
        K.lathe(F, 'kettle', [(hr * 1.75, hr * 0.15), (hr * 1.5, hr * 0.32), (hr * 1.05, hr * 0.4), (hr * 1.0, hr * 0.75), (0, hr * 1.12)],
                M('h_kettle', '#80868e', 'steel', dark='#62686e', light='#a0a6ae', metallic=0.4, rough=0.4), H @ Matrix.Translation(V((-hr * 0.05, 0, 0))), segs=24)
        mid = J['hand_R'].lerp(J['hand_L'], 0.5); dd = V((0.8, 0, 0.6)).normalized()
        K.cyl(F, 'pole', mid - dd * 0.65, mid + dd * 0.7, 0.025, wood)
        top = mid + dd * 0.7; Mp = K.frame(top, dd, camdir())
        K.cyl(F, 'yoke', Mp @ V((0, -0.1, 0)), Mp @ V((0, 0.1, 0)), 0.02, iron)
        for k in (-1, 0, 1): K.cyl(F, 'tine', Mp @ V((0, k * 0.09, 0)), Mp @ V((0, k * 0.09, 0.3)), 0.016, iron, r2=0.004)
    elif d == 'ink':      # a pale shadow-puppet levy: hood, spear, a lantern hung from it
        J = K.pose_figure(B, dict(lean=8, head_tilt=-4, arm_R=(50, 18, 80, 6), arm_L=(30, 22, 70, -6),
                                  leg_L=(26, 6, 6, 3), leg_R=(-20, 6, -18, 3)))
        ink = M('i_pale', '#e6e1d4', 'cloth')
        K.body(F, J, B, dict(torso=ink, upper=ink, fore=ink, hand=ink, thigh=ink, shin=ink), torso_r=[(0.13, 0.1), 0.1, (0.14, 0.11), 0.05])
        for s_ in 'LR':
            a, t = J['ankle_' + s_], J['toe_' + s_]
            K.tube(F, 'foot', [a, V((t.x, t.y, 0.03))], [0.045, 0.025], ink, 1)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'tunic', [(0.22, -0.3), (0.15, 0.0), (0.14, 0.3)], ink, K.frame(J['pelvis'], up), segs=16, jag=(0.08, 5, 3), close_top=False)
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        K.ball(F, 'face', J['head'], (hr * 0.85, hr * 0.8, hr * 0.95), M('i_skin', '#232838', 'skin'), H)
        K.lathe(F, 'hood', [(hr * 1.3, -hr * 1.2), (hr * 1.2, 0.0), (hr * 0.9, hr * 0.85), (0, hr * 1.15)], ink,
                H @ Matrix.Translation(V((-hr * 0.22, 0, 0))), segs=20, arc=(math.radians(55), math.radians(305)))
        K.lathe(F, 'tip', [(hr * 0.3, 0), (0.0, hr * 1.0)], ink, K.frame(H @ V((-hr * 0.7, 0, hr * 0.6)), (-1, 0, 0.3)), segs=10)
        hrr = J['hand_R']; dd = V((0.2, 0, 1)).normalized()
        K.cyl(F, 'spear', hrr - dd * 0.55, hrr + dd * 0.95, 0.025, ink)
        top = hrr + dd * 0.95
        K.lathe(F, 'spearhead', [(0.045, 0), (0.0, 0.2)], ink, K.frame(top, dd), segs=4)
        K.cyl(F, 'arm', top - dd * 0.12, top - dd * 0.12 + V((0.24, 0, 0)), 0.015, ink)
        lantern(F, top - dd * 0.12 + V((0.24, 0, -0.02)), 0.2, ink, warm)
    return J


# ---------------------------------------------------------------- necromancer (the player hero: six skins)
def necromancer(F, d, B):
    jade = K.glow('jade', '#46ffc4', 8.0)
    eye = K.glow('jade_eye', '#46ffc4', 10.0)
    if d == 'toybox':     # a little wizard swallowed by a huge floppy hood, eyes glowing in the dark, skull staff
        J = K.pose_figure(B, dict(lean=0, head_tilt=-2, arm_R=(50, 30, 95, 8), arm_L=(70, 34, 130, -10),
                                  leg_L=(10, 6, 2, 4), leg_R=(-8, 6, -2, 4)))
        robe = M('t_robe', '#5a3c8a', 'cloth', dark='#4e3278', light='#6a4ca0', scale=5)
        dark = M('t_void', '#1a1424', 'eye')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.36, -0.55), (0.28, -0.2), (0.22, 0.2), (0.12, 0.38)], robe, K.frame(J['pelvis'], up), segs=24)
        K.lathe(F, 'hem', [(0.365, -0.55), (0.36, -0.49)], M('t_trim', '#46ffc4', 'cloth', dark='#3ce8b0', light='#60ffd0'), K.frame(J['pelvis'], up),
                segs=24, close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.09, 0.1, 0.12], robe, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.065, M('t_skin', '#d8e8c8', 'skin'))
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        K.ball(F, 'void', J['head'], (hr * 0.95, hr * 0.92, hr * 0.92), dark, H)
        for s_ in (1, -1): K.ball(F, 'eye', H @ V((hr * 0.82, s_ * hr * 0.3, -hr * 0.05)), (0.05, 0.08, 0.1), eye, H)
        K.lathe(F, 'hood', [(hr * 1.2, -hr * 0.95), (hr * 1.18, 0.0), (hr * 1.0, hr * 0.8)], robe, H @ Matrix.Translation(V((-hr * 0.12, 0, 0))),
                segs=24, arc=(math.radians(42), math.radians(318)), close_top=False)
        tip = [H @ V((-hr * 0.12, 0, hr * 0.75)), H @ V((-hr * 0.3, 0, hr * 1.6)), H @ V((-hr * 0.9, 0, hr * 2.0)), H @ V((-hr * 1.5, 0, hr * 1.7))]
        K.tube(F, 'hoodtip', tip, [hr * 1.0, hr * 0.55, hr * 0.25, 0.04], robe, 2)
        K.ball(F, 'star', H @ V((hr * 0.2, -hr * 0.85, hr * 0.7)), 0.05, M('t_star', '#ffe070', 'gold'))
        hrr = J['hand_R']; K.cyl(F, 'staff', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 0.55)), 0.035, M('t_wood', '#9a6a3a', 'wood'))
        sk = hrr + V((0, 0, 0.7)); Bs = K.Body(head_r=0.15)
        U.skull(F, dict(head=sk, head_up=V((0, 0, 1))), Bs, M('t_bone', '#fff4d8', 'bone'), dark, eye)
        K.ball(F, 'wisp', J['hand_L'] + V((0.06, 0, 0.12)), 0.08, jade)
    elif d == 'gothic':   # a lich-priest: layered black and crimson robes open on a bare rib cage, bone crown, swinging censer
        J = K.pose_figure(B, dict(lean=4, head_tilt=-6, arm_R=(30, 16, 70, 4), arm_L=(70, 26, 110, -6),
                                  leg_L=(8, 4, 2, 2), leg_R=(-6, 4, -2, 2)))
        black = M('g_robe', '#24212a', 'cloth', dark='#1a181e', light='#302c36', scale=6)
        crim = M('g_crimson', '#6a1e24', 'cloth', dark='#4e1418', light='#7e2a30', scale=6)
        bone = M('g_bone', '#c8bca0', 'bone', dark='#a49880', light='#d8ceb4')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.4, -1.22), (0.26, -0.6), (0.17, 0.0), (0.2, 0.55), (0.1, 0.78)], black, K.frame(J['pelvis'], up), segs=22,
                arc=(math.radians(30), math.radians(330)), jag=(0.2, 8, 3), close_top=False)
        K.lathe(F, 'under', [(0.32, -1.18), (0.2, -0.6), (0.14, 0.0)], crim, K.frame(J['pelvis'], up), segs=16, jag=(0.12, 6, 4), close_top=False)
        for i in range(4):
            z = 0.62 - i * 0.11
            for s_ in (1, -1):
                pts = [J['pelvis'] + up * z + V((0.02, 0, 0)) + V((0.13 * math.cos(math.radians(a)), s_ * 0.15 * math.sin(math.radians(a)), -0.02 * a / 90))
                       for a in (0, 30, 60, 90)]
                K.tube(F, 'rib', pts, [0.022] * 4, bone, 1)
        K.tube(F, 'spine', [J['pelvis'] + up * 0.2, J['neck']], [0.03, 0.03], bone, 1)
        K.lathe(F, 'mantle', [(0.36, -0.2), (0.3, 0.06), (0.12, 0.2)], crim, K.frame(J['chest'] + up * 0.02, up), segs=18,
                arc=(math.radians(60), math.radians(300)), jag=(0.12, 6, 5), close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.07, 0.09, 0.13], black, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.04, bone)
        H, hr = U.skull(F, J, B, bone, M('g_sock', '#0e0c10', 'eye'), eye, scale=1.05)
        K.lathe(F, 'hood', [(hr * 1.4, -hr * 1.6), (hr * 1.3, -hr * 0.2), (hr * 1.2, hr * 0.6), (hr * 0.6, hr * 1.1), (0, hr * 1.2)], black,
                H @ Matrix.Translation(V((-hr * 0.3, 0, 0))), segs=20, arc=(math.radians(55), math.radians(305)))
        Hc = H @ Matrix.Translation(V((-hr * 0.05, 0, hr * 0.95)))
        K.lathe(F, 'crown', [(hr * 1.05, -0.03), (hr * 1.05, 0.03)], bone, Hc, segs=16, close_top=False)
        for k in range(7):
            t = math.radians(-90 + k * 30)
            K.cyl(F, 'tine', Hc @ V((hr * math.cos(t), hr * math.sin(t), 0)), Hc @ V((hr * 1.05 * math.cos(t), hr * 1.05 * math.sin(t), hr * (0.5 + 0.35 * (k == 3) + 0.15 * (k % 2)))),
                  0.025, bone, r2=0.003)
        hrr = J['hand_R']; K.cyl(F, 'staff', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 0.9)), 0.025, M('g_staff', '#2a2420', 'wood'))
        top = hrr + V((0, 0, 0.9)); K.cyl(F, 'arm', top, top + V((0.2, 0, 0.04)), 0.02, M('g_iron', '#4a4448', 'iron'))
        chain(F, [top + V((0.2, 0, 0.04)), top + V((0.22, 0, -0.2))], M('g_iron', '#4a4448', 'iron'), link=0.05, r=0.01)
        c = top + V((0.22, 0, -0.3))
        K.ball(F, 'censer', c, (0.08, 0.08, 0.1), M('g_brass', '#7a6232', 'gold', metallic=0.4))
        K.ball(F, 'ember', c + V((0, 0, 0.02)), (0.085, 0.085, 0.02), jade)
        for k in range(3):
            K.ball(F, 'smoke', c + V((-0.08 * k, 0.0, 0.14 + 0.13 * k)), 0.05 + 0.02 * k, K.glow('g_smoke', '#2a9c80', 1.6))
    elif d == 'snes':     # the classic dark mage: high-collared cape lined in red, pale face, orb staff, a spell in hand
        J = K.pose_figure(B, dict(lean=4, head_tilt=-4, arm_R=(30, 20, 80, 6), arm_L=(90, 30, 110, -10),
                                  leg_L=(16, 5, 2, 3), leg_R=(-12, 5, -3, 3)))
        robe = M('s_robe', '#2e2648', 'cloth', dark='#241e3a', light='#3a3058', scale=5)
        red = M('s_lining', '#b8283a', 'cloth', dark='#98202e', light='#d0364a')
        skin_ = M('s_skin', '#e6dcd0', 'skin')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.32, -0.68), (0.22, -0.3), (0.16, 0.1), (0.16, 0.45)], robe, K.frame(J['pelvis'], up), segs=20, close_top=False)
        K.lathe(F, 'sash', [(0.17, -0.04), (0.17, 0.04)], M('s_gold', '#e8b850', 'gold'), K.frame(J['pelvis'] + up * 0.1, up), segs=16, close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.07, 0.08, 0.1], robe, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.05, skin_)
        cape(F, J['neck'] + V((-0.02, 0, 0.02)), 0.24, 0.42, J['neck'].z - 0.04, robe, arc=(math.radians(80), math.radians(280)), jag=(0.12, 5, 3), lean=-0.15)
        cape(F, J['neck'] + V((-0.0, 0, 0.0)), 0.22, 0.4, J['neck'].z - 0.08, red, arc=(math.radians(85), math.radians(275)), jag=(0.1, 5, 3), lean=-0.15)
        K.lathe(F, 'collar', [(0.2, -0.02), (0.3, 0.3)], robe, K.frame(J['neck'] - V((0.05, 0, 0.05)), (-0.3, 0, 1)), segs=16,
                arc=(math.radians(70), math.radians(290)), close_top=False)
        H, hr = head(F, J, B, d, skin_, eyes='#2a1a3a')
        K.ball(F, 'hair', H @ V((-hr * 0.2, 0, hr * 0.25)), (hr * 1.0, hr * 1.04, hr * 0.92), M('s_hair', '#2a2238', 'hair'), H)
        K.lathe(F, 'fringe', [(hr * 1.06, -hr * 0.2), (hr * 1.04, hr * 0.5)], M('s_hair', '#2a2238', 'hair'), H @ Matrix.Translation(V((-hr * 0.12, 0, 0))),
                segs=16, arc=(math.radians(20), math.radians(110)), jag=(0.1, 4, 2), close_top=False)
        hrr = J['hand_R']; K.cyl(F, 'staff', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 0.62)), 0.028, M('s_staff', '#3a2a22', 'wood'))
        top = hrr + V((0, 0, 0.62))
        for k in range(3):
            t = 2 * math.pi * k / 3; K.cyl(F, 'claw', top, top + V((0.06 * math.cos(t), 0.06 * math.sin(t), 0.2)), 0.02, M('s_gold', '#e8b850', 'gold'), r2=0.004)
        K.ball(F, 'orb', top + V((0, 0, 0.14)), 0.08, jade)
        K.ball(F, 'spell', J['hand_L'] + V((0.08, 0, 0.06)), 0.07, jade)
    elif d == '8bit':     # robe, hood, two jade eyes, orb staff
        robe = M('e_robe', '#4a3a8a', 'cloth'); dark = M('e_void', '#14101c', 'eye')
        K.lathe(F, 'robe', [(0.5, 0.0), (0.36, 0.7), (0.26, 1.35)], robe, K.frame(V((0, 0, 0)), (0, 0, 1)), segs=4, smooth=False)
        K.box(F, 'trim', V((0.3, 0, 0.5)), (0.06, 0.12, 0.9), M('e_trim', '#46ffc4', 'cloth'))
        hc = V((0.04, 0, 1.6))
        K.box(F, 'hood', hc + V((-0.06, 0, 0.02)), (0.56, 0.56, 0.6), robe)
        K.box(F, 'hoodtip', hc + V((-0.2, 0, 0.38)), (0.24, 0.3, 0.3), robe)
        K.box(F, 'face', hc + V((0.2, 0, -0.04)), (0.1, 0.38, 0.38), dark)
        for s_ in (1, -1): K.box(F, 'eye', hc + V((0.26, s_ * 0.09, -0.02)), (0.04, 0.08, 0.08), eye)
        K.box(F, 'arm', V((0.42, -0.3, 1.05)), (0.56, 0.16, 0.16), robe)
        K.box(F, 'hand', V((0.72, -0.34, 1.05)), (0.14, 0.14, 0.14), M('e_skin', '#cfe0c0', 'skin'))
        K.cyl(F, 'staff', V((0.76, -0.36, 0.05)), V((0.76, -0.36, 2.1)), 0.045, M('e_staff', '#8a5a2c', 'wood'))
        K.box(F, 'orb', V((0.76, -0.36, 2.2)), (0.2, 0.2, 0.2), jade)
        J = dict(pelvis=V((0, 0, 0.7)))
    elif d == 'hd2d':     # a necromancer lord: layered teal-black robes, a mantle of bones, spiked crown, jade crystal staff
        J = K.pose_figure(B, dict(lean=4, head_tilt=-4, arm_R=(55, 22, 95, 6), arm_L=(55, 30, 100, -14),
                                  leg_L=(14, 4, 2, 3), leg_R=(-10, 4, -3, 3)))
        robe = M('h_robe', '#1e2a2e', 'cloth', dark='#162024', light='#28363a', scale=7)
        teal = M('h_teal', '#2a5a54', 'cloth', dark='#1e4640', light='#366a64', scale=7)
        bone = M('h_bone', '#d6ccb0', 'bone', dark='#b4a88c', light='#e6dec6')
        gold = M('h_gold', '#b8904a', 'gold', dark='#987434', light='#d0a85c', metallic=0.4)
        skin_ = M('h_skin', '#c8c0b4', 'skin', scale=8)
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.38, -1.02), (0.26, -0.5), (0.17, 0.05), (0.18, 0.5), (0.09, 0.68)], robe, K.frame(J['pelvis'], up), segs=22,
                arc=(math.radians(25), math.radians(335)), close_top=False)
        K.lathe(F, 'under', [(0.3, -1.0), (0.2, -0.5), (0.15, 0.0)], teal, K.frame(J['pelvis'], up), segs=16, close_top=False)
        K.slab(F, 'stole', [(-0.05, -0.95), (0.05, -0.95), (0.05, 0.6), (-0.05, 0.6)], 0.02, gold, K.frame(J['pelvis'] + V((0.2, -0.08, 0)), (1, 0, 0), (0, 1, 0)))
        K.lathe(F, 'belt', [(0.19, -0.03), (0.19, 0.03)], gold, K.frame(J['pelvis'] + up * 0.12, up), segs=16, close_top=False)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.07, 0.085, 0.12], robe, 2)
            K.ball(F, 'hand', J['hand_' + s_], 0.04, skin_)
        Mm = K.frame(J['chest'] + up * 0.08, up)
        for k in range(16):    # a mantle of ribs and vertebrae around the shoulders
            t = 2 * math.pi * k / 16
            p0 = Mm @ V((0.12 * math.cos(t), 0.14 * math.sin(t), 0.1)); p1 = Mm @ V((0.3 * math.cos(t), 0.34 * math.sin(t), -0.12))
            K.tube(F, 'mrib', [p0, p0.lerp(p1, 0.5) + up * 0.04, p1], [0.022, 0.024, 0.016], bone, 1)
        K.ball(F, 'vert', J['neck'] + V((-0.12, 0, -0.02)), (0.05, 0.08, 0.05), bone)
        H, hr = head(F, J, B, d, skin_, eyes='#46ffc4')
        for s_ in (1, -1): K.ball(F, 'eyeglow', H @ V((hr * 0.94, s_ * hr * 0.34, -hr * 0.05)), hr * 0.08, eye)
        K.lathe(F, 'hood', [(hr * 1.4, -hr * 1.8), (hr * 1.25, -hr * 0.2), (hr * 1.15, hr * 0.55), (hr * 0.6, hr * 1.05), (0, hr * 1.15)], robe,
                H @ Matrix.Translation(V((-hr * 0.25, 0, 0))), segs=22, arc=(math.radians(58), math.radians(302)))
        Hc = H @ Matrix.Translation(V((-hr * 0.15, 0, hr * 0.95)))
        K.lathe(F, 'crown', [(hr * 1.2, -0.03), (hr * 1.2, 0.04)], gold, Hc, segs=18, close_top=False)
        for k in range(9):
            t = math.radians(-100 + k * 25)
            K.cyl(F, 'spike', Hc @ V((hr * 1.2 * math.cos(t), hr * 1.2 * math.sin(t), 0)),
                  Hc @ V((hr * 1.3 * math.cos(t), hr * 1.3 * math.sin(t), hr * (0.55 + 0.4 * (k == 4) + 0.15 * (k % 2)))), 0.02, gold, r2=0.003)
        hrr = J['hand_R']; wood = M('h_staff', '#3a2e26', 'wood', scale=6)
        K.cyl(F, 'staff', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 1.0)), 0.025, wood)
        top = hrr + V((0, 0, 1.0))
        for k in range(3):
            t = 2 * math.pi * k / 3
            K.tube(F, 'root', [top, top + V((0.08 * math.cos(t), 0.08 * math.sin(t), 0.12)), top + V((0.04 * math.cos(t), 0.04 * math.sin(t), 0.3))],
                   [0.02, 0.018, 0.008], wood, 1)
        K.lathe(F, 'crystal', [(0.0, -0.08), (0.07, 0.04), (0.06, 0.2), (0.0, 0.32)], jade, K.frame(top + V((0, 0, 0.06)), (0, 0, 1)), segs=6, smooth=False)
        K.ball(F, 'spell', J['hand_L'] + V((0.06, 0, 0.06)), 0.05, jade)
    elif d == 'ink':      # a black ink robe with a white skull mask, a jade flame on the staff, smoke trailing
        J = K.pose_figure(B, dict(lean=8, head_tilt=-4, arm_R=(40, 18, 80, 6), arm_L=(-20, 30, 10, 10),
                                  leg_L=(14, 4, 2, 3), leg_R=(-10, 4, -3, 3)))
        ink = M('i_ink', '#262c3a', 'cloth', dark='#1e2430', light='#2e3646')
        bone = M('i_mask', '#e8e2d2', 'bone', dark='#d6cfbd', light='#f4efe2')
        up = (J['neck'] - J['pelvis']).normalized()
        K.lathe(F, 'robe', [(0.45, -1.0), (0.26, -0.5), (0.15, 0.05), (0.15, 0.5), (0.07, 0.66)], ink, K.frame(J['pelvis'], up), segs=22,
                jag=(0.25, 7, 9), close_top=False)
        for k in range(4):
            a0 = J['pelvis'] + V((-0.25, (k - 1.5) * 0.14, -0.75 + 0.06 * k))
            K.tube(F, 'smoke', [a0, a0 + V((-0.3, 0.03, 0.1)), a0 + V((-0.55, 0.0, 0.3 + 0.05 * k)), a0 + V((-0.7, 0, 0.55 + 0.08 * k))],
                   [0.07, 0.05, 0.03, 0.006], ink, 2)
        for s_ in 'LR':
            K.tube(F, 'sleeve', [J['shoulder_' + s_], J['elbow_' + s_], J['wrist_' + s_]], [0.06, 0.07, 0.1], ink, 2)
        hr = B.head_r; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
        U.skull(F, J, B, bone, M('i_sock', '#121218', 'eye'), eye, scale=0.85)
        K.lathe(F, 'hood', [(hr * 1.3, -hr * 1.3), (hr * 1.22, 0.0), (hr * 0.95, hr * 0.85), (0, hr * 1.2)], ink,
                H @ Matrix.Translation(V((-hr * 0.3, 0, 0))), segs=20, arc=(math.radians(58), math.radians(302)))
        K.lathe(F, 'tip', [(hr * 0.35, 0), (0.0, hr * 1.6)], ink, K.frame(H @ V((-hr * 0.5, 0, hr * 0.85)), (-0.6, 0, 1)), segs=10)
        hrr = J['hand_R']; K.cyl(F, 'staff', V((hrr.x, hrr.y, 0.02)), hrr + V((0, 0, 0.85)), 0.03, ink)
        top = hrr + V((0, 0, 0.85))
        K.lathe(F, 'cup', [(0.02, -0.04), (0.09, 0.06)], ink, K.frame(top, (0, 0, 1)), segs=10, close_top=False)
        flame(F, top + V((0, 0, 0.04)), 0.18, jade)
        flame(F, top + V((-0.06, 0, 0.12)), 0.1, jade)
    return J


UNITS = {   # name: (builder, canvas w, h, cx, foot at pixel scale 1, facing)
    'warrior': (warrior, 64, 72, 30, 66, 'right'),
    'hulk': (hulk, 96, 88, 44, 82, 'right'),
    'wraith': (wraith, 80, 84, 36, 78, 'right'),
    'paladin': (paladin, 72, 76, 36, 70, 'left'),
    'sister': (sister, 72, 76, 36, 70, 'left'),
    'recruit': (recruit, 72, 76, 36, 70, 'left'),
    'necromancer': (necromancer, 84, 100, 38, 94, 'right'),
}

SCALE = {   # keep each sprite near the height of the one it replaces (the hero stays the tallest)
    ('warrior', 'gothic'): 0.9,
    ('hulk', 'gothic'): 0.84,
    ('wraith', 'toybox'): 1.15, ('wraith', 'gothic'): 0.84, ('wraith', '8bit'): 0.9,
    ('paladin', 'toybox'): 1.08, ('paladin', 'gothic'): 0.86, ('paladin', '8bit'): 0.92,
    ('sister', 'gothic'): 0.75, ('sister', '8bit'): 0.9, ('sister', 'hd2d'): 0.9, ('sister', 'ink'): 0.88,
    ('recruit', 'gothic'): 0.71, ('recruit', '8bit'): 0.85, ('recruit', 'hd2d'): 0.85, ('recruit', 'ink'): 0.88,
    ('necromancer', 'toybox'): 1.2, ('necromancer', 'gothic'): 1.1, ('necromancer', 'snes'): 1.4, ('necromancer', '8bit'): 1.1,
    ('necromancer', 'hd2d'): 1.05, ('necromancer', 'ink'): 1.12}   # keep each sprite near the height of the one it replaces


def build(unit, d, S=4, samples=64):
    sc = stage.reset()
    fn, w, h, cx, foot, facing = UNITS[unit]
    D = DIRS[d]
    CUR.update(facing=facing, yaw=D['yaw'])
    F = K.Fig(unit)
    fn(F, d, BODY[d])
    yaw = -D['yaw'] if facing == 'right' else 180 + D['yaw']
    K.place(F, Matrix.Rotation(math.radians(yaw), 4, 'Z'))
    lights(sc, *D['light'])
    k = D['k'] * SCALE.get((unit, d), 1.0); w2, h2, cx2, ft2 = (round(v * k) for v in (w, h, cx, foot))
    stage.render_settings(sc, w2 * S, h2 * S, samples=samples)
    camera(sc, w2, h2, cx2, ft2, S, k, D['elev'])
    sc.render.film_transparent = True
    stage.enable_passes(sc)
    dbl = 2 if d == '8bit' else 1
    meta = dict(unit=unit, direction=d, w=(w2 + 2) * dbl, h=(h2 + 2) * dbl, cx=(cx2 + 1) * dbl, foot=(ft2 + 1) * dbl, facing=facing)
    return sc, meta


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    unit, d, out = a[0], a[1], a[2]
    S = int(a[3]) if len(a) > 3 else 4; samples = int(a[4]) if len(a) > 4 else 64
    sc, meta = build(unit, d, S, samples)
    sc.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    json.dump(meta, open(os.path.splitext(out)[0] + '.json', 'w'))
    print('rendered', unit, d)
