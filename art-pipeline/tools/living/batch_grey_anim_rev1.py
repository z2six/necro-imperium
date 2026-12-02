"""Builds the revision batch of Greywall's animated living from review 20261202-1055: the Knight Initiate (sent back:
his head did not bob as he walked, and his overhead swing should be a diagonal cut) and the Siege Sapper (skipped
with a note: make him a ranged unit that throws bombs), with the sapper's new bomb. ASSET_REVIEW 1.2.
usage: batch_grey_anim_rev1.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/grey2'; PREV = '20261202-1055-greywall-enemies-anim'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def yn(qs): return [dict(id=i, type='yesno', text=t) for i, t in qs]


def unit(sprite, name, purpose, addresses, qs):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=f'{name}: animation sheet rev1', group=name, sheet=sh,
                purpose=f'{purpose} The attack hits on frame {j["states"]["attack"]["hit"]}; faces left, as the game draws the living.',
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'), addresses=addresses, ask=yn(qs))


def proj(kind, name, purpose, qs):
    j, sh = sheet_of(f'{R}/projectiles/{kind}.json'); shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=f'{name}: bomb', group=name, sheet=sh, purpose=purpose, ask=yn(qs))


items = [
    unit('initiate', 'Knight Initiate', 'Greywall regular. Idle, walk, attack, death.',
         'His head bobs with every step, and he cuts diagonally down and across in front of him.',
         [('head_bob', 'Does his head bob now as he walks?'), ('diagonal', 'Does the attack read as a diagonal cut now?')]),
    unit('sapper', 'Siege Sapper', 'Greywall ranged regular. Idle, walk, attack (hurls a bomb, takes a new one from his satchel and lights it), death.',
         'He is a bomb thrower now: a lit bomb raised to throw, a satchel of bombs at his hip, the keg gone.',
         [('thrower', 'Does he read as a bomb thrower?')]),
    proj('sapper_bomb', 'Siege Sapper', 'The bomb as its own sprite: row 0 fly (a tumbling iron ball, its fuse sparking), row 1 impact (a flash, a '
         'fireball rising, black smoke). The game lobs it on an arc and bursts it on impact.',
         [('burst', 'Is the burst big enough for a bomb?')]),
]
batch = dict(schema=1, batch=NAME, title='Greywall: Knight Initiate and Siege Sapper rev1',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your notes on 20261202-1055 applied. The seven other Greywall enemies are in the game, and the game already '
                  'treats the sapper as a bomb thrower.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
