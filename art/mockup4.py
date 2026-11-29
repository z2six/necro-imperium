"""Mockup 4 — 'Crimson Eclipse Court': ornate midcore. Blood-eclipse sky, bone dragon, dense gold-filigree HUD (hero, formation, quests, prestige)."""
import sys; sys.path.insert(0, '.')
from common import *
from themes import base_theme

OUT = 'out/m4'; os.makedirs(OUT, exist_ok=True)
W, H, K = 640, 360, 3
log = AssetLog('m4'); STG = Stages()
T = base_theme(
    bone=Mat(make_ramp('#2a1416', '#f4e6d0', 6, hue_shift=.05)),
    cloth=Mat(make_ramp('#10040a', '#7a1428', 5, hue_shift=.03), tex=.3),
    cloth2=Mat(make_ramp('#08040a', '#2e1a30', 5), tex=.3),
    rust=Mat(make_ramp('#140808', '#8a3a2a', 5), spec=.6, tex=.6),
    ecloth=Mat(make_ramp('#0a0e20', '#4a6ab0', 5), tex=.3),
    ecloth2=Mat(make_ramp('#141418', '#6a6a70', 5)),
    steel=Mat(make_ramp('#0e0e16', '#e0e4ee', 6, hue_shift=-.03), spec=1.2),
    paint=Mat(make_ramp('#0a1440', '#5a8ae8', 5)),
    cape=Mat(make_ramp('#0a0c24', '#3a5ac8', 5), tex=.3),
    stone=Mat(make_ramp('#0c0608', '#8a6a6a', 6, hue_shift=.03), tex=.9),
    roof=Mat(make_ramp('#080406', '#4a2a30', 5), tex=.6),
    skin=Mat(make_ramp('#3a2a34', '#f0e6ee', 5, hue_shift=-.04)),
    eye=Mat(ramp('#ff2a3a', '#ff9a9a', '#ffffff'), emissive=True, glow=1.4),
    rune=Mat(ramp('#ff2a3a', '#ff7a7a', '#ffe0e0'), emissive=True),
    orb=Mat(ramp('#ff2a3a', '#ff8a8a', '#fff0f0'), emissive=True, glow=1.6),
    doorglow=Mat(ramp('#5a0812', '#c81a2a', '#ff6a6a', '#ffe0e0'), emissive=True, glow=1.1),
    glass=Mat(ramp('#a8101e', '#ff5a5a', '#ffd0d0'), emissive=True),
    glassg=Mat(ramp('#a8101e', '#ff5a5a', '#ffd0d0'), emissive=True),
    soulfire=Mat(ramp('#ff3a4a', '#ff9aa0', '#ffe8ea', '#ffffff'), emissive=True),
    spectral=Mat(make_ramp('#1a0610', '#e07a9a', 5), tex=.3),
    membrane=Mat(make_ramp('#140208', '#a01a2c', 4), tex=.4),
)
RS = dict(outline='selout', rim=(255, 80, 90), rim_dir=(1, 0), rim_strength=.6, dither=.25)
RSE = dict(outline='selout', rim=(255, 230, 170), rim_dir=(-1, 0), rim_strength=.5)
wd = World(W, H, K)
GROUND = 226
sky(wd, '#120208', '#8a1a1c', 0, GROUND, steps=12, mid='#3a0610')
stars(wd, 120, 120, seed=3, col=(255, 200, 200))
# eclipse: dark disc with fiery corona
ex, ey, er = 330, 70, 30
yy, xx = np.mgrid[0:H, 0:W]
d = np.sqrt((xx + .5 - ex) ** 2 + (yy + .5 - ey) ** 2)
cor = (d > er) & (d < er + 3)
wd.rgb[cor] = (255, 120, 90); wd.em[cor] += (255, 90, 60); wd.lit[cor] = 0
wd.rgb[d <= er] = (14, 2, 6); wd.lit[d <= er] = 0
inner = (d <= er) & (d > er - 1.2); wd.rgb[inner] = (120, 20, 20)
cloud_layer(wd, 82, 150, ['#1a0408', '#2e060e', '#4a0c14', '#7a1a1e', '#b0382a'], seed=6, scale=5, thresh=.45, stretch=6)
STG.world('blood-eclipse sky', wd)
ridge(wd, 190, 14, '#2a0810', seed=3, freq=.014, top_col='#7a1e22', y_floor=GROUND)
castle_silhouette(wd, 470, 210, 1.1, '#1c060c', win='#ffb060', seed=6, rim='#7a1e22')
castle_silhouette(wd, 40, 214, .7, '#160408', win=None, seed=9, rim='#5a141a')
ridge(wd, 212, 6, '#14040a', seed=8, freq=.03, top_col='#3a0c14', y_floor=GROUND)
tree_line(wd, 224, '#0e0306', seed=12, density=.06, hmin=10, hmax=30)
STG.world('ruined king\'s city parallax', wd)
ground(wd, GROUND - 3, ['#080306', '#10060a', '#180a0e', '#221014', '#2e161a', '#3a1e20'], seed=8, noise_scale=12,
       path=dict(y0=246, y1=286, cols=['#24161a', '#2e1e22', '#3a262a', '#463034']),
       tufts=dict(n=300, cols=['#14060a', '#2a0e14', '#4a1a20']), y1=H)
