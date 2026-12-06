"""Export a skeleton family's animations (scenes/anim_units.py): for each unit the per-state sheet, its emissive
sheet and JSON in the ANIMATION_SPEC.md format, per-state GIFs and a labelled preview; for the family every unit
and state side by side, and a Frostgrave scene where the three rise from their graves, march on the living, strike
and fall.
usage: python tools/anim_units_out.py <family> <out dir>"""
import sys, os, json, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scenes import anim_units as AU
from scenes.anim_units_cfg import UNITS
from tools.unit_sheet import original, depth_scale, FONT, FONTB
from tools.undead_sheet import NAMES, CAP

BG = (6, 52, 74)
STATES = [('idle', 8, True), ('walk', 10, True), ('attack', 12, False), ('death', 10, False), ('spawn', 10, False)]
SLUG = lambda name: name.lower().replace(' ', '_')


HEAL = ('heal', 12, False)                    # the casters' extra row: the cast on an ally


def states_of(R):
    return STATES + ([HEAL] if 'heal' in R else [])


def fps_of(u, st):
    """a unit can play a state slower or faster than the family default (cfg fps): the flesh shuffles"""
    return u.cfg.get('fps', {}).get(st, dict((s, f) for s, f, _ in STATES + [HEAL])[st])


def speed_of(u, n=8):
    """ground speed in px/s: a planted foot slides one stride in half of the n-frame cycle; floaters glide at speed_px"""
    if 'speed_px' in u.cfg: return u.cfg['speed_px']
    return 2 * u.cfg.get('stride', 10.0) * fps_of(u, 'walk') / n


def preview(img, k, bg=BG):
    c = Image.new('RGBA', img.size, bg + (255,)); c.alpha_composite(img); return c.resize((img.width * k, img.height * k), Image.NEAREST)


def crop_box(R):
    x0 = y0 = 10 ** 6; x1 = y1 = -1
    for frs in R.values():
        for img, _ in frs:
            bb = img.getbbox()
            if bb: x0, y0, x1, y1 = min(x0, bb[0]), min(y0, bb[1]), max(x1, bb[2]), max(y1, bb[3])
    return max(0, x0 - 1), max(0, y0 - 1), x1 + 1, y1 + 1


FLESH_NOTES = dict(
    rotting_a=dict(idle='swaying on its feet, head lolling, jaw working', attack='rears back and rakes down with its claws',
                   death='buckles at the knees and falls on its face', spawn='claws its way up out of the grave'),
    rotting_b=dict(idle='hanging head, the cut rope swaying', attack='lunges and throttles with both hands',
                   death='buckles at the knees and falls on its face', spawn='claws its way up out of the grave'),
    rotting_c=dict(idle='slumped, sword point resting on the ground', attack='heaves the sword overhead and chops down',
                   death='drops the sword and falls on its face', spawn='claws its way up out of the grave'),
    hulk_a=dict(idle='heavy breathing, belly and arms swaying', attack='raises the cleaver and hacks down',
                death='drops the cleaver, topples forward with the arm flung out and hits hard', spawn='digs the cleaver in and hauls itself up out of the ground'),
    hulk_b=dict(idle='heavy breathing, the chain and third arm swinging', attack='swings the meat hook back low and rips it up',
                death='topples forward and hits hard; the third arm flops over', spawn='hooks the ground and hauls itself up out of it'),
    hulk_c=dict(idle='gravestone planted in front of it', attack='heaves the gravestone up and drives it down like a pile driver',
                death='slumps down behind the gravestone, which stays standing', spawn='pushes the gravestone up out of the grave, sets it down, climbs out behind it'),
    ghoul_a=dict(idle='crouched low, breathing, sniffing, jaw working', attack='gathers, pounces with claws out and bites',
                 death='the legs fold, it drops and slumps over', spawn='claws first out of the grave, then shakes off the dirt'),
    ghoul_b=dict(idle='crouched low, breathing, the hair hanging', attack='gathers, pounces with claws out and bites',
                 death='the legs fold, it drops and slumps over', spawn='claws first out of the grave, then shakes off the dirt'),
    ghoul_c=dict(idle='crouched low on all fours, coiled, a fore paw pawing the ground', attack='coils, leaps and rakes with both claws, then bites',
                 death='slumps out of its crouch onto its belly', spawn='claws first out of the grave, then shakes off the dirt'),
    bileghoul_a=dict(idle='breathing, the bile sac swinging under it', attack='lunges and bites; bile bursts over the target',
                     death='the sac swells and bursts; it collapses in the bile', spawn='claws its way out of the grave'),
    bileghoul_b=dict(idle='bile pouring from its mouth into a puddle', attack='rears and spews a gout of bile over the target',
                     death='the throat sac bursts; it collapses in the bile', spawn='claws its way out of the grave'),
    bileghoul_c=dict(idle='the jar on its back fuming', attack='lunges and bites; bile bursts over the target',
                     death='the jar bursts; it collapses in the bile', spawn='the jar breaks the ground first'))


