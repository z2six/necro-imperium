"""Built battle stages: the fight happens on a constructed place (a castle terrace, a bridge, a stair landing) seen
from slightly above, not on an open field under a horizon. Solid shapes are drawn as boxes with a front face, a top
face and a visible side face that recede toward one vanishing point, so walls, towers, stairs and merlons read as
volumes. The lane rules stay: 520x480, units walk on y 366-460, the crypt sits at the left, foes enter at the right.
"""
import numpy as np, math
from PIL import Image, ImageDraw
from core import *
from scene import *

BW, BH = 520, 480
VP = (260.0, 170.0)          # vanishing point: the eye sits well above the terrace, looking down onto it


def C(c): return np.array(hx(c), np.float32) if isinstance(c, str) else np.asarray(c, np.float32)


def recede(x, y, f):
    """move a point toward the vanishing point; f=0 stays, f=1 reaches it"""
    return (x + (VP[0] - x) * f, y + (VP[1] - y) * f)


def mask_poly(pts):
    im = Image.new('L', (BW, BH), 0); ImageDraw.Draw(im).polygon([(float(x), float(y)) for x, y in pts], fill=255)
    return np.asarray(im) > 0


def fill(wd, m, col, lit=1.0, tex=None, seed=0, amt=.10):
    """paint a mask with a flat colour, optional value noise grain, and mark it lit by the scene"""
    c = C(col)
    if tex is None:
        wd.rgb[m] = c
    else:
        n = value_noise(BH, BW, tex, abs(int(seed)), 3)
        k = 1 + (n[m][:, None] - .5) * amt * 2 + (bayer(BH, BW, 0, 0)[m][:, None] - .5) * .05
        wd.rgb[m] = c * k
    wd.a[m] = 1; wd.lit[m] = lit


def poly(wd, pts, col, lit=1.0, tex=None, seed=0, amt=.1):
    m = mask_poly(pts); fill(wd, m, col, lit, tex, seed, amt); return m


