"""Mockup 5 — 'Frostgrave': restrained minimal-premium. Portrait, near-monochrome snow & mist with a single jade accent; hairline UI, lowercase type."""
import sys; sys.path.insert(0, '.')
from common import *
from themes import base_theme

OUT = 'out/m5'; os.makedirs(OUT, exist_ok=True)
W, H, K = 270, 480, 4
log = AssetLog('m5'); STG = Stages()
G = lambda a, b, n=5, **k: Mat(make_ramp(a, b, n, **k))
T = base_theme(
    bone=G('#1a1e26', '#f2f4f2', 6, hue_shift=.02),
    cloth=G('#0a0c12', '#3a4250', 5), cloth2=G('#08090e', '#262a34', 4),
    rust=G('#0e1014', '#5a606a', 4), wood=G('#0c0c10', '#4a4848', 4), leather=G('#0c0c10', '#3a3a40', 4),
    steel=Mat(make_ramp('#141820', '#f4f8fc', 6, hue_shift=-.02), spec=1.0), metal=G('#0c0e12', '#5a6070', 5),
    gold=G('#2a2010', '#e8d0a0', 4), flesh=G('#14181a', '#9aa6a4', 5), spectral=G('#0a1418', '#bff0e6', 5),
    ecloth=G('#20242c', '#dfe4ea', 5), ecloth2=G('#14161c', '#7a808a', 4), paint=G('#20242c', '#e6eaee', 4),
    plume=G('#2a1a0a', '#e8a040', 4), skin=G('#2a1e1a', '#e6c8b4', 5), fur=Mat(make_ramp('#14161a', '#c8ccd0', 5), tex=.5),
    cape=G('#14161c', '#c8ccd4', 5), robe=G('#2a2e36', '#f8f8f6', 6), stone=Mat(make_ramp('#0c0e12', '#9aa2ae', 6), tex=.6),
    roof=Mat(make_ramp('#0a0c10', '#d8e0ea', 5), tex=.3),  # snow-capped
    eye=Mat(ramp('#3dffc0', '#b0ffe6', '#ffffff'), emissive=True, glow=1.5),
    rune=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8'), emissive=True), orb=Mat(ramp('#2be0a6', '#9affdc', '#ffffff'), emissive=True, glow=1.8),
    doorglow=Mat(ramp('#0a5a44', '#2be0a6', '#9affdc', '#f0fffa'), emissive=True, glow=1.0),
    glass=Mat(ramp('#2be0a6', '#9affdc', '#f0fffa'), emissive=True), holy=Mat(ramp('#e89a30', '#ffd08a', '#fff6e0'), emissive=True, glow=1.2),
    fire=Mat(ramp('#e8701a', '#ffb050', '#ffe0a0', '#fff8ec'), emissive=True, glow=1.4),
    soulfire=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8', '#ffffff'), emissive=True),
)
RS = dict(outline='selout', rim=(120, 255, 210), rim_dir=(1, 0), rim_strength=.55, dither=.15, texk=.3)
RSE = dict(outline='selout', rim=(255, 190, 110), rim_dir=(-1, 0), rim_strength=.5, dither=.15, texk=.3)
wd = World(W, H, K)
GROUND = 300
sky(wd, '#161a22', '#aab4c0', 0, GROUND, steps=16, mid='#4e5866')
moon(wd, 196, 128, 15, '#b4bcc8', '#7e8896', seed=5)
STG.world('cold gradient sky', wd)
# five receding mountain layers (atmospheric perspective)
layers = [(170, 30, '#7a8694', '#b8c4d0'), (200, 26, '#5e6a78', '#a0acba'), (232, 20, '#444e5a', '#7a8694'), (258, 14, '#2e353e', '#56606c'), (280, 10, '#1e232a', '#3a424c')]
for i, (b, a, c, tc) in enumerate(layers):
    ridge(wd, b, a, c, seed=10 + i, freq=.02 + i * .008, top_col=tc, y_floor=GROUND, jag=1.4, lit=.15)
    if i >= 2: pine_line(wd, b + 6, c, seed=20 + i, density=.25, hmin=6 + i * 2, hmax=12 + i * 4, lit=.15)
STG.world('5 receding ridges + pines', wd)
ground(wd, GROUND - 4, ['#8a96a2', '#a2aeba', '#b8c2cc', '#cad2da', '#d8dfe6'], seed=5, noise_scale=4,
       path=dict(y0=336, y1=372, cols=['#7a8490', '#8a94a0', '#9aa4ae']), tufts=dict(n=60, cols=['#5a646e', '#76808c']), y1=404)
