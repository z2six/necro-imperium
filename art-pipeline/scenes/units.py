"""Game units redrawn as small 3D figures (lib/chars.py) and rendered for the sprite converter (pixel/sprite.py).

Each unit is built by one function from a Body (chibi or tall proportions) and a pose. The sprite camera is
orthographic, 20 degrees above the horizon, so the units sit in the stages' slightly-from-above view; each figure is
turned 30 degrees toward the camera. Undead face right, the living face left (as in the game's atlas).

usage: venv/bin/python scenes/units.py -- <unit> <chibi|tall> <out.exr> [S 4] [samples 64] [pose json]"""
import sys, os, math, json, random
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import bpy
from mathutils import Vector, Matrix
from lib import stage, mats
from lib import chars as K
from lib.chars import Vector as V

ELEV, YAW = 20.0, 50.0


# ---------------------------------------------------------------- shared pieces
def skull(F, J, B, bone, sock, eye, helm=None, jaw_open=0.0, scale=1.0):
    """a skull at the head joint: cranium, sockets with glowing eyes, nose hole, cheekbones, jaw"""
    hr = B.head_r * scale; c = J['head']; up = J['head_up']
    H = K.frame(c, up, (1, 0, 0))
    def at(x, y, z): return H @ V((x * hr, y * hr, z * hr))
    K.ball(F, 'cranium', at(-0.08, 0, 0.08), (hr * 0.98, hr * 0.9, hr * 0.92), bone, H)
    K.ball(F, 'face', at(0.32, 0, -0.28), (hr * 0.62, hr * 0.72, hr * 0.55), bone, H)
    for s in (1, -1):
        K.ball(F, 'socket', at(0.72, s * 0.34, -0.12), (hr * 0.2, hr * 0.21, hr * 0.24), sock, H)
        K.ball(F, 'eye', at(0.87, s * 0.32, -0.12), hr * 0.12, eye, H)
        K.ball(F, 'cheek', at(0.58, s * 0.55, -0.42), (hr * 0.2, hr * 0.14, hr * 0.12), bone, H)
    K.ball(F, 'nose', at(0.88, 0, -0.4), (hr * 0.08, hr * 0.09, hr * 0.12), sock, H)
    K.ball(F, 'jaw', at(0.3 + jaw_open * 0.05, 0, -0.78 - jaw_open * 0.2), (hr * 0.5, hr * 0.56, hr * 0.2), bone, H)
    K.box(F, 'mouth', at(0.62, 0, -0.66), (hr * 0.16, hr * 0.74, hr * 0.06), sock, H)
    return H, hr


def round_shield(F, center, normal, r, wood, rim, boss, up=(0, 0, 1)):
    M = K.frame(center, normal, up)
    K.lathe(F, 'shield', [(r, -0.025), (r * 0.98, 0.02), (0.0, 0.035)], wood, M, segs=24)
    bm_r = r * 1.02
    K.lathe(F, 'shield_rim', [(bm_r, -0.03), (bm_r, 0.035), (r * 0.9, 0.04)], rim, M, segs=24, close_top=False)
    K.ball(F, 'boss', M @ V((0, 0, 0.04)), (r * 0.26, r * 0.26, r * 0.16), boss, M)
    return M


def sword(F, hand, d, L, w, blade, guard, grip, notch=True):
    d = V(d).normalized(); M = K.frame(hand, d, (1, 0, 0))
    K.box(F, 'blade', M @ V((0, 0, 0.07 + L / 2)), (w, w * 0.25, L), blade, M, taper=(0.25, 0.6))
    K.box(F, 'guard', M @ V((0, 0, 0.06)), (w * 0.8, w * 3.0, w * 0.55), guard, M, bevel=0.01)
    K.cyl(F, 'grip', hand - d * 0.06, hand + d * 0.05, w * 0.32, grip)
    K.ball(F, 'pommel', hand - d * 0.08, w * 0.5, guard)
    return M


def bony_hand(F, J, side, bone, grip=True):
    w = J['wrist_' + side]; d = J['fore_dir_' + side]
    K.ball(F, 'palm' + side, w + d * 0.04, 0.045, bone)


def bony_foot(F, J, side, B, bone):
    a = J['ankle_' + side]; t = J['toe_' + side]; h = J['heel_' + side]
    K.ball(F, 'heel' + side, V((h.x + 0.03, h.y, 0.035)), (0.05, 0.04, 0.035), bone)
    for k, s in ((0, 0.0), (1, 0.045), (2, -0.045)):
        tip = V((t.x - 0.02 * abs(k), t.y + s * 1.2, 0.02))
        K.tube(F, 'toe%s%d' % (side, k), [a + V((0.02, s * 0.4, -0.01)), a.lerp(tip, 0.55) + V((0, s * 0.7, 0.01)), tip],
               [0.03, 0.022, 0.02], bone, subsurf=1)


