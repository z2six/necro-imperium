"""Export the Legionnaire's animations (scenes/anim_skel.py): the per-state sheet, its emissive sheet and JSON in the
ANIMATION_SPEC.md format, per-state GIFs, a labelled preview, every state side by side, and a Frostgrave scene with
two Legionnaires rising from their graves, marching on the living, striking and falling.
usage: python tools/anim_skel_out.py <out dir>"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scenes import anim_skel as A
from tools.unit_sheet import original, depth_scale, FONT, FONTB

BG = (6, 52, 74)
UNIT = 'legionnaire'
STATES = [('idle', 8, True), ('walk', 10, True), ('attack', 12, False), ('death', 10, False), ('spawn', 10, False)]
NOTES = dict(idle='8 frames, 8 fps, loop; guard stance, knee bob, skull lag, eye fire',
             walk='8 frames, 10 fps, loop; march, dust at each footfall',
             attack='8 frames, 12 fps; hit on frame index 3; wind-up, smear, flash',
             death='8 frames, 10 fps; hold the last; falls apart into a bone pile',
             spawn='10 frames, 10 fps; sword breaks the ground, claws out')


def preview(img, k, bg=BG):
    c = Image.new('RGBA', img.size, bg + (255,)); c.alpha_composite(img); return c.resize((img.width * k, img.height * k), Image.NEAREST)


def render_states():
    return {name: getattr(A, name)() for name, _, _ in STATES}


def crop_box(R):
    x0 = y0 = 10 ** 6; x1 = y1 = -1
    for frs in R.values():
        for img, _ in frs:
            bb = img.getbbox()
            if bb: x0, y0, x1, y1 = min(x0, bb[0]), min(y0, bb[1]), max(x1, bb[2]), max(y1, bb[3])
    return max(0, x0 - 1), max(0, y0 - 1), x1 + 1, y1 + 1


def main(out):
    os.makedirs(out, exist_ok=True)
    R = render_states(); box = crop_box(R)
    R = {k: [(img.crop(box), em.crop(box)) for img, em in v] for k, v in R.items()}
    w, h = R['idle'][0][0].size
    cx = int(round((A.BASE['an_n'][0] + A.BASE['an_f'][0]) / 2)) + 1 - box[0]      # between the feet
    foot = int(round(A.GROUND)) + 1 - box[1]
    ncol = max(len(v) for v in R.values())
    sheet = Image.new('RGBA', (w * ncol, h * len(STATES)), (0, 0, 0, 0)); sheet_e = Image.new('RGB', sheet.size, (0, 0, 0))
    meta = dict(w=w, h=h, cx=cx, foot=foot, facing='right', states={})
    for r, (name, fps, loop) in enumerate(STATES):
        for i, (img, em) in enumerate(R[name]):
            sheet.paste(img, (i * w, r * h)); sheet_e.paste(em.convert('RGB'), (i * w, r * h))
        st = dict(row=r, frames=len(R[name]), fps=fps, loop=loop)
        if name == 'attack': st.update(hit=A.HIT)
        if name == 'death': st.update(hold=True)
        meta['states'][name] = st
    sheet.save(f'{out}/{UNIT}_anim.png'); sheet_e.save(f'{out}/{UNIT}_anim_e.png')
    json.dump(meta, open(f'{out}/{UNIT}_anim.json', 'w'), indent=1)
    gd = f'{out}/gifs'; os.makedirs(gd, exist_ok=True)
    for name, fps, loop in STATES:
        frs = [preview(img, 4) for img, _ in R[name]]; dur = [int(1000 / fps)] * len(frs)
        if not loop: dur[-1] = 900
        frs[0].save(f'{gd}/{name}.gif', save_all=True, append_images=frs[1:], duration=dur, loop=0, disposal=2)
    # labelled preview
    f = ImageFont.truetype(FONTB, 16); fs = ImageFont.truetype(FONT, 13); K = 3
    pv = Image.new('RGB', (190 + ncol * w * K, 50 + len(STATES) * (h * K + 8)), (18, 22, 30)); dr = ImageDraw.Draw(pv)
    dr.text((14, 12), 'Legionnaire (skeleton warrior A), the animation pilot (3x): one row per state, as the game loads it', font=f, fill=(232, 234, 242))
    for r, (name, fps, loop) in enumerate(STATES):
        y = 44 + r * (h * K + 8)
        dr.text((14, y + 16), name, font=f, fill=(222, 226, 236))
        for j, line in enumerate(NOTES[name].split('; ')): dr.text((14, y + 40 + j * 17), line, font=fs, fill=(160, 168, 184))
        for i, (img, _) in enumerate(R[name]): pv.paste(preview(img, K).convert('RGB'), (190 + i * w * K, y))
    pv.save(f'{out}/{UNIT}_anim_preview.png')
    all_gif(R, out); stage_gif(R, cx, foot, out)
    print('saved', out, 'size', w, h, 'cx', cx, 'foot', foot, 'box', box)


def all_gif(R, out, K=4, secs=4.0):
    f = ImageFont.truetype(FONTB, 15); w, h = R['idle'][0][0].size; cols = 5
    pw, ph = w * K, h * K + 24; tick = 1 / 30; frames = []
    for n in range(int(secs / tick)):
        T = n * tick; img = Image.new('RGB', (pw * cols, ph), BG); dr = ImageDraw.Draw(img)
        for j, (name, fps, loop) in enumerate(STATES):
            fr = R[name]; L = len(fr)
            if loop: i = int(T * fps) % L
            else: cyc = L / fps + 0.9; i = min(L - 1, int((T % cyc) * fps))
            img.paste(preview(fr[i][0], K).convert('RGB'), (j * pw, 24)); dr.text((j * pw + 8, 4), f'{name} ({L} f, {fps} fps)', font=f, fill=(232, 240, 244))
        frames.append(img)
    frames[0].save(f'{out}/{UNIT}_anim_all.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


def flash(im, k=0.85):
    a = np.array(im).astype(float); m = a[..., 3] > 0
    a[m, :3] = a[m, :3] * (1 - k) + np.array([236, 250, 255]) * k
    return Image.fromarray(a.astype(np.uint8))


def stage_gif(R, cx, foot, out):
    """two Legionnaires rise from their graves beside the crypt door, march on a paladin and a sister, strike twice
    (the paladin flashes on each hit: the game's hit flash), take a blow (flash) and fall apart; the necromancer
    (take 2) idles at the door. 2x."""
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA'); crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260; base = bg0.copy(); base.alpha_composite(crypt, (L - 140, 170))
    nd = '/mnt/project-files/art-pipeline-3d/necro-anim2'; nm = json.load(open(f'{nd}/necromancer_anim2.json'))
    nsh = Image.open(f'{nd}/necromancer_anim2.png').convert('RGBA')
    nidle = [nsh.crop((i * nm['w'], 0, (i + 1) * nm['w'], nm['h'])) for i in range(8)]
    living = [(original('paladin', atlas, meta), 300, 432), (original('sister', atlas, meta), 322, 410)]
    SPD = 25.0                                                           # the walk's ground speed (px/s), so the feet don't slide
    def script(t0, walk):
        return [('wait', t0, 0), ('spawn', 1.0, 0), ('idle', 0.6, 0), ('walk', walk, SPD), ('attack', 8 / 12, 0), ('attack', 8 / 12, 0),
                ('idle', 0.5, 0), ('flash', 0.12, 0), ('death', 0.8, 0), ('hold', 2.0, 0)]
    actors = [dict(x=196, fy=428, sc=script(0.0, 2.85)), dict(x=178, fy=452, sc=script(0.45, 3.3))]
    tick = 1 / 20; total = 11.5; frames = []
    for n in range(int(total / tick)):
        T = n * tick; bg = base.copy(); items = []; pal_hit = False
        for a in actors:
            t = T; x = a['x']; st = None; fi = 0
            for name, dur, speed in a['sc']:
                if t < dur:
                    st = name; break
                t -= dur; x += speed * dur
            if st is None: st, t = 'hold', 0
            if st == 'wait': continue
            if st == 'walk': x += SPD * t
            if st in ('hold', 'flash'): fr = R['death'][-1][0] if st == 'hold' else R['idle'][0][0]
            else:
                fps = dict(idle=8, walk=10, attack=12, death=10, spawn=10)[st]; Lr = len(R[st])
                fi = int(t * fps) % Lr if st in ('idle', 'walk') else min(Lr - 1, int(t * fps)); fr = R[st][fi][0]
            if st == 'flash': fr = flash(fr)
            if st == 'attack' and fi == A.HIT: pal_hit = True
            k = depth_scale(a['fy']); im = fr.resize((round(fr.width * k), round(fr.height * k)), Image.NEAREST)
            items.append((a['fy'], im, x - cx * k, a['fy'] - foot * k))
        k = depth_scale(440); nim = nidle[int(T * 10) % 8]; nim = nim.resize((round(nim.width * k), round(nim.height * k)), Image.NEAREST)
        items.append((440, nim, 142 - nm['cx'] * k, 440 - nm['foot'] * k))
        for (im, ucx, ufy), x, fy in living:
            if pal_hit and x == 300: im = flash(im)
            kk = depth_scale(fy); items.append((fy, im.resize((round(im.width * kk), round(im.height * kk)), Image.NEAREST), x - ucx * kk, fy - ufy * kk))
        for _, im, x, y in sorted(items, key=lambda q: q[0]): bg.alpha_composite(im, (int(round(L + x)), int(round(y))))
        c = bg.crop((L + 60, 300, L + 390, 476)).convert('RGB')
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST))
    frames[0].save(f'{out}/{UNIT}_frostgrave.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


if __name__ == '__main__':
    main(sys.argv[1])
