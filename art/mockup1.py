"""Mockup 1 — 'Moonlit Gothic': atmospheric HD-pixel, big moon, fog, cyan-jade necromancy vs warm torchlit invaders."""
import sys; sys.path.insert(0, '.')
from common import *
from themes import base_theme

OUT = 'out/m1'; os.makedirs(OUT, exist_ok=True)
W, H, K = 640, 360, 3
log = AssetLog('m1')
T = base_theme(
    bone=Mat(make_ramp('#1c1a2c', '#e8e6dc', 6, hue_shift=.08)),
    cloth=Mat(make_ramp('#0c0a1a', '#3c4a78', 5, hue_shift=-.04), tex=.4),
    cloth2=Mat(make_ramp('#08070f', '#2a2c48', 5), tex=.3),
    stone=Mat(make_ramp('#0a0b14', '#7d8aa8', 6, hue_shift=-.05), tex=.9),
    roof=Mat(make_ramp('#07080f', '#36405e', 5), tex=.6),
)
RS_U = dict(rim=(150, 255, 225), rim_dir=(1, 0), rim_strength=.55, outline='selout')     # undead: jade rim from summoning magic
RS_E = dict(rim=(255, 170, 90), rim_dir=(1, 0), rim_strength=.5, outline='selout')       # enemies: warm torch rim from behind
RS_P = dict(outline='selout', rim=(140, 170, 230), rim_dir=(0, -1), rim_strength=.45)   # props: moonlight from above

wd = World(W, H, K)
ST_ = Stages()
GROUND = 240
# ---------------- sky
sky(wd, '#05060f', '#2c3660', 0, GROUND, steps=12, mid='#121a38')
stars(wd, 260, 170, seed=4)
moon(wd, 452, 86, 40, '#c4cadc', '#66729a', seed=8)
cloud_layer(wd, 88, 150, ['#0c1230', '#141c40', '#1e2a58', '#33447a', '#5a6ea4'], seed=11, scale=5, thresh=.45, alpha=1)
cloud_layer(wd, 30, 78, ['#0a0f26', '#111936', '#1a2448', '#2a3866'], seed=5, scale=4, thresh=.5, alpha=1)
ST_.world('sky, moon, clouds', wd)
# ---------------- far layers
ridge(wd, 196, 16, '#1a2142', seed=2, freq=.012, top_col='#3a4a7a', y_floor=GROUND)
castle_silhouette(wd, 470, 214, 1.0, '#151b36', win='#ffc070', seed=3, rim='#3d4c80')
ridge(wd, 220, 8, '#10142a', seed=7, freq=.02, top_col='#252f56', y_floor=GROUND)
pine_line(wd, 226, '#0c0f22', seed=4, density=.12, hmin=8, hmax=20)
tree_line(wd, 238, '#0a0c1a', seed=9, density=.05, hmin=12, hmax=34)
ST_.world('parallax: ridges, city, treelines', wd)
# ---------------- ground
ground(wd, GROUND - 4, ['#07070e', '#0d0e18', '#141623', '#1c1f30', '#262a3e', '#30364e'], seed=3,
       path=dict(y0=270, y1=312, cols=['#1a1a26', '#24232f', '#2f2d3a', '#3b3846']),
       tufts=dict(n=500, cols=['#11131e', '#1c2232', '#2a3448']))
scatter_pebbles(wd, GROUND, H, 160, ['#0c0c14', '#3a3e54'], seed=2)

ST_.world('terrain + path', wd)
# ---------------- props (back)
tree = mkp(S.dead_tree, T, log, 'dead tree', rs=RS_P, h=120, w=90, seed=21)
wd.blit_c(tree, 236, 252)
for i, (x, y, kd) in enumerate(((178, 252, 0), (202, 256, 1), (262, 250, 2), (348, 254, 0), (376, 249, 1), (612, 252, 2), (588, 248, 0), (152, 258, 2))):
    g = mkp(S.gravestone, T, log if i < 3 else None, f'grave {kd}', rs=RS_P, kind=kd, seed=20 + i)
    wd.blit_c(g, x, y)
