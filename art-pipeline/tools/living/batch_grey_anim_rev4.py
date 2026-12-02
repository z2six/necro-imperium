"""Builds the fourth revision batch of Greywall's animated living from review 20261202-1200: the Knight Initiate (a
forehand with his right hand: the swing goes from his right to his left, round the far side of him). ASSET_REVIEW 1.2.
usage: batch_grey_anim_rev4.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/grey5'; PREV = '20261202-1200-greywall-enemies-anim-rev3'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def yn(qs): return [dict(id=i, type='yesno', text=t) for i, t in qs]


def unit(sprite, name, purpose, addresses, qs):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=f'{name}: animation sheet rev4', group=name, sheet=sh,
                purpose=f'{purpose} The attack hits on frame {j["states"]["attack"]["hit"]}; faces left, as the game draws the living.',
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'), addresses=addresses, ask=yn(qs))


def proj(kind, name, purpose, addresses, qs):
    j, sh = sheet_of(f'{R}/projectiles/{kind}.json'); shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=f'{name}: bomb rev1', group=name, sheet=sh, purpose=purpose,
                revision_of=dict(batch=PREV, item=kind), addresses=addresses, ask=yn(qs))


items = [
    unit('initiate', 'Knight Initiate', 'Greywall regular. Idle, walk, attack, death.',
         'The sword and its trail now go from his right to his left: drawn back at his right side, round behind him, out at the dead.',
         [('right_to_left', 'Does the swing read right to left now?')]),
]
batch = dict(schema=1, batch=NAME, title='Greywall: Knight Initiate rev4',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your note on 20261202-1200 applied.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
