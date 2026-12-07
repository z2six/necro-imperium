"""Export the living's animations (scenes/anim_living.py): for each unit the sheet, its emissive sheet and JSON in the
ANIMATION_SPEC.md format (facing left, as the game wants the living), per-state GIFs and a labelled preview; the
projectiles (scenes/anim_projectiles_living.py); all units side by side; and a Frostgrave scene where the living march
in from the right on the dead, attack (bolts, arrows and holy light fly), take a blow and fall.
usage: python tools/anim_living_out.py <out dir> [unit key ...]"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import scenes.anim_living as AL
from scenes.anim_living_cfg import UNITS as FROST_UNITS
from scenes import anim_living_cfg_ash as ASH
from scenes import anim_living_cfg_grey as GREY
from scenes import anim_living_cfg_beasts as BEASTS
from scenes import anim_living_cfg_warrant as WARRANT
from scenes import anim_projectiles_living as PJ
from tools.unit_sheet import depth_scale, FONT, FONTB

BG = (6, 52, 74)
STATES = [('idle', 6, True), ('walk', 8, True), ('attack', 12, False), ('death', 10, False), ('heal', 12, False), ('throw', 12, False)]
FPS = {s: f for s, f, _ in STATES}
SPRITE = dict(recruit_a='recruit', torchbearer_a='torchbearer', warden_a='warden', ranger_b='ranger', sister_b='sister', paladin_a='paladin', aldren_a='aldren', huntmaster_a='huntmaster')
NAME = dict(recruit_a='Militia recruit', torchbearer_a='Torchbearer', warden_a='Pass warden', ranger_b='Snow ranger', sister_b='Holy sister',
            paladin_a='Frost paladin', aldren_a='Sir Aldren', huntmaster_a='Huntmaster Brann')
NOTES = dict(
    recruit_a=dict(idle='nervous guard, the pitchfork levelled', attack='pulls the fork back to his hip, lunges with a step and jabs', death='knees buckle, he drops the fork and falls on his face'),
    torchbearer_a=dict(idle='the torch flame burning, tongues rising and breaking off', attack='swings the torch over his head and down like a club; the flame streams back and bursts',
                       death='drops the torch, which gutters out in the snow, and falls'),
    warden_a=dict(idle='aiming down the stock', attack="holds his breath, shoots (the crossbow kicks up), hauls the string back with the goat's-foot lever, lays a new bolt",
                  death='drops the crossbow and falls on his face'),
    ranger_b=dict(idle='bow low, arrow nocked', attack='raises the bow, draws to the chest, looses, reaches over the shoulder for a new arrow and nocks it',
                  death='drops the bow and falls on her face'),
    sister_b=dict(idle='the sun disc glowing, motes drifting', attack='thrusts the staff; light gathers to the disc and a bolt of holy light flies',
                  death='sinks, the staff falls back and its light goes out', heal='raises the staff high in prayer; the disc blazes and light falls around her'),
    paladin_a=dict(idle='shield up, mace raised behind', attack='shoves the shield forward and brings the mace over the top and down', death='topples forward; the shield falls flat, the mace behind him'),
    aldren_a=dict(idle='at his post, both gauntlets on the planted greatsword, breathing', attack='heaves the sword out of the snow, swings it back over his shoulder and cleaves down; plants it again',
                  death='sinks to one knee on the sword, head bowed, the light leaving the blade; topples, the sword falling beside him'),
    huntmaster_a=dict(idle='running in low, the boar spear levelled, the wolf hide stirring', attack='coils back and drives the spear in with a long step',
                      death='drops the spear and falls on his face, the hide draped over him'))

UNITS = dict(FROST_UNITS, **ASH.UNITS, **GREY.UNITS, **BEASTS.UNITS)   # Frostgrave's, the Ashen Hamlet's and Greywall's living, and the beasts
SPRITE.update(ASH.SPRITE); NAME.update(ASH.NAME); NOTES.update(ASH.NOTES)
SPRITE.update(GREY.SPRITE); NAME.update(GREY.NAME); NOTES.update(GREY.NOTES)
SPRITE.update(BEASTS.SPRITE); NAME.update(BEASTS.NAME); NOTES.update(BEASTS.NOTES)
UNITS.update(WARRANT.UNITS); SPRITE.update(WARRANT.SPRITE); NAME.update(WARRANT.NAME); NOTES.update(WARRANT.NOTES)   # the Death Warrant heroes


def preview(img, k, bg=BG):
    c = Image.new('RGBA', img.size, bg + (255,)); c.alpha_composite(img); return c.resize((img.width * k, img.height * k), Image.NEAREST)


def drop_strays(img, em):
    """no stray single pixels (review 20261201-1706): a pixel with no neighbour at all that is not light (a spark or
    a mote is light, on the emissive sheet) is cleared, such as the thin tip of a blade breaking off for a frame"""
    a = np.array(img); al = a[..., 3] > 0; lit = np.array(em.convert('RGB')).sum(-1) > 0
    p = np.pad(al, 1); n = sum(np.roll(np.roll(p, dy, 0), dx, 1) for dy in (-1, 0, 1) for dx in (-1, 0, 1) if (dy, dx) != (0, 0))[1:-1, 1:-1]
    bad = al & (n == 0) & ~lit
    if not bad.any(): return img
    a[bad] = 0; return Image.fromarray(a)


def crop_box(R):
    x0 = y0 = 10 ** 6; x1 = y1 = -1
    for frs in R.values():
        for img, _ in frs:
            bb = img.getbbox()
            if bb: x0, y0, x1, y1 = min(x0, bb[0]), min(y0, bb[1]), max(x1, bb[2]), max(y1, bb[3])
    return max(0, x0 - 1), max(0, y0 - 1), x1 + 1, y1 + 1


def col(u, x, W, box):
    """the sheet column of design x, after the flip"""
    return W - 1 - (int(round((x + u.ox) * u.k)) + 1) - box[0]


def export_unit(key, out):
    with AL.living_light(): u = UNITS[key]()
    R = u.run_living() if hasattr(u, 'run_living') else AL.run(u); W = R['idle'][0][0].width; box = crop_box(R)   # a beast: the four-legged rig
    R = {k: [(drop_strays(img.crop(box), em.crop(box)), em.crop(box)) for img, em in v] for k, v in R.items()}
    w, h = R['idle'][0][0].size; slug = SPRITE[key]
    fp = lambda st: u.cfg.get('fps', {}).get(st, FPS[st])                 # a unit can play a state at its own speed (the beasts)
    cx = col(u, u.mid_x() if hasattr(u, 'mid_x') else (u.J0['an_n'][0] + u.J0['an_f'][0]) / 2, W, box); foot = int(round((u.G + u.oy) * u.k)) + 1 - box[1]
    ST = [s for s in STATES if s[0] in R]; ncol = max(len(v) for v in R.values())
    sheet = Image.new('RGBA', (w * ncol, h * len(ST)), (0, 0, 0, 0)); sheet_e = Image.new('RGB', sheet.size, (0, 0, 0))
    meta = dict(w=w, h=h, cx=cx, foot=foot, facing='left', states={})
    for r, (st, fps, loop) in enumerate(ST):
        fps = fp(st)
        for i, (img, em) in enumerate(R[st]):
            sheet.paste(img, (i * w, r * h)); sheet_e.paste(em.convert('RGB'), (i * w, r * h))
        d = dict(row=r, frames=len(R[st]), fps=fps, loop=loop)
        if st == 'attack':
            d.update(hit=u.cfg['hit'])
            if 'hits' in u.cfg: d.update(hits=list(u.cfg['hits']))        # an attack that strikes more than once (the duellist)
            if 'emit' in u.cfg:                                       # where the projectile starts, from (cx, foot)
                ex, ey = u.cfg['emit'](u)
                d.update(emit=[col(u, ex, W, box) - cx, int(round((ey + u.oy) * u.k)) + 1 - box[1] - foot], projectile=u.cfg['projectile'].removeprefix(slug + '_'))   # the game loads units/proj/<sprite>_<projectile>
        if st == 'throw':                                             # the opening throw: its own hit, emit and projectile
            ex, ey = u.cfg['throw_emit'](u); d.update(hit=u.cfg['throw_hit'])
            d.update(emit=[col(u, ex, W, box) - cx, int(round((ey + u.oy) * u.k)) + 1 - box[1] - foot], projectile=u.cfg['throw_projectile'].removeprefix(slug + '_'))
        if st == 'death': d.update(hold=True)
        meta['states'][st] = d
    os.makedirs(out, exist_ok=True)
    sheet.save(f'{out}/{slug}_anim.png'); sheet_e.save(f'{out}/{slug}_anim_e.png')
    json.dump(meta, open(f'{out}/{slug}_anim.json', 'w'), indent=1)
    gd = f'{out}/gifs'; os.makedirs(gd, exist_ok=True)
    for st, fps, loop in ST:
        fps = fp(st); frs = [preview(img, 4) for img, _ in R[st]]; dur = [int(1000 / fps)] * len(frs)
        if not loop: dur[-1] = 900
        frs[0].save(f'{gd}/{slug}_{st}.gif', save_all=True, append_images=frs[1:], duration=dur, loop=0, disposal=2)
    # the labelled preview
    f = ImageFont.truetype(FONTB, 16); fs = ImageFont.truetype(FONT, 13); K = 3; N = NOTES[key]; c = u.cfg
    speed = round(2 * c.get('stride', 10.0) * fp('walk') / len(R['walk']), 1)
    text = dict(idle=f"{len(R['idle'])} frames, {fp('idle')} fps, loop; {N['idle']}",
                walk=f"{len(R['walk'])} frames, {fp('walk')} fps, loop; {speed:g} px/s on the ground" + (f"; {N['walk']}" if 'walk' in N else ''),
                attack=f"{len(R['attack'])} frames, {fp('attack')} fps; hit on frame index {c['hit']}" + ('; the projectile leaves on the hit frame' if c.get('ranged') else '') + f"; {N['attack']}",
                death=f"{len(R['death'])} frames, {fp('death')} fps; hold the last; {N['death']}",
                heal=f"{len(R.get('heal', []))} frames, {FPS['heal']} fps; the cast on an ally; {N.get('heal', '')}",
                throw=f"{len(R.get('throw', []))} frames, {FPS['throw']} fps; leaves the hand on frame {c.get('throw_hit')}; {N.get('throw', '')}")
    LW = 250
    pv = Image.new('RGB', (LW + ncol * w * K, 50 + len(ST) * (h * K + 8)), (18, 22, 30)); dr = ImageDraw.Draw(pv)
    dr.text((14, 12), f"{NAME[key]} (3x): one row per state, as the game loads it", font=f, fill=(232, 234, 242))
    for r, (st, fps, loop) in enumerate(ST):
        y = 44 + r * (h * K + 8); dr.text((14, y + 16), st, font=f, fill=(222, 226, 236)); lines = []
        for part in text[st].split('; '):
            cur = ''
            for wd in part.split(' '):
                if len(cur) + len(wd) > 29: lines.append(cur); cur = wd
                else: cur = (cur + ' ' + wd).strip()
            lines.append(cur)
        for j, line in enumerate(lines): dr.text((14, y + 40 + j * 16), line, font=fs, fill=(160, 168, 184))
        for i, (img, _) in enumerate(R[st]): pv.paste(preview(img, K).convert('RGB'), (LW + i * w * K, y))
    pv.save(f'{out}/{slug}_anim_preview.png')
    reach = None
    if 'tip' in c:
        P, A = (u.attack_poses() if hasattr(u, 'attack_poses') else AL.poses(u))[c['hit']]; reach = cx - col(u, u.tip(P, A)[0], W, box)
    print('saved', key, slug, 'size', w, h, 'cx', cx, 'foot', foot, 'reach', reach, meta['states']['attack'].get('emit'))
    return dict(key=key, slug=slug, name=NAME[key], R=R, cx=cx, foot=foot, hit=c['hit'], reach=reach, u=u, meta=meta, speed=speed)


def family_gif(units, out, K=3, secs=4.0):
    """every unit (rows) in every state (columns)"""
    f = ImageFont.truetype(FONTB, 14)
    w = max(d['R']['idle'][0][0].width for d in units); h = max(d['R']['idle'][0][0].height for d in units)
    pw, ph = w * K, h * K + 20; tick = 1 / 30; frames = []
    for n in range(int(secs / tick)):
        T = n * tick; img = Image.new('RGB', (pw * len(STATES), ph * len(units)), BG); dr = ImageDraw.Draw(img)
        for r, d in enumerate(units):
            for j, (st, fps, loop) in enumerate(STATES):
                if st not in d['R']: continue
                fps = d['u'].cfg.get('fps', {}).get(st, fps)
                fr = d['R'][st]; L = len(fr)
                if loop: i = int(T * fps) % L
                else: cyc = L / fps + 0.9; i = min(L - 1, int((T % cyc) * fps))
                im = preview(fr[i][0], K).convert('RGB')
                img.paste(im, (j * pw + (pw - im.width) // 2, r * ph + 20 + (h * K - im.height)))
                dr.text((j * pw + 6, r * ph + 3), f"{d['name']}: {st}" if j == 0 else st, font=f, fill=(232, 240, 244))
        frames.append(img)
    frames[0].save(f'{out}/living_all.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


def flash(im, k=0.85):
    a = np.array(im).astype(float); m = a[..., 3] > 0
    a[m, :3] = a[m, :3] * (1 - k) + np.array([236, 250, 255]) * k
    return Image.fromarray(a.astype(np.uint8))


def sheet_frames(path, state):
    m = json.load(open(path + '.json')); sh = Image.open(path + '.png').convert('RGBA'); v = m['states'][state]
    return [sh.crop((i * m['w'], v['row'] * m['h'], (i + 1) * m['w'], (v['row'] + 1) * m['h'])) for i in range(v['frames'])], m, v['fps']


def stage_gif(units, out, projectiles, repo='/home/claude/necro-imperium/game/public/assets'):
    """Frostgrave: the dead hold the left (the game's own sheets), the living march in from the right in two waves,
    stop at their reach (the ranged at range), strike twice (the target flashes on each hit), take a blow (flash) and
    fall. 2x."""
    bg = Image.open(f'{repo}/bg_frost.png').convert('RGBA'); L = 260
    dead = [('fallen_soldier', 150, 432), ('fallen_knight', 132, 410), ('bone_lancer', 160, 456)]
    D = []
    for name, x, fy in dead:
        fr, m, fps = sheet_frames(f'{repo}/units/{name}_anim', 'idle'); D.append(dict(fr=fr, cx=m['cx'], foot=m['foot'], x=x, fy=fy, fps=fps))
    lanes = [(410, 432, 0.0), (420, 410, 0.5), (430, 456, 1.0)]
    actors = []; end = 0
    for j, d in enumerate(units):
        x0, fy, t0 = lanes[j % 3]; t0 += 3.6 * (j // 3)
        k = depth_scale(fy); tgt = [q for q in D if q['fy'] == fy][0]; aim = tgt['x']
        if d['u'].cfg.get('ranged'): stop = aim + 95
        else: stop = aim + 10 + (d['reach'] or 14) * k
        walk = max(0.4, (x0 - stop) / d['speed']); M = d['meta']['states']
        ta = M['attack']['frames'] / M['attack']['fps']
        sc = [('wait', t0, 0), ('walk', walk, -d['speed']), ('attack', ta, 0)] + \
             ([('heal', M['heal']['frames'] / M['heal']['fps'], 0)] if 'heal' in M else [('idle', 0.4, 0)]) + \
             [('attack', ta, 0), ('idle', 0.4, 0), ('flash', 0.12, 0), ('death', M['death']['frames'] / M['death']['fps'], 0), ('hold', 2.0, 0)]
        actors.append(dict(d=d, x=x0, fy=fy, sc=sc, aim=aim, tgt=tgt)); end = max(end, sum(q[1] for q in sc))
    tick = 1 / 20; total = round(end + 0.5); frames = []; shots = []
    for n in range(int(total / tick)):
        T = n * tick; im0 = bg.copy(); items = []; hit_now = set()
        for a in actors:
            d = a['d']; t = T; x = a['x']; st = None; fi = 0; R = d['R']; M = d['meta']['states']
            for name, dur, speed in a['sc']:
                if t < dur: st = name; break
                t -= dur; x += speed * dur
            if st is None: st, t = 'hold', 0
            if st == 'wait': continue
            if st == 'walk': x -= d['speed'] * t
            if st in ('hold', 'flash'): fr = R['death'][-1][0] if st == 'hold' else R['idle'][0][0]
            else:
                fps = M[st]['fps']; Lr = len(R[st])
                fi = int(t * fps) % Lr if st in ('idle', 'walk') else min(Lr - 1, int(t * fps)); fr = R[st][fi][0]
            if st == 'flash': fr = flash(fr)
            k = depth_scale(a['fy'])
            if st == 'attack' and fi == d['hit']:
                if d['u'].cfg.get('ranged'):
                    key = (id(a), round((T - t) * 100))
                    if key not in [s_[0] for s_ in shots]:
                        em = M['attack']['emit']
                        shots.append((key, T, x + em[0] * k, a['fy'] + em[1] * k, a['aim'] + 6, a['fy'] - 22 * k, d['u'].cfg['projectile'], k))
                else: hit_now.add(a['aim'])
            im = fr.resize((round(fr.width * k), round(fr.height * k)), Image.NEAREST)
            items.append((a['fy'], im, x - d['cx'] * k, a['fy'] - d['foot'] * k))
        for key, t0, sx, sy, tx, ty, pname, k in shots:
            pj = projectiles[pname]; v = pj['speed']; dt = T - t0; dist_ = sx - tx; tf = dist_ / v
            if dt < tf:
                fl = pj['fly']; im = fl[int(dt * 12) % len(fl)]; px_ = sx - v * dt; py_ = sy + (ty - sy) * dt / tf - 6 * math.sin(math.pi * dt / tf) * pj['arc']
                im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
                items.append((999, im, px_ - pj['pivot'][0] * k, py_ - pj['pivot'][1] * k))
            elif dt < tf + len(pj['impact']) / 14:
                if dt - tf < 0.1: hit_now.add(round(tx - 6))
                im = pj['impact'][int((dt - tf) * 14)]; im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
                items.append((999, im, tx - pj['ipivot'][0] * k, ty - pj['ipivot'][1] * k))
        for q in D:
            im = q['fr'][int(T * q['fps']) % len(q['fr'])]
            if q['x'] in hit_now: im = flash(im)
            kk = depth_scale(q['fy']); items.append((q['fy'], im.resize((round(im.width * kk), round(im.height * kk)), Image.NEAREST), q['x'] - q['cx'] * kk, q['fy'] - q['foot'] * kk))
        for _, im, x, y in sorted(items, key=lambda q: q[0]): im0.alpha_composite(im, (int(round(L + x)), int(round(y))))
        c = im0.crop((L + 80, 330, L + 430, 476)).convert('RGB')
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST))
    frames[0].save(f'{out}/living_frostgrave.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


def main(out, keys=None):
    units = [export_unit(k, f'{out}/{SPRITE[k]}') for k in UNITS if not keys or k in keys]
    for kind in PJ.NAMES: PJ.save(f'{out}/projectiles', kind)
    family_gif(units, out)
    if all(u['key'] in FROST_UNITS for u in units): stage_gif(units, out, PJ.load_all())   # the Frostgrave scene


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2:] or None)