wd.rgb[404:] = (14, 16, 20); wd.lit[404:] = 0
STG.world('snowfield', wd)
crypt = mkp(S.crypt, T, log, 'frost crypt', rs=dict(RS, rim_strength=.3), cat='structures')
wd.blit(crypt[0], -82, 352 - crypt[0].shape[0], crypt[1])
circ = mkp(S.summoning_circle, T, log, 'circle', rs=dict(outline=None), cat='vfx', rx=20, ry=5)
wd.blit_c(circ, 44, 374); wd.light(44, 368, 50, (60, 255, 190), 1.0, sy=.5)
for x, y, kd in ((96, 330, 1), (232, 326, 0), (120, 324, 2)):
    g = mkp(S.gravestone, T, log, 'grave', rs=RS, kind=kd); wd.blit_c(g, x, y)
STG.world('crypt + markers', wd)
nec = mk(S.necromancer, T, log, 'Necromancer', rs=RS)
skw = mk(S.skeleton_warrior, T, log, 'Skeleton Warrior', rs=RS)
ska = mk(S.skeleton_archer, T, log, 'Skeleton Archer', rs=RS)
wr = mk(S.wraith, T, log, 'Wraith', rs=RS)
fm = mk(S.footman, T, log, 'Frost Paladin', rs=RSE)
hd = mk(S.hound, T, log, 'Tracker Wolf', rs=RSE)
xb = mk(S.crossbowman, T, log, 'Pass Warden', rs=RSE)
sh = lambda w: (shadow_sprite(w, 4, 70), None)
def place(sp, x, by, **kw):
    wd.blit_c(sh(int(sp[0].shape[1] * .7)), x, by + 2); wd.blit_c(sp, x, by, **kw)
allp = [(nec, 44, 372), (ska, 82, 342), (ska, 76, 366), (skw, 128, 350), (skw, 120, 374),
        (fm, 160, 344), (hd, 170, 374), (fm, 196, 362), (xb, 236, 346), (hd, 230, 380)]
for s, x, y in sorted(allp, key=lambda t: t[2]): place(s, x, y)
wd.blit_c(wr, 100, 322, alpha=.8)
wd.light(56, 330, 50, (60, 255, 190), 1.0)
STG.world('units', wd)
slash_arc(wd, 140, 330, 10, -1.8, .5, (190, 255, 235), thick=2)
burst(wd, 148, 324, 6, (230, 255, 248), seed=2, rays=8)
bolt(wd, 92, 328, 150, 326, (60, 230, 170), core=(230, 255, 250), trail=2.4)
bolt(wd, 86, 352, 180, 348, (60, 230, 170), core=(230, 255, 250), trail=2.4)
pts = []
soul_trail(pts, 160, 370, 44, 320, K, n=30, seed=1, arc=-30, col=(120, 255, 210))
STG.world('vfx', wd)

img = light_pass(wd, (0.9, 0.94, 1.0))
STG.hi('lighting', img)
em_hi = up(wd.em, K); img, pem = particles_hi(img, pts, K); em_hi += pem
img += radial(H * K, W * K, 196 * K, 128 * K, 80 * K, 2)[..., None] * np.array([200, 210, 225]) * .18
img = bloom(img, em_hi, thresh=235, r1=6, r2=24, s1=.8, s2=.6)
img = apply_fog(img, [fog_band(H * K, W * K, 250 * K, 34 * K, '#c4ccd6', .45, seed=1, scale=3),
                      fog_band(H * K, W * K, 300 * K, 14 * K, '#dfe6ec', .4, seed=2, scale=4)])
# snow: pixel-aligned flakes, two sizes
rr = np.random.default_rng(4)
for _ in range(420):
    x, y = rr.integers(0, W * K), rr.integers(0, 404 * K)
    s = K if rr.random() < .8 else K * 2
    x, y = x // K * K, y // K * K
    img[y:y + s, x:x + s] = img[y:y + s, x:x + s] * .25 + np.array([240, 244, 250]) * .75
img = grade(img, sat=.85, contrast=1.04, gain=(.98, 1.0, 1.03))
img *= vignette(H * K, W * K, .35, 2.4)[..., None]
STG.hi('bloom, mist, snow, grade', img)

