"""Iteration 2 — 'Frostgrave' baseline + Moonlit features.
Portrait closed / portrait drawer-open / landscape closed / landscape side-drawer-open."""
import sys; sys.path.insert(0, '.')
from common import *
from themes import base_theme

OUT = 'out/m6'; os.makedirs(OUT, exist_ok=True)
log = AssetLog('m6')
G = lambda a, b, n=5, **k: Mat(make_ramp(a, b, n, **k))
T = base_theme(
    bone=G('#1a1e26', '#f2f4f2', 6, hue_shift=.02),
    cloth=G('#0a0c12', '#3a4250', 5), cloth2=G('#08090e', '#262a34', 4),
    rust=G('#0e1014', '#5a606a', 4), wood=G('#0c0c10', '#4a4848', 4), leather=G('#0c0c10', '#3a3a40', 4),
    steel=Mat(make_ramp('#141820', '#f4f8fc', 6, hue_shift=-.02), spec=1.0), metal=G('#0c0e12', '#5a6070', 5),
    gold=G('#2a2010', '#e8d0a0', 4), flesh=G('#101416', '#8a9896', 5), flesh2=G('#141618', '#9a9aa0', 5),
    spectral=G('#0a1418', '#bff0e6', 5), stitch=G('#1a1a1c', '#4a4a50', 3),
    ecloth=G('#20242c', '#dfe4ea', 5), ecloth2=G('#14161c', '#7a808a', 4), paint=G('#20242c', '#e6eaee', 4),
    plume=G('#2a1a0a', '#e8a040', 4), skin=G('#2a1e1a', '#e6c8b4', 5), fur=Mat(make_ramp('#14161a', '#c8ccd0', 5), tex=.5),
    cape=G('#14161c', '#c8ccd4', 5), robe=G('#2a2e36', '#f8f8f6', 6), stone=Mat(make_ramp('#0c0e12', '#9aa2ae', 6), tex=.6),
    roof=Mat(make_ramp('#0a0c10', '#d8e0ea', 5), tex=.3), blade=Mat(make_ramp('#1a2028', '#ffffff', 6), spec=1.4),
    eye=Mat(ramp('#3dffc0', '#b0ffe6', '#ffffff'), emissive=True, glow=1.5),
    rune=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8'), emissive=True), orb=Mat(ramp('#2be0a6', '#9affdc', '#ffffff'), emissive=True, glow=1.8),
    doorglow=Mat(ramp('#0a5a44', '#2be0a6', '#9affdc', '#f0fffa'), emissive=True, glow=1.0),
    glass=Mat(ramp('#2be0a6', '#9affdc', '#f0fffa'), emissive=True), holy=Mat(ramp('#e89a30', '#ffd08a', '#fff6e0'), emissive=True, glow=1.2),
    fire=Mat(ramp('#e8701a', '#ffb050', '#ffe0a0', '#fff8ec'), emissive=True, glow=1.4),
    soulfire=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8', '#ffffff'), emissive=True),
    bile=Mat(ramp('#2be0a6', '#8affd6', '#e8fff8'), emissive=True, glow=.8),
    crystal=G('#101a24', '#b8e0f0', 5), relic=G('#1a1410', '#e8b070', 5), glassg=Mat(ramp('#2be0a6', '#9affdc', '#f0fffa'), emissive=True),
)
T_nec = dict(T, cloth=G('#06080c', '#26303a', 5), cloth2=Mat(ramp('#0a3a30', '#147a5e', '#2be0a6', '#8affd6'), emissive=False))
RS = dict(outline='selout', rim=(120, 255, 210), rim_dir=(1, 0), rim_strength=.55, dither=.15, texk=.3)
RSE = dict(outline='selout', rim=(255, 190, 110), rim_dir=(-1, 0), rim_strength=.5, dither=.15, texk=.3)
RSP = dict(outline='selout', rim=(220, 230, 245), rim_dir=(0, -1), rim_strength=.35, dither=.15, texk=.3)

# ---------------- shared sprite library (logged once)
S_ = {}
def U(key, fn, label, t=T, rs=RS, **kw):
    S_[key] = mk(fn, t, log, label, rs=rs, **kw)