# ---------------------------------------------------------------- units
def skeleton_warrior(F, B, pose=None):
    P = dict(lean=4, head_tilt=-6, arm_R=(35, 14, 75, 4), arm_L=(55, 30, 92, -12),
             leg_L=(24, 5, 4, 3), leg_R=(-16, 6, -4, 4))
    P.update(pose or {})
    J = K.pose_figure(B, P)
    chibi = B.head_r > 0.3
    bone = K.mat('bone', '#ddd6c0', 'bone', dark='#c2b9a0', light='#eee8d6', rough=0.7)
    sock = K.mat('socket', '#121218', 'eye', rough=0.9)
    eye = K.glow('jade_eye', '#46ffc4', 10.0)
    rust = K.mat('rust_iron', '#6f7178', 'iron', dark='#575960', light='#878992', metallic=0.3, rough=0.6)
    wood = K.mat('shield_wood', '#86603e', 'wood', dark='#694a2e', light='#9a7250', scale=7)
    cloth = K.mat('tabard', '#7a3030', 'cloth', dark='#5a2226', light='#8e3a38')
    leather = K.mat('leather', '#5a4230', 'leather')
    steel = K.mat('blade', '#b2b6bd', 'steel', dark='#8c9099', light='#d0d4da', metallic=0.6, rough=0.4)
    bk = 1.0 if chibi else 0.8                          # bone thickness
    # spine, ribs, pelvis
    T = K.frame(J['chest'], J['neck'] - J['pelvis'], (1, 0, 0))
    K.tube(F, 'spine', [J['pelvis'], J['belly'], J['chest'], J['neck']], [0.05 * bk] * 4, bone, subsurf=1)
    ca, cb = 0.15 * (1.05 if chibi else 1.0), 0.19 * (1.05 if chibi else 1.0)
    nr = 3 if chibi else 4
    for i in range(nr):
        z = 0.07 - i * B.torso * (0.17 if chibi else 0.13); k = 1.0 - i * 0.1
        for s in (1, -1):
            pts = [T @ V((ca * k * math.cos(math.radians(180 - t * 30)), s * cb * k * math.sin(math.radians(180 - t * 30)),
                          z - 0.04 * t / 5)) for t in range(6)]
            K.tube(F, 'rib%d%s' % (i, 'L' if s > 0 else 'R'), pts, [0.042 * bk] * 6, bone, subsurf=1)
    K.box(F, 'sternum', T @ V((ca * 0.95, 0, -B.torso * 0.12)), (0.05, 0.08, B.torso * 0.34), bone, T, bevel=0.015)
    Pm = K.frame(J['pelvis'], J['neck'] - J['pelvis'], (1, 0, 0))
    K.ball(F, 'pelvis', J['pelvis'], (0.11, 0.17, 0.08), bone, Pm)
    # limbs
    for s in 'LR':
        K.ball(F, 'shoulder' + s, J['shoulder_' + s], 0.075 * bk, bone)
        K.bone_seg(F, 'humerus' + s, J['shoulder_' + s], J['elbow_' + s], 0.042 * bk, bone)
        K.bone_seg(F, 'radius' + s, J['elbow_' + s], J['wrist_' + s], 0.038 * bk, bone)
        K.ball(F, 'fist' + s, J['hand_' + s], 0.06 * bk, bone)
        K.bone_seg(F, 'femur' + s, J['hip_' + s], J['knee_' + s], 0.046 * bk, bone)
        K.ball(F, 'kneecap' + s, J['knee_' + s] + V((0.035, 0, 0)), 0.055 * bk, bone)
        K.bone_seg(F, 'tibia' + s, J['knee_' + s], J['ankle_' + s], 0.042 * bk, bone)
        bony_foot(F, J, s, B, bone)
    # gear: belt and tabard scrap, helm, shield, sword
    K.lathe(F, 'belt', [(0.17, -0.03), (0.17, 0.03)], leather, K.frame(J['pelvis'] + V((0, 0, 0.07)), J['neck'] - J['pelvis']),
            close_top=False)
    tab = [(-0.1, 0.0), (0.1, 0.0), (0.11, -0.2), (0.06, -0.15), (0.03, -0.25), (-0.03, -0.18), (-0.07, -0.24), (-0.11, -0.17)]
    K.slab(F, 'tabard', tab, 0.025, cloth, K.frame(J['pelvis'] + V((0.15, 0, 0.07)), (1, 0, 0.12), (0, 1, 0)))
    H, hr = skull(F, J, B, bone, sock, eye)
    HM = H @ Matrix.Translation(V((-0.06 * hr, 0, 0.0)))
    K.lathe(F, 'helm', [(hr * 1.06, 0.12 * hr), (hr * 1.03, 0.4 * hr), (hr * 0.82, 0.78 * hr), (hr * 0.42, 1.0 * hr), (0, 1.06 * hr)],
            rust, HM, segs=20)
    K.lathe(F, 'helm_rim', [(hr * 1.12, 0.08 * hr), (hr * 1.12, 0.2 * hr)], rust, HM, segs=20, close_top=False)
    K.box(F, 'nasal', H @ V((hr * 1.0, 0, 0.0)), (0.035, 0.06, hr * 0.42), rust, H)
    wl = J['wrist_L']
    round_shield(F, wl + V((0.07, -0.02, 0.0)), V((1.0, -0.45, 0.08)), 0.27 if chibi else 0.3, wood, rust, rust)
    sword(F, J['hand_R'], V((0.75, -0.05, 0.62)), 0.5 if chibi else 0.6, 0.12, steel, rust, leather)
    return J


def stitch_ring(F, c, n, r, thread, glow_m=None, count=9, w=0.035):
    """a seam around a limb: a thin jade-glowing gap with dark cross stitches over it"""
    M = K.frame(c, n, (1, 0, 0))
    if glow_m is not None:
        K.lathe(F, 'seam', [(r * 1.01, -0.012), (r * 1.01, 0.012)], glow_m, M, segs=18, close_top=False)
    for k in range(count):
        t = 2 * math.pi * k / count
        p = M @ V((r * 1.04 * math.cos(t), r * 1.04 * math.sin(t), 0))
        T = K.frame(p, M.to_3x3() @ V((0, 0, 1)), M.to_3x3() @ V((math.cos(t), math.sin(t), 0)))
        K.box(F, 'stitch', p, (w * 0.6, w * 0.6, w * 2.2), thread, T)