STG.world('terrain', wd)
crypt = mkp(S.crypt, T, log, 'crimson crypt (tier 3)', rs=dict(RS, rim_strength=.4), cat='structures', tier=3)
wd.blit(crypt[0], -46, 280 - crypt[0].shape[0], crypt[1])
for bx in (8, 96):
    br = mkp(S.brazier, dict(T, fire=Mat(ramp('#a8101e', '#ff4a4a', '#ffb0a0', '#fff0ea'), emissive=True, glow=1.6)), log if bx == 8 else None, 'blood brazier', rs=RS, cat='structures')
    wd.blit_c(br, bx, 282); wd.light(bx, 258, 70, (255, 60, 60), 1.1)
ban = mkp(S.banner, T, log, 'court banner', rs=RS, cat='structures', h=52)
wd.blit_c(ban, 120, 272)
circ = mkp(S.summoning_circle, T, log, 'blood circle', rs=dict(outline=None), cat='vfx', rx=34, ry=9)
wd.blit_c(circ, 104, 296); wd.light(104, 290, 80, (255, 50, 70), 1.2, sy=.5)
for i, (x, y, kd) in enumerate(((160, 236, 1), (186, 240, 0), (430, 236, 2), (570, 238, 0))):
    g = mkp(S.gravestone, T, log if i < 2 else None, 'grave', rs=RS, kind=kd); wd.blit_c(g, x, y)
STG.world('stronghold + props', wd)
nec = mk(S.necromancer, T, log, 'Necromancer (Crimson skin)', rs=RS)
vl = mk(S.vampire_lord, T, log, 'Vampire Lord', rs=RS)
skw = mk(S.skeleton_warrior, T, log, 'Bone Legionnaire', rs=RS)
ska = mk(S.skeleton_archer, T, log, 'Skeleton Archer', rs=RS)
wr = mk(S.wraith, T, log, 'Banshee', rs=RS)
abo = mk(S.abomination, T, log, 'Abomination', rs=RS)
drg = mk(S.bone_dragon, dict(T, bone=Mat(make_ramp('#3a2024', '#fff8ec', 6, hue_shift=.05))), log, 'Bone Dragon', rs=dict(RS, rim=(255, 200, 160), rim_dir=(0, -1), outline='solid', outline_col=(16, 2, 6)))
fm = mk(S.footman, T, log, 'Royal Guard', rs=RSE)
xb = mk(S.crossbowman, T, log, 'Arbalest', rs=RSE)
pr = mk(S.priest, T, log, 'Holy Sister', rs=RSE)
boss = mk(S.boss_knight, T, log, 'Iron Marshal (boss)', rs=RSE)
hd = mk(S.hound, T, log, 'War Hound', rs=RSE)
sh = lambda w: (shadow_sprite(w, 4, 140), None)
def place(sp, x, by, **kw):
    wd.blit_c(sh(int(sp[0].shape[1] * .7)), x, by + 2); wd.blit_c(sp, x, by, **kw)