fen = mkp(S.fence, T, log, 'iron fence', rs=RS_P, w=64)
wd.blit_c(fen, 300, 256)
wag = mkp(S.wagon, T, log, 'broken wagon', rs=RS_P)
wd.blit_c(wag, 560, 266)
crypt = mkp(S.crypt, T, log, 'crypt stronghold', rs=dict(outline='selout', rim=(120, 150, 220), rim_dir=(1, 0), rim_strength=.35), cat='structures')
wd.blit(crypt[0], -26, 296 - crypt[0].shape[0], crypt[1])
T_g = dict(T); T_g['fire'] = Mat(ramp('#0f8a5c', '#2fe0a0', '#8dffd6', '#eafff7'), emissive=True, glow=1.6)
brg = mkp(S.brazier, T_g, log, 'soulfire brazier', rs=RS_P, cat='structures')
for bx in (14, 110):
    wd.blit_c(brg, bx, 298); wd.light(bx, 274, 70, (60, 255, 180), 1.1)
ban = mkp(S.banner, T, log, 'crypt banner', rs=RS_P, cat='structures', h=46)
wd.blit_c(ban, 146, 286); wd.blit_c(ban, 2, 290)
circ = mkp(S.summoning_circle, T, log, 'summoning circle', rs=dict(outline=None), cat='vfx', rx=40, ry=10)
wd.blit_c(circ, 122, 318)
wd.light(122, 310, 90, (40, 255, 170), 1.3, sy=.5)
wd.light(56, 272, 80, (60, 220, 170), .8)  # door glow

cps = mkp(S.corpse, T, log, 'fallen militia', rs=RS_P, cat='props')
bp = mkp(S.bones_pile, T, log, 'bone pile', rs=RS_P)
for x, y in ((372, 312), (430, 320), (318, 318)): wd.blit_c(cps, x, y)
for x, y in ((262, 322), (486, 314), (400, 284)): wd.blit_c(bp, x, y)

ST_.world('props + stronghold', wd)
# ---------------- units
skw = mk(S.skeleton_warrior, T, log, 'Skeleton Warrior', rs=RS_U)
skw2 = mk(S.skeleton_warrior, T, None, rs=RS_U, helmet=False, seed=7)
log.add('units', 'Skeleton Thrall', skw2[0])
ska = mk(S.skeleton_archer, T, log, 'Skeleton Archer', rs=RS_U)
gh = mk(S.ghoul, T, log, 'Ghoul', rs=RS_U)
wr = mk(S.wraith, T, log, 'Wraith', rs=dict(RS_U, outline='selout'))
T_n = dict(T); T_n['cloth'] = Mat(make_ramp('#0c0612', '#5a2a6e', 5, hue_shift=-.04), tex=.3); T_n['cloth2'] = Mat(make_ramp('#1a0408', '#a01c34', 5), tex=.2)
nec = mk(S.necromancer, T_n, log, 'Necromancer', rs=RS_U)
abo = mk(S.abomination, T, log, 'Stitched Horror', rs=RS_U)
mil = mk(S.militia, T, log, 'Torch Farmer', rs=RS_E)
mil2 = mk(S.militia, T, None, rs=RS_E, torch=False, seed=19)
log.add('enemies', 'Militia Recruit', mil2[0])
fm = mk(S.footman, T, log, 'Shieldman', rs=RS_E)
xb = mk(S.crossbowman, T, log, 'Crossbowman', rs=RS_E)
pr = mk(S.priest, T, log, 'Priest Acolyte', rs=RS_E)
hd = mk(S.hound, T, log, 'War Hound', rs=RS_E)
boss = mk(S.boss_knight, T, log, 'Sir Aldren (boss)', rs=RS_E)