SPIRIT_NOTES = dict(
    wisp_a=dict(idle='bobbing, the soul fire burning (tongues rise, cool and break off), the tail curling, a blink', attack='draws in, gathers a soul flame at the mouth and spits it',
                death='gutters down to an ember and goes out', spawn='specks of soul light swirl together into a spark that blooms into the flame'),
    wisp_b=dict(idle='bobbing, the soul fire burning and streaming, jaw chattering', attack='rears back, the fire flares, a burning skull flies off',
                death='the fire dies; the skull drops and lies dark', spawn='specks of soul light swirl into a spark, the skull fades in and catches fire'),
    wisp_c=dict(idle='bobbing, the spark held cupped, the tail flowing and breaking into wisps', attack='thrusts the cupped hands and flicks the spark off; a new one forms',
                death='gutters down to an ember and goes out', spawn='specks of soul light swirl together into a spark that blooms into the ghost'),
    wraith_a=dict(idle='hovering, tatters and hood drifting, the scythe swaying', attack='draws the scythe back and reaps down through the target',
                  death='the cloak empties and collapses; the scythe falls beside it', spawn='ghost mist winds up into a column and it condenses inside, hood first'),
    wraith_b=dict(idle='hovering, the long hair flowing strand by strand, the gown wisps trailing, chain swinging', attack='draws a breath and wails; the rings hit on the scream',
                  death='a last shriek, then it dissolves upward', spawn='ghost mist winds up into a column and it condenses inside, hood first'),
    wraith_c=dict(idle='hovering, the lantern swinging on its hook, chains hanging', attack='hauls the staff back and whips the lantern into the target',
                  death='the cloak collapses; staff and lantern fall, the lantern goes out', spawn='ghost mist winds up into a column and it condenses inside, hood first'))


CASTER_NOTES = dict(
    acolyte_a=dict(idle='breathing, the soul flame burning in the palm', attack='draws the hand back, the flame swells, and throws it',
                   death='reels, sinks to its knees, the robe pooling, and slumps forward', spawn='a hand claws up, then it rises out of the grave',
                   heal='raises the flame high; the light gathers and bursts'),
    acolyte_b=dict(idle='the censer swinging gently, its soul fire burning straight up', attack='swings the censer back, then up and forward; a ball of soul smoke flies off',
                   death='the bones give way and the robe collapses; the skull settles on the heap, the censer falls',
                   spawn='a hand claws up, then it rises out of the grave', heal='swings the censer up high; the light gathers and bursts'),
    acolyte_c=dict(idle='the knife held low, blood dripping from the bowl', attack='cuts across the bowl with the knife and flings the blood',
                   death='drops the knife, sinks to its knees and slumps; the bowl spills', spawn='a hand claws up, then it rises out of the grave',
                   heal='raises the bowl high; the light gathers and bursts'),
    gravepriest_a=dict(idle='the lantern swaying on the crook', attack='raises the crook and thrusts it; a soul orb flies from the lantern',
                       death='the bones give way and the robe collapses; the mitre falls off, the crook falls back',
                       spawn='the crook breaks the ground, then he rises out of the grave', heal='raises the crook high; the light bursts at the lantern'),
    gravepriest_b=dict(idle='the tome and its loose pages floating, bobbing', attack='the tome rises and flares; a burning page flies from it',
                       death='the bones give way and the robe collapses; the tome falls shut, the pages flutter down',
                       spawn='a hand claws up, then he rises out of the grave', heal='lifts the tome high with both hands; the light bursts'),
    gravepriest_c=dict(idle='the bell and the belt lantern swaying', attack='swings the staff so the bell tolls; the toll rolls out at the target',
                       death='sinks to its knees and slumps; the staff falls back, the bell and the lantern go dark',
                       spawn='the bell staff breaks the ground, then he rises out of the grave', heal='rings the bell overhead; the light bursts'))


