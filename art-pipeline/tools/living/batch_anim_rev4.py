"""Builds the review batch with Sir Aldren's heavier swing, built from the owner's three reference GIFs (1 December).
Only the sheet: no scene check (the owner asked for none). Replaced in the inbox before any review by the same sheet
with his death starting from the sword on his shoulder (rev6), the owner's pick on 1 December.
usage: batch_anim_rev4.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R6 = 'out/living/rev6'; PREV = '20261201-1852-frostgrave-enemies-anim-rev3'
os.makedirs(OUT, exist_ok=True)
anims = lambda j: [dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False)))
                   for k, v in sorted(j['states'].items(), key=lambda kv: kv[1]['row'])]
j = json.load(open(f'{R6}/aldren/aldren_anim.json')); shutil.copy(f'{R6}/aldren/aldren_anim.png', f'{OUT}/aldren_anim.png')
hit = j['states']['attack']['hit']
items = [dict(id='aldren_anim', file='aldren_anim.png', type='sheet', title='Sir Aldren (boss): animation sheet, heavier swing, death from the shoulder',
              purpose='Drawn 1.45 times a regular. The attack starts and ends as he walks, the greatsword on his shoulder. He sinks, lifts '
                      'it off and cocks it back, then brings it over the top and down in one frame with a big smear, lunging deep. Its weight '
                      'carries the blade on round toward us (it looks shorter as it points at us) and low behind him, where he holds it a beat; '
                      'then he straightens and swings it up behind him onto his shoulder. When he dies he is struck with the sword on his '
                      'shoulder, swings it down point first and plants it, then kneels on it as before. '
                      f'Rows: idle, walk, attack, death; attack hits on frame {hit}, death holds its last frame. Faces left, as the game draws the living.',
              group='Sir Aldren', sheet=dict(frame_width=j['w'], frame_height=j['h'], animations=anims(j)),
              revision_of=dict(batch=PREV, item='aldren_anim'),
              addresses="Your message of 1 December: still unhappy with the swing, and three reference GIFs for a heavy swing in proper 3D. "
                        "Rebuilt from them: a short windup from the shoulder instead of the long one over his head, the swing in a single frame "
                        "with a smear along the blade's real path, the weight carrying it through into a deep lunge and round low behind him, "
                        "a held beat, then back onto his shoulder. Also your pick on 1 December: his death starts from the sword on his shoulder "
                        "instead of jumping to the planted sword; the rest of the death is unchanged. Idle and walk are unchanged.")]
batch = dict(schema=1, batch=NAME, title="Frostgrave enemies: Sir Aldren's heavier swing and his death from the shoulder",
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note=f'Your review of {PREV} applied. You approved this swing in chat, and it is already in the game. The sheet now also '
                  'starts his death from the sword on his shoulder, which goes into the game once you approve it here. Only the sheet, no scene check.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
