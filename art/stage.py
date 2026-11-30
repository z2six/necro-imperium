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
        n = value_noise(BH, BW, tex, seed, 3)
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