GAIT_NOTE = dict(rotting='a dragging, shuffling gait', hulk='heavy stomp at each footfall', ghoul='a loping gallop, dust at each strike',
                 bileghoul='a heavy trot, the bile sloshing',
                 wisp='floats, gliding with a lean, the tail trailing', wraith='floats, gliding with a lean, the tatters trailing',
                 acolyte='a slow robed walk, the hem swaying and flaring at each step', gravepriest='a slow robed walk, the hem swaying, what is held swinging')


def notes(u, name, R=None):
    c = u.cfg; hit = c.get('hit', 3); n = len(c['attack'])
    if u.key in FLESH_NOTES or u.key in SPIRIT_NOTES or u.key in CASTER_NOTES:
        F = FLESH_NOTES.get(u.key) or SPIRIT_NOTES.get(u.key) or CASTER_NOTES[u.key]; sp = u.key in SPIRIT_NOTES; fp = lambda st: fps_of(u, st); nf = lambda st: len(R[st])
        return dict(idle=f"{nf('idle')} frames, {fp('idle')} fps, loop; {F['idle']}",
                    walk=f"{nf('walk')} frames, {fp('walk')} fps, loop; {round(speed_of(u, nf('walk')), 1):g} px/s" + ('' if sp else ' on the ground') + '; ' + GAIT_NOTE[u.key.split('_')[0]],
                    attack=f"{n} frames, {fp('attack')} fps; hit on frame index {hit}" + ('; the projectile leaves on the hit frame' if c.get('ranged') else '') + f"; {F['attack']}",
                    death=f"{nf('death')} frames, {fp('death')} fps; hold the last" + ('' if R['death'][-1][0].getbbox() else ' (empty: nothing is left)') + f"; {F['death']}",
                    spawn=f"{nf('spawn')} frames, {fp('spawn')} fps; {F['spawn']}",
                    heal=f"{nf('heal')} frames, {fp('heal')} fps; optional (the cast on an ally); {F['heal']}" if 'heal' in R else '')
    return dict(idle='8 frames, 8 fps, loop; knee bob, skull lag, cloth and eye fire moving',
                walk='8 frames, 10 fps, loop; 25 px/s on the ground; dust at each footfall',
                attack=f'{n} frames, 12 fps; hit on frame index {hit}' + ('; the projectile leaves on the hit frame' if c.get('ranged') else '; wind-up, smear, flash'),
                death='8 frames, 10 fps; hold the last; falls apart into a pile',
                spawn='10 frames, 10 fps; the weapon breaks the ground first')