def corpse_hulk(F, B0, pose=None):
    """a hunched brute made of a few big readable shapes: an egg of a torso, a small head sunk in front of it,
    huge forearms, stubby legs; patched skins sewn together with jade light in the seams"""
    chibi = B0.head_r > 0.3
    k = 1.0
    P = dict(arm_raise=0.0, step=0.0); P.update(pose or {})
    green = K.mat('hulk_green', '#7e8a6c', 'flesh', dark='#67725a', light='#8e9a7c', scale=6)
    pale = K.mat('hulk_pale', '#b9ad9a', 'flesh', dark='#9e9280', light='#c8bdaa', scale=6)
    purple = K.mat('hulk_purple', '#8a7488', 'skin', dark='#715f72', light='#9a8496', scale=6)
    thread = K.mat('thread', '#2a2224', 'leather', rough=0.9)
    seam = K.glow('jade_seam', '#3cffbe', 5.0)
    eye = K.glow('jade_eye', '#46ffc4', 10.0)
    dead = K.mat('dead_eye', '#d8dccc', 'eye', rough=0.5)
    sock = K.mat('socket', '#121218', 'eye', rough=0.9)
    tooth = K.mat('tooth', '#e6dcc0', 'bone', rough=0.6)
    iron = K.mat('staple', '#6d6a6e', 'iron', metallic=0.3, rough=0.5)
    rag = K.mat('rag', '#5e4b3a', 'cloth', dark='#4a3a2c', light='#6e5a46')
    leather = K.mat('leather', '#4a3828', 'leather')
    blade = K.mat('cleaver', '#a2a6ac', 'steel', dark='#80848c', light='#bec2c8', metallic=0.4, rough=0.45)
    rust = K.mat('cleaver_rust', '#7a5a44', 'iron', rough=0.8)
    wood = K.mat('handle', '#6a4a30', 'wood')
    if chibi:
        legH, torsoC, torsoR, headR, shY, shZ = 0.62, V((0.0, 0, 1.3)), (0.66, 0.74, 0.74), 0.4, 0.74, 1.66
    else:
        legH, torsoC, torsoR, headR, shY, shZ = 0.95, V((0.05, 0, 1.68)), (0.62, 0.7, 0.8), 0.24, 0.72, 2.12
    lean = math.radians(24)
    T = K.frame(torsoC, (math.sin(lean), 0, math.cos(lean)), (1, 0, 0))
    K.ball(F, 'torso', torsoC, torsoR, green, T, segs=24)
    # pale belly patch with a jade seam
    bc = T @ V((torsoR[0] * 0.55, 0, -torsoR[2] * 0.35))
    K.ball(F, 'belly', bc, (torsoR[0] * 0.5, torsoR[1] * 0.62, torsoR[2] * 0.48), pale, T)
    stitch_ring(F, bc + T.to_3x3() @ V((torsoR[0] * 0.32, 0, 0)), T.to_3x3() @ V((1, 0, 0.1)), torsoR[1] * 0.5, thread, seam, count=12)
    # head sunk into the front top
    hc = T @ V((torsoR[0] * 0.78, 0, torsoR[2] * 0.62))
    H = K.frame(hc, (0.1, 0, 1), (1, 0, 0)); hr = headR
    K.ball(F, 'head', hc, (hr * 1.0, hr * 1.02, hr * 0.95), purple, H)
    K.ball(F, 'jaw', H @ V((hr * 0.45, 0, -hr * 0.55)), (hr * 0.72, hr * 0.98, hr * 0.5), purple, H)
    for s_ in (1, -1):
        K.cyl(F, 'tusk', H @ V((hr * 0.95, s_ * hr * 0.42, -hr * 0.62)), H @ V((hr * 1.12, s_ * hr * 0.48, -hr * 0.05)), hr * 0.13,
              tooth, r2=0.005)
    K.ball(F, 'sock_R', H @ V((hr * 0.8, -hr * 0.36, hr * 0.12)), hr * 0.25, sock, H)
    K.ball(F, 'eye_R', H @ V((hr * 0.96, -hr * 0.36, hr * 0.12)), hr * 0.17, eye, H)
    K.ball(F, 'eye_L', H @ V((hr * 0.92, hr * 0.36, hr * 0.1)), hr * 0.16, dead, H)
    K.box(F, 'brow', H @ V((hr * 0.86, 0, hr * 0.4)), (hr * 0.34, hr * 1.5, hr * 0.22), purple, H, bevel=0.03)
    K.box(F, 'scalp_seam', H @ V((-hr * 0.05, 0, hr * 0.94)), (hr * 1.4, 0.035, 0.035), thread, H)
    # arms hang to the ground like an ape's: the far (left) one pale and sewn on; the near fist drags the cleaver
    J = {}
    for s_, side in ((-1, 'R'), (1, 'L')):
        sh = V((0.05, s_ * shY, shZ - (0.0 if side == 'R' else 0.08)))
        if side == 'R':
            el = sh + V((0.12, -0.16, -0.55)); wr = el + V((0.26, -0.02, -0.42 if chibi else -0.55))
        else:
            el = sh + V((0.14, 0.12, -0.55)); wr = el + V((0.18, 0.02, -0.5 if chibi else -0.62))
        K.ball(F, 'shoulder' + side, sh, 0.34 if chibi else 0.3, green)
        m_ = green if side == 'R' else pale
        K.tube(F, 'upper' + side, [sh, el], [0.25, 0.21], m_, 2)
        K.tube(F, 'fore' + side, [el, el.lerp(wr, 0.6), wr], [0.21, 0.3, 0.26], m_, 2)
        K.ball(F, 'fist' + side, wr + (wr - el).normalized() * 0.12, 0.26, m_)
        if side == 'L': stitch_ring(F, sh.lerp(el, 0.3), (el - sh).normalized(), 0.245, thread, seam)
        J['wrist_' + side] = wr; J['elbow_' + side] = el; J['shoulder_' + side] = sh
    # stubby legs and big feet
    for s_, side in ((-1, 'R'), (1, 'L')):
        hp = V((-0.05, s_ * 0.36, legH + 0.05)); kn = V((0.12 + (P['step'] if side == 'L' else -P['step']), s_ * 0.44, legH * 0.55))
        an = V((0.04, s_ * 0.46, 0.14))
        m_ = purple if side == 'L' else green
        K.tube(F, 'thigh' + side, [hp, kn], [0.3, 0.25], m_, 2)
        K.tube(F, 'shin' + side, [kn, an], [0.25, 0.2], m_, 2)
        K.ball(F, 'foot' + side, V((an.x + 0.14, an.y, 0.1)), (0.26, 0.2, 0.11), m_)
        for kk in (-1, 0, 1):
            K.ball(F, 'toe', V((an.x + 0.36, an.y + kk * 0.09, 0.07)), 0.065, m_)
    # belt with a ragged loincloth
    Bf = K.frame(V((0.02, 0, legH + 0.12)), (math.sin(lean) * 0.5, 0, 1))
    K.lathe(F, 'belt', [(0.62 if chibi else 0.55, -0.07), (0.66 if chibi else 0.58, 0.07)], leather, Bf, close_top=False)
    rg = [(-0.26, 0.0), (0.26, 0.0), (0.28, -0.42), (0.14, -0.32), (0.05, -0.5), (-0.05, -0.36), (-0.15, -0.48), (-0.27, -0.34)]
    K.slab(F, 'loin', rg, 0.035, rag, K.frame(V((0.6 if chibi else 0.52, 0, legH + 0.12)), (1, 0, 0.15), (0, 1, 0)))
    for kk in range(3):
        p = T @ V((torsoR[0] * 0.2, -torsoR[1] * 0.97, torsoR[2] * (0.35 - kk * 0.25)))
        K.box(F, 'staple', p, (0.05, 0.03, 0.16), iron, K.frame(p, (0, -1, 0), (1, 0, 0)))
    # the cleaver, dragged point-down in front of the near fist
    wr = J['wrist_R']; d = V((0.55, -0.12, -0.83)).normalized()
    hand = wr + (wr - J['elbow_R']).normalized() * 0.1
    K.cyl(F, 'handle', hand - d * 0.2, hand + d * 0.18, 0.05, wood)
    M = K.frame(hand + d * 0.18, d, (1, 0, 0))           # local z along the handle, local x forward
    L = 0.62 if chibi else 0.72
    bl = [(-0.08, 0.0), (0.5, 0.0), (0.56, L), (0.34, L + 0.08), (-0.06, L - 0.02)]
    K.slab(F, 'cleaver', [(x, y) for x, y in bl], 0.04, blade, M @ Matrix.Rotation(math.radians(-90), 4, 'X'))
    K.ball(F, 'rust', M @ V((0.25, 0.0, L * 0.55)), (0.1, 0.04, 0.12), rust, M)
    J['pelvis'] = V((0, 0, legH))
    return J