# ---------------- minimal UI: hairlines, lowercase, single accent
ui = UI(W, H)
INK = (232, 236, 240); MUTE = (130, 138, 150); JADE = (110, 255, 205)
GLASS = dict(out='#0a0c10', b_hi='#3a4250', b_mid='#2a303a', b_lo='#1e222a', inner=None, fill_top='#141820', fill_bot='#10131a', border=1, chamfer=0, fill_alpha=.72, alpha=.8)
CTA = dict(GLASS, b_hi='#9affdc', b_mid='#2be0a6', b_lo='#0e6a50', fill_top='#123a32', fill_bot='#0c2a24', fill_alpha=.92)
log.add('ui', 'glass panel', panel(40, 20, GLASS)); log.add('ui', 'jade cta', panel(40, 20, CTA))
ui.text('frostgrave pass', 10, 10, fill=MUTE, outline=None, lower=True)
ui.text('214', 10, 20, fill=INK, outline=None, scale=3, spacing=2)
ui.text('wave', 66, 34, fill=MUTE, outline=None, lower=True)
# hairline progress with boss tick
ui.rgb[48, 10:150] = (60, 66, 76); ui.a[48, 10:150] = 1
ui.rgb[48, 10:112] = JADE; ui.em[48, 10:112] += np.array(JADE) * .5
ui.rgb[46:51, 150] = (255, 190, 110); ui.a[46:51, 150] = 1
ui.text('boss', 150, 52, fill=(255, 190, 110), outline=None, lower=True, align='center')
# resources right-aligned, icons small
rows = [('soul', '4.21m'), ('bone', '880k'), ('essence', '12.4k')]
for i, (kind, val) in enumerate(rows):
    y = 10 + i * 13
    ui.text(val, W - 22, y + 1, fill=INK if i == 0 else MUTE, outline=None, lower=True, align='right')
    ic = icon_sprite(T, kind, outline=(10, 12, 16)); log.add('icons', kind, ic[0])
    ui.blit(ic[0][::2, ::2] if False else ic[0], W - 19, y - 4, alpha=1)
# crypt hp hairline at the crypt
ui.text('crypt', 10, 404 - 13, fill=INK, outline=(20, 24, 30), lower=True)
ui.rgb[404 - 9, 40:110] = (60, 66, 76); ui.rgb[404 - 9, 40:96] = INK; ui.a[404 - 9, 40:110] = 1
# floating damage (sparse)
ui.text('1.2k', 150, 296, fill=INK, outline=(10, 12, 16), lower=True)
ui.text('+86', 58, 286, fill=JADE, outline=(6, 30, 22), lower=True, glow=.3)
# bottom sheet
by = 432
ui.blit(panel(W - 16, 28, CTA), 8, by)
ui.text('raise legion', 18, by + 5, fill=(230, 255, 248), outline=None, lower=True)
ui.text('lv 312  >  313', 18, by + 16, fill=(120, 200, 180), outline=None, lower=True)
ic = icon_sprite(T, 'soul', outline=(6, 30, 22)); ui.blit(ic[0], W - 72, by + 6)
ui.text('1.86m', W - 18, by + 10, fill=(230, 255, 248), outline=None, lower=True, align='right')
ui.glow_rect(10, by + 2, W - 20, 24, (40, 160, 120), .18)
# secondary actions: three square glass buttons
for i, (kind, nm, cd) in enumerate((('burst', 'reap', 0), ('wall', 'ossuary', .5), ('raise', 'reanimate', 0))):
    bx = 8 + i * 86
    ui.blit(panel(82, 20, GLASS), bx, by - 24)
    ic = icon_sprite(T, kind, outline=(10, 12, 16)); ui.blit(ic[0], bx + 3, by - 22)
    ui.text(nm, bx + 22, by - 17, fill=INK if not cd else MUTE, outline=None, lower=True)
    if cd: ui.text('12s', bx + 78, by - 17, fill=MUTE, outline=None, lower=True, align='right')
    log.add('icons', kind, ic[0])
# tab row text-only with active underline
tabs = ['battle', 'legion', 'crypt', 'relics', 'throne']
for i, t in enumerate(tabs):
    cx = 27 + i * 54
    on = i == 0
    ui.text(t, cx, H - 14, fill=INK if on else MUTE, outline=None, lower=True, align='center')
    if on: ui.rgb[H - 4, cx - 12:cx + 12] = JADE; ui.a[H - 4, cx - 12:cx + 12] = 1; ui.em[H - 4, cx - 12:cx + 12] += np.array(JADE) * .5
ui.rgb[H - 18, 8:W - 8] = (40, 44, 52); ui.a[H - 18, 8:W - 8] = 1
# discreet rewarded offer
ui.text('2x souls  watch', W - 10, 58, fill=MUTE, outline=None, lower=True, align='right')
ic = icon_sprite(T, 'play', outline=(10, 12, 16)); ui.blit(ic[0], W - 102, 53) if False else None

img = composite_ui(img, ui, K, glow_r=6, glow_s=.5)
to_img(img).save(f'{OUT}/mockup5_frostgrave.png')
STG.hi('final with UI', img); STG.save(f'{OUT}/mockup5_build.png', cols=5, tw=300)
vfx_samples(log, dict(slash=(190, 255, 235), burst=(230, 255, 248), bolt=(60, 230, 170), ring=(120, 255, 210), holy=(255, 190, 110)))
sheet(log, f'{OUT}/mockup5_assets.png')
print('done')
