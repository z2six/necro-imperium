"""Pixel UI kit: 9-slice-like panels with ornaments, bars, buttons, badges, icon frames, text helpers."""
import numpy as np, math
from core import *
import font as F

CORNERS = {
'skull': ["..###..", ".#####.", "#.#.#.#", "#######", ".#.#.#.", "..###..", "......."],
'rivet': ["...", ".#.", "..."],
'thorn': ["#......", "##.....", ".###...", ".####..", "..###..", "...##..", "......."],
'gem': ["..#..", ".###.", "#####", ".###.", "..#.."],
'fili': ["##.....", "#.#....", ".#.##..", "..#..#.", "..#.#..", "...#...", "......."],
'cross': [".#.", "###", ".#."],
}

class UI:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.rgb = np.zeros((h, w, 3), np.float32)
        self.a = np.zeros((h, w), np.float32)
        self.em = np.zeros((h, w, 3), np.float32)

    def blit(self, spr, x, y, alpha=1.0, glow=0.0):
        x, y = int(round(x)), int(round(y))
        h, w = spr.shape[:2]
        x0, y0 = max(0, x), max(0, y); x1, y1 = min(self.w, x + w), min(self.h, y + h)
        if x1 <= x0 or y1 <= y0: return
        s = spr[y0 - y:y1 - y, x0 - x:x1 - x]
        al = s[..., 3] / 255 * alpha
        self.rgb[y0:y1, x0:x1] = self.rgb[y0:y1, x0:x1] * (1 - al[..., None]) + s[..., :3] * al[..., None]
        self.a[y0:y1, x0:x1] = al + self.a[y0:y1, x0:x1] * (1 - al)
        if glow:
            self.em[y0:y1, x0:x1] += s[..., :3] * al[..., None] * glow

    def text(self, s, x, y, fill=(240, 230, 210), outline=(10, 6, 14), shadow=None, grad=None, scale=1, lower=False,
             align='left', glow=0.0, bevel=None, thick=False, spacing=1):
        t = F.render_text(s, fill, outline, shadow, grad, lower, scale, spacing, bevel, thick)
        if align == 'center': x = x - t.shape[1] // 2
        elif align == 'right': x = x - t.shape[1]
        self.blit(t, x, y, glow=glow)
        return t.shape[1]

    def glow_rect(self, x, y, w, h, col, s=1.0):
        self.em[max(0, y):y + h, max(0, x):x + w] += np.asarray(col, np.float32) * s

def _grad(h, w, top, bot, dither=.6, steps=8, oy=0):
    t = np.linspace(0, 1, h)[:, None]
    q = np.floor(t * steps + (bayer(h, w, 0, oy) - .5) * dither + .5) / steps
    q = np.clip(q, 0, 1)[..., None]
    return np.asarray(top, np.float32) * (1 - q) + np.asarray(bot, np.float32) * q

