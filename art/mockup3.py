"""Mockup 3 — 'Ashen Siege': gritty dark realism. Chunky 4x pixels, desaturated mud & ash, burning hamlet, rain, restrained iron UI."""
import sys; sys.path.insert(0, '.')
from common import *
from themes import base_theme

OUT = 'out/m3'; os.makedirs(OUT, exist_ok=True)
W, H, K = 480, 270, 4
log = AssetLog('m3'); STG = Stages()
T = base_theme(
    bone=Mat(make_ramp('#1e1a14', '#d8cca8', 6, hue_shift=.04), tex=.5),
    cloth=Mat(make_ramp('#100c0a', '#5a4a3a', 5), tex=.8),
    cloth2=Mat(make_ramp('#0c0a08', '#3e3428', 4), tex=.6),
    rust=Mat(make_ramp('#140c08', '#8a5a34', 5), tex=1.2, spec=.4),
    flesh=Mat(make_ramp('#12140e', '#7e8466', 6, hue_shift=.04), tex=.9),
    flesh2=Mat(make_ramp('#1a1210', '#8a6c62', 5), tex=.9),
    ecloth=Mat(make_ramp('#140c0a', '#6e3a2e', 5), tex=.7),
    ecloth2=Mat(make_ramp('#0e0c0a', '#4e4436', 4), tex=.6),
    steel=Mat(make_ramp('#101114', '#a8aca8', 6), spec=.6, tex=.5),
    paint=Mat(make_ramp('#120e0a', '#7a6a44', 4), tex=.6),
    gold=Mat(make_ramp('#1a1208', '#b89a5a', 4)),
    plume=Mat(make_ramp('#1a0a0a', '#7a2a24', 4)),
    fur=Mat(make_ramp('#100c0a', '#6a5440', 5), tex=1.0),
    wood=Mat(make_ramp('#100a08', '#6a5038', 5), tex=1.0),
    stone=Mat(make_ramp('#0e0d0c', '#6e6a62', 5), tex=1.2),
    eye=Mat(ramp('#ff6a2a', '#ffb070', '#fff0d0'), emissive=True, glow=1.2),   # undead eyes burn ember-orange here
    rune=Mat(ramp('#c84a1a', '#ff8a40', '#ffd0a0'), emissive=True),
    bile=Mat(ramp('#8aa020', '#c8d860', '#f0f8c0'), emissive=True, glow=.6),
    spectral=Mat(make_ramp('#0c0e10', '#8a9a9a', 5), tex=.4),
    skin=Mat(make_ramp('#1e120e', '#c09478', 5)),
    holy=Mat(ramp('#d8a040', '#f0d090', '#fff8e0'), emissive=True, glow=.9),
    soulfire=Mat(ramp('#c8641e', '#ffa850', '#ffe0b0', '#fff8f0'), emissive=True),
    relic=Mat(make_ramp('#1a0a08', '#c8584a', 5)),
    crystal=Mat(make_ramp('#140c10', '#b09aa0', 5)),
    glassg=Mat(ramp('#c8641e', '#ffa850', '#ffe0b0'), emissive=True),
)
RS = dict(outline='selout', dither=.45, texk=1.0, ambient=.14, rim=(255, 140, 70), rim_dir=(1, 0), rim_strength=.4)
RSE = dict(RS, rim=(255, 120, 60), rim_dir=(1, 0), rim_strength=.55)  # fire behind enemies lights their backs
wd = World(W, H, K)
GROUND = 168
sky(wd, '#121010', '#5a3a28', 0, GROUND, steps=10, mid='#2a2220')
cloud_layer(wd, 0, 70, ['#0e0c0c', '#161414', '#1e1b1a', '#2a2522'], seed=3, scale=3, thresh=.35, stretch=5)
cloud_layer(wd, 40, 120, ['#1a1514', '#2a201c', '#3e2c24', '#5a3a2a'], seed=8, scale=4, thresh=.42, stretch=5)
STG.world('overcast sky (fire-lit underside)', wd)
ridge(wd, 150, 8, '#241c18', seed=4, freq=.02, top_col='#3e2c22', y_floor=GROUND)
# burning hamlet silhouette
rng = np.random.default_rng(3)
house_c = hx('#140e0c'); fires = []
for hx_ in range(250, 480, 26):
    hw = rng.integers(14, 22); hh = rng.integers(10, 18); base = 160 + rng.integers(0, 4)
    wd.rgb[base - hh:base, hx_:hx_ + hw] = house_c; wd.lit[base - hh:base, hx_:hx_ + hw] = .1
    for i in range(hw // 2 + 2):
        y = base - hh - i
        x0, x1 = hx_ - 1 + i, hx_ + hw + 1 - i
        if x1 > x0: wd.rgb[y, max(0, x0):min(W, x1)] = house_c
    if rng.random() < .75:
        fx = hx_ + rng.integers(2, hw - 2); fy = base - hh - hw // 2 + 2
        fires.append((fx, fy, rng.uniform(.7, 1.3)))
    wx = hx_ + hw // 2; wd.rgb[base - 6:base - 3, wx] = (255, 150, 60); wd.em[base - 6:base - 3, wx] += (255, 130, 40)
# chapel spire
for i in range(40):
    hw = max(0, int(i * .14))
    wd.rgb[118 + i, 400 - hw:401 + hw] = house_c
wd.rgb[150:160, 395:406] = house_c
for fx, fy, s in fires:
    fh = int(16 * s)
    for j in range(fh):
        t = j / fh
        hw = 5 * s * (1 - t) ** .6 * (0.8 + 0.4 * math.sin(j * 1.3 + fx))
        sway = math.sin(j * .5 + fx) * 1.5 * t
        for x in range(int(fx - hw + sway), int(fx + hw + sway) + 1):
            y = fy - j
            if 0 <= y < H and 0 <= x < W and rng.random() < 1 - t * .6:
                core = 1 - abs(x - fx - sway) / max(hw, 1)
                c = mix((190, 40, 8), (255, 240, 170), np.clip(core * (1 - t) * 1.4, 0, 1))
                wd.rgb[y, x] = c; wd.em[y, x] += c * 1.1; wd.lit[y, x] = 0
    wd.light(fx, fy, 70 * s, (255, 120, 40), 1.2)
# smoke plumes
for fx, fy, s in fires[::2]:
    for j in range(90):
        y = fy - 8 - j
        if y < 0: break
        cx = fx + j * .5 + math.sin(j * .12) * 4
        r = 2 + j * .12
        for x in range(int(cx - r), int(cx + r) + 1):
            if 0 <= x < W and rng.random() < .85 - j / 140:
                t = j / 90
                c = mix((60, 40, 30), (34, 30, 30), min(1, t * 2))
                wd.rgb[y, x] = mix(wd.rgb[y, x], c, .55 * (1 - t * .5))
pine_line(wd, 166, '#0e0b0a', seed=6, density=.06, hmin=6, hmax=14)
tree_line(wd, 168, '#0a0807', seed=7, density=.03, hmin=10, hmax=26)
STG.world('burning hamlet, smoke, treeline', wd)
ground(wd, GROUND - 2, ['#0a0807', '#120e0c', '#1a1512', '#231c17', '#2e251e', '#3a2e24'], seed=5, noise_scale=10,
       path=dict(y0=190, y1=236, cols=['#1c1612', '#261d17', '#30251c', '#3c2e22']),
       tufts=dict(n=260, cols=['#141410', '#22221a', '#34321e']))
# puddles reflecting fire-sky
for px_, py_, rx, ry in ((150, 222, 18, 3), (300, 240, 24, 3.5), (420, 206, 14, 2.5), (60, 250, 16, 3)):
    yy, xx = np.mgrid[0:H, 0:W]
    m = ((xx - px_) / rx) ** 2 + ((yy - py_) / ry) ** 2 <= 1
    wd.rgb[m] = mix(wd.rgb[m], (110, 64, 40), .6); wd.lit[m] = .3
    wd.em[m] += np.array([60, 30, 14], np.float32)
    top = m & ~np.roll(m, 1, 0); wd.rgb[top] = (40, 30, 24)
scatter_pebbles(wd, GROUND, H, 200, ['#0c0a08', '#4a3e32'], seed=3)
STG.world('mud terrain, puddles', wd)
pal = mkp(S.bone_palisade, T, log, 'bone palisade', rs=RS, cat='structures', w=80, h=70)
wd.blit(pal[0], -6, 214 - 70, pal[1])
pal2 = mkp(S.bone_palisade, T, None, rs=RS, cat='structures', w=80, h=58, seed=53)
wd.blit(pal2[0], -20, 236 - 58, pal2[1])
T_g = dict(T); T_g['fire'] = Mat(ramp('#c84a1a', '#ff8a40', '#ffd0a0', '#fff4e0'), emissive=True, glow=1.4)
brz = mkp(S.brazier, T_g, log, 'ember brazier', rs=RS, cat='structures')
wd.blit_c(brz, 78, 222); wd.light(78, 200, 60, (255, 130, 50), 1.1)
ban = mkp(S.banner, dict(T, cloth=Mat(make_ramp('#0a0808', '#3a2a24', 4), tex=1.0)), log, 'tattered standard', rs=RS, cat='structures', h=60)
wd.blit_c(ban, 66, 210)
cart = mkp(S.siege_ram_cart, T, log, 'siege mantlet', rs=RSE, cat='props')
wd.blit_c(cart, 440, 214)
cp = mkp(S.corpse, T, log, 'corpse', rs=RS); bp = mkp(S.bones_pile, T, log, 'bones', rs=RS)
for x, y in ((210, 226), (262, 236), (330, 218)): wd.blit_c(cp, x, y)
for x, y in ((180, 258), (300, 205)): wd.blit_c(bp, x, y)
g = mkp(S.gravestone, T, log, 'leaning grave', rs=RS, kind=2); wd.blit_c(g, 120, 186); wd.blit_c(g, 350, 182)
STG.world('palisade, standard, debris', wd)
skw = mk(S.skeleton_warrior, T, log, 'Skeleton Warrior', rs=RS)
skt = mk(S.skeleton_warrior, T, log, 'Skeleton Thrall', rs=RS, helmet=False, seed=8)
ska = mk(S.skeleton_archer, T, log, 'Skeleton Archer', rs=RS)
gh = mk(S.ghoul, T, log, 'Ghoul', rs=RS)
abo = mk(S.abomination, T, log, 'Corpse Hulk', rs=RS)
fm = mk(S.footman, T, log, 'Heavy Footman', rs=RSE)
mil = mk(S.militia, T, log, 'Torch Farmer', rs=RSE)
mil2 = mk(S.militia, T, None, rs=RSE, torch=False, seed=3)
xb = mk(S.crossbowman, T, log, 'Crossbowman', rs=RSE)
hd = mk(S.hound, T, log, 'War Hound', rs=RSE)
sh = lambda w: (shadow_sprite(w, 4, 140), None)
def place(sp, x, by, **kw):
    wd.blit_c(sh(int(sp[0].shape[1] * .7)), x, by + 2); wd.blit_c(sp, x, by, **kw)
allp = [(ska, 104, 198), (ska, 92, 226), (abo, 158, 218), (gh, 198, 204), (skw, 226, 226), (skt, 236, 196), (gh, 204, 232),
        (fm, 262, 210), (hd, 266, 232), (mil, 292, 196), (fm, 306, 228), (mil2, 336, 214), (xb, 378, 200), (mil, 392, 230), (xb, 420, 218)]
for s, x, y in sorted(allp, key=lambda t: t[2]): place(s, x, y)
for s, x, y in allp:
    if s is mil: wd.light(x - 9, y - 36, 46, (255, 140, 50), 1.2)
STG.world('units + enemies', wd)
# VFX: sparks, blood, arrows
burst(wd, 246, 202, 8, (255, 200, 120), seed=4, rays=8)
burst(wd, 240, 222, 6, (255, 170, 90), seed=5, rays=7)
for (x0, y0, x1, y1) in ((112, 182, 196, 176), (104, 208, 220, 202)):
    bolt(wd, x0, y0, x1, y1, (150, 130, 110), core=(220, 210, 190), trail=4, em=.2)
bolt(wd, 368, 186, 252, 182, (150, 130, 110), core=(220, 210, 190), trail=4, em=.2)
rngb = np.random.default_rng(9)
for _ in range(22):  # blood spatter
    x, y = 250 + rngb.integers(-14, 14), 206 + rngb.integers(-10, 26)
    wd.rgb[y, x] = (90, 14, 12)
cr = mkp(S.crow, T, log, 'crow', rs=dict(outline=None))
for x, y in ((180, 60), (196, 52), (320, 80), (210, 70)): wd.blit_c(cr, x, y)
STG.world('vfx: sparks, bolts, blood, crows', wd)

img = light_pass(wd, (0.66, 0.58, 0.52))
img += radial(H * K, W * K, 370 * K, 160 * K, 220 * K, 1.6, sy=.45)[..., None] * np.array([200, 90, 30]) * .45
STG.hi('lighting', img)
pts = []
motes(pts, W * K, H * K, 220, (100, 900), (255, 140, 60), K, seed=2, glow=.6)
em_hi = up(wd.em, K); img, pem = particles_hi(img, pts, K); em_hi += pem
img = bloom(img, em_hi, thresh=200, r1=6, r2=26, s1=.7, s2=.7)
img = apply_fog(img, [fog_band(H * K, W * K, 165 * K, 16 * K, '#4a3a30', .5, seed=3, scale=4),
                      fog_band(H * K, W * K, 262 * K, 16 * K, '#100c0a', .5, seed=4)])
# rain: pixel-aligned diagonal streaks
rr = np.random.default_rng(11)
for _ in range(700):
    x = rr.integers(0, W); y = rr.integers(-10, H); L = rr.integers(3, 7)
    for j in range(L):
        xx, yy = (x - j // 2) * K, (y + j) * K
        if 0 <= xx < W * K - K and 0 <= yy < H * K - K:
            img[yy:yy + K, xx:xx + K] = img[yy:yy + K, xx:xx + K] * .7 + np.array([150, 150, 160]) * .3
img = grade(img, lift=(.03, .02, .015), gain=(1.05, .98, .9), sat=.72, contrast=1.12, gamma=.98)
img *= vignette(H * K, W * K, .6, 1.8)[..., None]
STG.hi('bloom, haze, rain, desaturated grade', img)

# ---------------- UI: restrained iron & leather
ui = UI(W, H)
IRON = dict(out='#050404', b_hi='#8a8278', b_mid='#4a443e', b_lo='#1e1a18', inner='#0a0908', fill_top='#1e1814', fill_bot='#120e0c',
            border=2, chamfer=1, corner='rivet', corner_col='#b0a898', corner_off=1, tex=.5, fill_alpha=.82)
LEATH = dict(IRON, fill_top='#3a2618', fill_bot='#24160e', b_hi='#a08a6a', b_mid='#5a4632', b_lo='#2a1e14')
BLOODB = dict(IRON, fill_top='#5a1410', fill_bot='#2e0a08', b_hi='#c8a888', b_mid='#6a5040', corner='rivet')
BONE = ((236, 226, 200), (180, 166, 136)); EMB = ((255, 200, 140), (230, 110, 40))
for n, st in (('iron panel', IRON), ('leather panel', LEATH), ('blood button', BLOODB)): log.add('ui', n, panel(36, 20, st))
# top-left: region text only, with thin rule
ui.text('ASHEN HAMLET', 8, 7, grad=BONE, outline=(6, 4, 2), shadow=(0, 0, 0))
ui.text('WAVE 23', 8, 18, grad=EMB, outline=(6, 4, 2))
ui.rgb[28, 8:120] = (90, 80, 68); ui.a[28, 8:120] = .8
ui.blit(bar(112, 6, .45, '#c83a20', '#6a1408', dict(IRON, border=1, chamfer=0, corner=None, inner=None), ticks=6), 8, 31)
ui.text('PALISADE', 8, 40, fill=(160, 150, 130), outline=(6, 4, 2))
ui.blit(bar(64, 6, .62, '#b8aa86', '#6a5c40', dict(IRON, border=1, chamfer=0, corner=None, inner=None), ticks=8), 56, 40)
# resources: bare icons and numbers, top right
res = [('soul', '3,412', ((220, 210, 190), (170, 150, 120))), ('corpse', '87', BONE), ('bone', '640', BONE), ('gold', '1,920', ((240, 210, 150), (180, 130, 60)))]
x = W - 6
for kind, val, gc in reversed(res):
    tw = F.text_width(val)
    x -= tw + 4
    ui.text(val, x, 9, grad=gc, outline=(6, 4, 2))
    ic = icon_sprite(T, kind, outline=(6, 4, 2)); x -= 18; ui.blit(ic[0], x, 4); log.add('icons', kind, ic[0])
    x -= 6
# event: champion approaching
ui.blit(panel(124, 18, BLOODB), W - 130, 26)
ui.text('BANNER CAPTAIN NEARS', W - 68, 32, fill=(255, 220, 200), outline=(20, 4, 2), align='center')
# bottom-left: commands as a leather strip
ui.blit(panel(232, 30, LEATH), 6, H - 36)
cmds = [('raise', 'RAISE', 0), ('wall', 'WALL', 0), ('burst', 'REAP', .7), ('plague', 'ROT', .3)]
for i, (kind, nm, cd) in enumerate(cmds):
    bx = 11 + i * 56
    ui.blit(button(20, 20, dict(IRON, corner=None, chamfer=1), cooldown=cd), bx, H - 31)
    ic = icon_sprite(T, kind, outline=(6, 4, 2)); ui.blit(ic[0], bx + 2, H - 29); log.add('icons', 'cmd ' + kind, ic[0])
    ui.text(nm, bx + 23, H - 25, fill=(220, 206, 176) if not cd else (120, 110, 96), outline=(6, 4, 2))
# bottom-right: legion count + raise CTA
ui.text('LEGION 27/32', W - 108, H - 29, grad=BONE, outline=(6, 4, 2), align='right')
ui.text('+1 PER 4 CORPSES', W - 108, H - 18, fill=(150, 140, 120), outline=(6, 4, 2), align='right')
ui.blit(panel(96, 30, BLOODB), W - 102, H - 36)
ic = icon_sprite(T, 'corpse', outline=(6, 4, 2)); ui.blit(ic[0], W - 98, H - 29)
ui.text('RAISE DEAD', W - 46, H - 30, grad=((255, 230, 210), (220, 170, 140)), outline=(20, 4, 2), align='center')
ui.text('20 CORPSES', W - 46, H - 19, fill=(200, 160, 130), outline=(20, 4, 2), align='center')
# minimal side nav (icons only)
for i, kind in enumerate(('tower', 'scroll', 'relic', 'map', 'crown')):
    y = 66 + i * 22
    ui.blit(panel(20, 20, dict(IRON, corner=None)), W - 26, y)
    ic = icon_sprite(T, kind, outline=(6, 4, 2)); ui.blit(ic[0], W - 24, y + 2); log.add('icons', 'nav ' + kind, ic[0])
# damage text, small and grim
ui.text('64', 254, 168, fill=(230, 220, 200), outline=(10, 4, 2))
ui.text('118', 236, 180, grad=EMB, outline=(20, 4, 2))
ui.text('+1 CORPSE', 150, 160, fill=(200, 190, 160), outline=(10, 4, 2))
for s, x, y in allp:
    hp_pip(ui, x - 6, y - s[0].shape[0] - 3, 12, .35 + (x % 9) / 14, col=(190, 180, 150) if x < 250 else (190, 50, 30))

img = composite_ui(img, ui, K, glow_r=6, glow_s=.3)
to_img(img).save(f'{OUT}/mockup3_ashen_siege.png')
STG.hi('final with UI', img); STG.save(f'{OUT}/mockup3_build.png')
vfx_samples(log, dict(slash=(230, 200, 160), burst=(255, 200, 120), bolt=(150, 130, 110), ring=(255, 150, 80), holy=(240, 200, 120)))
sheet(log, f'{OUT}/mockup3_assets.png')
print('done')
