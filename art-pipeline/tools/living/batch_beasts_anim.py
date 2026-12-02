"""Builds the review batch of the animated beasts: the tracker wolf (option A) and the war hound (option B) of
20261202-1258-beasts-base, on the ghouls' four-legged rig. ASSET_REVIEW 1.2.
usage: batch_beasts_anim.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/beasts1'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def yn(qs): return [dict(id=i, type='yesno', text=t) for i, t in qs]


def unit(sprite, name, purpose, qs):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=f'{name}: animation sheet', group=name, sheet=sh,
                purpose=f'{purpose} The bite hits on frame {j["states"]["attack"]["hit"]}; faces left, as the game draws the living.',
                ask=yn(qs))


items = [
    unit('wolf', 'Tracker Wolf', 'Frostgrave regular, option A. Idle (panting, head low on the scent), run (36 px/s, the game\'s speed), '
         'a leaping bite, death.', [('bite_reads', 'Does the leap and bite read clearly?')]),
    unit('hound', 'War Hound', 'Ashen Hamlet regular, option B. Idle (panting, the broken chain swinging), run (38 px/s), a leaping bite, death.',
         [('chain_ok', 'Does the broken chain swing believably?')]),
]
batch = dict(schema=1, batch=NAME, title='Beasts: tracker wolf and war hound animated',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note='As you asked, I went ahead with wolf A and hound B. This batch replaces 20261202-1258-beasts-base, which you can skip.',
             ask=[dict(id='death_belly', type='yesno', text='Is dying flat on the belly fine, rather than rolling onto the side?')],
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