def wraith(F, B, pose=None):
    chibi = B.head_r > 0.3
    P = dict(lean=10, head_tilt=-6, arm_R=(70, 20, 120, 4), arm_L=(55, 18, 95, 6), leg_L=(0, 0, 0, 0), leg_R=(0, 0, 0, 0))
    P.update(pose or {})
    J = K.pose_figure(B, P)
    lift = 0.32 if chibi else 0.4                    # floats above the ground
    for k in list(J):
        if isinstance(J[k], V) and not k.startswith('fore_dir') and k != 'head_up': J[k] = J[k] + V((0, 0, lift))
    cloak = K.mat('wraith_cloak', '#3e5a5e', 'cloth', dark='#2c4448', light='#4f6e70', scale=5)
    inner = K.mat('wraith_void', '#06080a', 'eye', rough=1.0)
    eye = K.glow('jade_eye', '#46ffc4', 12.0)
    bone = K.mat('bone', '#ddd6c0', 'bone', dark='#c2b9a0', light='#eee8d6', rough=0.7)
    wood = K.mat('scythe_wood', '#3b3232', 'wood')
    smoke = K.mat('smoke', '#7fa6a2', 'cloth', dark='#6a908c', light='#94bab6', emit='#5ad8b8', emit_k=0.6)
    bladeg = K.glow('scythe_blade', '#c8fff0', 5.0)
    r = B.r
    base = V((J['pelvis'].x - 0.02, 0, lift - (0.05 if chibi else 0.1)))
    top = J['neck'].z - 0.04
    Mr = K.frame(base, (0.1, 0, 1), (1, 0, 0))
    L = top - base.z
    K.lathe(F, 'robe', [(0.36 if chibi else 0.38, 0.0), (0.3, L * 0.35), (0.24, L * 0.75), (0.16, L)], cloak, Mr,
            segs=22, jag=(0.22, 7, 3))
    for k, (dx, dy, ln) in enumerate(((-0.12, 0.1, 0.36), (0.06, -0.14, 0.42), (-0.2, -0.04, 0.3), (0.14, 0.12, 0.26))):
        a = base + V((dx, dy, 0.02))
        K.tube(F, 'wisp%d' % k, [a, a + V((-0.08, 0, -ln * 0.5)), a + V((-0.2, 0, -ln))], [0.07, 0.045, 0.012], smoke, 2)
    # hood with a dark opening and two eyes
    hr = B.head_r * 1.08; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
    K.ball(F, 'hood', H @ V((-hr * 0.08, 0, hr * 0.05)), (hr * 1.05, hr * 0.98, hr * 1.05), cloak, H)
    K.cyl(F, 'peak', H @ V((-hr * 0.5, 0, hr * 0.6)), H @ V((-hr * 1.1, 0, hr * 1.25)), hr * 0.42, cloak, r2=0.01)
    K.ball(F, 'void', H @ V((hr * 0.62, 0, -hr * 0.1)), (hr * 0.5, hr * 0.68, hr * 0.72), inner, H)
    for s in (1, -1):
        K.ball(F, 'eye', H @ V((hr * 1.08, s * hr * 0.26, -hr * 0.05)), (hr * 0.08, hr * 0.12, hr * 0.17), eye, H)
    # sleeves with bony hands
    for s in 'LR':
        K.tube(F, 'sleeve' + s, [J['shoulder_' + s], J['elbow_' + s], J['wrist_' + s]],
               [r['shoulder'] * 1.3, r['elbow'] * 1.5, r['wrist'] * 2.4], cloak, 2)
        K.ball(F, 'hand' + s, J['hand_' + s] + J['fore_dir_' + s] * 0.04, 0.055, bone)
    # scythe: shaft through both hands, pale glowing blade at the top
    hR, hL = J['hand_R'], J['hand_L']
    d = (hL - hR); d = (d + V((0, 0, 0.9))).normalized() if d.length < 0.15 else d.normalized()
    d = V((0.25, 0.05, 1.0)).normalized()
    a = hR - d * (0.55 if chibi else 0.7); b = hR + d * (1.05 if chibi else 1.25)
    K.cyl(F, 'shaft', a, b, 0.032, wood)
    M = K.frame(b, V((0, -1, 0)), (1, 0, 0))            # local x forward, local y up
    k = 1.0 if chibi else 1.2
    outer = [(0.0, 0.06), (0.28, 0.13), (0.52, 0.1), (0.72, -0.02), (0.84, -0.22)]
    inner = [(0.66, -0.1), (0.45, -0.03), (0.2, -0.05), (0.0, -0.07)]
    pts = [(x * k, y * k) for x, y in outer + inner]
    K.slab(F, 'blade', pts, 0.03, bladeg, M)
    return J