def courses(wd, m, y0, y1, step, col, k=.78, stagger=None, x_from=None):
    """mortar lines on a front face: horizontal courses every `step`, vertical joints staggered per course"""
    for y in range(int(y0), int(y1), step):
        row = m[y] if 0 <= y < BH else None
        if row is None: continue
        wd.rgb[y][row] = wd.rgb[y][row] * k
        if stagger:
            off = (stagger // 2) * ((y - int(y0)) // step % 2)
            for x in range(int(x_from or 0) + off, BW, stagger):
                for yy in range(y + 1, min(y + step, BH)):
                    if 0 <= x < BW and m[yy, x]: wd.rgb[yy, x] *= k


def side_courses(wd, m, xa, xb, y0, y1, step, k=.8):
    """mortar lines on a receding side face: each course line runs toward the vanishing point"""
    for y in range(int(y0), int(y1), step):
        for x in range(int(min(xa, xb)), int(max(xa, xb)) + 1):
            f = (x - xa) / (xb - xa + 1e-6)
            yy = int(round(y + (VP[1] - y) * f * abs(xb - xa) / max(1, abs(VP[0] - xa))))
            if 0 <= yy < BH and 0 <= x < BW and m[yy, x]: wd.rgb[yy, x] *= k


def box(wd, x0, x1, ytop, ybot, depth, front, top, side, lit=1.0, seed=0, brick=None, snow=None):
    """a block whose front face spans x0..x1, ytop..ybot; depth (0..1) pulls its back toward the vanishing point.
    Top face is visible because the eye is above most tops in these stages; the side facing the centre is visible."""
    bl, br = recede(x0, ytop, depth), recede(x1, ytop, depth)
    out = {}
    out['top'] = poly(wd, [(x0, ytop), (x1, ytop), br, bl], top, lit, tex=6, seed=seed + 1, amt=.08) if ytop > VP[1] else None
    if x1 < VP[0]:      # left of centre: right face shows
        bb = recede(x1, ybot, depth)
        out['side'] = poly(wd, [(x1, ytop), br, bb, (x1, ybot)], side, lit, tex=5, seed=seed + 2)
        if brick: side_courses(wd, out['side'], x1, bb[0], ytop, ybot, brick[1])
    elif x0 > VP[0]:    # right of centre: left face shows
        bb = recede(x0, ybot, depth)
        out['side'] = poly(wd, [(x0, ytop), bl, bb, (x0, ybot)], side, lit, tex=5, seed=seed + 2)
        if brick: side_courses(wd, out['side'], x0, bb[0], ytop, ybot, brick[1])
    out['front'] = poly(wd, [(x0, ytop), (x1, ytop), (x1, ybot), (x0, ybot)], front, lit, tex=5, seed=seed + 3)
    if brick: courses(wd, out['front'], ytop + brick[1], ybot, brick[1], None, stagger=brick[0], x_from=x0)
    # edge highlight along the lit top lip, dark contact line at the base
    for x in range(int(max(0, x0)), int(min(BW, x1))):
        if 0 <= int(ytop) < BH: wd.rgb[int(ytop), x] = wd.rgb[int(ytop), x] * 1.25
        if 0 <= int(ybot) - 1 < BH: wd.rgb[int(ybot) - 1, x] *= .7
    if snow is not None and out['top'] is not None: snowcap(wd, out['top'], snow, seed)
    return out


def snowcap(wd, m, col, seed=0, drip=2):
    seed = abs(int(seed))
    """snow lying on a top face with a soft lumpy lip that spills over the front edge"""
    c = C(col); wd.rgb[m] = c * (1 + (value_noise(BH, BW, 5, seed + 9, 2)[m][:, None] - .5) * .12)
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return
    rng = np.random.default_rng(seed)
    bottom = {}
    for y, x in zip(ys, xs): bottom[x] = max(bottom.get(x, 0), y)
    for x, y in bottom.items():
        n = int(rng.integers(0, drip + 1)) if rng.random() < .55 else 0
        for j in range(1, n + 1):
            if y + j < BH: wd.rgb[y + j, x] = c * (.92 - j * .06); wd.lit[y + j, x] = 1


def merlons(wd, x0, x1, ytop, h, w, gap, depth, front, top, side, snow=None, seed=0):
    x = x0
    i = 0
    while x + w <= x1 + 1:
        box(wd, x, x + w, ytop, ytop + h, depth, front, top, side, seed=seed + i, snow=snow)
        x += w + gap; i += 1


def floor_uv(y0=0):
    """world coordinates of the floor plane for every pixel below the vanishing point: u across, z into the screen"""
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    dy = np.maximum(yy - VP[1], 1)
    z = 5000 / dy                     # larger = farther (about one stone row per unit near the lane)
    u = (xx - VP[0]) / dy * 12        # about one stone per unit across
    return u, z


def flagstones(wd, m, cols, joint, size=12, seed=0, k=.72):
    """paving on the floor plane inside mask m: staggered rows of stones, joints in true perspective"""
    u, z = floor_uv()
    row = np.floor(z * size)
    uu = u + (row % 2) * .5
    col = np.floor(uu)
    fu, fz = uu - col, z * size - row
    h = ((col.astype(np.int64) * 73856093) ^ (row.astype(np.int64) * 19349663)) % len(cols)
    R = np.array([hx(c) for c in cols], np.float32)
    n = value_noise(BH, BW, 6, seed + 1, 3)
    base = R[h] * (1 + (n[..., None] - .5) * .16)
    # joint width in pixels: the derivative of u, z per pixel
    du = np.abs(np.gradient(uu, axis=1)); dz = np.abs(np.gradient(z * size, axis=0))
    jt = (fu < du * 1.0) | (fz < dz * 1.0)
    lip = (fz > 1 - dz * 1.0) & ~jt          # the near edge of each stone catches light
    out = base.copy(); out[jt] = np.array(hx(joint), np.float32); out[lip] *= 1.12
    wd.rgb[m] = out[m]; wd.a[m] = 1; wd.lit[m] = 1


def drift(wd, cx, cy, rx, ry, col, seed=0, lit=1.0):
    """a snow drift: soft mound with a lit crest and a shaded underside"""
    yy, xx = np.mgrid[0:BH, 0:BW]
    n = value_noise(BH, BW, 9, seed, 3)
    d = ((xx - cx) / rx) ** 2 + ((yy - cy) / ry) ** 2 + (n - .5) * .6
    m = d < 1
    c = C(col); t = np.clip((yy - (cy - ry)) / (2 * ry), 0, 1)
    sh = (1.08 - t * .28)[m][:, None]
    wd.rgb[m] = c * sh; wd.a[m] = 1; wd.lit[m] = lit


def icicles(wd, x0, x1, y, col, seed=0, maxl=7):
    rng = np.random.default_rng(seed); c = C(col)
    for x in range(int(x0), int(x1)):
        if rng.random() < .35:
            L = int(rng.integers(2, maxl))
            for j in range(L):
                if 0 <= y + j < BH and 0 <= x < BW: wd.rgb[y + j, x] = c * (1.1 - j / L * .4); wd.lit[y + j, x] = 1


def arch(wd, cx, ybot, w, h, col_in, depth=.08, frame=None):
    """an opening: a dark passage with a round top; the inner jamb on the far side shows depth"""
    r = w / 2; yt = ybot - h
    yy, xx = np.mgrid[0:BH, 0:BW]
    m = ((xx >= cx - r) & (xx < cx + r) & (yy >= yt + r) & (yy < ybot)) | (((xx - cx) ** 2 + (yy - (yt + r)) ** 2 <= r * r) & (yy < yt + r + 1))
    g = np.clip((yy - yt) / h, 0, 1)
    wd.rgb[m] = (C(col_in) * (0.6 + .4 * g[..., None]))[m]; wd.lit[m] = .6; wd.a[m] = 1
    if frame is not None:   # voussoirs: a ring of lighter stones around the top
        ring = (((xx - cx) ** 2 + (yy - (yt + r)) ** 2 <= (r + 4) ** 2) & ~m & (yy < yt + r + 1)) | \
               (((xx >= cx - r - 4) & (xx < cx - r)) | ((xx >= cx + r) & (xx < cx + r + 4))) & (yy >= yt + r) & (yy < ybot)
        wd.rgb[ring] = C(frame); wd.lit[ring] = 1
        ang = np.arctan2(yy - (yt + r), xx - cx)
        joints = ring & ((np.round(ang / (math.pi / 9)) * (math.pi / 9) - ang) ** 2 < .004) & (yy < yt + r)
        wd.rgb[joints] *= .7
    return m


def stairs(wd, x0, ybase, n, run, rise, depth, tread, riser, side, wall=None, seed=0, snow=None):
    """a flight climbing to the right along the back wall: a sloped masonry wall carries the steps"""
    x1 = x0 + n * run
    if wall:
        m = poly(wd, [(x0, ybase), (x1, ybase), (x1, ybase - n * rise), (x0, ybase - rise)], wall, 1, tex=5, seed=seed)
        courses(wd, m, ybase - n * rise, ybase, 7, None, stagger=12, x_from=x0)
    for i in range(n):
        x = x0 + i * run; yt = ybase - (i + 1) * rise
        box(wd, x, x + run + 1, yt, yt + rise, depth, riser, tread, side, seed=seed + i, snow=snow)


# ------------------------------------------------------------------ more volumes and surfaces
def cylinder(wd, cx, r, ytop, ybot, lit_col, dark_col, course=8, seed=0, rim=None):
    """a round tower: shaded across its width (light from the upper left), stone courses bowed by perspective"""
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    m = (np.abs(xx - cx) <= r) & (yy >= ytop) & (yy < ybot)
    u = np.clip((xx - cx) / r, -1, 1)
    shade = np.clip(.5 - u * .55 + np.sqrt(np.clip(1 - u * u, 0, 1)) * .25, 0, 1)[..., None]
    L, D = C(lit_col), C(dark_col)
    n = value_noise(BH, BW, 5, seed, 3)[..., None]
    col = D + (L - D) * shade
    col = col * (1 + (n - .5) * .12)
    wd.rgb[m] = col[m]; wd.a[m] = 1; wd.lit[m] = 1
    bow = np.sqrt(np.clip(1 - u * u, 0, 1)) * r * .12 * np.sign(yy - VP[1])   # courses curve: we look down on it
    rel = (yy - ytop + bow) % course
    wd.rgb[m & (rel < 1)] *= .74
    # vertical joints staggered per course
    ang = np.arcsin(u) / (math.pi / 2)
    k = np.floor((yy - ytop + bow) / course)
    jt = ((ang * 9 + (k % 2) * .5) % 1) < .09
    wd.rgb[m & jt & (rel >= 1)] *= .8
    if rim is not None:
        e = m & (np.abs(xx - (cx - r)) < 1.5); wd.rgb[e] = wd.rgb[e] * .6 + C(rim) * .4
    return m


def gable_house(wd, x0, x1, ybase, wall_h, roof_h, depth, wall, wall_side, roof_l, roof_r, timber=None, seed=0, wins=(), door=None, roof_snow=None):
    """a house with its gable end toward us: front wall + gable triangle, the two roof slopes receding toward the
    vanishing point, and the side wall facing the centre"""
    yt = ybase - wall_h; cx = (x0 + x1) / 2; ridge = (cx, yt - roof_h)
    fb = lambda p: recede(p[0], p[1], depth)
    # side wall
    if x1 < VP[0]: poly(wd, [(x1, yt), fb((x1, yt)), fb((x1, ybase)), (x1, ybase)], wall_side, 1, tex=5, seed=seed)
    elif x0 > VP[0]: poly(wd, [(x0, yt), fb((x0, yt)), fb((x0, ybase)), (x0, ybase)], wall_side, 1, tex=5, seed=seed)
    # roof slopes (eave overhang 2px)
    eL, eR = (x0 - 3, yt + 2), (x1 + 3, yt + 2)
    ml = poly(wd, [eL, ridge, fb(ridge), fb(eL)], roof_l, 1, tex=4, seed=seed + 1, amt=.18)
    mr = poly(wd, [ridge, eR, fb(eR), fb(ridge)], roof_r, 1, tex=4, seed=seed + 2, amt=.18)
    for m in (ml, mr):    # shingle rows
        ys, xs = np.nonzero(m)
        for y, x in zip(ys, xs):
            if (y + (x // 5) * 2) % 4 == 0: wd.rgb[y, x] *= .82
    if roof_snow is not None:
        for m in (ml, mr): snowcap(wd, m & (value_noise(BH, BW, 6, seed + 7, 2) > .45), roof_snow, seed + 3, drip=1)
    # front wall and gable
    poly(wd, [(x0, yt), (x1, yt), (x1, ybase), (x0, ybase)], wall, 1, tex=5, seed=seed + 4)
    poly(wd, [(x0, yt), ridge, (x1, yt)], wall, 1, tex=5, seed=seed + 5)
    if timber is not None:   # half-timbering: posts, a beam, braces
        t = C(timber)
        for x in (x0, x1 - 2, (x0 + x1) // 2 - 1):
            wd.rgb[int(yt - (roof_h if x == (x0 + x1) // 2 - 1 else 0)):int(ybase), int(x):int(x) + 2] = t
        wd.rgb[int(yt):int(yt) + 2, int(x0):int(x1)] = t
        for i in range(int(roof_h)):     # rafters along the gable edge
            for xx in (int(x0 + (cx - x0) * i / roof_h), int(x1 - (x1 - cx) * i / roof_h)):
                if 0 <= xx < BW: wd.rgb[int(yt - i), xx] = t
    for (wx, wy, ww, wh, col) in wins:
        c = C(col); wd.rgb[wy:wy + wh, wx:wx + ww] = c; wd.em[wy:wy + wh, wx:wx + ww] += c * .85; wd.lit[wy:wy + wh, wx:wx + ww] = 0
        wd.rgb[wy - 1, wx - 1:wx + ww + 1] = C(timber or '#1a1210')
    if door:
        dx, dw, dh, dc = door
        wd.rgb[int(ybase - dh):int(ybase), int(dx):int(dx + dw)] = C(dc); wd.lit[int(ybase - dh):int(ybase), int(dx):int(dx + dw)] = 1
    return ridge


def planks(wd, m, cols, gap, seed=0, plank=1.0, board=6.0):
    """a boardwalk: planks run left-right (one per z row), butt joints staggered along each plank"""
    u, z = floor_uv()
    row = np.floor(z * plank); fz = z * plank - row
    uu = u / board + ((row * 37) % 7) / 7
    col = np.floor(uu); fu = uu - col
    h = ((row.astype(np.int64) * 2654435761) ^ (col.astype(np.int64) * 40503)) % len(cols)
    R = np.array([hx(c) for c in cols], np.float32)
    n = value_noise(BH, BW, 3, seed, 2)
    grain = (np.sin((u * 3 + n * 2) * 4) * .5 + .5)[..., None]
    out = R[h] * (.92 + grain * .12)
    dz = np.abs(np.gradient(z * plank, axis=0)); du = np.abs(np.gradient(uu, axis=1))
    jt = (fz < dz * 1.2) | (fu < du * 1.0)
    out[jt] = C(gap)
    lip = (fz > 1 - dz) & ~jt; out[lip] *= 1.12
    wd.rgb[m] = out[m]; wd.a[m] = 1; wd.lit[m] = 1


def cobbles(wd, m, cols, mortar, seed=0, size=1.6):
    """small rounded setts in perspective: each stone darkens toward its edge"""
    u, z = floor_uv()
    row = np.floor(z * size); uu = u * size * .9 + (row % 2) * .5
    col = np.floor(uu)
    fu, fz = uu - col, z * size - row
    d = np.maximum(np.abs(fu - .5), np.abs(fz - .5)) * 2
    h = ((row.astype(np.int64) * 73856093) ^ (col.astype(np.int64) * 19349663)) % len(cols)
    R = np.array([hx(c) for c in cols], np.float32)
    out = R[h] * (1.08 - d[..., None] * .25)
    out[d > .86] = C(mortar)
    wd.rgb[m] = out[m]; wd.a[m] = 1; wd.lit[m] = 1


def reflect(wd, m, y_line, tint, k=.55):
    """still water inside mask m mirrors what stands above y_line"""
    ys, xs = np.nonzero(m)
    src = 2 * y_line - ys
    ok = (src >= 0) & (src < BH)
    c = C(tint)
    wd.rgb[ys[ok], xs[ok]] = wd.rgb[src[ok], xs[ok]] * (1 - k) + c * k
    wd.em[ys[ok], xs[ok]] += wd.em[src[ok], xs[ok]] * .5
    wd.rgb[ys[~ok], xs[~ok]] = c
    wd.lit[m] = .5; wd.a[m] = 1
    for y in range(0, BH, 3):
        row = m[y]
        if row.any(): wd.rgb[y, row] *= np.where((np.arange(BW)[row] // 9 + y) % 4 == 0, 1.18, 1.0)[:, None]


def aurora(wd, y0, cols, seed=0, k=.45):
    yy, xx = np.mgrid[0:BH, 0:BW].astype(np.float32)
    n = value_noise(BH, BW, 40, seed, 2)
    for i, c in enumerate(cols):
        band = y0 + i * 18 + np.sin(xx * .012 + i * 2) * 22 + n * 20
        f = np.clip(1 - np.abs(yy - band) / 30, 0, 1) * (yy < band + 4)
        streak = (np.sin(xx * .35 + n * 6) * .5 + .5) ** 2
        a = (f * (.4 + .6 * streak) * k)[..., None]
        wd.rgb = wd.rgb * (1 - a) + C(c) * a
        wd.em += C(c) * a * .4


def rubble(wd, x0, x1, y0, y1, cols, n, seed=0, snow=None):
    """loose blocks lying about: small boxes in perspective, farthest first"""
    rng = np.random.default_rng(seed); pts = sorted([(rng.uniform(y0, y1), rng.uniform(x0, x1)) for _ in range(n)])
    for (y, x) in pts:
        s = 3 + (y - VP[1]) / 60 * rng.uniform(.8, 1.6); c = cols[int(rng.integers(0, len(cols)))]
        box(wd, x, x + s * rng.uniform(1, 1.8), y - s, y, .05, c, C(c) * 1.2, C(c) * .7, seed=int(x * 7 + y), snow=snow)


def rockface(wd, m, col, seed=0, cell=20, snow=None, light=(-.6, -.7, .5)):
    """a rock mass broken into flat facets (Voronoi cells, each a plane facing its own way), lit from the upper left
    with a dark seam on the shadow side of every facet; snow lies on the facets that face up"""
    from scipy.spatial import cKDTree
    rng = np.random.default_rng(seed)
    ys, xs = np.nonzero(m)
    if len(xs) == 0: return
    x0, x1, y0, y1 = xs.min(), xs.max(), ys.min(), ys.max()
    n = max(8, int((x1 - x0 + 1) * (y1 - y0 + 1) / (cell * cell)))
    P = np.stack([rng.uniform(x0 - cell, x1 + cell, n), rng.uniform(y0 - cell, y1 + cell, n) * 1.0], 1)
    P[:, 1] = P[:, 1]
    tree = cKDTree(P * [1, .6])                       # cells taller than wide: columns of rock
    yy, xx = np.mgrid[y0:y1 + 1, x0:x1 + 1]
    _, idx = tree.query(np.stack([xx.ravel(), yy.ravel() * .6], 1)); idx = idx.reshape(xx.shape)
    nx = rng.uniform(-.8, .8, n); ny = rng.uniform(-.9, .5, n); nz = np.ones(n) * .8
    N = np.stack([nx, ny, nz], 1); N /= np.linalg.norm(N, axis=1, keepdims=True)
    L = np.array(light); L = L / np.linalg.norm(L)
    sh = np.clip(N @ L, 0, 1); sh = np.round(sh * 4) / 4
    c = C(col)
    S = sh[idx]
    tex = value_noise(BH, BW, 4, seed + 5, 2)[y0:y1 + 1, x0:x1 + 1]
    out = c * (.5 + S[..., None] * .8) * (1 + (tex[..., None] - .5) * .14)
    # crevices only where a facet meets a brighter one above or to its left (the shadow side)
    edge = np.zeros_like(idx, bool)
    edge[1:, :] |= (idx[1:, :] != idx[:-1, :]) & (S[1:, :] < S[:-1, :])
    edge[:, 1:] |= (idx[:, 1:] != idx[:, :-1]) & (S[:, 1:] < S[:, :-1])
    out[edge] *= .55
    hi = np.zeros_like(idx, bool)      # and a lit lip where a facet's top edge catches the light
    hi[1:, :] |= (idx[1:, :] != idx[:-1, :]) & (S[1:, :] > S[:-1, :])
    out[hi] *= 1.18
    sub = m[y0:y1 + 1, x0:x1 + 1]
    reg = wd.rgb[y0:y1 + 1, x0:x1 + 1]; reg[sub] = out[sub]
    wd.a[y0:y1 + 1, x0:x1 + 1][sub] = 1; wd.lit[y0:y1 + 1, x0:x1 + 1][sub] = 1
    if snow is not None:
        up = sub & (N[idx][..., 1] < -.4) & ~edge & (yy < y0 + (y1 - y0) * .35)
        reg[up] = C(snow) * (.9 + sh[idx][up][:, None] * .12)