def export_unit(key, name, out, title):
    """render and write one unit; returns what the family previews need"""
    u = UNITS[key](); R = u.render() if hasattr(u, 'render') else AU.render(u); box = crop_box(R)
    R = {k: [(img.crop(box), em.crop(box)) for img, em in v] for k, v in R.items()}
    w, h = R['idle'][0][0].size; slug = SLUG(name)
    mid = u.mid_x() if hasattr(u, 'mid_x') else (u.J0['an_n'][0] + u.J0['an_f'][0]) / 2     # four legs: the middle of the body
    k = getattr(u, 'k', 1.0)                                          # a beast drawn k times bigger (the Huntmaster's hound)
    cx = int(round((mid + u.ox) * k)) + 1 - box[0]
    foot = int(round((u.G + u.oy) * k)) + 1 - box[1]
    ncol = max(len(v) for v in R.values())
    ST = states_of(R)
    sheet = Image.new('RGBA', (w * ncol, h * len(ST)), (0, 0, 0, 0)); sheet_e = Image.new('RGB', sheet.size, (0, 0, 0))
    meta = dict(w=w, h=h, cx=cx, foot=foot, facing='right', states={})
    for r, (st, _, loop) in enumerate(ST):
        fps = fps_of(u, st)
        for i, (img, em) in enumerate(R[st]):
            sheet.paste(img, (i * w, r * h)); sheet_e.paste(em.convert('RGB'), (i * w, r * h))
        d = dict(row=r, frames=len(R[st]), fps=fps, loop=loop)
        if st == 'attack':
            d.update(hit=u.cfg['hit'])
            if 'emit' in u.cfg:                                       # where the projectile starts, from (cx, foot)
                ex, ey = u.cfg['emit'](u); d.update(emit=[int(round(ex + u.ox)) + 1 - box[0] - cx, int(round(ey + u.oy)) + 1 - box[1] - foot],
                                                     projectile=u.cfg['projectile'])
        if st == 'death': d.update(hold=True)
        meta['states'][st] = d
    os.makedirs(out, exist_ok=True)
    sheet.save(f'{out}/{slug}_anim.png'); sheet_e.save(f'{out}/{slug}_anim_e.png')
    json.dump(meta, open(f'{out}/{slug}_anim.json', 'w'), indent=1)
    gd = f'{out}/gifs'; os.makedirs(gd, exist_ok=True)
    for st, _, loop in ST:
        fps = fps_of(u, st); frs = [preview(img, 4) for img, _ in R[st]]; dur = [int(1000 / fps)] * len(frs)
        if not loop: dur[-1] = 900
        frs[0].save(f'{gd}/{slug}_{st}.gif', save_all=True, append_images=frs[1:], duration=dur, loop=0, disposal=2)
    f = ImageFont.truetype(FONTB, 16); fs = ImageFont.truetype(FONT, 13); K = 3; NT = notes(u, name, R)
    LW = 260 if u.key in SPIRIT_NOTES or u.key in CASTER_NOTES else 210
    pv = Image.new('RGB', (LW + ncol * w * K, 50 + len(ST) * (h * K + 8)), (18, 22, 30)); dr = ImageDraw.Draw(pv)
    dr.text((14, 12), f'{title} (3x): one row per state, as the game loads it', font=f, fill=(232, 234, 242))
    for r, (st, fps, loop) in enumerate(ST):
        y = 44 + r * (h * K + 8)
        dr.text((14, y + 16), st, font=f, fill=(222, 226, 236))
        lines = []
        for part in NT[st].split('; '):
            cur = ''
            for wd in part.split(' '):
                if len(cur) + len(wd) > (31 if LW > 210 else 24): lines.append(cur); cur = wd
                else: cur = (cur + ' ' + wd).strip()
            lines.append(cur)
        for j, line in enumerate(lines): dr.text((14, y + 40 + j * 16), line, font=fs, fill=(160, 168, 184))
        for i, (img, _) in enumerate(R[st]): pv.paste(preview(img, K).convert('RGB'), (LW + i * w * K, y))
    pv.save(f'{out}/{slug}_anim_preview.png')
    hp = None
    if 'tip' in u.cfg:
        P, A = (u.attack_poses() if hasattr(u, 'attack_poses') else AU.attack_poses(u))[u.cfg['hit']]; t = u.tip(P, A); hp = int(round(t[0] + u.ox)) + 1 - box[0] - cx
    print('saved', key, name, 'size', w, h, 'cx', cx, 'foot', foot, 'reach', hp)
    return dict(key=key, name=name, slug=slug, R=R, cx=cx, foot=foot, hit=u.cfg['hit'], reach=hp, u=u, meta=meta,
                speed=speed_of(u, len(R['walk'])) if 'fps' in u.cfg else 25.0)