def frost_paladin(F, B, pose=None):
    chibi = B.head_r > 0.3
    P = dict(lean=2, head_tilt=0, arm_R=(95, 22, 150, 10), arm_L=(30, 24, 85, -6), leg_L=(20, 6, 2, 3), leg_R=(-14, 6, -4, 3))
    P.update(pose or {})
    J = K.pose_figure(B, P)
    plate = K.mat('plate', '#9fb0c8', 'steel', dark='#7f90aa', light='#c2cfe0', metallic=0.5, rough=0.35)
    enamel = K.mat('enamel', '#5a7eb4', 'steel', dark='#46679a', light='#7298cc', metallic=0.3, rough=0.4)
    white = K.mat('tabard_w', '#e8e6e0', 'cloth', dark='#cfccc4', light='#f6f4ee')
    gold = K.mat('gold', '#d9a93c', 'gold', dark='#b0832a', light='#f0c860', metallic=0.5, rough=0.35)
    slit = K.mat('slit', '#0e1016', 'eye')
    leather = K.mat('leather', '#4a3828', 'leather')
    r = B.r
    K.body(F, J, B, dict(torso=plate, upper=plate, fore=plate, hand=plate, thigh=plate, shin=plate),
           torso_r=[(r['pelvis'] * 1.25, r['pelvis'] * 1.1), r['belly'] * 1.15, (r['chest'] * 1.25, r['chest'] * 1.15), r['neck'] * 1.4],
           arm_r=[r['shoulder'] * 1.2, r['elbow'] * 1.25, r['wrist'] * 1.35], leg_r=[r['hip'] * 1.15, r['knee'] * 1.25, r['ankle'] * 1.35])
    K.boots(F, J, B, plate, h=0.11)
    up = (J['neck'] - J['pelvis']).normalized()
    # breastplate, tabard with a gold sun, belt
    K.ball(F, 'breast', J['chest'] + V((0.04, 0, -0.02)), (r['chest'] * 1.2, r['chest'] * 1.3, r['chest'] * 1.05), enamel,
           K.frame(J['chest'], up))
    tw = r['chest'] * 1.1
    tab = [(-tw, 0.0), (tw, 0.0), (tw * 0.95, -B.torso * 0.95), (0, -B.torso * 1.1), (-tw * 0.95, -B.torso * 0.95)]
    Mt = K.frame(J['chest'] + V((r['chest'] * 1.28, 0, 0.06)), (1, 0, 0.08), (0, 1, 0))
    K.slab(F, 'tabard', tab, 0.025, white, Mt)
    sun_c = Mt @ V((0, -B.torso * 0.35, 0.02))
    K.cyl(F, 'sun', sun_c, sun_c + Mt.to_3x3() @ V((0, 0, 0.03)), tw * 0.42, gold, segs=16)
    K.lathe(F, 'belt', [(r['pelvis'] * 1.35, -0.035), (r['pelvis'] * 1.35, 0.035)], leather,
            K.frame(J['pelvis'] + up * 0.1, up), close_top=False)
    for s in 'LR':
        K.ball(F, 'pauldron' + s, J['shoulder_' + s] + V((0, 0, 0.05)), (r['shoulder'] * 2.0, r['shoulder'] * 1.9, r['shoulder'] * 1.4), enamel)
    # great helm with a visor slit and a gold cross, plume
    hr = B.head_r * 1.02; H = K.frame(J['head'], J['head_up'], (1, 0, 0))
    K.lathe(F, 'helm', [(hr * 0.94, -hr * 0.98), (hr * 1.02, -hr * 0.35), (hr * 1.02, hr * 0.25), (hr * 0.86, hr * 0.72),
                        (hr * 0.5, hr * 0.95), (0, hr * 1.02)], plate, H, segs=22)
    K.lathe(F, 'helm_band', [(hr * 1.05, hr * 0.12), (hr * 1.05, hr * 0.3)], enamel, H, segs=22, close_top=False)
    K.box(F, 'visor', H @ V((hr * 0.97, 0, hr * 0.0)), (0.05, hr * 1.1, hr * 0.14), slit, H)
    K.box(F, 'visor_v', H @ V((hr * 0.99, 0, -hr * 0.3)), (0.05, hr * 0.16, hr * 0.55), slit, H)
    K.box(F, 'crest', H @ V((-hr * 0.05, 0, hr * 0.98)), (hr * 1.1, 0.05, hr * 0.22), gold, H, bevel=0.015)
    K.tube(F, 'plume', [H @ V((hr * 0.2, 0, hr * 0.78)), H @ V((-hr * 0.4, 0, hr * 1.05)), H @ V((-hr * 1.0, 0, hr * 0.75)),
                        H @ V((-hr * 1.25, 0, hr * 0.2))], [0.06, 0.08, 0.07, 0.03], white, 2)
    # heater shield on the left arm (the near side: the living face left), mace in the right hand
    wl = J['wrist_L']
    sh = [(0.0, 0.42), (0.3, 0.38), (0.32, 0.0), (0.2, -0.3), (0.0, -0.46), (-0.2, -0.3), (-0.32, 0.0), (-0.3, 0.38)]
    k = 0.92 if chibi else 1.05
    sh = [(x * k, y * k) for x, y in sh]
    Ms = K.frame(wl + V((0.08, 0.06, 0.0)), V((1, 0.55, 0.05)), (0, 0, 1))
    Ms = Ms @ Matrix.Rotation(math.radians(90), 4, 'Z')
    K.slab(F, 'shield', sh, 0.05, white, Ms, bevel=0.01)
    K.slab(F, 'shield_rim', [(x * 1.06, y * 1.06) for x, y in sh], 0.035, enamel, Ms @ Matrix.Translation(V((0, 0, -0.012))))
    sc_ = Ms @ V((0, 0.05, 0.03))
    K.cyl(F, 'shield_sun', sc_, Ms @ V((0, 0.05, 0.06)), 0.11 * k, gold, segs=16)
    for a in range(8):
        t = a * math.pi / 4
        K.box(F, 'ray', Ms @ V((0.17 * k * math.cos(t), 0.05 + 0.17 * k * math.sin(t), 0.045)), (0.05, 0.11 * k, 0.02), gold,
              Ms @ Matrix.Rotation(t - math.pi / 2, 4, 'Z'))
    hR = J['hand_R']; d = V((0.25, 0.0, 0.97)).normalized()
    K.cyl(F, 'mace_shaft', hR - d * 0.12, hR + d * (0.5 if chibi else 0.62), 0.04, leather)
    mh = hR + d * (0.58 if chibi else 0.7)
    K.ball(F, 'mace_head', mh, 0.11, gold)
    for a in range(6):
        t = a * math.pi / 3
        K.box(F, 'flange', mh + V((0.1 * math.cos(t), 0.1 * math.sin(t), 0)), (0.07, 0.07, 0.2), plate,
              K.frame(mh, d, (math.cos(t), math.sin(t), 0)))
    return J