units = [(nec, 104, 292), (ska, 156, 262), (ska, 150, 288), (vl, 196, 278), (abo, 238, 286), (skw, 280, 262), (skw, 292, 290), (skw, 304, 276)]
enemies = [(fm, 330, 266), (hd, 336, 290), (fm, 352, 280), (pr, 396, 262), (xb, 420, 284), (fm, 380, 296), (xb, 450, 266), (boss, 520, 298)]
for s, x, y in sorted(units + enemies, key=lambda t: t[2]): place(s, x, y)
wd.blit_c(wr, 240, 240, alpha=.85)
wd.blit_c(drg, 250, 196)
wd.light(250, 160, 90, (255, 200, 190), .35)
wd.light(118, 246, 60, (255, 60, 70), 1.1)
wd.light(396, 240, 46, (255, 220, 140), .9); wd.light(520, 250, 80, (255, 220, 150), .8)
STG.world('army, bone dragon, enemies', wd)
# dragon breath: soul-fire cone
for i in range(70):
    t = i / 70
    x = 310 + t * 110; spread = 1 + t * 20
    for j in range(-int(spread), int(spread) + 1):
        if np.random.default_rng(i * 31 + j + 100).random() < .9 - t * .45:
            y = int(144 + t * 98 + j * .8)
            c = mix((255, 240, 220), (220, 30, 50), t ** .6)
            xi = int(x - j * .5)
            if 0 <= xi < W and 0 <= y < H:
                wd.rgb[y, xi] = c; wd.em[y, xi] += c * 1.1; wd.lit[y, xi] = 0
wd.light(400, 220, 90, (255, 80, 70), 1.0)
slash_arc(wd, 316, 270, 13, -1.8, .5, (255, 160, 160), thick=3)
burst(wd, 330, 262, 9, (255, 220, 200), seed=3)
ring(wd, 420, 240, 24, 7, (255, 60, 80), em=.8, thick=2)
for (x0, y0, x1, y1) in ((164, 248, 322, 244), (158, 274, 340, 270)):
    bolt(wd, x0, y0, x1, y1, (255, 60, 80), core=(255, 230, 230), trail=2.4)
pts = []
soul_trail(pts, 340, 284, 104, 250, K, n=40, seed=3, arc=-50, col=(255, 110, 130))
motes(pts, W * K, H * K, 160, (500, 1000), (255, 90, 100), K, seed=5)
STG.world('vfx: soulfire breath, curse ring', wd)

img = light_pass(wd, (0.78, 0.64, 0.68))
STG.hi('lighting', img)
em_hi = up(wd.em, K); img, pem = particles_hi(img, pts, K); em_hi += pem
img += radial(H * K, W * K, ex * K, ey * K, 120 * K, 2.2)[..., None] * np.array([255, 70, 50]) * .5
img += god_rays(H * K, W * K, ex * K, ey * K, (255, 90, 70), strength=.12, n=16, seed=5, spread=1.3)
img = bloom(img, em_hi, thresh=210, r1=7, r2=26, s1=.9, s2=.8)
img = apply_fog(img, [fog_band(H * K, W * K, 222 * K, 14 * K, '#5a141a', .5, seed=3)])
img = grade(img, lift=(.02, 0, .01), gain=(1.05, .96, .96), sat=1.05, contrast=1.08)
img *= vignette(H * K, W * K, .5, 2.2)[..., None]
STG.hi('bloom, rays, fog, grade', img)

# ---------------- ornate midcore UI
ui = UI(W, H)
GOLDF = dict(out='#0a0204', b_hi='#fff0b0', b_mid='#c8923a', b_lo='#5a3410', inner='#2a0a0e', fill_top='#3a0c14', fill_bot='#1a0408',
             border=3, chamfer=3, corner='fili', corner_col='#ffe8a0', corner_off=0, tex=.3, fill_alpha=.92, shine='#6a1a22')