sh = lambda w: (shadow_sprite(w, 4, 120), None)
def place(sp, x, by, **kw):
    wd.blit_c(sh(int(sp[0].shape[1] * .7)), x, by + 2)
    wd.blit_c(sp, x, by, **kw)

units = [
    (nec, 124, 314),
    (ska, 184, 284), (ska, 172, 312), (ska, 210, 298),
    (abo, 270, 306),
    (gh, 318, 290), (skw2, 336, 316),
    (skw, 352, 300), (skw2, 340, 280),
]
enemies = [
    (hd, 392, 314), (fm, 384, 292), (mil, 410, 280), (fm, 406, 318), (mil2, 434, 302),
    (mil, 462, 318), (xb, 500, 284), (pr, 526, 304), (mil2, 476, 288),
    (boss, 596, 318),
]
allp = [(s, x, y) for s, x, y in units] + [(s, x, y) for s, x, y in enemies]
allp.sort(key=lambda t: t[2])
for s, x, y in allp:
    place(s, x, y)
wd.blit_c(wr, 240, 280, alpha=.85)
wd.blit_c(wr, 300, 262, alpha=.78)
wd.light(240, 264, 40, (90, 230, 255), .6)
wd.light(300, 246, 40, (90, 230, 255), .5)
wd.light(136, 264, 60, (60, 255, 190), 1.2)
for s, x, y in enemies:
    if s is mil:
        wd.light(x + 9, y - 36, 50, (255, 150, 60), 1.3)
wd.light(526, 282, 40, (255, 220, 120), .8)
wd.light(596, 280, 70, (255, 220, 140), .7)

ST_.world('units + enemies (albedo)', wd)
# ---------------- VFX
slash_arc(wd, 368, 290, 14, -1.9, .4, (180, 255, 230), thick=3)
slash_arc(wd, 352, 310, 11, -1.6, .6, (180, 255, 230), thick=2)
burst(wd, 381, 278, 9, (255, 240, 200), seed=2)
burst(wd, 372, 306, 7, (140, 255, 220), seed=5)
for (x0, y0, x1, y1) in ((196, 270, 318, 262), (222, 284, 380, 276), (186, 298, 336, 294)):
    bolt(wd, x0, y0, x1, y1, (60, 230, 170), core=(220, 255, 240), trail=2.5)
bolt(wd, 520, 288, 446, 282, (255, 200, 90), core=(255, 255, 220), trail=2)
bolt(wd, 494, 274, 404, 270, (190, 170, 150), core=(230, 230, 230), trail=3)
pts = []
soul_trail(pts, 372, 306, 70, 236, K, n=40, seed=1, arc=-40)
soul_trail(pts, 430, 314, 80, 246, K, n=46, seed=2, arc=-60)
motes(pts, W * K, H * K, 140, (680, 1000), (110, 255, 210), K, seed=3)
motes(pts, W * K, H * K, 60, (200, 900), (255, 170, 80), K, seed=4, glow=.5)
for (x, y) in ((372, 308), (430, 316)):
    ring(wd, x, y, 8, 3, (90, 255, 200), em=.9)

ST_.world('vfx layer', wd)
# ---------------- render world
ambient = (0.62, 0.66, 0.86)
img = light_pass(wd, ambient)
em_hi = up(wd.em, K)
ST_.hi('dynamic lights', img)
img, pem = particles_hi(img, pts, K)
em_hi += pem
# moon halo
img += radial(H * K, W * K, 452 * K, 86 * K, 150 * K, 2.4)[..., None] * np.array([90, 110, 170]) * .35
img += god_rays(H * K, W * K, 452 * K, 86 * K, (120, 150, 220), strength=.16, n=12, seed=2)
img = bloom(img, em_hi, thresh=215, r1=7, r2=28, s1=.9, s2=.75)
fogs = [fog_band(H * K, W * K, 232 * K, 22 * K, '#4a5c94', .55, seed=1, scale=3),
        fog_band(H * K, W * K, 345 * K, 18 * K, '#0a0c18', .6, seed=2, scale=4)]
