"""Builds the first revision batch of the animated beasts from review 20261202-1310 (asked: not flat on the belly):
the tracker wolf and the war hound now die rolling onto their side. Only the death row changed. ASSET_REVIEW 1.2.
usage: batch_beasts_anim_rev1.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/beasts2'; PREV = '20261202-1310-beasts-anim'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def unit(sprite, name):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=f'{name}: animation sheet rev1', group=name, sheet=sh,
                purpose='Only the death row changed; idle, run and bite are as you approved them. Faces left, as the game draws the living.',
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'),
                addresses='The death: it yelps, buckles, tips over onto its side, a hind leg kicks once, and it lies stretched out.')


items = [unit('wolf', 'Tracker Wolf'), unit('hound', 'War Hound')]
batch = dict(schema=1, batch=NAME, title='Beasts: dying on their side (rev1)',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='Your answer on 20261202-1310 applied: they no longer die flat on the belly. The approved sheets are already in the game.',
             ask=[dict(id='on_side', type='yesno', text='Do they read as falling onto their side now?')],
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