DARK = dict(GOLDF, corner=None, border=2, fill_top='#22080c', fill_bot='#120306', b_hi='#d8b070', b_mid='#8a5a24', b_lo='#3a2008', inner=None)
GEMR = dict(GOLDF, corner='gem', b_hi='#ffd0d0', b_mid='#c8202e', b_lo='#5a0810', fill_top='#a01a28', fill_bot='#4a0610', corner_col='#fff0c0')
GOLDT = ((255, 246, 200), (230, 160, 50)); RED = ((255, 200, 200), (255, 80, 80))
RAR = {'C': ('#c0c0c0', '#606060', '#202020'), 'R': ('#a0d0ff', '#3a7ad8', '#102a5a'), 'E': ('#e0b0ff', '#9a4ae0', '#3a105a'), 'L': ('#fff0b0', '#e0a030', '#5a3408')}
for n, st in (('filigree frame', GOLDF), ('dark plate', DARK), ('gem button', GEMR)): log.add('ui', n, panel(48, 26, st))
# hero frame (top-left)
ui.blit(panel(134, 52, GOLDF), 4, 4)
pf = panel(40, 40, dict(GOLDF, corner='gem', fill_top='#5a1020', fill_bot='#200408')); ui.blit(pf, 9, 9)
por = nec[0][0:34, 6:40]; ui.blit(por, 12, 12)
ui.text('MORVAIN', 52, 10, grad=GOLDT, outline=(20, 4, 4), bevel=(255, 255, 230))
ui.text('THE PALE', 52, 20, fill=(220, 170, 170), outline=(20, 4, 4))
ui.blit(panel(18, 12, GEMR), 116, 8); ui.text('64', 125, 11, fill=(255, 255, 255), outline=(40, 4, 8), align='center')
ui.blit(bar(80, 6, .66, '#ff7a8a', '#a01a2a', dict(DARK, border=1, chamfer=0)), 52, 31)
ui.text('XP', 52, 40, fill=(200, 150, 150), outline=(20, 4, 4))
for i, kind in enumerate(('haste', 'heart', 'burst', 'relic')):
    ic = icon_sprite(T, kind, outline=(20, 4, 4)); ui.blit(up(ic[0], 1)[:, :], 66 + i * 17, 39) if False else ui.blit(ic[0], 66 + i * 17, 38)
    log.add('icons', 'buff ' + kind, ic[0])