def holy_sister(F, B, pose=None):
    chibi = B.head_r > 0.3
    P = dict(lean=0, head_tilt=-6, arm_L=(45, 16, 100, -4), arm_R=(30, 14, 80, 14), leg_L=(6, 4, 2, 2), leg_R=(-6, 4, -2, 2))
    P.update(pose or {})
    J = K.pose_figure(B, P)
    habit = K.mat('habit', '#dad6cc', 'cloth', dark='#bdb8ac', light='#ebe8e0')
    grey = K.mat('scapular', '#7c7f8a', 'cloth', dark='#62656f', light='#8e919c')
    veil = K.mat('veil', '#3e424e', 'cloth', dark='#2e313b', light='#4c505c')
    skin = K.mat('skin', '#e9c4a4', 'skin', dark='#d4a888', light='#f4d6ba', scale=2)
    eye = K.mat('eye_dark', '#2a2028', 'eye')
    gold = K.mat('gold', '#d9a93c', 'gold', dark='#b0832a', light='#f0c860', metallic=0.5, rough=0.35)
    iron = K.mat('lantern_iron', '#3a3a40', 'iron', metallic=0.3, rough=0.5)
    flame = K.glow('lantern_flame', '#ffc46a', 9.0, cls='lantern')
    book = K.mat('book', '#6a2228', 'leather', dark='#521a1f', light='#7c2a30')
    r = B.r
    up = V((0, 0, 1))
    # habit: a long robe from the chest to the ground, scapular panel over it
    base = V((J['pelvis'].x, 0, 0.0))
    top = J['chest'].z + 0.05
    Mr = K.frame(base, up, (1, 0, 0))
    rb = 0.34 if chibi else 0.36
    K.lathe(F, 'habit', [(rb, 0.0), (rb * 0.85, top * 0.3), (r['chest'] * 1.2, top * 0.75), (r['neck'] * 1.6, top)], habit, Mr, segs=22,
            jag=(0.02, 9, 5))
    sc = [(-0.11, 0.0), (0.11, 0.0), (0.12, -top * 0.88), (-0.12, -top * 0.88)]
    K.slab(F, 'scapular', sc, 0.02, grey, K.frame(V((J['chest'].x + r['chest'] * 1.12, 0, top - 0.04)), (1, 0, 0.04), (0, 1, 0)))
    # sleeves and hands
    for s in 'LR':
        K.tube(F, 'sleeve' + s, [J['shoulder_' + s], J['elbow_' + s], J['wrist_' + s]],
               [r['shoulder'] * 1.3, r['elbow'] * 1.5, r['wrist'] * 2.2], habit, 2)
        K.ball(F, 'hand' + s, J['hand_' + s], r['wrist'] * 1.3, skin)
    # head: face, white wimple, dark veil falling down the back
    H, hr = K.face(F, J, B, skin, eye, eye_y=0.3, eye_z=-0.02, eye_r=0.12)
    K.ball(F, 'wimple', H @ V((-hr * 0.05, 0, -hr * 0.92)), (hr * 0.82, hr * 0.95, hr * 0.34), habit, H)
    K.ball(F, 'veil', H @ V((-hr * 0.22, 0, hr * 0.12)), (hr * 1.08, hr * 1.12, hr * 1.1), veil, H)
    K.ball(F, 'band', H @ V((hr * 0.12, 0, hr * 0.45)), (hr * 0.95, hr * 1.06, hr * 0.32), habit, H)
    K.tube(F, 'veil_back', [H @ V((-hr * 0.6, 0, 0)), V((J['chest'].x - r['chest'] * 1.2, 0, J['chest'].z - 0.1)),
                            V((J['belly'].x - r['belly'] * 1.5, 0, J['belly'].z - 0.2))], [(hr * 0.9, hr * 0.5), (0.24, 0.12), (0.2, 0.06)], veil, 2)
    # gold sun pendant, lantern in the near (left) hand, book in the other
    pc = J['chest'] + V((r['chest'] * 1.15, 0, -0.02))
    K.cyl(F, 'pendant', pc, pc + V((0.03, 0, 0)), 0.06, gold, segs=14)
    hL = J['hand_L']; lc = hL + V((0.0, 0.0, -0.2))
    K.cyl(F, 'lantern_bail', hL, lc + V((0, 0, 0.12)), 0.012, iron)
    Ml = K.frame(lc, (0, 0, 1))
    K.lathe(F, 'lantern_cap', [(0.09, 0.08), (0.03, 0.15)], iron, Ml, segs=10)
    K.lathe(F, 'lantern_base', [(0.09, -0.12), (0.09, -0.09)], iron, Ml, segs=10)
    K.ball(F, 'lantern_glow', lc, (0.07, 0.07, 0.09), flame)
    for a in range(4):
        t = a * math.pi / 2 + math.pi / 4
        K.cyl(F, 'lantern_bar', lc + V((0.08 * math.cos(t), 0.08 * math.sin(t), -0.1)), lc + V((0.08 * math.cos(t), 0.08 * math.sin(t), 0.09)), 0.012, iron)
    hR = J['hand_R']
    K.box(F, 'book', hR + V((0.04, 0, 0.04)), (0.13, 0.05, 0.17), book, K.frame(hR, (0, 0, 1), (1, 0, 0)), bevel=0.01)
    K.box(F, 'book_gold', hR + V((0.07, 0.03, 0.04)), (0.06, 0.01, 0.08), gold)
    return J


def militia_recruit(F, B, pose=None):
    chibi = B.head_r > 0.3
    P = dict(lean=-6, head_tilt=4, crouch=0.04, arm_L=(70, 14, 95, 6), arm_R=(42, 20, 85, 10),
             leg_L=(16, 11, -2, 9), leg_R=(-16, 11, -8, 9))
    P.update(pose or {})
    J = K.pose_figure(B, P)
    jacket = K.mat('quilt', '#a88d5e', 'cloth', dark='#8c7349', light='#bba06e', scale=9)
    trousers = K.mat('trousers', '#5d4c3c', 'cloth', dark='#4a3c30', light='#6c5a48')
    boot = K.mat('boot', '#3e2e24', 'leather')
    skin = K.mat('skin', '#e2b48e', 'skin', dark='#c99874', light='#efc6a2', scale=2)
    eye = K.mat('eye_dark', '#2a2028', 'eye')
    white = K.mat('eye_white', '#f2efe8', 'eye')
    fur = K.mat('fur', '#7b6650', 'fur', dark='#5f4e3c', light='#927c62', scale=12)
    wood = K.mat('fork_wood', '#8a6a44', 'wood', dark='#6e5434', light='#9c7c52')
    iron = K.mat('fork_iron', '#6e6c70', 'iron', metallic=0.3, rough=0.55)
    belt = K.mat('belt', '#3a2a20', 'leather')
    brow = K.mat('brow', '#4a3426', 'hair')
    r = B.r
    K.body(F, J, B, dict(torso=jacket, upper=jacket, fore=jacket, hand=skin, thigh=trousers, shin=trousers),
           torso_r=[(r['pelvis'] * 1.55, r['pelvis'] * 1.4), r['belly'] * 1.5, (r['chest'] * 1.45, r['chest'] * 1.35), r['neck'] * 1.2],
           arm_r=[r['shoulder'] * 1.5, r['elbow'] * 1.55, r['wrist'] * 1.4], leg_r=[r['hip'] * 1.4, r['knee'] * 1.4, r['ankle'] * 1.4])
    K.boots(F, J, B, boot, h=0.14, w=r['ankle'] * 3.0)
    up = (J['neck'] - J['pelvis']).normalized()
    K.lathe(F, 'belt', [(r['pelvis'] * 1.62, -0.03), (r['pelvis'] * 1.62, 0.03)], belt, K.frame(J['pelvis'] + up * 0.12, up), close_top=False)
    K.lathe(F, 'jacket_skirt', [(r['pelvis'] * 1.75, -0.17), (r['pelvis'] * 1.6, 0.06)], jacket, K.frame(J['pelvis'] + up * 0.06, up),
            close_top=False)
    H, hr = K.face(F, J, B, skin, eye, white=white, eye_y=0.32, eye_z=-0.02, eye_r=0.16, brow=brow)
    K.ball(F, 'mouth', H @ V((hr * 0.93, 0, -hr * 0.45)), (hr * 0.05, hr * 0.12, hr * 0.07), eye, H)
    # fur cap with ear flaps
    K.lathe(F, 'cap', [(hr * 1.06, hr * 0.32), (hr * 1.04, hr * 0.62), (hr * 0.8, hr * 0.98), (0, hr * 1.06)], fur,
            H @ Matrix.Translation(V((-hr * 0.06, 0, 0))), segs=18)
    for s in (1, -1):
        K.ball(F, 'flap', H @ V((-hr * 0.1, s * hr * 0.92, -hr * 0.2)), (hr * 0.35, hr * 0.16, hr * 0.45), fur, H)
    # pitchfork held out in front with both hands, pointing at the foe
    hL, hR = J['hand_L'], J['hand_R']
    d = (hL - hR).normalized()
    a = hR - d * (0.25 if chibi else 0.3); b = hL + d * (0.55 if chibi else 0.75)
    K.cyl(F, 'shaft', a, b, 0.03, wood)
    M = K.frame(b, d, (0, 0, 1))
    K.box(F, 'fork_bar', b, (0.2, 0.04, 0.04), iron, M)
    for k in (-1, 0, 1):
        t0 = M @ V((k * 0.09, 0, 0)); t1 = M @ V((k * 0.09 * 1.1, 0, 0.3 if chibi else 0.36))
        K.cyl(F, 'tine', t0, t1, 0.018, iron, r2=0.006)
    return J