img = apply_fog(img, fogs)
img = grade(img, lift=(0.015, 0.02, 0.05), gain=(1.02, 1.0, 1.04), gamma=1.04, sat=1.08, contrast=1.06)
img *= vignette(H * K, W * K, .55, 2.0)[..., None]
ST_.hi('bloom, rays, fog, grade', img)

# ---------------- UI (same 3x pixel grid)
ui = UI(W, H)
ST = dict(out='#06050b', b_hi='#a8b4d8', b_mid='#56607e', b_lo='#262a3c', inner='#0c0d16', fill_top='#1a1d30', fill_bot='#0e0f1a',
          border=2, chamfer=3, corner='thorn', corner_col='#c8d4f0', tex=.25, alpha=1, fill_alpha=.88, shine='#3a4266')
STB = dict(ST, fill_top='#232842', fill_bot='#121424', corner='rivet', chamfer=2)
GOLDT = ((255, 236, 170), (214, 150, 60))
JADE = ((200, 255, 235), (60, 210, 160))
log.add('ui', 'panel 9-slice', panel(60, 30, ST)); log.add('ui', 'button', panel(30, 30, STB))
# region panel
p = panel(168, 36, ST); ui.blit(p, 6, 6)
ui.text('THE FALLEN ROAD', 14, 11, grad=GOLDT, outline=(12, 6, 4), bevel=(255, 250, 220))
ui.text('WAVE 37', 14, 23, fill=(210, 220, 245), outline=(6, 6, 12))
ui.text('/ 40', 58, 23, fill=(120, 130, 170), outline=(6, 6, 12))
b = bar(70, 8, .82, '#ff8a6a', '#b0283a', dict(ST, border=1, chamfer=1, corner=None, inner=None), ticks=4)
ui.blit(b, 96, 23)
skull = icon_sprite(T, 'skull'); blit_icon(ui, skull, 156, 19, glow=.6)
log.add('icons', 'boss skull', skull[0])
# crypt heart hp
p = panel(168, 20, dict(ST, corner=None)); ui.blit(p, 6, 44)
hrt = icon_sprite(T, 'heart'); blit_icon(ui, hrt, 9, 46); log.add('icons', 'crypt heart', hrt[0])
ui.blit(bar(118, 10, .74, '#7affd0', '#13a07a', dict(ST, border=1, chamfer=1, corner=None, inner=None), ticks=10), 28, 49)
ui.text('74%', 150, 50, fill=(220, 255, 240), outline=(4, 10, 8))
# resources
res = [('soul', '12.4K', JADE), ('gold', '8,210', GOLDT), ('corpse', '146', ((235, 220, 200), (170, 140, 110))), ('bone', '2.3K', ((245, 240, 230), (180, 170, 160))), ('essence', '38', ((220, 200, 255), (150, 110, 230)))]
x = 196
for kind, val, gcol in res:
    w = 22 + F.text_width(val) + 8
    p = panel(w, 20, dict(STB, corner=None, chamfer=3)); ui.blit(p, x, 6)
    ic = icon_sprite(T, kind); blit_icon(ui, ic, x + 3, 8, glow=.5 if kind in ('soul', 'essence') else .25)
    log.add('icons', kind, ic[0])
    ui.text(val, x + 21, 12, grad=gcol, outline=(6, 4, 8))
    x += w + 4
ui.text('+186/S', 203, 28, fill=(120, 255, 200), outline=(4, 10, 8))
# top-right buttons
for i, kind in enumerate(('chest', 'gear')):
    bx = W - 30 - i * 28
    ui.blit(panel(24, 24, STB), bx, 6)
    ic = icon_sprite(T, kind); blit_icon(ui, ic, bx + 4, 10); log.add('icons', kind, ic[0])