# title plate (top-center)
ui.blit(panel(190, 34, GOLDF), W // 2 - 95, 4)
ui.text("KING'S RUIN", W // 2, 9, grad=GOLDT, outline=(20, 4, 4), align='center', bevel=(255, 255, 230))
ui.text('WAVE 112', W // 2 - 4, 21, grad=RED, outline=(20, 4, 4), align='right')
for i in range(3):
    ui.text('*', W // 2 + 8 + i * 9, 21, grad=GOLDT if i < 2 else ((90, 60, 40), (60, 40, 30)), outline=(20, 4, 4))
ui.blit(bar(150, 5, .7, '#ffd070', '#c07020', dict(DARK, border=1, chamfer=0), ticks=10), W // 2 - 75, 31)
# event ribbon
ui.blit(panel(130, 20, GEMR), W // 2 - 65, 40)
ui.text('CRIMSON ECLIPSE', W // 2, 43, fill=(255, 240, 220), outline=(40, 4, 8), align='center')
ui.text('EVENT  2D 14H', W // 2, 51, fill=(255, 200, 160), outline=(40, 4, 8), align='center') if False else None
ui.text('2D 14H', W // 2 + 62, 52, fill=(255, 200, 160), outline=(40, 4, 8), align='right') if False else None
# resources (top-right grid)
ui.blit(panel(154, 52, GOLDF), W - 158, 4)
res = [('soul', '1.82M'), ('gold', '96.4M'), ('blood', '2,310'), ('bone', '412K'), ('essence', '18.6K'), ('relic', '64')]
for i, (kind, val) in enumerate(res):
    cx = W - 152 + (i % 2) * 74; cy = 9 + (i // 2) * 15
    ic = icon_sprite(T, kind, outline=(20, 4, 4)); ui.blit(ic[0], cx, cy - 2); log.add('icons', kind, ic[0])
    ui.text(val, cx + 18, cy + 2, grad=GOLDT if kind in ('gold',) else ((255, 240, 240), (220, 180, 180)), outline=(20, 4, 4))
# left menu column
for i, (kind, nm) in enumerate((('sword', 'ARMY'), ('tower', 'CRYPT'), ('scroll', 'LORE'), ('relic', 'RELIC'), ('map', 'EXPED'), ('chest', 'SHOP'))):
    y = 64 + i * 26
    ui.blit(panel(30, 24, dict(DARK, chamfer=2)), 4, y)
    ic = icon_sprite(T, kind, outline=(20, 4, 4)); ui.blit(ic[0], 11, y + 1); log.add('icons', 'menu ' + kind, ic[0])
    ui.text(nm, 19, y + 16, fill=(230, 200, 160), outline=(20, 4, 4), align='center') if False else None
    if kind in ('relic', 'chest'):
        ui.blit(panel(9, 9, dict(GEMR, corner=None, border=1, inner=None, chamfer=2)), 28, y - 2)
# quests (right)
ui.blit(panel(148, 74, GOLDF), W - 152, 62)
ui.text('DARK CONTRACTS', W - 78, 67, grad=GOLDT, outline=(20, 4, 4), align='center')
qs = [('RAISE 300 DEAD', 1.0), ('SLAY THE MARSHAL', .0), ('NO SPIRITS RUN', .55)]
for i, (q, p) in enumerate(qs):
    y = 79 + i * 18
    ui.blit(panel(10, 10, dict(DARK, chamfer=1, border=1, fill_top='#7ad040' if p >= 1 else '#22080c', fill_bot='#3a8a10' if p >= 1 else '#120306')), W - 146, y)
    ui.text(q, W - 132, y + 1, fill=(160, 150, 140) if p >= 1 else (240, 225, 215), outline=(20, 4, 4))
    ui.blit(bar(100, 4, p, '#ffd070', '#c07020', dict(DARK, border=1, chamfer=0)), W - 132, y + 10)
    ui.blit(icon_sprite(T, 'relic' if i == 1 else 'soul', outline=(20, 4, 4))[0], W - 24, y - 2)
# prestige call-out
ui.blit(panel(148, 34, dict(GOLDF, fill_top='#4a2a6a', fill_bot='#1e0a30', corner='gem')), W - 152, 140)
ic = icon_sprite(T, 'crown', outline=(20, 4, 4)); blit_icon(ui, ic, W - 146, 149, glow=.6)
ui.text('THRONE SUCCESSION', W - 126, 146, grad=((255, 235, 255), (220, 170, 255)), outline=(20, 4, 20))
ui.text('READY  +128 SIGILS', W - 126, 158, fill=(255, 220, 140), outline=(20, 4, 20))
ui.glow_rect(W - 150, 142, 144, 30, (120, 60, 180), .25)
# boss bar (enemy side, center-right)
ui.blit(panel(164, 24, GEMR), 430, 182)
ui.text('IRON MARSHAL HADRIK', 512, 186, fill=(255, 240, 230), outline=(40, 4, 8), align='center')
ui.blit(bar(150, 6, .41, '#ff9a6a', '#c01020', dict(DARK, border=1, chamfer=0), ticks=10), 437, 196)
ui.text('ENRAGE 0:42', 512, 206, fill=(255, 190, 150), outline=(30, 4, 4), align='center')
# combo
ui.text('X48', 372, 150, grad=((255, 250, 200), (255, 120, 60)), outline=(40, 6, 0), scale=2, thick=True, align='center', shadow=(10, 0, 0))
ui.text('COMBO', 372, 168, fill=(255, 210, 160), outline=(40, 6, 0), align='center')
# damage
ui.text('2,418', 300, 226, fill=(255, 255, 255), outline=(30, 6, 10))
ui.text('9,604!', 410, 210, grad=((255, 250, 180), (255, 110, 40)), outline=(40, 6, 0), thick=True)
ui.text('+42', 120, 230, grad=RED, outline=(30, 4, 8), glow=.3)
for s, x, y in units[1:] + enemies[:-1]:
    hp_pip(ui, x - 7, y - s[0].shape[0] - 3, 14, .35 + (x % 9) / 14, col=(255, 90, 110) if x < 320 else (120, 180, 255))
# bottom: formation strip with rarity frames
ui.blit(panel(300, 54, GOLDF), 38, H - 58)
ui.text('FORMATION', 46, H - 54, grad=GOLDT, outline=(20, 4, 4))
ui.text('CAP 186/200', 330, H - 54, fill=(230, 200, 170), outline=(20, 4, 4), align='right')
cards = [(skw, 'C', '48'), (ska, 'R', '36'), (abo, 'E', '6'), (vl, 'E', '4'), (wr, 'R', '12'), (drg, 'L', '1')]
for i, (sp, rar, cnt) in enumerate(cards):
    cx = 46 + i * 48
    hi_, mid_, lo_ = RAR[rar]
    ui.blit(panel(44, 36, dict(DARK, b_hi=hi_, b_mid=mid_, b_lo=lo_, fill_top='#30101a', fill_bot='#14040a', chamfer=2)), cx, H - 44)
    pr_ = sp[0]
    ph, pw = pr_.shape[:2]
    sc = pr_[max(0, ph // 2 - 22 if sp is drg else 0):, :]
    if sp is drg:
        crop = pr_[10:42, 84:124]
    elif sp is abo:
        crop = pr_[2:34, 18:56]
    else:
        crop = pr_[0:30, max(0, pw // 2 - 18):pw // 2 + 18]
    ui.blit(crop[:30, :38], cx + 3, H - 41)
    ui.text(cnt, cx + 41, H - 16, fill=(255, 255, 255), outline=(10, 2, 4), align='right')
    log.add('ui', f'unit card {rar}', panel(44, 36, dict(DARK, b_hi=hi_, b_mid=mid_, b_lo=lo_, fill_top='#30101a', fill_bot='#14040a', chamfer=2))) if i in (0, 1, 2, 5) else None
# skills (bottom center-right)
ui.blit(panel(196, 54, GOLDF), 342, H - 58)
sk = [('raise', 0, 'Q'), ('burst', 0, 'W'), ('wall', .4, 'E'), ('plague', .8, 'R'), ('haste', 0, 'T')]
for i, (kind, cd, key) in enumerate(sk):
    bx = 350 + i * 37
    st = dict(DARK, b_hi='#fff0b0' if not cd else '#8a6a4a', b_mid='#c8923a' if not cd else '#4a3424', chamfer=3, corner='rivet', corner_col='#fff0b0')
    ui.blit(button(32, 32, st, cooldown=cd), bx, H - 50)
    ic = icon_sprite(T, kind, outline=(20, 4, 4)); blit_icon(ui, ic, bx + 8, H - 42, glow=.6 if not cd else 0)
    log.add('icons', 'skill ' + kind, ic[0])
    ui.blit(panel(9, 9, dict(GEMR, corner=None, border=1, inner=None, chamfer=2)), bx + 25, H - 53)
    if cd: ui.text(f'{int(cd * 20)}', bx + 16, H - 38, fill=(255, 255, 255), outline=(0, 0, 0), align='center')
    ui.text(['24', '60', '', '', '90'][i], bx + 16, H - 16, fill=(255, 150, 160), outline=(20, 4, 4), align='center') if not cd else None
# summon CTA
ui.blit(panel(92, 54, GEMR), W - 96, H - 58)
ui.text('SUMMON', W - 50, H - 50, grad=GOLDT, outline=(40, 4, 8), align='center', bevel=(255, 255, 230))
ui.text('BONE', W - 50, H - 38, fill=(255, 230, 220), outline=(40, 4, 8), align='center')
ui.text('DRAGON', W - 50, H - 29, fill=(255, 230, 220), outline=(40, 4, 8), align='center')
ic = icon_sprite(T, 'blood', outline=(40, 4, 8)); ui.blit(ic[0], W - 78, H - 21)
ui.text('1,200', W - 60, H - 16, fill=(255, 255, 255), outline=(40, 4, 8))
ui.glow_rect(W - 94, H - 56, 88, 50, (200, 30, 40), .25)

img = composite_ui(img, ui, K, glow_r=8, glow_s=.6)
to_img(img).save(f'{OUT}/mockup4_crimson_court.png')
STG.hi('final with UI', img); STG.save(f'{OUT}/mockup4_build.png')
vfx_samples(log, dict(slash=(255, 160, 160), burst=(255, 220, 200), bolt=(255, 60, 80), ring=(255, 60, 80), holy=(255, 220, 140)))
sheet(log, f'{OUT}/mockup4_assets.png')
print('done')
