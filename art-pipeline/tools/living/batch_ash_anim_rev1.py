"""Builds the revision batch of the Ashen Hamlet's animated living: the six sheets the owner sent back with notes from
20261201-2218 (in chat, 23:41), and the two projectiles, which the review skipped and come again unchanged. The Plague
Hunter and the Shieldman were approved and are in the game. Only the sheets: no scene check.
usage: batch_ash_anim_rev1.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/ash2'; PREV = '20261201-2218-ashen-hamlet-enemies-anim'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def unit(sprite, title, purpose, group, addresses):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    rows = ', '.join(a['name'] for a in sh['animations'])
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=title, group=group, sheet=sh,
                purpose=f'{purpose} Rows: {rows}; the attack hits on frame {j["states"]["attack"]["hit"]}, the death holds its last frame. '
                        'Faces left, as the game draws the living.',
                revision_of=dict(batch=PREV, item=f'{sprite}_anim'), addresses=addresses)


def proj(kind, title, purpose, group):
    j, sh = sheet_of(f'{R}/projectiles/{kind}.json'); shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=title, purpose=purpose, group=group, sheet=sh,
                revision_of=dict(batch=PREV, item=kind),
                addresses='Skipped in your last review, so it comes again unchanged.')


EVEN = ('His upper and lower arm are now the same length, with a soft bend at the elbow instead of a sharp corner near the hand, in '
        'every row and in his still.')
items = [
    unit('farmer', 'Torch Farmer: animation sheet rev1',
         'Idle: the torch held out at the dead, the sickle ready behind. Attack: rears back and hooks the sickle over the top and down with '
         'a step, thrusting the torch forward. Death: drops both and falls on his face; the torch gutters out on the ground.', 'Torch Farmer',
         'Your notes: "why is its upper arm so much longer than its lower arm", "the torch itself doesn\'t animate during the attack '
         'animation. It\'s like solid objects", and "when it falls with the face to the ground, it next becomes super long." ' + EVEN +
         ' The torch\'s flame now lives through the attack like in idle and walk, and streams back as he thrusts it. His legs keep their '
         'length when he lies on his face.'),
    unit('vguard', 'Village Guard: animation sheet rev1',
         'Idle and walk: at ease, the mace hanging, the buckler out. Attack: swings the mace up behind his head and over the top and down. '
         'Death: drops mace and buckler and falls on his face.', 'Village Guard',
         'Your note: "why does its pants suddenly become like this pillow or this thing that it falls on, instead of it remaining like '
         'anchored to his body?" His tunic\'s skirt now folds in against his legs as he goes down and lies flat with him, and his legs keep '
         'their length when he lies down.'),
    unit('scout', 'Archer Scout: animation sheet rev1',
         'Idle and walk: an arrow nocked, the string at rest. Attack: raises the bow and draws to the cheek, looses on the hit frame (the '
         'string snaps forward, the drawing hand flies back), takes a new arrow from the quiver at her hip and nocks it. Death: drops the '
         'bow and falls.', 'Archer Scout',
         'Your notes: "the string sometimes misses a pixel", "should be in front of the character, not behind", and "it\'s weird that the '
         'string is pulled back while it\'s walking around and not attacking." The string is drawn in front of her now as an unbroken '
         '1-pixel line in every frame. In idle and walk it is at rest, straight from tip to tip; she only draws it in the attack. Her still '
         'has the string in front too.'),
    proj('scout_arrow', 'Archer Scout: arrow', 'The arrow as its own sprite, flying left at the dead: a short ash shaft, ochre fletching, a steel '
         'head. Row 0 fly (loops), row 1 impact (splinters and bone chips, no white flash).', 'Archer Scout'),
    unit('pacolyte', 'Priest Acolyte: animation sheet rev1, with his blessing',
         'Idle and walk: the club raised, the sun on his breast glowing. Attack: hauls the club back by his ear and brings it down over the '
         'top. Death: drops the club and falls. Heal (an extra row): raises his free hand; light gathers to the palm and falls around him.',
         'Priest Acolyte',
         'Your note: "the lower arm is super duper short... you\'re doing the bend of the arm like way at the end, and then you also have to '
         'do a very sharp corner instead of just doing a very soft bend... where the elbow is supposed to be." ' + EVEN),
    unit('mire', 'Mother Mire (mid boss): animation sheet rev1',
         'Drawn 1.3 times a regular. Walk: she hobbles on her crooked staff. Attack: rocks back and heaves the staff forward; the pot slops '
         'its glowing green brew over the dead. Death: drops the staff and crumples.', 'Mother Mire',
         'Your note: "same issue with the weird lower arm and upper arm thing, length." Her arms are now the same length above and below '
         'the elbow, with a soft bend at the elbow, in every row and in her still.'),
    unit('lantern', 'The Lantern Priest (region boss): animation sheet rev1, with his blessing',
         'Drawn 1.45 times a regular. Idle and walk: the great lantern held up before him. Attack: swings the lantern back past his hip, '
         'then heaves it underhand, low, forward and up with his whole body leaning in; the ball of purifying flame flies from it on the '
         'hit frame and the lantern carries on over his head before he brings it back. Death: drops it, its light dying. Heal (an extra '
         'row): lifts the lantern high; its light bursts in a ring and falls around him.', 'The Lantern Priest',
         'Your note: "His attack animation is rather underwhelming. This would literally just be like booping the nose... it should... '
         'properly like full body swing that thing." The short push is gone: he now swings the lantern back, through a low underhand arc '
         'and up in front of him with his whole body behind it, with a trail of holy light along the swing and the follow-through carried '
         'over his head.'),
    proj('lantern_flame', 'The Lantern Priest: purifying flame', 'His projectile, flying left at the dead: a ball of holy light, bigger than the '
         "Holy Sister's, with a long streaming tail and sparkles. Row 0 fly (loops), row 1 impact (a flash, a ring, motes rising).", 'The Lantern Priest'),
]
batch = dict(schema=1, batch=NAME, title='Ashen Hamlet enemies: the six animations you sent back, revised',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note=f'Your review of {PREV} (in chat) applied. The Plague Hunter and the Shieldman, which you approved, are in the game. '
                  'These are the six you sent back with notes, and the two projectiles you skipped, unchanged. The Torch Farmer, the '
                  'Priest Acolyte and Mother Mire have even arms with a soft elbow in their stills too, and the Archer Scout\'s still has '
                  'the string in front. Only the sheets, no scene check.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