U('nec', S.necromancer, 'Necromancer', t=T_nec)
U('skw', S.skeleton_warrior, 'Skeleton Warrior')
U('skt', S.skeleton_warrior, 'Skeleton Thrall', helmet=False, seed=9)
U('ska', S.skeleton_archer, 'Skeleton Archer')
U('gh', S.ghoul, 'Ghoul')
U('wr', S.wraith, 'Wraith')
U('abo', S.abomination, 'Corpse Hulk')
U('fm', S.footman, 'Frost Paladin', rs=RSE)
U('hd', S.hound, 'Tracker Wolf', rs=RSE)
U('xb', S.crossbowman, 'Pass Warden', rs=RSE)
U('pr', S.priest, 'Holy Sister', rs=RSE)
U('mil', S.militia, 'Torchbearer', rs=RSE)
U('boss', S.boss_knight, 'Sir Aldren, the Last Guard', rs=RSE)
PINE = {h: mkp(S.snow_pine, T, log if h == 110 else None, 'snow pine', rs=RSP, h=h, seed=70 + h) for h in (60, 80, 110, 140)}
ROCK = mkp(S.snow_rock, T, log, 'snow rock', rs=RSP)
CRYPT = mkp(S.crypt, T, log, 'frost crypt', rs=dict(RS, rim_strength=.3), cat='structures')
CIRC = mkp(S.summoning_circle, T, log, 'summoning circle', rs=dict(outline=None), cat='vfx', rx=26, ry=6)
CORPSE = mkp(S.corpse, dict(T, cloth=G('#20242c', '#c8ccd4', 5), cloth2=G('#14161c', '#7a808a', 4)), log, 'fallen paladin', rs=RSP)
BONES = mkp(S.bones_pile, T, log, 'bone pile', rs=RSP)
GRAVES = [mkp(S.gravestone, T, log, f'grave {k}', rs=RSP, kind=k, seed=20 + k) for k in range(3)]
BRZ = mkp(S.brazier, dict(T, fire=Mat(ramp('#0f8a5c', '#2fe0a0', '#8dffd6', '#eafff7'), emissive=True, glow=1.6)), log, 'soulfire brazier', rs=RSP, cat='structures')
BAN = mkp(S.banner, dict(T, cloth=G('#06080c', '#2a343e', 5)), log, 'legion standard', rs=RSP, cat='structures', h=50)

