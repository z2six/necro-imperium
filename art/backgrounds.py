"""Battle backgrounds: three per region (early waves, the mid boss stretch, the boss), all from one biome but each its
own place, plus one per stage of Aurelgard. Same recipe as mockups 3 and 4: a graded sky, layered silhouettes, a lit
ground band where the armies walk, emissive windows and fires, then a light pass, fog, god rays, bloom and a grade.
Called from game_assets.py with its namespace (sprites, theme, output folder).
Battle layout is fixed: 520x480, horizon at y=330, the marching lane at y 384-430."""
import numpy as np, math, os
from PIL import Image
from core import *
from scene import *

BW, BH, HZ = 520, 480, 330
SHIPPED = {'frost', 'ash', 'eclipse'}          # regions in the game today; the rest are painted ahead of their content

def paint(ns, out_dir, future_dir, trial=None):
    """trial: list of (region, variant) to render with the depth pass into future_dir/../persp (for review)"""
    PERSP = [False]
    S, T, SPR, mkp, Mat, make_ramp, ramp = ns['S'], ns['T'], ns['SPR'], ns['mkp'], ns['Mat'], ns['make_ramp'], ns['ramp']
    RSP, RSE = ns['RSP'], ns['RSE']
    PINE = {h: mkp(S.snow_pine, T, None, rs=RSP, h=h, seed=70 + h) for h in (60, 80, 110, 140)}
    ROCK = mkp(S.snow_rock, T, None, rs=RSP)
    bark = lambda a, b: dict(T, bark=Mat(make_ramp(a, b, 5), tex=.6))
    DT = {k: mkp(S.dead_tree, bark(*c), None, rs=RSP, h=h, w=w, seed=21 + i)
          for i, (k, c, h, w) in enumerate([('ash', ('#0a0809', '#3a302c'), 80, 60), ('bog', ('#080c0a', '#2a3428'), 110, 80),
                                             ('bogs', ('#080c0a', '#2a3428'), 70, 50), ('red', ('#0c0809', '#3a2628'), 90, 64),
                                             ('pale', ('#0e0e10', '#5a5a5e'), 100, 70)])}
    CART = mkp(S.siege_ram_cart, T, None, rs=RSE)
    WAGON = mkp(S.wagon, T, None, rs=RSE)
    STAKES = mkp(S.bone_palisade, dict(T, wood=Mat(make_ramp('#0e0a0a', '#5a4a44', 5), tex=1.0), bloodblade=Mat(ramp('#b03040', '#ff6070', '#ffd0d0'), emissive=True)), None, rs=RSE, w=70, h=40)
    FENCE = mkp(S.fence, T, None, rs=RSP, w=60)
    BRAZ = mkp(S.brazier, T, None, rs=RSE)
    BAN = {c: mkp(S.banner, dict(T, cloth=Mat(make_ramp(*cc, 5))), None, rs=RSE, h=50)
           for c, cc in (('red', ('#1a0608', '#c83a3a')), ('gold', ('#1a1206', '#e8c070')), ('blue', ('#060a1a', '#5a7ac8')))}

    def grave(wd, i, x, y): wd.blit_c((SPR[f'grave{i % 3}']['rgba'], SPR[f'grave{i % 3}']['em']), x, y)

    # ------------------------------------------------------------------ small painters
    def rect(wd, x0, y0, x1, y1, col, lit=.1):
        x0, x1, y0, y1 = int(max(0, x0)), int(min(BW, x1)), int(max(0, y0)), int(min(BH, y1))
        if x1 > x0 and y1 > y0:
            wd.rgb[y0:y1, x0:x1] = hx(col) if isinstance(col, str) else col; wd.a[y0:y1, x0:x1] = 1; wd.lit[y0:y1, x0:x1] = lit

    def win(wd, x, y, col, w=1, h=2, k=.9, light=0):
        x, y = int(x), int(y)
        if 0 <= x < BW - w and 0 <= y < BH - h:
            c = hx(col); wd.rgb[y:y + h, x:x + w] = c; wd.em[y:y + h, x:x + w] += c * k; wd.lit[y:y + h, x:x + w] = 0
            if light: wd.light(x, y, light, c, .6)

    def gable(wd, x0, x1, base, hh, col, lit=.1):
        rect(wd, x0, base - hh, x1, base, col, lit)
        w = x1 - x0
        for i in range(w // 2 + 2):
            rect(wd, x0 - 1 + i, base - hh - i, x1 + 1 - i, base - hh - i + 1, col, lit)

    def spire(wd, cx, base, w, h, col, lit=.1):
        for i in range(int(h)):
            hw = w / 2 * (i / h)
            rect(wd, cx - hw, base - h + i, cx + hw + 1, base - h + i + 1, col, lit)

    def tower(wd, x, base, w, h, col, cap=None, winc=None, rng=None, crenel=True, lit=.1):
        rect(wd, x, base - h, x + w, base, col, lit)
        if crenel and not cap:
            for k in range(0, w, 4): rect(wd, x + k, base - h - 3, x + k + 2, base - h, col, lit)
        if cap == 'spire': spire(wd, x + w / 2, base - h, w + 4, h * .5, col, lit)
        if cap == 'cone': spire(wd, x + w / 2, base - h, w + 2, w * 1.1, col, lit)
        if winc and rng is not None:
            for k in range(int(h / 9)):
                if rng.random() < .6: win(wd, x + w / 2, base - h + 5 + k * 9, winc)

    def house_row(wd, x0, x1, base, col, winc, rng, hmin=10, hmax=20, wmin=14, wmax=24, p_win=.6, gap=(2, 8)):
        x = x0
        while x < x1:
            w = int(rng.integers(wmin, wmax)); h = int(rng.integers(hmin, hmax))
            gable(wd, x, x + w, base + int(rng.integers(0, 3)), h, col)
            for k in range(w // 6):
                if rng.random() < p_win: win(wd, x + 3 + k * 6, base - h + 4 + int(rng.integers(0, max(1, h - 8))), winc)
            x += w + int(rng.integers(*gap))

    def crenel_wall(wd, x0, x1, base, h, col, lit=.1, step=6):
        rect(wd, x0, base - h, x1, base, col, lit)
        for x in range(int(x0), int(x1), step): rect(wd, x, base - h - 4, x + step // 2, base - h, col, lit)

    def fire(wd, fx, fy, s, rng, light=True):
        fh = int(14 * s)
        for j in range(fh):
            t = j / fh; hw = 4 * s * (1 - t) ** .6 * (0.8 + 0.4 * math.sin(j * 1.3 + fx)); sway = math.sin(j * .5 + fx) * 1.5 * t
            for x in range(int(fx - hw + sway), int(fx + hw + sway) + 1):
                y = int(fy - j)
                if 0 <= y < BH and 0 <= x < BW and rng.random() < 1 - t * .6:
                    core = 1 - abs(x - fx - sway) / max(hw, 1)
                    c = mix((190, 70, 20), (255, 230, 170), np.clip(core * (1 - t) * 1.4, 0, 1))
                    wd.rgb[y, x] = c; wd.em[y, x] += c * .9; wd.lit[y, x] = 0
        if light: wd.light(fx, fy, 60 * s, (255, 140, 60), 1.0)

    def smoke(wd, fx, fy, rng, n=110, col0=(60, 44, 36), col1=(34, 30, 30), drift=.5, k=.5):
        for j in range(n):
            y = int(fy - 8 - j)
            if y < 0: break
            cx = fx + j * drift + math.sin(j * .12) * 4; r = 2 + j * .12
            for x in range(int(cx - r), int(cx + r) + 1):
                if 0 <= x < BW and rng.random() < .85 - j / (n * 1.45):
                    t = j / n; c = mix(col0, col1, min(1, t * 2))
                    wd.rgb[y, x] = mix(wd.rgb[y, x], c, k * (1 - t * .5))

    def glow_pool(wd, cx, cy, rx, ry, col, emk=.25, alpha=.55):
        yy, xx = np.mgrid[0:BH, 0:BW]; mm = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 <= 1
        wd.rgb[mm] = mix(wd.rgb[mm], hx(col), alpha); wd.lit[mm] = .3; wd.em[mm] += hx(col) * emk

    def water(wd, y0, y1, tint, k=.55, ripple=True):
        """mirror what sits above y0 into a still band, darkened and tinted; emissive mirrors too"""
        h = y1 - y0
        src = wd.rgb[max(0, y0 - h):y0][::-1]; srce = wd.em[max(0, y0 - h):y0][::-1]
        n = min(h, src.shape[0])
        for j in range(n):
            off = int(2 * math.sin(j * .9)) if ripple and j % 2 else 0
            row = np.roll(src[j], off, 0); rowe = np.roll(srce[j], off, 0)
            wd.rgb[y0 + j] = mix(row, hx(tint), k + j / h * .25); wd.em[y0 + j] += rowe * .5 * (1 - j / h)
        wd.lit[y0:y1] = .4; wd.a[y0:y1] = 1
        for j in range(0, h, 3): wd.rgb[y0 + j, ::7] = wd.rgb[y0 + j, ::7] * 1.15

    def sun_disc(wd, cx, cy, r, col, halo):
        yy, xx = np.mgrid[0:BH, 0:BW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2)
        wd.rgb += (np.clip(1 - d / (r * 6), 0, 1) ** 2)[..., None] * hx(halo) * .6 * (yy < HZ)[..., None]
        m = d < r; wd.rgb[m] = hx(col); wd.em[m] += hx(col) * .8; wd.lit[m] = 0

    def eclipse(wd, ex, ey, er):
        yy, xx = np.mgrid[0:BH, 0:BW]; d = np.sqrt((xx - ex) ** 2 + (yy - ey) ** 2)
        ringm = (d > er - 1.5) & (d < er + 1.5); wd.rgb[ringm] = (255, 120, 110); wd.em[ringm] += (255, 70, 60)
        corona = np.clip(1 - (d - er) / (er * 1.5), 0, 1) * (d >= er); wd.rgb += (corona ** 2)[..., None] * np.array([70, 18, 18]) * (yy < HZ)[..., None]
        wd.rgb[d < er - 1.5] = (10, 6, 8)
        wd.lights.append((ex, ey, er * 9, np.array([200, 60, 60], np.float32), .35, 1, 1.4))

    def aurora(wd, y0, cols, seed):
        rng = np.random.default_rng(seed)
        for band in range(3):
            ph = rng.random() * 9; amp = rng.uniform(10, 22); yb = y0 + band * 18
            c = hx(cols[band % len(cols)])
            for x in range(BW):
                yc = yb + amp * math.sin(x * .012 + ph) + 6 * math.sin(x * .05 + ph * 2)
                L = int(30 + 20 * math.sin(x * .03 + ph))
                for j in range(L):
                    y = int(yc - j)
                    if 0 <= y < HZ:
                        a = (1 - j / L) ** 1.5 * .35 * (.6 + .4 * math.sin(x * .2 + band))
                        wd.rgb[y, x] = mix(wd.rgb[y, x], c, a); wd.em[y, x] += c * a * .25

    def lanterns(wd, x0, x1, y, sag, col, step=12, rng=None):
        for x in range(int(x0), int(x1)):
            t = (x - x0) / max(1, x1 - x0); yy = int(y + sag * 4 * t * (1 - t))
            if 0 <= yy < BH: wd.rgb[yy, x] = mix(wd.rgb[yy, x], (20, 16, 14), .7)
            if (x - x0) % step == step // 2: win(wd, x, yy + 1, col, 2, 2, 1.0, light=14)

    def stained(wd, cx, cy, r, cols):
        yy, xx = np.mgrid[0:BH, 0:BW]; d = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2); ang = np.arctan2(yy - cy, xx - cx)
        m = d < r
        seg = ((ang + math.pi) / (2 * math.pi) * 12).astype(int) + (d > r * .55) * 3
        C = np.array([hx(c) for c in cols])
        col = C[seg % len(C)]
        lead = (np.abs(((ang + math.pi) / (2 * math.pi) * 12) % 1 - .5) > .42) | (np.abs(d - r * .55) < .8) | (d > r - 1.2)
        col = np.where(lead[..., None], np.array([30, 24, 30.]), col)
        wd.rgb[m] = col[m]; wd.em[m] += col[m] * .9 * (~lead[m])[..., None]; wd.lit[m] = 0
        wd.light(cx, cy + r * 3, r * 7, (255, 200, 150), .8)

    def finish(wd, name, ambient, fogs, gradek, rays=None, region=None):
        if PERSP[0]: foreground(wd, region or name, np.random.default_rng(3))
        img = light_pass(wd, ambient)
        img = apply_fog(img, [fog_band(BH, BW, y, h, c, a, seed=s, scale=3) for (y, h, c, a, s) in fogs])
        if rays: img = img + god_rays(BH, BW, *rays[:2], hx(rays[2]), strength=rays[3], n=14, seed=7, spread=rays[4] if len(rays) > 4 else .9, length=rays[5] if len(rays) > 5 else 1.0)
        img = img + blur_f(wd.em, 3) * .35
        img = grade(img, **gradek)
        d = out_dir if (region or name) in SHIPPED else future_dir
        if PERSP[0]: d = os.path.join(os.path.dirname(future_dir), 'persp'); os.makedirs(d, exist_ok=True)
        Image.fromarray(np.clip(img, 0, 255).astype(np.uint8), 'RGB').save(f'{d}/bg_{name}.png', optimize=True)
        Image.fromarray(np.clip(wd.em, 0, 255).astype(np.uint8), 'RGB').save(f'{d}/bg_{name}_e.png', optimize=True)

    def ground_std(wd, cols, path, tufts, seed, ns_=8, pebbles=None):
        ground(wd, HZ - 2, cols, seed=seed, noise_scale=ns_, path=dict(y0=384, y1=430, cols=path), tufts=dict(n=tufts[0], cols=tufts[1]))
        if PERSP[0]: depth_ground(wd, cols, path, tufts, seed)
        elif pebbles: scatter_pebbles(wd, HZ, BH, 220, pebbles, seed=seed + 1)

    VP = (260, HZ - 40)
    def depth_ground(wd, cols, path, tufts, seed):
        """re-texture the ground plane in perspective: patches stretch and grow toward the viewer, furrows and
        wheel tracks converge on a vanishing point, the far field hazes into the horizon, near tufts are tall"""
        rng = np.random.default_rng(seed + 50)
        R = np.array([hx(c) for c in cols]); P = np.array([hx(c) for c in path])
        N = value_noise(64, 1024, 18, seed + 3, 4)
        for y in range(HZ - 1, BH):
            s = (y - VP[1]) / (BH - VP[1])                       # 0 at the vanishing point, 1 at the bottom edge
            zrow = int(np.clip((1 / max(s, .05) - 1) * 6, 0, 63))  # depth into the field
            u = ((np.arange(BW) - VP[0]) / s + 512).astype(int) % 1024
            n = N[zrow, u]
            on_path = 384 <= y < 430
            ramp_ = P if on_path else R
            v = n * .75 + (1 - s) * .35 + (bayer(1, BW, 0, y)[0] - .5) * .2
            if not on_path: v = v - (s - .6) * .5                   # near ground darker, far ground catches the sky
            idx = np.clip(v * len(ramp_), 0, len(ramp_) - 1).astype(int)
            wd.rgb[y] = ramp_[idx]
        # converging tracks and furrows
        for k in range(-14, 15):
            xb = VP[0] + k * 46 + int(rng.integers(-14, 15))
            for y in range(HZ + 2, BH):
                if 380 <= y < 432 and abs(k) < 6: continue
                t = (y - VP[1]) / (BH - VP[1]); x = int(VP[0] + (xb - VP[0]) * t)
                if 0 <= x < BW:
                    wd.rgb[y, x] *= .87
                    if t > .7 and x + 1 < BW: wd.rgb[y, x + 1] *= .93
        # wheel ruts along the lane, edges of the road in perspective
        for yy_ in (386, 428):
            wd.rgb[yy_:yy_ + 2] *= .8
        # tufts: tiny near the horizon, tall near the viewer
        tc = [hx(c) for c in tufts[1]]
        for _ in range(tufts[0] * 2):
            y = int(HZ + (BH - HZ) * rng.random() ** .7); x = int(rng.integers(0, BW))
            if 382 <= y < 432: continue
            s = (y - VP[1]) / (BH - VP[1]); hgt = max(1, int(s * s * 7))
            for i in range(hgt):
                for dx in ((0,) if hgt < 4 else (-1, 0, 1)):
                    xx_ = x + dx + (i * dx) // 3
                    if 0 <= y - i < BH and 0 <= xx_ < BW: wd.rgb[y - i, xx_] = tc[min(i * len(tc) // hgt, len(tc) - 1)]
        # pebbles grow with nearness
        for _ in range(160):
            y = int(HZ + (BH - HZ) * rng.random() ** .6); x = int(rng.integers(0, BW - 4))
            if 382 <= y < 432: continue
            s = (y - VP[1]) / (BH - VP[1]); r_ = max(1, int(s * 3))
            wd.rgb[y:y + r_, x:x + r_ + 1] *= .6; wd.rgb[y, x:x + r_] = np.minimum(255, wd.rgb[y, x:x + r_] * 1.25)

    def foreground(wd, kind, rng):
        """big dark shapes in front of the battle, cut by the frame: the viewer stands somewhere"""
        dark = hx({'frost': '#0e1218', 'ash': '#0a0807', 'eclipse': '#0c0809', 'sunspire': '#1a100c', 'cathedral': '#0e100a'}.get(kind, '#0a0a0c'))
        rim = hx({'frost': '#8a9ab0', 'ash': '#a0583a', 'eclipse': '#a04040', 'sunspire': '#ffb070', 'cathedral': '#d8c890'}.get(kind, '#666666'))
        yy, xx = np.mgrid[0:BH, 0:BW]
        for (cx, cy, rx, ry) in ((-10, 500, 90, 44), (540, 506, 110, 50), (150, 520, 50, 30)):
            nn = value_noise(BH, BW, 30, abs(int(cx)) + 7, 3)
            m = (((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (nn - .5) * .5) < 1
            wd.rgb[m] = dark; wd.lit[m] = .15; wd.em[m] = 0
            top = m & ~np.roll(m, 2, 0)
            wd.rgb[top] = mix(dark, rim, .45)
        return

    # ================================================================== I. FROSTGRAVE PASS
    def frost(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(1 + v)
        if v == 0:   # the pass under a cold moon (the original)
            sky(wd, '#141820', '#aab4c0', 0, HZ, steps=16, mid='#4a5462'); moon(wd, 380, 120, 15, '#b4bcc8', '#7e8896', seed=5)
            stars(wd, 90, 200, seed=3, col=(200, 210, 230))
            cloud_layer(wd, 60, 160, ['#2a313c', '#38404c', '#48515e', '#5c6674'], seed=4, scale=4, thresh=.55, stretch=6, alpha=.9)
            cols = [('#7a8694', '#b8c4d0'), ('#5e6a78', '#a0acba'), ('#444e5a', '#7a8694'), ('#2e353e', '#56606c'), ('#1e232a', '#3a424c')]
            for i, (b, a) in enumerate([(220, 34), (252, 28), (282, 22), (306, 15), (322, 10)]):
                c, tc = cols[i]
                top = ridge(wd, b, a, c, seed=10 + i, freq=(.02 + i * .008) * .8, top_col=tc, y_floor=HZ + 2, jag=1.4, lit=.15)
                if i >= 2: pine_line(wd, top + 3, c, seed=20 + i, density=.25, hmin=6 + i * 2, hmax=12 + i * 4, lit=.15)
            castle_silhouette(wd, 400, 312, .6, '#3a424e', win='#ffc070', seed=6, lit=.15, rim='#6a7482')
        elif v == 1:  # the huntmaster's woods under the aurora
            sky(wd, '#070a12', '#3a4a5a', 0, HZ, steps=16, mid='#141e2c'); stars(wd, 160, 220, seed=13, col=(210, 225, 240))
            aurora(wd, 120, ['#3affb0', '#2ad0c8', '#7a9aff'], 5)
            cols = [('#2a3644', '#5a6a7c'), ('#1e2834', '#46566a'), ('#141c26', '#34404e')]
            for i, (b, a) in enumerate([(250, 30), (290, 20), (318, 12)]):
                top = ridge(wd, b, a, cols[i][0], seed=40 + i, freq=.018 + i * .01, top_col=cols[i][1], y_floor=HZ + 2, jag=1.2, lit=.15)
                pine_line(wd, top + 3, cols[i][0], seed=44 + i, density=.45, hmin=10 + i * 6, hmax=22 + i * 10, lit=.12)
            gable(wd, 300, 344, 326, 14, '#141a22'); rect(wd, 336, 296, 340, 312, '#141a22')
            for x in (306, 318, 330): win(wd, x, 316, '#ffb050', 2, 3, 1.0, light=26)
            smoke(wd, 338, 296, rng, n=70, col0=(70, 78, 90), col1=(40, 46, 56), drift=.3, k=.35)
        else:         # the last guard's tower, storm closing in
            sky(wd, '#0c1018', '#6a7484', 0, HZ, steps=14, mid='#2a323e')
            cloud_layer(wd, 10, 120, ['#1a1e26', '#242a34', '#2e3540', '#3a424e'], seed=21, scale=3, thresh=.38, stretch=5)
            cloud_layer(wd, 90, 220, ['#2a3038', '#3a424c', '#4a5460', '#5e6874'], seed=22, scale=4, thresh=.45, stretch=6, alpha=.9)
            for i, (b, a, c, tc) in enumerate([(240, 40, '#3a4452', '#7a8696'), (286, 24, '#262e38', '#56606e'), (316, 12, '#1a2028', '#3a444e')]):
                ridge(wd, b, a, c, seed=50 + i, freq=.02 + i * .008, top_col=tc, y_floor=HZ + 2, jag=1.5, lit=.15)
            # the tower on its crag, right of centre
            ridge(wd, 300, 0, '#1a2028', seed=1, y_floor=HZ + 2)
            for k in range(40): rect(wd, 380 - k * .6, 250 + k * 2, 470 + k * .4, 252 + k * 2, '#161b22')
            tower(wd, 404, 254, 30, 120, '#161b22', winc='#ffc070', rng=rng)
            for k in range(0, 34, 6): rect(wd, 402 + k, 130, 405 + k, 134, '#161b22')
            fire(wd, 419, 132, 1.3, rng); wd.light(419, 120, 140, (255, 150, 70), .7)
            rect(wd, 140, 300, 220, 322, '#161b22'); rect(wd, 150, 286, 166, 300, '#161b22')  # ruined wall
            for x in range(140, 220, 8): rect(wd, x, 296, x + 4, 300, '#161b22')
        ground_std(wd, ['#7e8a98', '#98a4b0', '#aeb8c4', '#c2ccd6', '#d4dce4', '#e2e8ee'], ['#a4aebb', '#b0bac6', '#bcc6d0'],
                   (120, ['#4a525c', '#6a7480']), 5 + v, ns_=4)
        for (cy, amp, ph) in [(372, 3, 0), (440, 4, 2), (470, 5, 4)]:
            for x in range(BW):
                y = int(cy + math.sin(x * .03 + ph) * amp); wd.rgb[y:y + 2, x] *= .9
        if v == 0:
            for i, (x, y) in enumerate([(170, 342), (236, 338), (330, 346), (470, 350)]): grave(wd, i, x, y)
            wd.blit_c(ROCK, 300, 350); wd.blit_c(ROCK, 505, 364)
            for (x, y, h) in [(500, 352, 80), (470, 342, 60), (150, 338, 60)]: wd.blit_c(PINE[h], x, y)
            wd.lights.append((380, 120, 160, np.array([120, 130, 150], np.float32), .25, 1, 1.6))
        elif v == 1:
            for (x, y, h) in [(120, 350, 140), (200, 340, 80), (470, 348, 110), (520, 360, 140), (40, 356, 110)]: wd.blit_c(PINE[h], x, y)
            wd.blit_c(ROCK, 260, 352)
        else:
            for i, (x, y) in enumerate([(200, 344), (250, 340), (300, 346)]): grave(wd, i, x, y)
            wd.blit_c(BRAZ, 360, 352); wd.light(360, 330, 70, (255, 150, 70), .9)
            wd.blit_c(BAN['blue'], 470, 352); wd.blit_c(ROCK, 120, 356)
            for (x, y, h) in [(30, 354, 110), (90, 344, 80)]: wd.blit_c(PINE[h], x, y)
        amb = [(0.9, 0.94, 1.0), (0.72, 0.84, 0.95), (0.78, 0.82, 0.92)][v]
        fogs = [[(HZ - 30, 34, '#c4ccd6', .45, 1), (HZ, 14, '#dfe6ec', .4, 2)],
                [(HZ - 26, 30, '#6a8a9a', .4, 3), (HZ, 14, '#c8dce4', .35, 4)],
                [(HZ - 40, 40, '#8a94a2', .5, 5), (HZ, 14, '#d0d8e0', .4, 6)]][v]
        finish(wd, ['frost', 'frost_1', 'frost_2'][v], amb, fogs, dict(sat=[.88, .95, .82][v], contrast=1.05, gain=(.98, 1.0, 1.03)), region='frost')

    # ================================================================== II. ASHEN HAMLET
    def ash(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(10 + v)
        house_c = hx('#140e0c'); fires = []
        if v == 0:   # the burning hamlet (the original)
            sky(wd, '#100e0e', '#4a3226', 0, HZ, steps=12, mid='#2a2220')
            cloud_layer(wd, 20, 140, ['#0e0c0c', '#161414', '#1e1b1a', '#2a2522'], seed=3, scale=3, thresh=.35, stretch=5)
            cloud_layer(wd, 110, 230, ['#1a1514', '#2a201c', '#3a2a22', '#4e3428'], seed=8, scale=4, thresh=.42, stretch=5)
            ridge(wd, 300, 14, '#221a16', seed=4, freq=.02, top_col='#3a2a22', y_floor=HZ)
            r2 = np.random.default_rng(1)
            for hx_ in range(230, BW - 24, 26):
                hw = r2.integers(14, 22); hh = r2.integers(10, 18); base = 322 + r2.integers(0, 4)
                wd.rgb[base - hh:base, hx_:hx_ + hw] = house_c; wd.lit[base - hh:base, hx_:hx_ + hw] = .1
                for i in range(hw // 2 + 2):
                    y = base - hh - i; x0, x1 = hx_ - 1 + i, hx_ + hw + 1 - i
                    if x1 > x0: wd.rgb[y, max(0, x0):min(BW, x1)] = house_c
                if r2.random() < .7: fires.append((hx_ + r2.integers(2, hw - 2), base - hh - hw // 2 + 2, r2.uniform(.6, 1.1)))
                wx = hx_ + hw // 2; wd.rgb[base - 6:base - 3, wx] = (255, 150, 60); wd.em[base - 6:base - 3, wx] += (220, 120, 40)
            for i in range(46):
                hw = max(0, int(i * .14)); wd.rgb[272 + i, 430 - hw:431 + hw] = house_c
            wd.rgb[310:322, 424:437] = house_c
        elif v == 1:  # Mother Mire's bog: sick green dusk, a broken mill, the hamlet burning far off
            sky(wd, '#0c0e0c', '#4a4a2e', 0, HZ, steps=12, mid='#22261c')
            cloud_layer(wd, 30, 160, ['#121410', '#1a1e16', '#24281e', '#323626'], seed=31, scale=3, thresh=.4, stretch=5)
            ridge(wd, 296, 16, '#1a1c14', seed=33, freq=.02, top_col='#2e3222', y_floor=HZ)
            for hx_ in range(20, 200, 30):
                gable(wd, hx_, hx_ + 14, 318, 8, '#100e0c')
                if rng.random() < .8: fires.append((hx_ + 7, 306, rng.uniform(.4, .7)))
            rect(wd, 380, 250, 392, 322, '#0e0e0c')   # the broken windmill
            for k in range(4):
                a = .6 + k * 1.57 + .3
                for t in range(40 if k != 2 else 18):
                    x, y = 386 + math.cos(a) * t, 254 + math.sin(a) * t
                    rect(wd, x, y, x + 3, y + 2, '#0e0e0c')
            tree_line(wd, 330, '#0a0c08', seed=34, density=.03, hmin=12, hmax=30)
        else:         # the lantern chapel among the graves
            sky(wd, '#0e0a0a', '#6a3a26', 0, HZ, steps=14, mid='#2e1c18')
            cloud_layer(wd, 40, 170, ['#1a1210', '#2a1c16', '#3a261c', '#503224'], seed=41, scale=4, thresh=.42, stretch=6)
            ridge(wd, 304, 12, '#1e1612', seed=43, freq=.02, top_col='#36261c', y_floor=HZ)
            cc = '#120c0a'
            rect(wd, 300, 250, 420, 326, cc); gable(wd, 300, 420, 326, 76, cc)
            tower(wd, 338, 250, 26, 70, cc, cap='spire', crenel=False)
            for x in range(310, 420, 16): win(wd, x, 286, '#ffc46a', 3, 8, 1.0)
            win(wd, 349, 200, '#ffe09a', 4, 6, 1.2, light=60)
            stained(wd, 360, 266, 9, ['#ffb050', '#ffe09a', '#e8701a', '#ffd27a'])
            house_row(wd, 0, 260, 326, cc, '#ffb050', rng, hmin=8, hmax=14)
            for k in range(5): fires.append((40 + k * 50 + int(rng.integers(0, 20)), 312, rng.uniform(.4, .8)))
        for fx, fy, s in fires: fire(wd, fx, fy, s, rng)
        for fx, fy, s in fires[::2]: smoke(wd, fx, fy, rng)
        if v != 1:
            pine_line(wd, 326, '#0e0b0a', seed=6, density=.05, hmin=6, hmax=14)
            tree_line(wd, 330, '#0a0807', seed=7, density=.025, hmin=10, hmax=26)
        gc = [['#1e1a18', '#28221e', '#342c26', '#40362e', '#4c4036', '#5a4c40'], ['#161812', '#1e2218', '#282c1e', '#323626', '#3c402c', '#484a34'],
              ['#1e1816', '#28201c', '#342a24', '#40342c', '#4c3e34', '#5a4a3e']][v]
        ground_std(wd, gc, [['#241e1a', '#2c241e', '#342a22', '#3e3226'], ['#1c1c16', '#24241c', '#2c2c22'], ['#2a221e', '#342a24', '#3e322a']][v],
                   (260, ['#141410', '#22221a', '#34321e']), 5 + v * 7, ns_=10, pebbles=['#0c0a08', '#4a3e32'])
        if v == 0:
            for px_, py_, rx, ry in ((200, 420, 18, 3), (330, 448, 24, 3.5), (450, 400, 14, 2.5)): glow_pool(wd, px_, py_, rx, ry, '#644230', .16)
            wd.blit_c(CART, 488, 356); wd.blit_c(DT['ash'], 190, 344)
            for i, (x, y) in enumerate([(150, 346), (280, 340), (380, 350)]): grave(wd, i, x, y)
        elif v == 1:
            for px_, py_, rx, ry in ((120, 350, 60, 8), (420, 360, 80, 9), (260, 456, 50, 6)): glow_pool(wd, px_, py_, rx, ry, '#3a6a22', .18, .42)
            wd.light(120, 346, 80, (120, 255, 110), .6); wd.light(420, 356, 90, (120, 255, 110), .6)
            for (x, y) in ((60, 350), (180, 346), (470, 352)): wd.blit_c(DT['bog'], x, y)
            wd.blit_c(DT['bogs'], 330, 344)
            for k in range(40): win(wd, rng.integers(0, BW), rng.integers(200, 360), '#9aff8a', 1, 1, 1.0)
        else:
            for i, x in enumerate(range(150, 520, 34)): grave(wd, i, x + int(rng.integers(-6, 6)), 342 + int(rng.integers(-3, 6)))
            wd.blit_c(FENCE, 80, 352); wd.blit_c(FENCE, 460, 356); wd.blit_c(WAGON, 60, 360)
        amb = [(0.55, 0.5, 0.48), (0.5, 0.56, 0.46), (0.6, 0.5, 0.46)][v]
        fogs = [[(HZ - 24, 30, '#3a2c24', .5, 1), (HZ + 6, 14, '#5a4436', .35, 2)],
                [(HZ - 20, 36, '#3a4a2a', .55, 3), (HZ + 8, 16, '#5a6a44', .4, 4)],
                [(HZ - 26, 30, '#4a2e22', .45, 5), (HZ + 6, 14, '#6a4836', .35, 6)]][v]
        finish(wd, ['ash', 'ash_1', 'ash_2'][v], amb, fogs, [dict(sat=.8, contrast=1.06, gain=(1.04, .98, .92)), dict(sat=.85, contrast=1.06, gain=(.98, 1.03, .9)),
                                                              dict(sat=.85, contrast=1.07, gain=(1.06, .97, .9))][v], region='ash')

    # ================================================================== III. GREYWALL BARRICADES
    def eclipse_bg(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(20 + v)
        sky(wd, '#0e0a0c', ['#4a2a2c', '#5a2a26', '#3a1a20'][v], 0, HZ, steps=14, mid='#24161a'); stars(wd, 60, 160, seed=9 + v, col=(230, 200, 200))
        eclipse(wd, *[(340, 110, 20), (180, 150, 28), (260, 90, 34)][v])
        cloud_layer(wd, 120, 220, ['#1a1012', '#24161a', '#301c20', '#3e2428'], seed=12 + v, scale=4, thresh=.5, stretch=6, alpha=.85)
        for i, (b, a, c, tc) in enumerate([(262, 26, '#2a1c20', '#3e2a2e'), (292, 18, '#1e1418', '#2e2024'), (316, 10, '#140e10', '#22181a')]):
            ridge(wd, b, a, c, seed=30 + i + v * 3, freq=.018 + i * .006, top_col=tc, y_floor=HZ, jag=1.1, lit=.15)
        wallc = '#1a1416'
        if v == 0:   # the Greywall on the horizon (the original)
            rect(wd, 250, 292, BW, 326, wallc)
            for x in range(250, BW, 6): rect(wd, x, 288, x + 3, 292, wallc)
            for tx in (262, 330, 410, 490):
                rect(wd, tx, 262, tx + 16, 326, wallc)
                for x in range(tx, tx + 16, 4): rect(wd, x, 258, x + 2, 262, wallc)
                win(wd, tx + 7, 280, '#ffaa5a', 1, 4, 1.0); wd.light(tx + 8, 282, 26, (255, 140, 70), .6)
            castle_silhouette(wd, 300, 262, .5, '#24181c', win='#ffa060', seed=8, lit=.1)
        elif v == 1:  # the siege camp before the exorcist's shrine
            for k in range(14):
                x = 20 + k * 36 + int(rng.integers(-6, 6)); b = 318 + int(rng.integers(0, 8)); w = int(rng.integers(16, 26))
                for j in range(w // 2): rect(wd, x + j, b - w // 2 + j, x + w - j, b - w // 2 + j + 1, '#140e10')
                if rng.random() < .6: fire(wd, x + w // 2, b + 2, .5, rng)
            for sx in (120, 400):  # siege towers
                rect(wd, sx, 200, sx + 26, 322, '#120c0e')
                for y in range(206, 320, 14): rect(wd, sx - 2, y, sx + 28, y + 2, '#1c1416')
            tower(wd, 250, 322, 18, 64, '#140e10', cap='cone'); win(wd, 258, 284, '#ff8a6a', 2, 4, 1.0, light=40)
        else:         # Hadrik's keep: the gatehouse, close and huge
            crenel_wall(wd, 0, BW, 330, 70, wallc)
            for tx in (150, 330):
                rect(wd, tx, 180, tx + 44, 330, wallc)
                for x in range(tx, tx + 44, 8): rect(wd, x, 172, x + 4, 180, wallc)
                for y in (200, 230, 262): win(wd, tx + 20, y, '#ff8a5a', 3, 6, 1.0)
            rect(wd, 194, 230, 330, 330, wallc)
            for x in range(194, 330, 8): rect(wd, x, 222, x + 4, 230, wallc)
            for y in range(262, 330):   # fire behind the gate
                t = (y - 262) / 68; c = mix((40, 8, 8), (255, 110, 60), t ** 1.5)
                wd.rgb[y, 232:292] = c; wd.em[y, 232:292] += c * .7; wd.lit[y, 232:292] = 0
            for x in range(234, 292, 6): rect(wd, x, 262, x + 2, 330, '#1a1010')   # portcullis
            for y in range(270, 330, 10): rect(wd, 232, y, 292, y + 2, '#1a1010')
            wd.light(262, 320, 120, (255, 90, 60), .9)
            for x in (120, 400): wd.blit_c(BRAZ, x, 352); wd.light(x, 330, 70, (255, 140, 70), .9)
        tree_line(wd, 330, '#0e0a0c', seed=13 + v, density=.02, hmin=8, hmax=20)
        ground_std(wd, ['#1e181a', '#282022', '#32282a', '#3e3234', '#4a3c3e', '#584848'], ['#221a1c', '#2a2022', '#322628'],
                   (200, ['#120e10', '#201a1c']), 7 + v, ns_=8, pebbles=['#0c0a0a', '#463a3a'])
        if v == 0:
            wd.blit_c(STAKES, 470, 352); wd.blit_c(STAKES, 400, 344); wd.blit_c(CART, 300, 348)
            for i, (x, y) in enumerate([(170, 344), (230, 340)]): grave(wd, i, x, y)
        elif v == 1:
            wd.blit_c(STAKES, 90, 350); wd.blit_c(BAN['red'], 200, 346); wd.blit_c(BAN['red'], 330, 344); wd.blit_c(WAGON, 460, 356)
        else:
            wd.blit_c(STAKES, 40, 356); wd.blit_c(STAKES, 490, 356); wd.blit_c(BAN['red'], 180, 348); wd.blit_c(BAN['red'], 350, 348)
        finish(wd, ['eclipse', 'eclipse_1', 'eclipse_2'][v], (0.62, 0.52, 0.55), [(HZ - 26, 30, '#3a2226', .45, 1), (HZ + 4, 14, '#4a3034', .35, 2)],
               dict(sat=.82, contrast=1.06, gain=(1.03, .97, .98)), region='eclipse')

    # ================================================================== IV. BLACKFEN MARSH
    def marsh(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(30 + v)
        sky(wd, '#060a0a', ['#3a5a4a', '#4a5a3a', '#2a4a4a'][v], 0, HZ, steps=14, mid='#142420')
        if v != 1: moon(wd, [120, 0, 400][v], [80, 0, 90][v], [12, 0, 18][v], '#d8e8d0', '#8aa090', seed=7)
        stars(wd, 60, 150, seed=31 + v, col=(200, 230, 210))
        cloud_layer(wd, 60, 180, ['#0e1614', '#16201c', '#1e2a24', '#28362e'], seed=32 + v, scale=4, thresh=.5, stretch=7, alpha=.8)
        ridge(wd, 290, 14, '#121a16', seed=34 + v, freq=.02, top_col='#22302a', y_floor=HZ)
        tree_line(wd, 300, '#0c1410', seed=35 + v, density=.06, hmin=14, hmax=40)
        if v == 0:   # drowned forest, stilt huts
            for hx_ in (80, 330):
                rect(wd, hx_, 290, hx_ + 30, 306, '#0c1210'); gable(wd, hx_ - 2, hx_ + 32, 292, 4, '#0c1210')
                for k in range(4): rect(wd, hx_ + k * 9, 306, hx_ + k * 9 + 2, 330, '#0c1210')
                win(wd, hx_ + 12, 296, '#c8ff8a', 3, 4, 1.0, light=40)
        elif v == 1:  # the plague hospice
            rect(wd, 220, 250, 470, 326, '#0e1210'); gable(wd, 220, 470, 252, 0, '#0e1210')
            for k in range(250, 470, 4): rect(wd, k, 246 - abs((k - 345) // 8), k + 4, 252, '#0e1210')
            tower(wd, 330, 250, 30, 40, '#0e1210', cap='cone')
            for x in range(232, 466, 16):
                for y in (266, 294): win(wd, x, y, '#d8ff9a' if rng.random() < .7 else '#ffd27a', 3, 6, 1.0)
            win(wd, 343, 222, '#d8ff9a', 4, 6, 1.0, light=80)
            smoke(wd, 260, 246, rng, n=90, col0=(70, 90, 70), col1=(40, 54, 44), drift=.4, k=.35)
        else:         # the sunken shrine
            rect(wd, 260, 240, 380, 330, '#0e1614')
            spire(wd, 320, 240, 130, 50, '#0e1614')
            for x in (268, 300, 340, 372): rect(wd, x, 230, x + 8, 330, '#101a18')
            win(wd, 316, 268, '#6effcd', 8, 14, 1.2, light=120)
            for x in (140, 180, 440, 480): rect(wd, x, 260 + (x % 30), x + 8, 330, '#0e1614')   # broken columns
        water(wd, HZ - 2, HZ + 44, ['#14241e', '#18261e', '#102420'][v], k=.5)
        ground(wd, HZ + 40, ['#121a14', '#18221a', '#1e2a20', '#263226', '#2e3a2c', '#384432'], seed=36 + v, noise_scale=9,
               path=dict(y0=388, y1=430, cols=['#22281e', '#2a3024', '#32382a']), tufts=dict(n=260, cols=['#0e1610', '#1a2a1a', '#2a3e22']))
        water(wd, 446, 470, '#14241e', k=.6)
        for (x, y) in [(40, 360), (170, 352), (480, 362)][: 3 - (v == 2)]: wd.blit_c(DT['bog'], x, y)
        wd.blit_c(DT['bogs'], 410, 350)
        for k in range(60): win(wd, rng.integers(0, BW), rng.integers(200, 380), '#c8ff8a', 1, 1, 1.0)
        finish(wd, ['marsh', 'marsh_1', 'marsh_2'][v], [(0.5, 0.62, 0.55), (0.55, 0.62, 0.5), (0.5, 0.6, 0.62)][v],
               [(HZ - 14, 40, '#4a6a5a', .55, 1), (HZ + 30, 20, '#6a8a7a', .45, 2), (420, 24, '#4a6a5a', .3, 3)],
               dict(sat=.85, contrast=1.07, gain=(.94, 1.04, .98)), region='marsh')

    # ================================================================== V. SUNSPIRE WATCH (dawn)
    def sunspire(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(40 + v)
        sky(wd, ['#1a1a3a', '#2a2a4a', '#2a224a'][v], '#ffc87a', 0, HZ, steps=18, mid=['#a85a5a', '#c8706a', '#b0606e'][v])
        sx, sy = [(380, 214), (140, 200), (250, 190)][v]
        sun_disc(wd, sx, sy, [16, 18, 20][v], '#fff4d0', '#ffb070')
        cloud_layer(wd, 120, 240, ['#6a3a4a', '#9a5a5a', '#d08a6a', '#ffc890'], seed=41 + v, scale=4, thresh=.5, stretch=8, alpha=.9, lit=0)
        cl = [('#8a5a5a', '#e8a070'), ('#6a4048', '#c8805e'), ('#4a2e38', '#a0644e'), ('#2e1e28', '#6a4038')]
        tops = []
        for i, (b, a) in enumerate([(220, 40), (260, 34), (296, 24), (322, 12)]):
            tops.append(ridge(wd, b, a, cl[i][0], seed=44 + i + v * 5, freq=.012 + i * .006, top_col=cl[i][1], y_floor=HZ + 2, jag=.6, rough=.35, lit=.2))
        if v == 0:   # dawn cliffs and the first beacons
            for bx_, L in ((90, 1), (430, 2)):
                by_ = int(min(t[bx_ + 5] for t in tops)) + 4
                tower(wd, bx_, by_, 10, 34, '#2a1a22', crenel=False); fire(wd, bx_ + 5, by_ - 34, .8, rng)
        elif v == 1:  # the beacon chain, banners in the wind
            for k, (bx_, L) in enumerate(((40, 1), (180, 0), (330, 2), (470, 1))):
                by_ = int(min(t[bx_ + 6] for t in tops)) + 4
                tower(wd, bx_, by_, 12, 44 - k * 3, '#24161e', crenel=False); fire(wd, bx_ + 6, by_ - 44 + k * 3, .9, rng)
        else:         # the high spire, from the ground to the top of the sky
            rect(wd, 330, 60, 372, 326, '#22141c'); spire(wd, 351, 60, 52, 50, '#22141c')
            for y in range(90, 320, 22): win(wd, 349, y, '#fff0c0', 3, 8, 1.0)
            fire(wd, 351, 14, 1.0, rng); wd.light(351, 20, 160, (255, 220, 150), .6)
            for x in (300, 380): tower(wd, x, 326, 16, 90, '#22141c', cap='cone')
        ground_std(wd, ['#2e2220', '#46322a', '#5e4632', '#76583c', '#8c6a46', '#a07c52'], ['#9a7a52', '#a6865c', '#b29266'],
                   (220, ['#4a5a24', '#6a7a2e', '#8a9a3a']), 46 + v, ns_=7, pebbles=['#3a2418', '#c8a070'])
        wd.blit_c(BAN['gold'], [200, 120, 220][v], 352); wd.blit_c(BAN['gold'], [430, 380, 470][v], 352)
        wd.blit_c(BRAZ, [300, 260, 150][v], 354); wd.light([300, 260, 150][v], 334, 60, (255, 180, 90), .7)
        finish(wd, ['sunspire', 'sunspire_1', 'sunspire_2'][v], (1.05, 0.92, 0.82),
               [(HZ - 30, 30, '#f0c8a0', .45, 1), (HZ + 6, 14, '#ffe0b8', .35, 2)], dict(sat=1.02, contrast=1.05, gain=(1.05, 1.0, .92)),
               rays=(sx, sy, '#ffd8a0', .28, .9, .8), region='sunspire')

    # ================================================================== VI. IRON MARCH
    def iron(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(50 + v)
        sky(wd, '#0c0a0a', ['#5a3a26', '#7a3a1e', '#4a2a22'][v], 0, HZ, steps=12, mid='#241a16')
        cloud_layer(wd, 10, 150, ['#0e0c0c', '#161212', '#1e1818', '#2a2220'], seed=51 + v, scale=3, thresh=.3, stretch=5)
        cloud_layer(wd, 120, 240, ['#1e1612', '#2e2018', '#3e2a1e', '#5a3a22'], seed=52 + v, scale=4, thresh=.42, stretch=5)
        ridge(wd, 290, 18, '#1a1412', seed=53 + v, freq=.02, top_col='#2e221a', y_floor=HZ)
        if v == 0:   # the war camp
            for k in range(16):
                x = 10 + k * 32 + int(rng.integers(-6, 6)); b = 318 + int(rng.integers(0, 10)); w = int(rng.integers(18, 28))
                for j in range(w // 2): rect(wd, x + j, b - w // 2 + j, x + w - j, b - w // 2 + j + 1, '#14100e')
                if rng.random() < .5: fire(wd, x + w // 2 + 8, b + 4, .45, rng)
            for x in (90, 260, 430): rect(wd, x, 270, x + 2, 320, '#14100e'); rect(wd, x + 2, 272, x + 16, 282, '#3a1a14')
        elif v == 1:  # the foundry
            rect(wd, 180, 250, 420, 326, '#100c0a')
            for k, x in enumerate((200, 250, 340, 390)):
                h = [150, 190, 170, 130][k]; rect(wd, x, 326 - h, x + 14, 326, '#100c0a')
                win(wd, x + 3, 326 - h - 2, '#ff8a3c', 8, 2, 1.2); smoke(wd, x + 7, 326 - h, rng, n=140, col0=(40, 32, 28), col1=(20, 18, 18), drift=.6, k=.6)
            for x in range(190, 416, 14): win(wd, x, 280, '#ff9a3c', 4, 10, 1.0)
            glow_pool(wd, 300, 318, 90, 6, '#ff7a2a', .5, .7); wd.light(300, 300, 160, (255, 120, 50), 1.0)
        else:         # the siege park, the horizon burning
            for x in range(0, BW, 60): fire(wd, x + int(rng.integers(0, 30)), 318, rng.uniform(.6, 1.2), rng)
            for tx in (100, 380):   # trebuchets
                rect(wd, tx, 270, tx + 6, 326, '#0e0a0a'); rect(wd, tx + 30, 270, tx + 36, 326, '#0e0a0a'); rect(wd, tx, 270, tx + 36, 274, '#0e0a0a')
                for t in range(80): rect(wd, tx + 18 - t * .7, 272 - t * .9, tx + 20 - t * .7, 274 - t * .9, '#0e0a0a')
            for cx_ in (230, 290): rect(wd, cx_, 312, cx_ + 30, 318, '#141010'); rect(wd, cx_ + 4, 318, cx_ + 10, 324, '#141010')
        ground_std(wd, ['#141210', '#1e1a16', '#28221c', '#342c24', '#40362c', '#4e4236'], ['#2a241e', '#322a22', '#3a3028'],
                   (180, ['#0e0c0a', '#1e1a14']), 56 + v, ns_=9, pebbles=['#0a0808', '#4a3e34'])
        wd.blit_c(CART if v != 1 else WAGON, [470, 80, 470][v], 356); wd.blit_c(BAN['red'], [200, 460, 160][v], 350)
        wd.blit_c(BRAZ, [330, 160, 340][v], 354); wd.light([330, 160, 340][v], 334, 60, (255, 150, 70), .8)
        finish(wd, ['iron', 'iron_1', 'iron_2'][v], (0.72, 0.62, 0.56), [(HZ - 26, 34, '#3a2a22', .55, 1), (HZ + 6, 14, '#4a3a30', .4, 2)],
               dict(sat=.8, contrast=1.08, gain=(1.05, .96, .9)), region='iron')

    # ================================================================== VII. CATHEDRAL OF DAWN
    def cathedral(v):
        wd = World(BW, BH, 1); rng = np.random.default_rng(60 + v)
        sky(wd, '#141a34', ['#e8c890', '#f0d0a0', '#d8b080'][v], 0, HZ, steps=18, mid='#6a6a8a')
        stars(wd, 40, 100, seed=61 + v, col=(230, 230, 255))
        cloud_layer(wd, 90, 220, ['#4a4a6a', '#7a7090', '#b8a0a0', '#f0d0a8'], seed=62 + v, scale=4, thresh=.55, stretch=8, alpha=.85)
        for i, (b, a, c, tc) in enumerate([(270, 20, '#5a5a6a', '#9a9098'), (300, 14, '#3a3c46', '#6a6870'), (320, 8, '#2a2c32', '#4a4a52')]):
            ridge(wd, b, a, c, seed=64 + i + v * 3, freq=.015 + i * .006, top_col=tc, y_floor=HZ, jag=.7, lit=.15)
        cc = '#1c1e26'
        if v == 0:   # cloister gardens
            rect(wd, 60, 280, 460, 326, cc)
            for x in range(70, 456, 22):
                rect(wd, x, 290, x + 14, 326, '#0e1014'); win(wd, x + 6, 300, '#ffe0a0', 2, 4, 1.0)
            tower(wd, 240, 280, 30, 50, cc, cap='spire', crenel=False); win(wd, 253, 250, '#ffe0a0', 4, 8, 1.0, light=50)
        elif v == 1:  # the pilgrim road, the cathedral looming far off
            rect(wd, 290, 200, 430, 326, '#3a3c4a', .15); gable(wd, 290, 430, 326, 126, '#3a3c4a', .15)
            for x in (296, 410): tower(wd, x, 200, 18, 40, '#3a3c4a', cap='spire', crenel=False, lit=.15)
            stained(wd, 360, 240, 10, ['#ff6a8a', '#6ab0ff', '#ffd27a', '#b07aff'])
            house_row(wd, 0, 260, 326, cc, '#ffe0a0', rng, hmin=10, hmax=18)
        else:         # the rose window
            rect(wd, 150, 110, 370, 330, cc); gable(wd, 150, 370, 330, 220, cc)
            for x in (130, 350): tower(wd, x, 330, 40, 220, cc, cap='spire', crenel=False)
            stained(wd, 260, 200, 34, ['#ff5a7a', '#5aa0ff', '#ffd27a', '#a06aff', '#6affc8'])
            for x in (176, 330):
                for y in (250, 290): win(wd, x, y, '#ffd8a0', 6, 22, 1.0)
            rect(wd, 240, 280, 280, 330, '#0a0a0e'); win(wd, 258, 300, '#ffd27a', 4, 6, 1.0, light=60)
        ground_std(wd, ['#262a1e', '#323826', '#3e462e', '#4c5636', '#5a663e', '#6a7648'], ['#6e6a58', '#7a7462', '#86806c'],
                   (240, ['#2a3a1e', '#3e5226', '#5a6e30']), 66 + v, ns_=8)
        for k in range(10):   # candles along the lane
            x = 20 + k * 52; win(wd, x, 378, '#ffe0a0', 1, 2, 1.2, light=22); rect(wd, x, 380, x + 1, 384, '#c8c0a8', .5)
        wd.blit_c(BAN['gold'], [100, 470, 60][v], 352)
        finish(wd, ['cathedral', 'cathedral_1', 'cathedral_2'][v], (0.95, 0.9, 0.82), [(HZ - 26, 30, '#d8c8b0', .4, 1), (HZ + 6, 14, '#f0e0c8', .3, 2)],
               dict(sat=.95, contrast=1.05, gain=(1.04, 1.0, .94)), rays=(-60, -40, '#fff0c8', .16, .5, 1.3), region='cathedral')

    # ================================================================== VIII. AURELGARD (one per stage)
    def capital(stage):
        wd = World(BW, BH, 1); rng = np.random.default_rng(70 + stage)
        sky(wd, '#060814', '#3a3a5a', 0, HZ, steps=16, mid='#141a30'); stars(wd, 160, 220, seed=71 + stage, col=(220, 225, 255))
        moon(wd, [420, 90, 260][stage], [80, 70, 60][stage], 16, '#f4f0e0', '#9aa4c0', seed=8)
        cloud_layer(wd, 120, 230, ['#141a2a', '#1e2438', '#2a3048', '#3a4260'], seed=72 + stage, scale=4, thresh=.55, stretch=7, alpha=.8)
        ridge(wd, 300, 12, '#121626', seed=73 + stage, freq=.02, top_col='#262c44', y_floor=HZ)
        cc = '#10131e'
        if stage == 0:   # the outer walls
            crenel_wall(wd, 0, BW, 326, 60, cc)
            for tx in (30, 150, 300, 440):
                rect(wd, tx, 230, tx + 40, 326, cc)
                for x in range(tx, tx + 40, 8): rect(wd, x, 222, x + 4, 230, cc)
                for y in (250, 280): win(wd, tx + 18, y, '#ffcf7a', 3, 6, 1.0)
                fire(wd, tx + 20, 222, .6, rng)
            castle_silhouette(wd, 200, 262, .5, '#1a1e2e', win='#ffcf7a', seed=9, lit=.1)
        elif stage == 1:  # the lower city: roofs, lantern strings, bell towers
            house_row(wd, 0, BW, 300, '#181c2c', '#ffcf7a', rng, hmin=16, hmax=34, wmin=16, wmax=28, p_win=.7)
            for tx in (120, 380): tower(wd, tx, 300, 16, 70, '#181c2c', cap='spire', crenel=False)
            house_row(wd, -10, BW, 326, cc, '#ffb050', rng, hmin=18, hmax=40, wmin=20, wmax=34, p_win=.6, gap=(0, 3))
            lanterns(wd, 0, 260, 280, 14, '#ffcf7a'); lanterns(wd, 260, BW, 276, 12, '#ffcf7a')
        else:             # the palace
            rect(wd, 120, 180, 400, 326, cc)
            for tx, h in ((110, 200), (180, 170), (240, 250), (310, 170), (380, 200)):
                tower(wd, tx, 326, 30, h, cc, cap='spire', crenel=False)
            for x in range(132, 396, 14):
                for y in (210, 250, 290): win(wd, x, y, '#ffd890', 3, 8, 1.0)
            win(wd, 253, 130, '#ffe8b0', 4, 12, 1.2, light=80)
            for x in (150, 360): rect(wd, x, 200, x + 2, 240, '#2a2a3a'); rect(wd, x + 2, 202, x + 22, 222, '#a8842a', .3)
        ground_std(wd, ['#141826', '#1c2132', '#252b3e', '#2e364a', '#384258', '#444e66'], ['#4a4e5e', '#545868', '#5e6272'],
                   (120, ['#10141e', '#1e2432']), 76 + stage, ns_=8)
        for x in range(0, BW, 24):   # paving
            wd.rgb[384:430, x] *= .85
        wd.blit_c(BAN['blue'], 90, 352); wd.blit_c(BAN['gold'], 440, 352)
        for x in (180, 340): wd.blit_c(BRAZ, x, 354); wd.light(x, 334, 60, (255, 190, 110), .8)
        finish(wd, f'capital{stage + 1}', (0.55, 0.6, 0.85), [(HZ - 24, 30, '#2a3050', .45, 1), (HZ + 6, 14, '#3a4060', .35, 2)],
               dict(sat=.92, contrast=1.06, gain=(.98, .98, 1.05)), region='capital')

    FN = {'frost': frost, 'ash': ash, 'eclipse': eclipse_bg, 'marsh': marsh, 'sunspire': sunspire, 'iron': iron, 'cathedral': cathedral, 'capital': capital}
    if trial:
        PERSP[0] = True
        for (k, v) in trial: FN[k](v)
        PERSP[0] = False
        return
    # regions in the game are built stages (art/stages.py); the painted plains remain only for regions still to come
    import stages
    for k, f in stages.STAGES.items():
        if k not in stages.IMPORTED: f(ns, out_dir)
    for v in range(3):
        for k, f in FN.items():
            if k not in SHIPPED: f(v)

    fg = PINE[140][0].copy(); fg[..., :3] *= np.array([.55, .6, .68])
    Image.fromarray(np.clip(fg, 0, 255).astype(np.uint8), 'RGBA').save(f'{out_dir}/fg_pine.png')