def necromancer(F, B, pose=None, look='jade'):
    chibi = B.head_r > 0.3
    P = dict(lean=2, head_tilt=-4, arm_R=(30, 42, 60, 40), arm_L=(30, 20, 70, 10), leg_L=(6, 4, 2, 2), leg_R=(-6, 4, -2, 2))
    P.update(pose or {})
    B = B.scaled(1.12)
    J = K.pose_figure(B, P)
    if look == 'jade':
        robe = K.mat('n_robe', '#2c2c36', 'cloth', dark='#22222a', light='#3a3a46')
        trim = K.mat('n_trim', '#1d5650', 'cloth', dark='#16423e', light='#246a62')
        glowc = '#46ffc4'
    else:
        robe = K.mat('m_robe', '#3a4468', 'cloth', dark='#2e3656', light='#48527a')
        trim = K.mat('m_trim', '#9aa6c6', 'cloth', dark='#8290b2', light='#b2bcd8')
        glowc = '#c69cff'
    bone = K.mat('bone', '#ddd6c0', 'bone', dark='#c2b9a0', light='#eee8d6', rough=0.7)
    void = K.mat('wraith_void', '#06080a', 'eye', rough=1.0)
    skin = K.mat('pale_skin_' + look, '#c9c6c2' if look == 'jade' else '#d6c8cc', 'skin', scale=2)
    eye = K.glow('n_eye_' + look, glowc, 12.0)
    gem = K.glow('n_gem_' + look, glowc, 7.0)
    wood = K.mat('staff_wood', '#3a2e2a' if look == 'jade' else '#5a5c6c', 'wood')
    silver = K.mat('silver', '#c8ccd8', 'steel', dark='#a4a8b8', light='#e2e6ee', metallic=0.4, rough=0.35)
    hair = K.mat('hair_silver', '#aeb4d4', 'hair', dark='#8e94b8', light='#c6cae4', scale=10)
    r = B.r
    up = V((0, 0, 1))
    base = V((J['pelvis'].x - 0.02, 0, 0.0)); top = J['neck'].z - 0.02
    Mr = K.frame(base, up, (1, 0, 0))
    rb = 0.42 if chibi else 0.44
    K.lathe(F, 'robe', [(rb, 0.0), (rb * 0.8, top * 0.3), (r['chest'] * 1.3, top * 0.74), (r['neck'] * 1.8, top)], robe, Mr, segs=24,
            jag=(0.09, 8, 11))
    K.lathe(F, 'hem', [(rb * 1.02, 0.02), (rb * 0.95, 0.12)], trim, Mr, segs=24, close_top=False)
    st_ = [(-0.05, 0.0), (0.05, 0.0), (0.09, -(top - 0.1)), (-0.09, -(top - 0.1))]
    K.slab(F, 'stripe', st_, 0.02, trim, K.frame(V((J['chest'].x + r['chest'] * 1.3, 0, top - 0.02)), (1, 0, -0.18), (0, 1, 0)))
    K.lathe(F, 'sash', [(r['belly'] * 1.45, -0.04), (r['belly'] * 1.42, 0.04)], trim, K.frame(J['belly'] + V((0, 0, -0.02)), up), close_top=False)
    K.ball(F, 'sash_gem', J['belly'] + V((r['belly'] * 1.42, 0, -0.02)), 0.045, gem)
    for s in 'LR':
        K.tube(F, 'sleeve' + s, [J['shoulder_' + s], J['elbow_' + s], J['wrist_' + s]],
               [r['shoulder'] * 1.35, r['elbow'] * 1.6, r['wrist'] * 2.6], robe, 2)
        K.ball(F, 'hand' + s, J['hand_' + s] + J['fore_dir_' + s] * 0.03, r['wrist'] * 1.25, skin)
    hr = B.head_r
    H = K.frame(J['head'], J['head_up'], (1, 0, 0))
    # hood with a dark opening and glowing eyes (both looks)
    K.ball(F, 'hood', H @ V((-hr * 0.1, 0, hr * 0.04)), (hr * 1.08, hr * 1.0, hr * 1.08), robe if look == 'jade' else trim, H)
    K.ball(F, 'void', H @ V((hr * 0.6, 0, -hr * 0.12)), (hr * 0.52, hr * 0.68, hr * 0.7), void, H)
    for s in (1, -1):
        K.ball(F, 'eye', H @ V((hr * 1.06, s * hr * 0.26, -hr * 0.06)), (hr * 0.08, hr * 0.12, hr * 0.15), eye, H)
    if look == 'jade':
        # bone-plate mantle, crown of bone spikes
        for k in range(9):
            t = math.radians(-120 + k * 30)
            p = J['neck'] + V((r['chest'] * 1.05 * math.cos(t), r['chest'] * 1.45 * math.sin(t), -0.1))
            K.ball(F, 'plate%d' % k, p, (0.11, 0.08, 0.05), bone, K.frame(p, (math.cos(t) * 0.6, math.sin(t) * 0.6, 1)))
        for k in range(5):
            t = math.radians(-60 + k * 30)
            b0 = H @ V((hr * 0.7 * math.cos(t) - hr * 0.15, hr * 0.85 * math.sin(t), hr * 0.62))
            K.cyl(F, 'spike%d' % k, b0, b0 + H.to_3x3() @ V((0.02, 0, hr * (0.75 if k == 2 else 0.55))), 0.05, bone, r2=0.004)
    else:
        # silver mantle and a standing crescent crown behind the hood
        K.lathe(F, 'mantle', [(r['chest'] * 1.75, -0.16), (r['neck'] * 2.2, 0.02)], silver,
                K.frame(J['neck'] + V((0, 0, -0.02)), (0, 0, 1)), segs=20)
        cc = H @ V((-hr * 0.35, 0, hr * 1.05))
        cres = [(0.34 * math.cos(t), 0.34 * math.sin(t)) for t in np.linspace(-0.25, math.pi + 0.25, 15)] + \
               [(0.25 * math.cos(t), 0.12 + 0.2 * math.sin(t)) for t in np.linspace(math.pi + 0.1, -0.1, 13)]
        Mc = K.frame(cc, V((0.45, -1, 0.1)), (0, 0, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Z')
        K.slab(F, 'crown', [(x, y - 0.12) for x, y in cres], 0.035, silver, Mc)
        K.ball(F, 'crown_gem', cc + V((0.0, 0, -0.02)), 0.05, gem)
    # staff in the right hand (near side): jade skull and crystal, or a crescent with a hanging orb
    hR = J['hand_R']; d = V((0.08, 0.0, 1.0)).normalized()
    L1 = 1.4 if chibi else 1.6
    a = V((hR.x + 0.02, hR.y, 0.04)); b = hR + d * L1
    K.cyl(F, 'staff', a, b, 0.035, wood)
    if look == 'jade':
        sk = b + V((0, 0, 0.1))
        K.ball(F, 'staff_skull', sk, (0.12, 0.11, 0.11), bone)
        for s in (1, -1):
            K.ball(F, 'staff_eye', sk + V((0.1, s * 0.045, 0.0)), 0.03, eye)
        K.ball(F, 'crystal', sk + V((0, 0, 0.2)), (0.07, 0.07, 0.13), gem)
        for k in range(3):
            t = k * 2.1
            K.cyl(F, 'prong%d' % k, sk + V((0.08 * math.cos(t), 0.08 * math.sin(t), 0.05)),
                  sk + V((0.06 * math.cos(t), 0.06 * math.sin(t), 0.28)), 0.016, bone, r2=0.004)
    else:
        cc = b + V((0, 0, 0.18))
        cres = [(0.24 * math.cos(t), 0.24 * math.sin(t)) for t in np.linspace(-1.9, 1.9, 13)] + \
               [(0.06 + 0.17 * math.cos(t), 0.17 * math.sin(t)) for t in np.linspace(1.5, -1.5, 11)]
        K.slab(F, 'crescent', cres, 0.035, silver, K.frame(cc, (0, -1, 0), (0, 0, 1)) @ Matrix.Rotation(math.radians(90), 4, 'Z'))
        K.cyl(F, 'orb_chain', cc + V((0, 0, 0.05)), cc + V((0, 0, -0.12)), 0.008, silver)
        K.ball(F, 'orb', cc + V((0, 0, -0.16)), 0.07, gem)
    return J


UNITS = {
    # name: (builder, canvas w, h, cx, foot, facing)
    'warrior': (skeleton_warrior, 52, 60, 24, 55, 'right'),
    'hulk': (corpse_hulk, 84, 84, 34, 78, 'right'),
    'wraith': (wraith, 60, 68, 26, 63, 'right'),
    'paladin': (frost_paladin, 56, 64, 28, 59, 'left'),
    'sister': (holy_sister, 52, 60, 26, 55, 'left'),
    'recruit': (militia_recruit, 60, 60, 30, 55, 'left'),
    'necromancer': (necromancer, 72, 92, 30, 86, 'right'),
    'necromancer_moon': (lambda F, B, pose=None: necromancer(F, B, pose, 'moon'), 72, 92, 30, 86, 'right'),
}
SCALE = {   # pixel-size multiplier per unit and body, so each new sprite stands about as tall as the one it replaces
    ('paladin', 'chibi'): 1.08, ('necromancer', 'chibi'): 1.2, ('necromancer_moon', 'chibi'): 1.18,
    ('necromancer', 'tall'): 1.02, ('necromancer_moon', 'tall'): 1.02, ('wraith', 'tall'): 0.88, ('hulk', 'tall'): 0.95,
}


# ---------------------------------------------------------------- render setup
def sprite_camera(sc, w, h, cx, foot, S, k=1.0):
    e = math.radians(ELEV); PPU = K.PPU * k
    v = V((0, math.cos(e), -math.sin(e))); right = V((1, 0, 0)); up = V((0, math.sin(e), math.cos(e)))
    C = right * ((w / 2 - cx) / PPU) + up * ((foot - h / 2) / PPU) - v * 30
    cam = stage.camera(sc, tuple(C), tuple(C + v), ortho=w / PPU)
    sc.render.resolution_x, sc.render.resolution_y = w * S, h * S
    return cam


def sprite_lights(sc):
    stage.world_sky(sc, zenith='#1a2236', horizon='#2c3650', strength=0.9, ground='#161b24')
    def sun(d, e, col, name, group, ang):
        o = stage.sun(sc, (0, 0, 0), e, col, angle_deg=ang, group=group, name=name)
        o.rotation_euler = V(d).normalized().to_track_quat('Z', 'Y').to_euler()
    sun((-0.55, -0.85, 0.95), 4.2, '#dfe6f8', 'key', 'moon', 3)       # from the camera's left, above, in front
    sun((0.7, 1.0, 0.55), 2.6, '#a8bff2', 'rim', 'sky', 4)           # rim from behind on the right
    sun((0.8, -0.9, 0.15), 0.7, '#8494c4', 'fill', 'sky', 10)        # low fill from the right front


def build(unit, style, S=4, samples=64, pose=None):
    sc = stage.reset()
    fn, w, h, cx, foot, facing = UNITS[unit]
    B = K.CHIBI if style == 'chibi' else K.TALL
    F = K.Fig(unit)
    fn(F, B, pose)
    yaw = -YAW if facing == 'right' else 180 + YAW
    K.place(F, Matrix.Rotation(math.radians(yaw), 4, 'Z'))
    sprite_lights(sc)
    stage.render_settings(sc, w * S, h * S, samples=samples)
    sprite_camera(sc, w, h, cx, foot, S, SCALE.get((unit, style), 1.0))
    sc.render.film_transparent = True
    stage.enable_passes(sc)
    return sc


if __name__ == '__main__':
    a = sys.argv[sys.argv.index('--') + 1:]
    unit, style, out = a[0], a[1], a[2]
    S = int(a[3]) if len(a) > 3 else 4; samples = int(a[4]) if len(a) > 4 else 64
    pose = json.loads(a[5]) if len(a) > 5 else None
    sc = build(unit, style, S, samples, pose)
    sc.render.filepath = os.path.abspath(out)
    bpy.ops.render.render(write_still=True)
    fn, w, h, cx, foot, facing = UNITS[unit]
    json.dump(dict(unit=unit, style=style, w=w + 2, h=h + 2, cx=cx + 1, foot=foot + 1, facing=facing),   # +1: outline pad
              open(os.path.splitext(out)[0] + '.json', 'w'))
    print('rendered', unit, style, out)