def build(W, H, K, L, stages=None):
    """L: layout dict. Returns hi-res image (no UI) and placement info."""
    wd = World(W, H, K)
    HZ = L['horizon']
    sky(wd, '#141820', '#aab4c0', 0, HZ, steps=16, mid='#4a5462')
    moon(wd, *L['moon'], 15, '#b4bcc8', '#7e8896', seed=5)
    stars(wd, 60, int(HZ * .5), seed=3, col=(200, 210, 230))
    cloud_layer(wd, int(HZ * .35), int(HZ * .62), ['#2a313c', '#38404c', '#48515e', '#5c6674'], seed=4, scale=4, thresh=.55, stretch=6, alpha=.9)
    if stages: stages.world('sky, moon, thin clouds', wd)
    n = len(L['ridges'])
    cols = [('#7a8694', '#b8c4d0'), ('#5e6a78', '#a0acba'), ('#444e5a', '#7a8694'), ('#2e353e', '#56606c'), ('#1e232a', '#3a424c')]
    for i, (b, a) in enumerate(L['ridges']):
        c, tc = cols[i]
        ridge(wd, b, a, c, seed=10 + i, freq=(.02 + i * .008) * L.get('fq', 1), top_col=tc, y_floor=HZ + 2, jag=1.4, lit=.15)
        if i >= 2: pine_line(wd, b + 6, c, seed=20 + i, density=.25, hmin=6 + i * 2, hmax=12 + i * 4, lit=.15)
    castle_silhouette(wd, L['keep'][0], L['keep'][1], L['keep'][2], '#3a424e', win='#ffc070', seed=6, lit=.15, rim='#6a7482')
    if stages: stages.world('5 receding ridges, enemy keep', wd)
    ground(wd, HZ - 2, ['#7e8a98', '#98a4b0', '#aeb8c4', '#c2ccd6', '#d4dce4', '#e2e8ee'], seed=5, noise_scale=4,
           path=dict(y0=L['path'][0], y1=L['path'][1], cols=['#7a8490', '#8a94a0', '#9aa4ae']), tufts=dict(n=90, cols=['#4a525c', '#6a7480']))
    # snow drift shading bands (soft blue shadows)
    for (cy, amp, ph) in L['drifts']:
        for x in range(W):
            y = int(cy + math.sin(x * .03 + ph) * amp)
            if 0 <= y < H: wd.rgb[y:y + 2, x] *= .9
    if stages: stages.world('snowfield + drifts', wd)
    # props: pines midground
    for (x, y, h) in L['pines_mid']: wd.blit_c(PINE[h], x, y)
    cr = CRYPT[0]; wd.blit(cr, L['crypt'][0], L['crypt'][1] - cr.shape[0], CRYPT[1])
    for bx, by in L['brz']: wd.blit_c(BRZ, bx, by); wd.light(bx, by - 22, 60, (60, 255, 190), 1.0)
    wd.blit_c(BAN, *L['banner'])
    wd.blit_c(CIRC, *L['circle']); wd.light(L['circle'][0], L['circle'][1] - 6, 60, (60, 255, 190), 1.1, sy=.5)
    for i, (x, y) in enumerate(L['graves']): wd.blit_c(GRAVES[i % 3], x, y)
    for x, y in L['corpses']: wd.blit_c(CORPSE, x, y)
    for x, y in L['bones']: wd.blit_c(BONES, x, y)
    for x, y in L['rocks']: wd.blit_c(ROCK, x, y)
    if stages: stages.world('crypt, braziers, pines, debris', wd)
    sh = lambda w: (shadow_sprite(w, 4, 70), None)
    placed = []
    for key, x, y in sorted(L['units'], key=lambda t: t[2]):
        sp = S_[key]
        if key == 'wr':
            wd.blit_c(sp, x, y, alpha=.82); wd.light(x, y - 18, 34, (90, 255, 210), .5)
        else:
            wd.blit_c(sh(int(sp[0].shape[1] * .7)), x, y + 2); wd.blit_c(sp, x, y)
        placed.append((key, x, y, sp[0].shape[0]))
        if key == 'mil': wd.light(x - 9, y - 36, 44, (255, 160, 70), .75)
        if key == 'pr': wd.light(x, y - 30, 36, (255, 210, 130), .8)
        if key == 'boss': wd.light(x, y - 40, 70, (255, 200, 130), .7)
        if key == 'nec': wd.light(x + 12, y - 50, 60, (60, 255, 190), 1.2)
    if stages: stages.world('legion vs. invaders', wd)
    # VFX
    pts = []
    for (x, y) in L['slashes']: slash_arc(wd, x, y, 11, -1.8, .5, (190, 255, 235), thick=2)
    for (x, y) in L['bursts']: burst(wd, x, y, 7, (230, 255, 248), seed=x, rays=8)
    for (x0, y0, x1, y1) in L['bolts']: bolt(wd, x0, y0, x1, y1, (60, 230, 170), core=(230, 255, 250), trail=2.4)
    for (x0, y0, x1, y1) in L['ebolts']: bolt(wd, x0, y0, x1, y1, (255, 200, 110), core=(255, 250, 230), trail=2.2)
    for (x, y) in L['harvest']:
        ring(wd, x, y, 7, 2.5, (90, 255, 200), em=.9)
        soul_trail(pts, x, y - 4, L['circle'][0], L['circle'][1] - 10, K, n=34, seed=x, arc=-34, col=(120, 255, 210))
    if 'wall' in L:  # bone wall spell active
        x, y = L['wall']
        for i in range(7):
            hh = 10 + (i % 3) * 4
            for j in range(hh):
                for dx in (-1, 0, 1):
                    xx, yy = x + i * 2 + dx * (j < hh - 3), y - j + i * 3
                    if 0 <= xx < W and 0 <= yy < H:
                        wd.rgb[yy, xx] = mix((150, 160, 170), (245, 248, 250), j / hh)
                        wd.lit[yy, xx] = 1
            wd.em[y - hh + i * 3, x + i * 2] += (90, 255, 200)
    if stages: stages.world('vfx: slashes, soul bolts, harvest', wd)
    # foreground frame
    for (x, y, h) in L['pines_fg']: wd.blit_c(PINE[h], x, y, tint=(.55, .6, .68))
    img = light_pass(wd, (0.9, 0.94, 1.0))
    if stages: stages.hi('lighting', img)
    em_hi = up(wd.em, K); img, pem = particles_hi(img, pts, K); em_hi += pem
    img += radial(H * K, W * K, L['moon'][0] * K, L['moon'][1] * K, 80 * K, 2)[..., None] * np.array([200, 210, 225]) * .18
    img = bloom(img, em_hi, thresh=235, r1=6, r2=24, s1=.85, s2=.65)
    img = apply_fog(img, [fog_band(H * K, W * K, (HZ - 30) * K, 34 * K, '#c4ccd6', .45, seed=1, scale=3),
                          fog_band(H * K, W * K, HZ * K, 14 * K, '#dfe6ec', .4, seed=2, scale=4)])
    rr = np.random.default_rng(4)
    for _ in range(int(W * H / 300)):
        x, y = rr.integers(0, W * K), rr.integers(0, H * K)
        s = K if rr.random() < .8 else K * 2
        x, y = x // K * K, y // K * K
        img[y:y + s, x:x + s] = img[y:y + s, x:x + s] * .25 + np.array([240, 244, 250]) * .75
    img = grade(img, sat=.88, contrast=1.05, gain=(.98, 1.0, 1.03))
    img *= vignette(H * K, W * K, .35, 2.4)[..., None]
    if stages: stages.hi('bloom, mist, snow, grade', img)
    return img, placed

