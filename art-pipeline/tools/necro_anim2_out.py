"""Export the Hollow Hood's second animation set (scenes/necro_anim2.py): the per-state sheet, its emissive sheet and
JSON in the ANIMATION_SPEC.md format, preview GIFs, a labelled preview, every state side by side, and the necromancer
at the crypt door in the Frostgrave start view with the new A units on the lane.
usage: python tools/necro_anim2_out.py <out dir> <undead design dir>"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scenes import necro_anim as A, necro_anim2 as N, necro_skull_projectile as SP
from tools.unit_sheet import original, depth_scale, FONT, FONTB

BG = (6, 52, 74)
STATES = [('idle', 10, True), ('walk', 12, True), ('cast', 14, False), ('hurt', 14, False), ('death', 10, False), ('spawn', 12, False)]
NOTES = dict(idle='8 frames, 10 fps, loop; hover, orbiting soul skulls', walk='8 frames, 12 fps, loop; glide, wind streaks',
             cast='10 frames, 14 fps; release on frame index 4; the skull is the projectile', hurt='5 frames, 14 fps; skulls knocked wide',
             death='8 frames, 10 fps; hold the last; soul light out, robes collapse', spawn='10 frames, 12 fps; skulls arc into the idle ring')
HIT = 4
SPEED = 9            # projectile px per frame at 14 fps in the previews (the game sets its own speed)


def render_states():
    return dict(idle=N.idle(), walk=N.walk(), cast=N.cast(), hurt=N.hurt(), death=N.death(), spawn=N.spawn())


def crop_box(R):
    """the union of every frame's pixels, plus a 1 px margin"""
    x0 = y0 = 10 ** 6; x1 = y1 = -1
    for frs in R.values():
        for img, _ in frs:
            bb = img.getbbox()
            if bb: x0, y0, x1, y1 = min(x0, bb[0]), min(y0, bb[1]), max(x1, bb[2]), max(y1, bb[3])
    return max(0, x0 - 1), max(0, y0 - 1), x1 + 1, y1 + 1


def anchors(box):
    """foot anchor, and where the projectile's pivot starts on the release frame, all in cropped frame px"""
    img, _ = A.frame(A.pose(mist=0)); a = np.array(img)[..., 3] > 0
    ys, xs = np.nonzero(a); foot = int(ys.max()) + N.BY - box[1]; cx = int(round(A.FOOTX)) + 1 + N.BX - box[0]
    rg = A.Rig(N.cast_poses()[HIT]); hx, hy = N.palm(rg)
    ex, ey = hx + 1 + 7 - box[0], hy + 1 - 1 - box[1]             # just ahead of the palm, where frame 3 held the skull
    return cx, foot, [int(round(ex - cx)), int(round(ey - foot))]


