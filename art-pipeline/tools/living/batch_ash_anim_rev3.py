"""Builds the third revision batch of the Ashen Hamlet's animated living: the Priest Acolyte, sent back from
20261202-1028 (a leg still showed above the robe's hem and past its front).
ASSET_REVIEW 1.2: a short note, one-line addresses, one yes/no ask per fixed note.
usage: batch_ash_anim_rev3.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/ash4'; PREV = '20261202-1028-ashen-hamlet-enemies-anim-rev2'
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
    unit('pacolyte', 'Priest Acolyte: animation sheet rev3', 'Ashen Hamlet regular (healer): idle, walk, attack, death, heal.', 'Priest Acolyte',
         'His legs never show above the robe\'s hem or past its front now; they only come out under the hem.',
         [('right_leg', 'In idle, is his right leg inside the robe now?'), ('legs_hem', 'In every row, do his legs only come out under the hem?')]),
]
batch = dict(schema=1, batch=NAME, title='Ashen Hamlet: Priest Acolyte rev3',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your notes on 20261202-1028 applied. Mother Mire and the Lantern Priest are in the game; Greywall\'s animations are next.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