# ---------------- UI kit (Frostgrave language)
INK = (232, 236, 240); MUTE = (130, 138, 150); JADE = (110, 255, 205); AMBER = (255, 190, 110)
GLASS = dict(out='#0a0c10', b_hi='#3a4250', b_mid='#2a303a', b_lo='#1e222a', inner=None, fill_top='#141820', fill_bot='#10131a', border=1, chamfer=0, fill_alpha=.72, alpha=.8)
CTA = dict(GLASS, b_hi='#9affdc', b_mid='#2be0a6', b_lo='#0e6a50', fill_top='#123a32', fill_bot='#0c2a24', fill_alpha=.92)
SHEET = dict(GLASS, fill_top='#0e1116', fill_bot='#0a0c10', fill_alpha=.94, alpha=1, b_hi='#4a5260')
log.add('ui', 'glass panel', panel(40, 20, GLASS)); log.add('ui', 'jade cta', panel(40, 20, CTA)); log.add('ui', 'drawer sheet', panel(40, 20, SHEET))

def disc(r, fill=(16, 19, 26), edge=(70, 78, 92), a=.8):
    n = 2 * r + 1; yy, xx = np.mgrid[0:n, 0:n]; d = np.sqrt((xx - r) ** 2 + (yy - r) ** 2)
    out = np.zeros((n, n, 4), np.float32)
    m = d <= r; out[m, :3] = fill; out[m, 3] = 255 * a
    e = (d <= r) & (d > r - 1); out[e, :3] = edge; out[e, 3] = 255
    return out

def skill_btn(ui, cx, cy, kind, cd=0.0, label=None, r=13, ready_glow=True):
    ui.blit(disc(r), cx - r, cy - r)
    # cooldown arc (jade hairline = remaining ready portion)
    for i in range(int(r * 7)):
        a = i / (r * 7)
        ang = -math.pi / 2 + a * math.tau
        x, y = int(round(cx + math.cos(ang) * r)), int(round(cy + math.sin(ang) * r))
        if 0 <= x < ui.w and 0 <= y < ui.h:
            on = a >= cd
            ui.rgb[y, x] = JADE if on else (60, 66, 76); ui.a[y, x] = 1
            if on and ready_glow and cd == 0: ui.em[y, x] += np.array(JADE) * .5
    ic = icon_sprite(T, kind, outline=(10, 12, 16))
    ui.blit(ic[0], cx - 8, cy - 8, alpha=1 if cd == 0 else .55)
    if label: label = f'{int(cd * 30)}s' if cd else label
    if label: ui.text(label, cx, cy + r + 3, fill=INK if cd == 0 else MUTE, outline=(14, 16, 20), lower=True, align='center')
    return ic