ui.blit(panel(14, 9, dict(ST, b_hi='#ff9a9a', b_mid='#c23040', b_lo='#701020', fill_top='#e8404c', fill_bot='#a01828', corner=None, chamfer=2, inner=None, border=1)), W - 40, 3)
ui.text('!', W - 34, 4, fill=(255, 255, 255), outline=None)
# rewarded offer (right)
p = panel(92, 34, dict(ST, b_hi='#ffe0a0', b_mid='#a07838', b_lo='#4a3010', corner='gem', corner_col='#fff0c0')); ui.blit(p, W - 98, 36)
ic = icon_sprite(T, 'ad'); blit_icon(ui, ic, W - 93, 45)
ui.text('2X SOULS', W - 74, 42, grad=JADE, outline=(4, 8, 6))
ui.text('30 MIN', W - 74, 54, fill=(230, 210, 160), outline=(8, 6, 4))
log.add('icons', 'rewarded ad', ic[0])
# quest tracker
p = panel(92, 30, dict(ST, corner=None)); ui.blit(p, W - 98, 74)
ui.text('CONTRACT', W - 92, 78, fill=(160, 170, 210), outline=None)
ui.text('SLAY 50 KNIGHTS', W - 92, 88, fill=(230, 230, 240), outline=(6, 6, 10))
ui.blit(bar(80, 5, .64, '#ffd37a', '#c07a20', dict(ST, border=1, chamfer=0, corner=None, inner=None)), W - 92, 97)
# bottom: army capacity + auto
p = panel(150, 34, ST); ui.blit(p, 6, H - 40)
ui.text('ARMY', 14, H - 35, grad=GOLDT, outline=(10, 6, 4))
ui.text('34/40', 44, H - 35, fill=(210, 230, 255), outline=(6, 6, 12))
ui.blit(bar(88, 5, 34 / 40, '#b8a8ff', '#6040c0', dict(ST, border=1, chamfer=0, corner=None, inner=None), ticks=8), 14, H - 25)
ab = panel(40, 22, dict(STB, b_hi='#8affd8', b_mid='#1e9c74', b_lo='#0a4030', fill_top='#1c6a52', fill_bot='#0c3a2c', corner=None))
ui.blit(ab, 110, H - 36); ui.text('AUTO', 130, H - 29, fill=(220, 255, 240), outline=(4, 20, 14), align='center', glow=.3)
log.add('ui', 'auto toggle', ab)
# spell bar
spells = [('raise', 'RAISE', 0, '42'), ('burst', 'BURST', .0, '120'), ('wall', 'WALL', .62, ''), ('plague', 'PLAGUE', .25, '')]
sx = W // 2 - (4 * 36) // 2 + 6
for i, (kind, nm, cd, cost) in enumerate(spells):
    bx = sx + i * 36
    hl = i == 1
    st = dict(STB, b_hi='#d0fff0' if hl else '#a8b4d8', b_mid='#3aa486' if hl else '#56607e', corner='rivet')
    bp = button(32, 34, st, cooldown=cd)
    ui.blit(bp, bx, H - 41)
    ic = icon_sprite(T, kind); blit_icon(ui, ic, bx + 8, H - 37, glow=.7 if cd == 0 else .0)
    log.add('icons', 'spell ' + kind, ic[0])
    if cd: ui.text(f'{int(cd * 30)}S', bx + 16, H - 30, fill=(255, 255, 255), outline=(0, 0, 0), align='center')
    ui.text(nm, bx + 16, H - 17, fill=(200, 210, 235) if not hl else (180, 255, 225), outline=(4, 4, 8), align='center')
    if hl: ui.glow_rect(bx + 2, H - 38, 28, 28, (40, 160, 120), .35)
