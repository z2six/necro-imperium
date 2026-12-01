"""Export the Hollow Hood's animation: a sheet with one row per state, the matching emissive sheet, the JSON the
loader reads (ANIMATION_SPEC.md), the old 10-frame row as a fallback, preview GIFs, a labelled preview sheet, and the
necromancer animating at the crypt door in the Frostgrave start view.
usage: python tools/necro_anim_out.py <out dir>"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scenes import necro_anim as A
from tools.unit_sheet import original, depth_scale, FONT, FONTB

BG = (6, 52, 74)
STATES = [('idle', 6, True), ('walk', 8, True), ('cast', 12, False), ('hurt', 12, False), ('death', 10, False), ('spawn', 12, False)]


def render_states():
    R = {}
    R['idle'] = [A.frame(p) for p in A.idle()]
    R['walk'] = [A.frame(p) for p in A.walk()]
    R['cast'] = [A.frame(p) for p in A.cast()]
    R['hurt'] = A.hurt_frames()
    R['death'] = [A.frame(p) for p in A.death()]
    R['spawn'] = A.spawn()
    return R


def anchors():
    img, _ = A.frame(A.pose(mist=0)); a = np.array(img)[..., 3] > 0
    ys, xs = np.nonzero(a); foot = int(ys.max()); cx = int(round(A.FOOTX)) + 1
    rg = A.Rig(A.cast()[3]); x, y = rg.post(*rg.at('fore', 66.5, 30.5))
    return cx, foot, [int(round(x + 1 - cx)), int(round(y + 1 - foot))]


def main(out):
    os.makedirs(out, exist_ok=True)
    R = render_states(); w, h = R['idle'][0][0].size
    cx, foot, emit = anchors()
    ncol = max(len(v) for v in R.values())
    sheet = Image.new('RGBA', (w * ncol, h * len(STATES)), (0, 0, 0, 0)); sheet_e = Image.new('RGB', sheet.size, (0, 0, 0))
    meta = dict(w=w, h=h, cx=cx, foot=foot, facing='right', states={})
    for r, (name, fps, loop) in enumerate(STATES):
        for i, (img, em) in enumerate(R[name]):
            sheet.paste(img, (i * w, r * h)); sheet_e.paste(em, (i * w, r * h))
        st = dict(row=r, frames=len(R[name]), fps=fps, loop=loop)
        if name == 'cast': st.update(hit=3, emit=emit)
        if name == 'death': st.update(hold=True)
        meta['states'][name] = st
    sheet.save(f'{out}/necromancer_anim.png'); sheet_e.save(f'{out}/necromancer_anim_e.png')
    json.dump(meta, open(f'{out}/necromancer_anim.json', 'w'), indent=1)
    # the old layout: idle 0-1, walk 2-5, windup 6, strike 7 (release), follow-through 8, recover 9
    pick = [R['idle'][0], R['idle'][3]] + [A.frame(p) for p in A.walk(4)] + [R['cast'][1], R['cast'][3], R['cast'][4], R['cast'][5]]
    old = Image.new('RGBA', (w * 10, h), (0, 0, 0, 0)); old_e = Image.new('RGB', old.size, (0, 0, 0))
    for i, (img, em) in enumerate(pick): old.paste(img, (i * w, 0)); old_e.paste(em, (i * w, 0))
    old.save(f'{out}/necromancer_10f.png'); old_e.save(f'{out}/necromancer_10f_e.png')
    json.dump(dict(w=w, h=h, cx=cx, foot=foot, frames=10, anim='caster', layout='idle 0-1, walk 2-5, windup 6, strike 7, follow 8, recover 9'),
              open(f'{out}/necromancer_10f.json', 'w'), indent=1)
    # GIFs at 3x, and a labelled preview sheet
    gd = f'{out}/gifs'; os.makedirs(gd, exist_ok=True)
    for name, fps, loop in STATES:
        frs = [A.preview(img, 3, BG) for img, _ in R[name]]
        dur = [int(1000 / fps)] * len(frs)
        if not loop: dur[-1] = 900
        frs[0].save(f'{gd}/{name}.gif', save_all=True, append_images=frs[1:], duration=dur, loop=0, disposal=2)
    f = ImageFont.truetype(FONTB, 16); fs = ImageFont.truetype(FONT, 13); K = 2
    pw = 150 + ncol * w * K; ph = 50 + len(STATES) * (h * K + 8)
    pv = Image.new('RGB', (pw, ph), (18, 22, 30)); dr = ImageDraw.Draw(pv)
    dr.text((14, 12), 'Hollow Hood animation, 2x  (one row per state, as the game will load it)', font=f, fill=(232, 234, 242))
    notes = dict(idle='6 frames, 6 fps, loop', walk='6 frames, 8 fps, loop; levitating glide', cast='6 frames, 12 fps; bolt fires on frame 4',
                 hurt='4 frames, 12 fps', death='8 frames, 10 fps; hold the last', spawn='10 frames, 12 fps')
    for r, (name, fps, loop) in enumerate(STATES):
        y = 44 + r * (h * K + 8)
        dr.text((14, y + 20), name, font=f, fill=(222, 226, 236)); dr.text((14, y + 44), notes[name].split(';')[0], font=fs, fill=(160, 168, 184))
        if ';' in notes[name]: dr.text((14, y + 62), notes[name].split(';')[1].strip(), font=fs, fill=(160, 168, 184))
        for i, (img, _) in enumerate(R[name]):
            pv.paste(A.preview(img, K, BG), (150 + i * w * K, y))
    pv.save(f'{out}/necromancer_anim_preview.png')
    stage_gif(R, cx, foot, out); all_gif(R, out)
    print('saved', out, meta['states'], 'cx', cx, 'foot', foot, 'emit', emit)


def stage_gif(R, cx, foot, out):
    """the necromancer at the crypt door in the Frostgrave start view (2x): spawn, idle, cast twice, idle, hurt, idle"""
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA'); crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260; base = bg0.copy(); base.alpha_composite(crypt, (L - 140, 170))
    others = [('warrior', 196, 412), ('wraith', 222, 392), ('hulk', 236, 456), ('paladin', 300, 424), ('sister', 330, 400)]
    nx, nf = 150, 440; k = depth_scale(nf)
    seq = [('spawn', i, 12) for i in range(10)] + [('idle', i % 6, 6) for i in range(12)] + \
          [('cast', i, 12) for i in range(6)] + [('idle', i % 6, 6) for i in range(6)] + [('cast', i, 12) for i in range(6)] + \
          [('idle', i % 6, 6) for i in range(6)] + [('hurt', i, 12) for i in range(4)] + [('idle', i % 6, 6) for i in range(6)] + \
          [('walk', i % 6, 8) for i in range(12)]
    frames, durs = [], []; gx = 0.0
    for name, i, fps in seq:
        bg = base.copy(); img = R[name][i][0]
        if name == 'walk': gx += 2.0                      # he glides forward while walking
        im2 = img.resize((round(img.width * k), round(img.height * k)), Image.NEAREST)
        items = [(nf, im2, nx + gx - cx * k, nf - foot * k)]
        for u, x, fy in others:
            im, ucx, ufy = original(u, atlas, meta); kk = depth_scale(fy)
            items.append((fy, im.resize((round(im.width * kk), round(im.height * kk)), Image.NEAREST), x - ucx * kk, fy - ufy * kk))
        for _, im, x, y in sorted(items, key=lambda q: q[0]):
            bg.alpha_composite(im, (int(round(L + x)), int(round(y))))
        c = bg.crop((L + 60, 300, L + 360, 476)).convert('RGB')
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST)); durs.append(int(1000 / fps))
    frames[0].save(f'{out}/necromancer_frostgrave.gif', save_all=True, append_images=frames[1:], duration=durs, loop=0)


def all_gif(R, out, K=3, secs=4.0):
    """every state playing side by side at its own speed (one-shot states hold a moment, then replay)"""
    f = ImageFont.truetype(FONTB, 18); w, h = R['idle'][0][0].size; cols = 3
    pw, ph = w * K, h * K + 30; W, H = pw * cols, ph * 2
    tick = 1 / 25; frames = []
    for n in range(int(secs / tick)):
        T = n * tick; img = Image.new('RGB', (W, H), BG); dr = ImageDraw.Draw(img)
        for j, (name, fps, loop) in enumerate(STATES):
            fr = R[name]; L = len(fr)
            if loop: i = int(T * fps) % L
            else:
                cyc = L / fps + 0.8; tt = T % cyc; i = min(L - 1, int(tt * fps))
            x, y = (j % cols) * pw, (j // cols) * ph
            img.paste(A.preview(fr[i][0], K, BG), (x, y + 30)); dr.text((x + 10, y + 6), f'{name}  ({L} frames, {fps} fps)', font=f, fill=(232, 240, 244))
        frames.append(img)
    frames[0].save(f'{out}/necromancer_all.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


if __name__ == '__main__':
    main(sys.argv[1])
