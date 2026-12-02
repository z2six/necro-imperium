"""Builds the first batch of Greywall's animated living: the nine picks the owner approved (review 20261202-1028 said
yes to animating them), as sheets, and the two new projectiles. ASSET_REVIEW 1.2: a short note, short asks.
usage: batch_grey_anim.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/grey1'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def asks(qs):
    out = []
    for q in qs:
        i, t = q[0], q[1]; d = dict(id=i, type='choice' if len(q) > 2 else 'yesno', text=t)
        if len(q) > 2: d['options'] = q[2]
        out.append(d)
    return out


def unit(sprite, name, role, what, qs=()):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    d = dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=f'{name}: animation sheet', group=name, sheet=sh,
             purpose=f'Greywall {role}. {what} The attack hits on frame {j["states"]["attack"]["hit"]}; faces left, as the game draws the living.')
    if qs: d['ask'] = asks(qs)
    return d


def proj(kind, name, what):
    j, sh = sheet_of(f'{R}/projectiles/{kind}.json'); shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=f'{name}: {what.split(":")[0]}', group=name, sheet=sh,
                purpose=what + ' Row 0 fly (loops), row 1 impact.')


items = [
    unit('xbow', 'Greywall Arbalester', 'regular (ranged)',
         'Attack: shoots, then tips the arbalest down and winds the string back with the crank, lays a new bolt and aims again.',
         [('crank', 'In the attack, can you see him winding the string back?')]),
    proj('xbow_bolt', 'Greywall Arbalester', 'bolt: a short heavy bolt with iron fletching, flying almost flat.'),
    unit('initiate', 'Knight Initiate', 'regular',
         'Attack: rears back and brings the raised sword over the top and down with a step, the shield shoved forward.'),
    unit('pikeman', 'Pavise Pikeman', 'regular',
         'Attack: levels the pike, draws it back and drives it straight out with a step; a thrust, so no swoosh.',
         [('thrust', 'Does the thrust hit hard enough without a swoosh?')]),
    unit('heavy', 'Heavy Footman', 'regular (armoured)',
         'Attack: hauls the greatsword over his shoulder and sweeps it round and down, its weight carrying it on low.'),
    unit('templar', 'Templar Novice', 'regular',
         'Attack: cocks the sword by his ear and cuts over the top and down, the sun shield shoved forward.'),
    unit('captain', 'Banner Captain', 'regular',
         'Attack: cocks the falchion back and chops it down while his free hand pulls back. Death: the banner pole on his back comes down with him.',
         [('banner', 'When he dies, does the banner coming down with him look right?')]),
    unit('sapper', 'Siege Sapper', 'swift',
         'Runs hard with the lit keg on his shoulder. Attack (rarely seen, he blows up on reach): slams the keg down. Death: the keg rolls ahead and its fuse sputters out.',
         [('keg_death', 'When he is killed, what should the keg do?', ['Fuse goes out (as now)', 'It explodes'])]),
    unit('exorcist', 'The Sunlit Exorcist', 'mid boss (ranged)',
         'Attack: draws her palm in as the light gathers, then thrusts it out and the noon light flies. Death: the light in her palm and her halo die as she falls.',
         [('halo', 'Should her halo fade as she dies, as it does now?')]),
    proj('exorcist_light', 'The Sunlit Exorcist', 'light: a bolt of noon light, flying flat, bursting into holy sparks.'),
    unit('hadrik', 'Iron Marshal Hadrik', 'region boss',
         'Attack: from the shoulder, cocks the warhammer back and brings it over the top into the ground, then heaves it back up.'),
]
batch = dict(schema=1, batch=NAME, title="Greywall: the nine enemies animated",
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='All nine Greywall picks animated (idle, walk, attack, death), plus the arbalest bolt and the exorcist\'s light. '
                  'Their arms are now even with a soft elbow, and the exorcist\'s legs stay inside her robe, as you asked for the hamlet.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