def cast_demo(R, fly, imp, w, h, cx, foot, emit, extra=72):
    """the cast with the projectile composited (preview only): it leaves on the release frame, flies, bursts;
    the necromancer goes back to idle meanwhile"""
    seq = [R['cast'][i] for i in range(len(R['cast']))] + [R['idle'][i % 8] for i in range(8)]
    out = []; px = None
    for i, (img, em) in enumerate(seq):
        c = Image.new('RGBA', (w + extra, h)); c.alpha_composite(img)
        if i >= HIT:
            d = (i - HIT) * SPEED; x = cx + emit[0] + d; y = foot + emit[1]
            if x < w + extra - 18: fr = fly[(i - HIT) % len(fly)][0]; px = x
            else:
                j = i - HIT - int((w + extra - 18 - cx - emit[0]) // SPEED) - 1
                fr = imp[j][0] if j < len(imp) else None; x = px
            if fr is not None: c.alpha_composite(fr, (int(round(x - SP.PX)), int(round(y - SP.PY))))
        out.append(c)
    return out


def main(out, ud):
    os.makedirs(out, exist_ok=True)
    R = render_states(); box = crop_box(R)
    R = {k: [(img.crop(box), em.crop(box)) for img, em in v] for k, v in R.items()}
    w, h = R['idle'][0][0].size
    cx, foot, emit = anchors(box)
    fly, imp = SP.save(out)
    ncol = max(len(v) for v in R.values())
    sheet = Image.new('RGBA', (w * ncol, h * len(STATES)), (0, 0, 0, 0)); sheet_e = Image.new('RGB', sheet.size, (0, 0, 0))
    meta = dict(w=w, h=h, cx=cx, foot=foot, facing='right', states={})
    for r, (name, fps, loop) in enumerate(STATES):
        for i, (img, em) in enumerate(R[name]):
            sheet.paste(img, (i * w, r * h)); sheet_e.paste(em, (i * w, r * h))
        st = dict(row=r, frames=len(R[name]), fps=fps, loop=loop)
        if name == 'cast': st.update(hit=HIT, emit=emit, projectile='necro_skull_projectile.json')
        if name == 'death': st.update(hold=True)
        meta['states'][name] = st
    sheet.save(f'{out}/necromancer_anim2.png'); sheet_e.save(f'{out}/necromancer_anim2_e.png')
    json.dump(meta, open(f'{out}/necromancer_anim2.json', 'w'), indent=1)
    demo = cast_demo(R, fly, imp, w, h, cx, foot, emit)
    gd = f'{out}/gifs'; os.makedirs(gd, exist_ok=True)
    for name, fps, loop in STATES:
        frs = [A.preview(img, 3, BG) for img, _ in R[name]]
        dur = [int(1000 / fps)] * len(frs)
        if not loop: dur[-1] = 900
        frs[0].save(f'{gd}/{name}.gif', save_all=True, append_images=frs[1:], duration=dur, loop=0, disposal=2)
    frs = [A.preview(img, 3, BG) for img in demo]
    frs[0].save(f'{gd}/cast_with_projectile.gif', save_all=True, append_images=frs[1:], duration=[int(1000 / 14)] * len(frs), loop=0)
    frs = [A.preview(im, 6, BG) for im, _ in fly] + [A.preview(im, 6, BG) for im, _ in imp]
    frs[0].save(f'{gd}/projectile.gif', save_all=True, append_images=frs[1:], duration=[83] * 6 + [71] * 6, loop=0)
    f = ImageFont.truetype(FONTB, 16); fs = ImageFont.truetype(FONT, 13); K = 2
    rows = STATES + [('cast + projectile', 14, False), ('projectile', 12, True)]
    notes = dict(NOTES, **{'cast + projectile': 'preview only: the game spawns the; projectile at emit on frame 4',
                           'projectile': 'fly (6, loop) then; impact (6), 44x30 frames'})
    pw = 170 + max(ncol * w, len(demo) * 0 + (w + 72) * 6) * K; ph = 50 + len(rows) * (h * K + 8)
    pv = Image.new('RGB', (170 + ncol * w * K, ph), (18, 22, 30)); dr = ImageDraw.Draw(pv)
    dr.text((14, 12), 'Hollow Hood animation, take 2 (2x): one row per state, as the game loads it', font=f, fill=(232, 234, 242))
    for r, (name, fps, loop) in enumerate(rows):
        y = 44 + r * (h * K + 8)
        dr.text((14, y + 20), name, font=f, fill=(222, 226, 236))
        for j, line in enumerate(notes[name].split('; ')): dr.text((14, y + 44 + j * 18), line, font=fs, fill=(160, 168, 184))
        if name == 'cast + projectile':
            for i, img in enumerate(demo[HIT - 1:HIT + 5]): pv.paste(A.preview(img, K, BG), (170 + i * (w + 72) * K, y))
        elif name == 'projectile':
            for i, (img, _) in enumerate(fly + imp): pv.paste(A.preview(img, K * 2, BG), (170 + i * (SP.PW * K * 2 + 8), y + 10))
        else:
            for i, (img, _) in enumerate(R[name]): pv.paste(A.preview(img, K, BG), (170 + i * w * K, y))
    pv.save(f'{out}/necromancer_anim2_preview.png')
    all_gif(R, demo, out); stage_gif(R, cx, foot, emit, fly, imp, out, ud)
    print('saved', out, 'size', w, h, 'cx', cx, 'foot', foot, 'emit', emit, 'box', box)


def all_gif(R, demo, out, K=2, secs=4.0):
    f = ImageFont.truetype(FONTB, 16); w, h = R['idle'][0][0].size; dw = demo[0].width; cols = 3
    pw, ph = dw * K, h * K + 26; W, H = pw * cols, ph * 2; tick = 1 / 28; frames = []
    for n in range(int(secs / tick)):
        T = n * tick; img = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(img)
        for j, (name, fps, loop) in enumerate(STATES):
            fr = [q[0] for q in R[name]] if name != 'cast' else demo; L = len(fr)
            if loop: i = int(T * fps) % L
            else: cyc = L / fps + 0.8; i = min(L - 1, int((T % cyc) * fps))
            x, y = (j % cols) * pw, (j // cols) * ph
            img.paste(A.preview(fr[i], K, BG), (x, y + 26))
            label = f'{name}  ({len(R[name])} frames, {fps} fps)' + ('  + projectile' if name == 'cast' else '')
            dr.text((x + 8, y + 5), label, font=f, fill=(232, 240, 244))
        frames.append(img)
    frames[0].save(f'{out}/necromancer_anim2_all.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


def stage_gif(R, cx, foot, emit, fly, imp, out, ud):
    """the crypt door in the Frostgrave start view (2x): spawn, idle, two casts, a hit, the glide; the undead on the
    lane are the new A designs, the living the originals"""
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA'); crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260; base = bg0.copy(); base.alpha_composite(crypt, (L - 140, 170))
    def design(u):
        im = Image.open(f'{ud}/{u}_A.png').convert('RGBA'); bb = im.getbbox(); im = im.crop(bb); return im, im.width / 2, im.height - 1
    others = [(design('warrior'), 200, 412), (design('wraith'), 228, 392), (design('hulk'), 240, 456),
              (original('paladin', atlas, meta), 330, 424), (original('sister', atlas, meta), 352, 400)]
    nx, nf = 150, 440; k = depth_scale(nf)
    seq = [('spawn', i, 12) for i in range(10)] + [('idle', i % 8, 10) for i in range(16)] + [('cast', i, 14) for i in range(10)] + \
          [('idle', i % 8, 10) for i in range(8)] + [('hurt', i, 14) for i in range(5)] + [('idle', i % 8, 10) for i in range(8)] + \
          [('cast', i, 14) for i in range(10)] + [('idle', i % 8, 10) for i in range(8)] + [('walk', i % 8, 12) for i in range(16)]
    frames, durs = [], []; gx = 0.0; shots = []
    hitx = 330 - 10                                                     # the paladin
    for name, i, fps in seq:
        bg = base.copy(); img = R[name][i][0]
        if name == 'walk': gx += 1.6
        im2 = img.resize((round(img.width * k), round(img.height * k)), Image.NEAREST)
        items = [(nf, im2, nx + gx - cx * k, nf - foot * k)]
        if name == 'cast' and i == HIT: shots.append([nx + gx + emit[0] * k, nf + emit[1] * k, 0, -1])
        for sh in shots:                                                # [x, y, age, impact frame]
            if sh[3] < 0:
                fr = fly[sh[2] % len(fly)][0]
            else:
                fr = imp[sh[3]][0]
            fr2 = fr.resize((round(fr.width * k), round(fr.height * k)), Image.NEAREST)
            items.append((nf + 1, fr2, sh[0] - SP.PX * k, sh[1] - SP.PY * k))
        for sh in shots:
            sh[2] += 1
            if sh[3] < 0:
                tx, ty = hitx, 424 - 24 * depth_scale(424)                 # aim at the paladin's chest
                dx, dy = tx - sh[0], ty - sh[1]; d = math.hypot(dx, dy) or 1
                st = min(d, SPEED * k); sh[0] += dx / d * st; sh[1] += dy / d * st
                if d <= SPEED * k: sh[3] = 0
            else: sh[3] += 1
        shots = [sh for sh in shots if sh[3] < len(imp)]
        for (im, ucx, ufy), x, fy in others:
            kk = depth_scale(fy); items.append((fy, im.resize((round(im.width * kk), round(im.height * kk)), Image.NEAREST), x - ucx * kk, fy - ufy * kk))
        for _, im, x, y in sorted(items, key=lambda q: q[0]): bg.alpha_composite(im, (int(round(L + x)), int(round(y))))
        c = bg.crop((L + 60, 290, L + 390, 476)).convert('RGB')
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST)); durs.append(int(1000 / fps))
    frames[0].save(f'{out}/necromancer_anim2_frostgrave.gif', save_all=True, append_images=frames[1:], duration=durs, loop=0)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