log.add('ui', 'spell button (cooldown)', button(32, 32, STB, cooldown=.6))
# nav + upgrade
navs = ['sword', 'tower', 'scroll', 'relic', 'map', 'crown']
nx = W - 6 - 6 * 22 - 70
for i, kind in enumerate(navs):
    bx = nx + i * 22
    ui.blit(panel(20, 20, dict(STB, corner=None, chamfer=2)), bx, H - 26)
    ic = icon_sprite(T, kind); blit_icon(ui, ic, bx + 2, H - 24)
    log.add('icons', 'nav ' + kind, ic[0])
ui.text('ARMY BUILD LORE RELIC MAP THRONE', 0, 0, fill=(0, 0, 0), outline=None) if False else None
up_st = dict(ST, b_hi='#ffe9a8', b_mid='#c08a2a', b_lo='#5a3a10', fill_top='#7a2a3c', fill_bot='#3a0c18', corner='skull', corner_col='#ffe9a8', inner='#1a0810')
ubtn = panel(66, 34, up_st); ui.blit(ubtn, W - 72, H - 40)
log.add('ui', 'upgrade button', ubtn)
ui.text('RAISE', W - 39, H - 33, grad=GOLDT, outline=(20, 6, 4), align='center', bevel=(255, 255, 230))
ui.text('LEGION', W - 39, H - 23, grad=GOLDT, outline=(20, 6, 4), align='center', bevel=(255, 255, 230))
ui.blit(panel(12, 11, dict(ST, b_hi='#ff9a9a', b_mid='#c23040', b_lo='#701020', fill_top='#e8404c', fill_bot='#a01828', corner=None, chamfer=2, inner=None, border=1)), W - 14, H - 45)
ui.text('3', W - 10, H - 43, fill=(255, 255, 255), outline=None)
# boss nameplate
p = panel(118, 22, dict(ST, b_hi='#ffd48a', b_mid='#8a5a20', b_lo='#3a2008', corner='gem', corner_col='#ffe8b0', fill_top='#2a1010', fill_bot='#140808'))
ui.blit(p, 532, 214)
ui.text('SIR ALDREN', 538, 218, grad=((255, 230, 200), (255, 150, 110)), outline=(16, 4, 4))
ui.text('LV 40', 644 - 16, 218, fill=(255, 210, 160), outline=(16, 4, 4), align='right')
ui.blit(bar(106, 6, .58, '#ff6a5a', '#a01020', dict(ST, border=1, chamfer=0, corner=None, inner=None), ticks=5), 538, 228)
# small hp pips over units / enemies
for s, x, y in enemies[:-1]:
    hp_pip(ui, x - 7, y - s[0].shape[0] - 3, 14, (x * 7 % 10) / 10 * .7 + .3)
for s, x, y in units[1:]:
    hp_pip(ui, x - 7, y - s[0].shape[0] - 3, 14, (x * 3 % 10) / 10 * .5 + .5, col=(90, 240, 190))
# damage numbers / pickups
ui.text('128', 380, 252, fill=(255, 255, 255), outline=(20, 10, 20))
ui.text('412!', 398, 262, grad=((255, 250, 180), (255, 120, 40)), outline=(30, 6, 0), scale=1, thick=True)
ui.text('+3', 366, 288, grad=JADE, outline=(2, 20, 14), glow=.4)
ui.text('+5', 426, 296, grad=JADE, outline=(2, 20, 14), glow=.4)
ui.text('RAISED!', 296, 226, grad=JADE, outline=(2, 20, 14), glow=.3)

img = composite_ui(img, ui, K, glow_r=9, glow_s=.7)
to_img(img).save(f'{OUT}/mockup1_moonlit_gothic.png')
ST_.hi('final with UI', img)
ST_.save(f'{OUT}/mockup1_build.png')
vfx_samples(log, dict(slash=(180, 255, 230), burst=(140, 255, 220), bolt=(60, 230, 170), ring=(90, 255, 200), holy=(255, 200, 90)))
sheet(log, f'{OUT}/mockup1_assets.png')
print('done')