def panel(w, h, st):
    """st keys: out, b_hi, b_mid, b_lo, inner, fill_top, fill_bot, border(int), chamfer(int), corner(str|None), corner_col, tex(float), seed"""
    rgb = np.zeros((h, w, 3), np.float32); a = np.zeros((h, w), np.float32)
    yy, xx = np.mgrid[0:h, 0:w]
    c = st.get('chamfer', 2)
    def inside(m):  # chamfer mask with inset m
        x0, y0, x1, y1 = m, m, w - 1 - m, h - 1 - m
        cc = max(0, c - m * 0)
        ok = (xx >= x0) & (xx <= x1) & (yy >= y0) & (yy <= y1)
        ok &= (xx - x0) + (yy - y0) >= cc
        ok &= (x1 - xx) + (yy - y0) >= cc
        ok &= (xx - x0) + (y1 - yy) >= cc
        ok &= (x1 - xx) + (y1 - yy) >= cc
        return ok
    m0 = inside(0)
    rgb[m0] = hx(st['out']) if isinstance(st['out'], str) else st['out']; a[m0] = st.get('alpha', 1.0)
    b = st.get('border', 2)
    m1 = inside(1)
    # bevel border: light top-left, dark bottom-right
    bev = np.where((xx + yy) < (w + h) * .5 - (xx - yy) * 0, 1, 0)
    hi, mid, lo = hx(st['b_hi']), hx(st['b_mid']), hx(st['b_lo'])
    bc = np.where(((yy <= 1 + 0) | (xx <= 1))[..., None], hi, np.where(((yy >= h - 2) | (xx >= w - 2))[..., None], lo, mid))
    rgb[m1] = bc[m1]
    if b > 1:
        m2 = inside(b)
        for i in range(2, b):
            mi = inside(i) & ~inside(i + 1)
            rgb[mi] = mid
    mi = inside(b)
    if st.get('inner'):
        rgb[mi] = hx(st['inner'])
        mf = inside(b + 1)
    else:
        mf = mi
    fill = _grad(h, w, hx(st['fill_top']), hx(st['fill_bot']), steps=st.get('steps', 8))
    if st.get('tex'):
        rng = np.random.default_rng(st.get('seed', 0))
        n = value_noise(h, w, max(2, w // 10), st.get('seed', 0), 3)
        fill = fill * (1 + (n[..., None] - .5) * st['tex'])
    rgb[mf] = fill[mf]
    fa = st.get('fill_alpha', 1.0)
    a[mf] = fa
    # top inner highlight line
    if st.get('shine'):
        top = mf & ~np.roll(mf, 1, 0)
        rgb[top] = rgb[top] * .5 + hx(st['shine']) * .5
    out = np.dstack([rgb, a * 255])
    cn = st.get('corner')
    if cn:
        pat = CORNERS[cn]; ph, pw = len(pat), len(pat[0])
        cc = hx(st.get('corner_col', st['b_hi'])); cd = hx(st.get('corner_dark', st['out']))
        for (ox, oy, fx, fy) in ((0, 0, 1, 1), (w - pw, 0, -1, 1), (0, h - ph, 1, -1), (w - pw, h - ph, -1, -1)):
            off = st.get('corner_off', -1)
            for j in range(ph):
                for i in range(pw):
                    ch = pat[j][i]
                    if ch == '#':
                        X = ox + (i if fx > 0 else pw - 1 - i) + off * fx
                        Y = oy + (j if fy > 0 else ph - 1 - j) + off * fy
                        if 0 <= X < w and 0 <= Y < h:
                            out[Y, X, :3] = cc if (i + j) % 3 else cd * .5 + cc * .5
                            out[Y, X, 3] = 255
    return out

def bar(w, h, frac, col_top, col_bot, st, back=(20, 14, 24), ticks=0, glow_end=True):
    p = panel(w, h, dict(st, fill_top=back, fill_bot=back) if isinstance(back, str) else dict(st, fill_top='#140e18', fill_bot='#0a070e'))
    b = st.get('border', 2) + (1 if st.get('inner') else 0)
    iw = w - 2 * b; ih = h - 2 * b
    fw = int(round(iw * frac))
    if fw > 0:
        g = _grad(ih, fw, hx(col_top), hx(col_bot), steps=4)
        p[b:b + ih, b:b + fw, :3] = g
        p[b, b:b + fw, :3] = np.minimum(255, g[0] * 1.35 + 20)
        if glow_end: p[b:b + ih, b + fw - 1, :3] = np.minimum(255, g[:, -1] * 1.5 + 40)
    if ticks:
        for i in range(1, ticks):
            x = b + int(iw * i / ticks)
            p[b:b + ih, x, :3] *= .55
    return p

def icon_sprite(T, kind, outline=(8, 5, 12), rim=None, size=16):
    from sprites import icon
    sb, m = icon(T, kind, size=size)
    rgba, em = sb.render(m.mats, outline='solid', outline_col=outline, dither=.15, light=(-.6, -.7, .6), ambient=.3, rim=rim, rim_dir=(1, 1), rim_strength=.4)
    return rgba, em

def button(w, h, st, icon=None, label=None, sub=None, lbl_col=(250, 240, 220), cooldown=0.0, badge=None, ui_scale_text=1):
    p = panel(w, h, st)
    if cooldown > 0:
        # radial cooldown wedge darkening
        yy, xx = np.mgrid[0:h, 0:w]
        ang = (np.arctan2(xx - w / 2, -(yy - h / 2)) / (2 * math.pi)) % 1
        m = (ang < cooldown) & (p[..., 3] > 0)
        p[m, :3] *= .4
    return p

def blit_icon(ui, ic, x, y, glow=0.0, scale=1):
    rgba, em = ic
    if scale > 1:
        rgba = up(rgba, scale); em = up(em, scale)
    ui.blit(rgba, x, y)
    if glow:
        h, w = em.shape[:2]
        x0, y0 = max(0, x), max(0, y)
        ui.em[y0:y + h, x0:x + w] += em[y0 - y:, x0 - x:][:ui.h - y0, :ui.w - x0] * glow

def composite_ui(img, ui, uk, glow_r=10, glow_s=.8):
    rgb = up(ui.rgb, uk); a = up(ui.a[..., None], uk)
    out = img * (1 - a) + rgb * a
    if ui.em.max() > 0:
        em = up(ui.em, uk)
        out = out + blur_f(em, glow_r) * glow_s + em * 0.15
    return out

def fit_crop(img, H, W):
    return img[:H, :W]