def boss_bar(ui, cx, y, w, frac, name='sir aldren, the last guard', lv='lv 40'):
    ui.text(name, cx - w // 2, y, fill=AMBER, outline=(20, 14, 8), lower=True)
    ui.text(lv, cx + w // 2, y, fill=INK, outline=(20, 14, 8), lower=True, align='right')
    yb = y + 11
    ui.rgb[yb, cx - w // 2:cx + w // 2] = (60, 54, 48); ui.a[yb, cx - w // 2:cx + w // 2] = 1
    fw = int(w * frac)
    ui.rgb[yb, cx - w // 2:cx - w // 2 + fw] = AMBER; ui.em[yb, cx - w // 2:cx - w // 2 + fw] += np.array(AMBER) * .5
    for k in range(1, 4):  # phase ticks
        x = cx - w // 2 + int(w * k / 4); ui.rgb[yb - 1:yb + 2, x] = INK; ui.a[yb - 1:yb + 2, x] = 1

def handle(ui, cx, y, label='swipe up'):
    ui.rgb[y, cx - 16:cx + 16] = INK; ui.a[y, cx - 16:cx + 16] = .9
    ui.rgb[y + 1, cx - 16:cx + 16] = INK; ui.a[y + 1, cx - 16:cx + 16] = .9
    if label: ui.text(label, cx, y - 11, fill=INK, outline=(14, 16, 20), lower=True, align='center')

def top_hud(ui, W, region='frostgrave pass', wave='214', compact=False):
    ui.text(region, 10, 10, fill=INK, outline=(14, 16, 20), lower=True)
    ui.text(wave, 10, 20, fill=INK, outline=(14, 16, 20), scale=3, spacing=2)
    ww = F.text_width(wave, 2, scale=3)
    ui.text('wave', 14 + ww, 34, fill=MUTE, outline=(14, 16, 20), lower=True)
    rows = [('soul', '4.21m', '+86k/s'), ('bone', '880k', None), ('essence', '12.4k', None)]
    for i, (kind, val, rate) in enumerate(rows):
        y = 10 + i * 13
        ui.text(val, W - 22, y + 1, fill=INK if i == 0 else MUTE, outline=(14, 16, 20), lower=True, align='right')
        ic = icon_sprite(T, kind, outline=(10, 12, 16)); ui.blit(ic[0], W - 19, y - 4)
        log.add('icons', kind, ic[0])
    ui.text('+86k/s', W - 22, 49, fill=JADE, outline=(6, 30, 22), lower=True, align='right')

def roster(ui, x, y, w, rows_n=4, row_h=34):
    """Legion level-up list in glass rows."""
    data = [('skw', 'skeleton warrior', 'lv 48', 'dps 2.4k', '86.1k', .7, True), ('ska', 'bone archer', 'lv 41', 'dps 3.1k', '120k', .35, True),
            ('wr', 'wraith', 'lv 19', 'eth 940', '410k', .8, True), ('abo', 'corpse hulk', 'lv 6', 'hp 61k', '1.2m', .1, False),
            ('gh', 'ghoul', 'lv 22', 'hp 18k', '240k', .5, True)]
    for i, (key, name, lv, stat, cost, prog, ok) in enumerate(data[:rows_n]):
        ry = y + i * row_h
        ui.blit(panel(w, row_h - 4, GLASS), x, ry)
        # portrait in a hairline square
        pw = 28
        ui.blit(panel(pw, row_h - 8, dict(GLASS, fill_top='#1a2028', fill_bot='#12161c')), x + 2, ry + 2)
        sp = S_[key][0]; sh_, sw_ = sp.shape[:2]
        if key == 'abo': crop = sp[2:2 + row_h - 10, 22:22 + pw - 2]
        else: crop = sp[0:row_h - 10, max(0, sw_ // 2 - (pw - 2) // 2):sw_ // 2 + (pw - 2) // 2]
        ui.blit(crop, x + 3, ry + 3)
        ui.text(name, x + pw + 7, ry + 4, fill=INK if ok else MUTE, outline=None, lower=True)
        ui.text(lv, x + pw + 7, ry + 15, fill=JADE if ok else MUTE, outline=None, lower=True)
        ui.text(stat, x + pw + 7 + F.text_width(lv, lower=True) + 8, ry + 15, fill=MUTE, outline=None, lower=True)
        bx0 = x + pw + 7; bw = w - pw - 7 - 78
        ui.rgb[ry + row_h - 8, bx0:bx0 + bw] = (50, 56, 66); ui.a[ry + row_h - 8, bx0:bx0 + bw] = 1
        ui.rgb[ry + row_h - 8, bx0:bx0 + int(bw * prog)] = JADE if ok else MUTE
        bx = x + w - 72
        ui.blit(panel(68, row_h - 10, CTA if ok else GLASS), bx, ry + 3)
        ui.text('level up' if ok else 'locked', bx + 34, ry + 6, fill=(230, 255, 248) if ok else MUTE, outline=None, lower=True, align='center')
        ic = icon_sprite(T, 'soul', outline=(6, 30, 22)); ui.blit(ic[0][4:14, 2:14] if False else ic[0], bx + 2, ry + 12, alpha=1 if ok else .5)
        ui.text(cost, bx + 64, ry + 17, fill=INK if ok else MUTE, outline=None, lower=True, align='right')
        if i == 0:
            ui.rgb[ry + 2:ry + 5, x + w - 4:x + w - 1] = AMBER; ui.a[ry + 2:ry + 5, x + w - 4:x + w - 1] = 1

def tabs_row(ui, x, y, w, items, active=0):
    step = w // len(items)
    for i, t in enumerate(items):
        cx = x + step * i + step // 2
        on = i == active
        ui.text(t, cx, y, fill=INK if on else MUTE, outline=None, lower=True, align='center')
        if on:
            ui.rgb[y + 11, cx - 12:cx + 12] = JADE; ui.a[y + 11, cx - 12:cx + 12] = 1; ui.em[y + 11, cx - 12:cx + 12] += np.array(JADE) * .5

def float_text(ui, items):
    for t, x, y, kind in items:
        if kind == 'dmg': ui.text(t, x, y, fill=INK, outline=(10, 12, 16), lower=True)
        elif kind == 'crit': ui.text(t, x, y, fill=AMBER, outline=(30, 16, 4), lower=True, thick=True)
        else: ui.text(t, x, y, fill=JADE, outline=(6, 30, 22), lower=True, glow=.3)

# ================================================================= PORTRAIT
W, H, K = 270, 480, 4
LP = dict(horizon=262, moon=(196, 92), ridges=[(150, 30), (182, 26), (214, 20), (240, 14), (258, 10)], keep=(196, 236, .55),
          path=(330, 372), drifts=[(300, 3, 0), (400, 4, 2), (452, 5, 4)],
          pines_mid=[(250, 300, 80), (232, 292, 60)], crypt=(-80, 380), brz=[(66, 388)], banner=(84, 372), circle=(42, 400),
          graves=[(108, 300), (150, 296), (220, 304)], corpses=[(170, 430), (200, 396)], bones=[(120, 440), (240, 440)], rocks=[(30, 470), (250, 460)],
          units=[('nec', 44, 398), ('ska', 70, 352), ('ska', 64, 436), ('gh', 100, 418), ('abo', 96, 372), ('skw', 128, 346), ('skw', 132, 398), ('skt', 124, 440),
                 ('wr', 90, 318), ('wr', 150, 330),
                 ('fm', 160, 360), ('hd', 162, 424), ('fm', 172, 400), ('mil', 196, 338), ('pr', 206, 382), ('xb', 236, 350), ('hd', 196, 448), ('boss', 232, 438)],
          slashes=[(144, 336), (146, 388)], bursts=[(152, 332), (154, 384)], bolts=[(80, 330, 152, 326), (74, 414, 160, 410)], ebolts=[(228, 336, 168, 332)],
          harvest=[(170, 426), (200, 392)], pines_fg=[(282, 500, 140), (-8, 500, 110)])
STP = Stages()
imgP, placedP = build(W, H, K, LP, STP)

def portrait_closed(img):
    ui = UI(W, H)
    top_hud(ui, W)
    boss_bar(ui, W // 2, 72, 170, .58)
    ui.text('boss  0:42', W // 2 + 6, 80, fill=MUTE, outline=(14, 16, 20), lower=True, align='center') if False else None
    # wave progress hairline under the big number
    ui.rgb[52, 10:100] = (60, 66, 76); ui.rgb[52, 10:78] = JADE; ui.a[52, 10:100] = 1; ui.em[52, 10:78] += np.array(JADE) * .5
    # skill rail (right edge, vertical)
    rail = [('raise', 0, 'raise'), ('burst', 0, 'burst'), ('wall', .45, 'wall'), ('plague', .2, 'plague')]
    for i, (k, cd, lb) in enumerate(rail):
        ic = skill_btn(ui, W - 20, 132 + i * 44, k, cd, lb)
        log.add('icons', 'skill ' + k, ic[0])
    # auto chip
    ui.blit(panel(30, 13, CTA), W - 35, 98); ui.text('auto', W - 20, 101, fill=(230, 255, 248), outline=None, lower=True, align='center')
    # army + crypt status (left, tiny)
    ui.text('legion 34/40', 10, H - 22, fill=INK, outline=(14, 16, 20), lower=True)
    ui.text('crypt', 10, 250, fill=INK, outline=(14, 16, 20), lower=True)
    ui.rgb[256, 38:96] = (60, 66, 76); ui.rgb[256, 38:84] = INK; ui.a[256, 38:96] = 1
    # floating text over units
    float_text(ui, [('1.2k', 150, 314, 'dmg'), ('4.9k', 156, 368, 'crit'), ('+86', 178, 410, 'soul'), ('+120', 204, 374, 'soul')])
    for key, x, y, h in placedP:
        if key in ('boss', 'nec', 'wr'): continue
        hp_pip(ui, x - 6, y - h - 3, 12, .35 + (x * 7 % 10) / 15, col=JADE if x < 155 else AMBER, back=(30, 34, 40))
    handle(ui, W // 2, H - 8)
    return composite_ui(img.copy(), ui, K, glow_r=6, glow_s=.5)

SHIFT = 196
def portrait_open(img):
    sh = img.copy()
    sh[:-SHIFT * K] = img[SHIFT * K:]
    sh[-SHIFT * K:] = 0
    sh[:-SHIFT * K] *= .92
    ui = UI(W, H)
    # compact header over the pushed-up scene
    ui.text('214', 10, 8, fill=INK, outline=(14, 16, 20), scale=2, spacing=1)
    ui.text('wave', 44, 15, fill=MUTE, outline=(14, 16, 20), lower=True)
    ui.text('4.21m', W - 22, 9, fill=INK, outline=(14, 16, 20), lower=True, align='right')
    ui.blit(icon_sprite(T, 'soul', outline=(10, 12, 16))[0], W - 19, 4)
    boss_bar(ui, W // 2 + 4, 30, 150, .58)
    for key, x, y, h in placedP:
        if key in ('boss', 'nec', 'wr') or y - SHIFT - h < 50: continue
        hp_pip(ui, x - 6, y - SHIFT - h - 3, 12, .35 + (x * 7 % 10) / 15, col=JADE if x < 155 else AMBER, back=(30, 34, 40))
    float_text(ui, [('4.9k', 156, 368 - SHIFT, 'crit'), ('+86', 178, 410 - SHIFT, 'soul')])
    DY = H - SHIFT - 8
    ui.blit(panel(W, SHIFT + 14, SHEET), 0, DY)
    handle(ui, W // 2, DY + 5, label=None)
    ui.text('hides after 6s idle', W - 10, DY + 3, fill=MUTE, outline=None, lower=True, align='right')
    # skills row inside drawer
    sk = [('raise', 0, 'raise'), ('burst', 0, 'burst'), ('wall', .45, 'wall'), ('plague', .2, 'plague')]
    for i, (k, cd, lb) in enumerate(sk):
        skill_btn(ui, 30 + i * 46, DY + 26, k, cd, k, r=11)
    ui.blit(panel(46, 15, CTA), W - 54, DY + 19); ui.text('auto on', W - 31, DY + 23, fill=(230, 255, 248), outline=None, lower=True, align='center')
    ui.rgb[DY + 53, 8:W - 8] = (40, 44, 52); ui.a[DY + 53, 8:W - 8] = 1
    tabs_row(ui, 4, DY + 58, W - 8, ['legion', 'crypt', 'research', 'relics', 'throne'], 0)
    ui.text('legion  34/40', 10, DY + 76, fill=INK, outline=None, lower=True)
    for i, t in enumerate(('x1', 'x10', 'max')):
        cx = W - 74 + i * 26
        on = i == 1
        ui.text(t, cx, DY + 76, fill=JADE if on else MUTE, outline=None, lower=True, align='center')
    roster(ui, 6, DY + 89, W - 12, rows_n=3, row_h=36)
    return composite_ui(sh, ui, K, glow_r=6, glow_s=.5)

pc = portrait_closed(imgP); to_img(pc).save(f'{OUT}/v2_portrait_closed.png')
po = portrait_open(imgP); to_img(po).save(f'{OUT}/v2_portrait_drawer_open.png')
STP.hi('final, drawer closed', pc); STP.hi('final, drawer open', po)
STP.save(f'{OUT}/v2_portrait_build.png', cols=6, tw=260)

# ================================================================= LANDSCAPE
W, H, K = 480, 270, 4
LL = dict(horizon=150, moon=(330, 50), ridges=[(70, 26), (96, 22), (118, 18), (134, 12), (146, 8)], keep=(360, 136, .7), fq=.7,
          path=(196, 236), drifts=[(176, 3, 0), (238, 4, 2)],
          pines_mid=[(456, 176, 80), (440, 168, 60), (130, 166, 60)], crypt=(-30, 226), brz=[(108, 228), (14, 230)], banner=(124, 216), circle=(84, 236),
          graves=[(160, 172), (196, 168), (300, 174), (420, 180)], corpses=[(276, 228), (318, 202)], bones=[(220, 244), (380, 240)], rocks=[(470, 270), (12, 272)],
          units=[('nec', 86, 232), ('ska', 128, 190), ('ska', 120, 224), ('abo', 160, 214), ('gh', 196, 228), ('skw', 222, 196), ('skw', 230, 222), ('skt', 206, 180),
                 ('wr', 170, 176), ('wr', 236, 166),
                 ('fm', 258, 194), ('hd', 262, 228), ('fm', 276, 214), ('mil', 304, 186), ('pr', 320, 220), ('xb', 350, 194), ('mil', 366, 228), ('xb', 390, 210), ('boss', 432, 232)],
          slashes=[(244, 184), (250, 212)], bursts=[(252, 180), (256, 208)], bolts=[(136, 176, 252, 170), (128, 210, 262, 204)], ebolts=[(342, 178, 268, 174)],
          harvest=[(276, 226), (318, 200)], pines_fg=[(486, 292, 140)])
STL = Stages()
imgL, placedL = build(W, H, K, LL, STL)

def landscape_closed(img):
    ui = UI(W, H)
    top_hud(ui, W)
    ui.rgb[52, 10:100] = (60, 66, 76); ui.rgb[52, 10:78] = JADE; ui.a[52, 10:100] = 1
    boss_bar(ui, W // 2 + 10, 10, 170, .58)
    # skills: bottom-centre row
    for i, (k, cd, lb) in enumerate([('raise', 0, 'raise'), ('burst', 0, 'burst'), ('wall', .45, 'wall'), ('plague', .2, 'plague')]):
        skill_btn(ui, W // 2 - 66 + i * 44, H - 32, k, cd, lb)
    ui.blit(panel(30, 13, CTA), W // 2 + 110, H - 38); ui.text('auto', W // 2 + 125, H - 35, fill=(230, 255, 248), outline=None, lower=True, align='center')
    ui.text('legion 34/40', 10, H - 22, fill=INK, outline=(14, 16, 20), lower=True)
    # side handle (right edge) for the drawer
    ui.rgb[H // 2 - 16:H // 2 + 16, W - 5:W - 3] = INK; ui.a[H // 2 - 16:H // 2 + 16, W - 5:W - 3] = .9
    float_text(ui, [('1.2k', 250, 158, 'dmg'), ('4.9k', 262, 196, 'crit'), ('+86', 280, 212, 'soul')])
    for key, x, y, h in placedL:
        if key in ('boss', 'nec', 'wr'): continue
        hp_pip(ui, x - 6, y - h - 3, 12, .35 + (x * 7 % 10) / 15, col=JADE if x < 250 else AMBER, back=(30, 34, 40))
    return composite_ui(img.copy(), ui, K, glow_r=6, glow_s=.5)

PW = 196
def landscape_open(img):
    # scene pans left so the clash stays visible beside the side sheet
    SX = 110
    sh = img.copy(); sh[:, :-SX * K] = img[:, SX * K:]; sh[:, -SX * K:] = 0; sh *= .94
    ui = UI(W, H)
    ui.text('214', 10, 8, fill=INK, outline=(14, 16, 20), scale=2)
    ui.text('wave', 44, 15, fill=MUTE, outline=(14, 16, 20), lower=True)
    boss_bar(ui, (W - PW) // 2 + 10, 30, 150, .58)
    DX = W - PW
    ui.blit(panel(PW + 4, H, SHEET), DX, 0)
    ui.rgb[H // 2 - 16:H // 2 + 16, DX + 4:DX + 6] = INK; ui.a[H // 2 - 16:H // 2 + 16, DX + 4:DX + 6] = .9
    for i, (k, cd) in enumerate([('raise', 0), ('burst', 0), ('wall', .45), ('plague', .2)]):
        skill_btn(ui, DX + 26 + i * 36, 22, k, cd, None, r=11)
    ui.text('4.21m', W - 22, 42, fill=INK, outline=None, lower=True, align='right'); ui.blit(icon_sprite(T, 'soul', outline=(10, 12, 16))[0], W - 19, 37)
    ui.rgb[52, DX + 10:W - 6] = (40, 44, 52); ui.a[52, DX + 10:W - 6] = 1
    tabs_row(ui, DX + 8, 58, PW - 12, ['legion', 'crypt', 'lore', 'relics', 'throne'], 0)
    ui.text('legion 34/40', DX + 12, 78, fill=INK, outline=None, lower=True)
    ui.text('x10', W - 10, 78, fill=JADE, outline=None, lower=True, align='right')
    roster(ui, DX + 10, 92, PW - 16, rows_n=5, row_h=35)
    ui.text('hides after 6s idle', W - 10, H - 12, fill=MUTE, outline=None, lower=True, align='right')
    for key, x, y, h in placedL:
        if key in ('boss', 'nec', 'wr') or x - SX > W - PW - 6 or x - SX < 4: continue
        hp_pip(ui, x - SX - 6, y - h - 3, 12, .35 + (x * 7 % 10) / 15, col=JADE if x < 250 else AMBER, back=(30, 34, 40))
    return composite_ui(sh, ui, K, glow_r=6, glow_s=.5)

lc = landscape_closed(imgL); to_img(lc).save(f'{OUT}/v2_landscape_closed.png')
lo = landscape_open(imgL); to_img(lo).save(f'{OUT}/v2_landscape_drawer_open.png')
STL.hi('final, drawer closed', lc); STL.hi('final, side drawer open', lo)
STL.save(f'{OUT}/v2_landscape_build.png')
vfx_samples(log, dict(slash=(190, 255, 235), burst=(230, 255, 248), bolt=(60, 230, 170), ring=(120, 255, 210), holy=(255, 190, 110)))
sheet(log, f'{OUT}/v2_assets.png')
print('done')
