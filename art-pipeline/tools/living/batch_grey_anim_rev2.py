"""Builds the second revision batch of Greywall's animated living from review 20261202-1108: the Knight Initiate
(swing mostly horizontally, from behind him), the Siege Sapper (a black arm stuck out as he lit the fuse; the bomb
he drops should explode) and his bomb (a pixel bigger and round). ASSET_REVIEW 1.2.
usage: batch_grey_anim_rev2.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/grey3'; PREV = '20261202-1108-greywall-enemies-anim-rev1'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def yn(qs): return [dict(id=i, type='yesno', text=t) for i, t in qs]


def unit(sprite, name, purpose, addresses, qs):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=f'{name}: animation sheet rev2', group=name, sheet=sh,
                purpose=f'{purpose} The attack hits on frame {j["states"]["attack"]["hit"]}; faces left, as the game draws the living.',
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'), addresses=addresses, ask=yn(qs))


def proj(kind, name, purpose, addresses, qs):
    j, sh = sheet_of(f'{R}/projectiles/{kind}.json'); shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=f'{name}: bomb rev1', group=name, sheet=sh, purpose=purpose,
                revision_of=dict(batch=PREV, item=kind), addresses=addresses, ask=yn(qs))


items = [
    unit('initiate', 'Knight Initiate', 'Greywall regular. Idle, walk, attack, death.',
         'He draws the sword back behind him and swings it round flat in front of him at chest height.',
         [('horizontal', 'Is the swing mostly horizontal now?')]),
    unit('sapper', 'Siege Sapper', 'Greywall ranged regular. Idle, walk, attack (hurls a bomb, takes a new one from his satchel and lights it), death.',
         'He tips the bomb\'s fuse to the match at his wrist, low in front of him; the bomb he drops behind him goes off.',
         [('black_thing', 'Is the black thing gone when he lights the fuse?'), ('death_boom', 'Does the dropped bomb explode the way you want?')]),
    proj('sapper_bomb', 'Siege Sapper', 'The bomb as its own sprite: row 0 fly (a tumbling iron ball, its fuse sparking), row 1 impact (a flash, a '
         'fireball rising, black smoke). The game lobs it on an arc and bursts it on impact.',
         'A pixel bigger, round and a shade lighter; the one in his hand matches.',
         [('bomb_size', 'Is the bomb big and round enough now?')]),
]
batch = dict(schema=1, batch=NAME, title='Greywall: Knight Initiate and Siege Sapper rev2',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your notes on 20261202-1108 applied.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
