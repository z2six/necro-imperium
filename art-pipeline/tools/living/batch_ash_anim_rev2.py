"""Builds the second revision batch of the Ashen Hamlet's animated living: the three sheets sent back from
20261201-2357 (robes round the legs, the acolyte's pouch and arc, Mire's brew pool, the shattering lantern).
ASSET_REVIEW 1.2: a short note, one-line addresses, one yes/no ask per fixed note.
usage: batch_ash_anim_rev2.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/ash3'; PREV = '20261201-2357-ashen-hamlet-enemies-anim-rev1'
os.makedirs(OUT, exist_ok=True)


def unit(sprite, title, purpose, group, addresses, ask):
    j = json.load(open(f'{R}/{sprite}/{sprite}_anim.json')); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    sh = dict(frame_width=j['w'], frame_height=j['h'],
              animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=title, purpose=purpose, group=group, sheet=sh,
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'), addresses=addresses,
                ask=[dict(id=i, type='yesno', text=t) for i, t in ask])


items = [
    unit('pacolyte', 'Priest Acolyte: animation sheet rev2', 'Ashen Hamlet regular (healer): idle, walk, attack, death, heal.', 'Priest Acolyte',
         'Knee-length robe with both legs inside it, the pouch up at the girdle, the swing arc in front of his face.',
         [('robe_knee', 'Is the robe knee-length now, with his legs inside it?'), ('pouch_belt', 'Is the pouch up at the belt now?'),
          ('arc_front', 'Is the swing arc in front of his face now?')]),
    unit('mire', 'Mother Mire: animation sheet rev2', 'Ashen Hamlet mid boss: idle, walk, attack, death.', 'Mother Mire',
         'Her legs are inside the robe in every row and come out under its hem; the pot splashes into a brew pool when she dies.',
         [('legs_inside', 'Are her legs inside the robe now, in every row?'), ('brew_pool', 'Does the brew splash into a pool when she dies?')]),
    unit('lantern', 'The Lantern Priest: animation sheet rev2', 'Ashen Hamlet region boss: idle, walk, attack, death, heal.', 'The Lantern Priest',
         'His vestment ends at mid-shin with his legs inside it, the legs in grey hose in front of the cape; the lantern shatters when it falls.',
         [('legs_front', 'Are his legs in front of the cape now, in every frame?'), ('vest_ok', 'Is the shorter vestment (to mid-shin) OK?'),
          ('shatters', 'Does the lantern shatter when it falls?')]),
]
batch = dict(schema=1, batch=NAME, title='Ashen Hamlet: Acolyte, Mire and Lantern Priest rev2',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your notes on 20261201-2357 applied; the five you approved are in the game. These three stills changed too (robes, pouch).',
             ask=[dict(id='greywall_next', type='yesno', text="Shall I animate Greywall's nine picks next?")],
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