def family_gif(units, out, fam, K=3, secs=4.0):
    """every unit (rows) in every state (columns), each at its own speed"""
    f = ImageFont.truetype(FONTB, 14)
    w = max(d['R']['idle'][0][0].width for d in units); h = max(d['R']['idle'][0][0].height for d in units)
    pw, ph = w * K, h * K + 20; tick = 1 / 30; frames = []
    ST = STATES + ([HEAL] if any('heal' in d['R'] for d in units) else [])
    for n in range(int(secs / tick)):
        T = n * tick; img = Image.new('RGB', (pw * len(ST), ph * len(units)), BG); dr = ImageDraw.Draw(img)
        for r, d in enumerate(units):
            for j, (st, _, loop) in enumerate(ST):
                if st not in d['R']: continue
                fr = d['R'][st]; L = len(fr); fps = d['meta']['states'][st]['fps']
                if loop: i = int(T * fps) % L
                else: cyc = L / fps + 0.9; i = min(L - 1, int((T % cyc) * fps))
                im = preview(fr[i][0], K).convert('RGB')
                img.paste(im, (j * pw + (pw - im.width) // 2, r * ph + 20 + (h * K - im.height)))
                dr.text((j * pw + 6, r * ph + 3), f"{d['name']}: {st}" if j == 0 else st, font=f, fill=(232, 240, 244))
        frames.append(img)
    frames[0].save(f'{out}/{fam}_all.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


def flash(im, k=0.85):
    a = np.array(im).astype(float); m = a[..., 3] > 0
    a[m, :3] = a[m, :3] * (1 - k) + np.array([236, 250, 255]) * k
    return Image.fromarray(a.astype(np.uint8))


def ghost(im, a=0.86):
    im = im.copy(); im.putalpha(im.getchannel('A').point(lambda v: int(v * a))); return im


def stage_gif(units, out, fam, projectiles=None):
    """the family in Frostgrave: the three rise from their graves beside the crypt door, march on a paladin and a
    sister, strike twice (the target flashes on each hit), take a blow (flash) and fall apart; the necromancer idles
    at the door. Ranged units stop short and loose their projectiles. 2x."""
    bg0 = Image.open('out/fgw/pkg/bg_frost.png').convert('RGBA'); crypt = Image.open('out/fgw/pkg/crypt/crypt.png').convert('RGBA')
    atlas = Image.open('ref/atlas.png').convert('RGBA'); meta = json.load(open('ref/atlas.json'))
    L = 260; base = bg0.copy(); base.alpha_composite(crypt, (L - 140, 170))
    nd = '/mnt/project-files/art-pipeline-3d/necro-anim2'; nm = json.load(open(f'{nd}/necromancer_anim2.json'))
    nsh = Image.open(f'{nd}/necromancer_anim2.png').convert('RGBA')
    nidle = [nsh.crop((i * nm['w'], 0, (i + 1) * nm['w'], nm['h'])) for i in range(8)]
    living = [(original('paladin', atlas, meta), 300, 432), (original('sister', atlas, meta), 322, 410)]
    target = {432: 300, 410: 322}
    lanes = [(196, 432, 0.0), (168, 456, 0.4), (214, 408, 0.8)]          # start x, foot y, delay
    actors = []; end = 0
    for d, (x0, fy, t0) in zip(units, lanes):
        SPD = d.get('speed', 25.0); FPS = {st: v['fps'] for st, v in d['meta']['states'].items()}
        k = depth_scale(fy); aim = 300 if fy >= 420 else 322
        if d['u'].cfg.get('ranged'): stop = aim - 70
        else:                                                            # the weapon reaches the target, the belly doesn't walk through it
            front = d['R']['idle'][0][0].getbbox()[2] - d['cx'] if 'speed' in d and d['speed'] != 25.0 else 0
            stop = aim - 8 - max(d['reach'] or 14, front - 4) * k
        walk = max(0.4, (stop - x0) / SPD)
        ta = len(d['R']['attack']) / FPS['attack']
        sc = [('wait', t0, 0), ('spawn', len(d['R']['spawn']) / FPS['spawn'], 0), ('idle', 0.6 + 0.15 * len(actors), 0), ('walk', walk, SPD),
              ('attack', ta, 0)] + ([('heal', len(d['R']['heal']) / FPS['heal'], 0)] if 'heal' in d['R'] else []) + [('attack', ta, 0), ('idle', 0.5, 0),
              ('flash', 0.12, 0), ('death', len(d['R']['death']) / FPS['death'], 0), ('hold', 3.0, 0)]
        actors.append(dict(d=d, x=x0, fy=fy, sc=sc, aim=aim, spd=SPD, fps=FPS)); end = max(end, sum(q[1] for q in sc) - 1.0)
    tick = 1 / 20; total = max(12.0, round(end)); frames = []; shots = []
    for n in range(int(total / tick)):
        T = n * tick; bg = base.copy(); items = []; hit_now = set()
        for a in actors:
            d = a['d']; t = T; x = a['x']; st = None; fi = 0; R = d['R']
            for name, dur, speed in a['sc']:
                if t < dur: st = name; break
                t -= dur; x += speed * dur
            if st is None: st, t = 'hold', 0
            if st == 'wait': continue
            if st == 'walk': x += a['spd'] * t
            if st in ('hold', 'flash'): fr = R['death'][-1][0] if st == 'hold' else R['idle'][0][0]
            else:
                fps = a['fps'][st]; Lr = len(R[st])
                fi = int(t * fps) % Lr if st in ('idle', 'walk') else min(Lr - 1, int(t * fps)); fr = R[st][fi][0]
            if st == 'flash': fr = flash(fr)
            if d['u'].cfg.get('float'): fr = ghost(fr)                     # the game draws floaters at alpha .86
            k = depth_scale(a['fy'])
            if st == 'attack' and fi == d['hit']:
                if d['u'].cfg.get('ranged'):
                    key = (id(a), round((T - t) * 100))
                    if key not in [s_[0] for s_ in shots]:
                        em = d['meta']['states']['attack']['emit']
                        shots.append((key, T, x + em[0] * k, a['fy'] + em[1] * k, a['aim'] - 6, a['fy'] - 26 * k, d['u'].cfg['projectile'], k))
                else: hit_now.add(a['aim'])
            im = fr.resize((round(fr.width * k), round(fr.height * k)), Image.NEAREST)
            items.append((a['fy'], im, x - d['cx'] * k, a['fy'] - d['foot'] * k))
        for key, t0, sx, sy, tx, ty, pname, k in shots:                  # projectiles in flight, then their impact
            pj = projectiles[pname]; v = pj['speed']; dt = T - t0; dist_ = tx - sx; tf = dist_ / v
            if dt < tf:
                fl = pj['fly']; im = fl[int(dt * 14) % len(fl)]; px_ = sx + v * dt; py_ = sy + (ty - sy) * dt / tf - 6 * math.sin(math.pi * dt / tf) * pj.get('arc', 0)
                im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
                items.append((999, im, px_ - pj['pivot'][0] * k, py_ - pj['pivot'][1] * k))
            elif dt < tf + len(pj['impact']) / 14:
                if dt - tf < 0.1: hit_now.add(round(tx + 6))
                im = pj['impact'][int((dt - tf) * 14)]; im = im.resize((round(im.width * k), round(im.height * k)), Image.NEAREST)
                items.append((999, im, tx - pj['ipivot'][0] * k, ty - pj['ipivot'][1] * k))
        k = depth_scale(440); nim = nidle[int(T * 10) % 8]; nim = nim.resize((round(nim.width * k), round(nim.height * k)), Image.NEAREST)
        items.append((440, nim, 142 - nm['cx'] * k, 440 - nm['foot'] * k))
        for (im, ucx, ufy), x, fy in living:
            if x in hit_now: im = flash(im)
            kk = depth_scale(fy); items.append((fy, im.resize((round(im.width * kk), round(im.height * kk)), Image.NEAREST), x - ucx * kk, fy - ufy * kk))
        for _, im, x, y in sorted(items, key=lambda q: q[0]): bg.alpha_composite(im, (int(round(L + x)), int(round(y))))
        c = bg.crop((L + 60, 300, L + 390, 476)).convert('RGB')
        frames.append(c.resize((c.width * 2, c.height * 2), Image.NEAREST))
    frames[0].save(f'{out}/{fam}_frostgrave.gif', save_all=True, append_images=frames[1:], duration=int(tick * 1000), loop=0)


def legionnaire():
    """the pilot's delivered sheet, for the warrior family's previews"""
    d = '/mnt/project-files/art-pipeline-3d/unit-anim/legionnaire'; m = json.load(open(f'{d}/legionnaire_anim.json'))
    sh = Image.open(f'{d}/legionnaire_anim.png').convert('RGBA'); R = {}
    for st, v in m['states'].items():
        R[st] = [(sh.crop((i * m['w'], v['row'] * m['h'], (i + 1) * m['w'], (v['row'] + 1) * m['h'])), None) for i in range(v['frames'])]
    class U: cfg = dict(attack=[0] * 8, hit=3); key = 'warrior_a'
    return dict(key='warrior_a', name='Legionnaire', slug='legionnaire', R=R, cx=m['cx'], foot=m['foot'], hit=3, reach=24, u=U(), meta=m)


def main(fam, out, keys=None):
    units = []
    for i, (name, _) in enumerate(CAP[fam]):
        key = f'{fam}_{"abc"[i]}'
        if keys and key not in keys: continue
        if key == 'warrior_a': units.append(legionnaire()); continue
        units.append(export_unit(key, name, f'{out}/{SLUG(name)}', f'{name} ({NAMES[fam].lower()} {"ABC"[i]})'))
    family_gif(units, out, fam)
    pj = None
    if any(d['u'].cfg.get('ranged') for d in units):
        from scenes.anim_projectiles import load_all, save as save_pj
        pj = load_all()
        for d in units:
            if d['u'].cfg.get('ranged'): save_pj(f'{out}/projectiles', d['u'].cfg['projectile'])
    stage_gif(units, out, fam, pj)


if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], sys.argv[3:] or None)
