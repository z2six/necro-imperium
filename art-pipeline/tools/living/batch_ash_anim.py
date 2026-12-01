"""Builds the review batch of the Ashen Hamlet's living, animated: the owner's eight picks from 20261201-2033 (one sheet
each: idle, walk, attack, death, and the blessing for the Acolyte and the Lantern Priest) and the two new projectiles.
Only the sheets: no scene check (the owner asked for none).
usage: batch_ash_anim.py <batch name> <out dir>"""
import sys, os, json, shutil

NAME, OUT = sys.argv[1], sys.argv[2]
R = 'out/living/ash1'; BASE = '20261201-2033-ashen-hamlet-enemies-base'
os.makedirs(OUT, exist_ok=True)


def sheet_of(js):
    j = json.load(open(js)); st = sorted(j['states'].items(), key=lambda kv: kv[1]['row'])
    return j, dict(frame_width=j['w'], frame_height=j['h'],
                   animations=[dict(name=k, row=v['row'], start=0, frames=v['frames'], fps=v['fps'], loop=bool(v.get('loop', False))) for k, v in st])


def unit(sprite, title, purpose, group):
    j, sh = sheet_of(f'{R}/{sprite}/{sprite}_anim.json'); shutil.copy(f'{R}/{sprite}/{sprite}_anim.png', f'{OUT}/{sprite}_anim.png')
    rows = ', '.join(a['name'] for a in sh['animations'])
    return dict(id=f'{sprite}_anim', file=f'{sprite}_anim.png', type='sheet', title=title, group=group, sheet=sh,
                purpose=f'{purpose} Rows: {rows}; the attack hits on frame {j["states"]["attack"]["hit"]}, the death holds its last frame. '
                        'Faces left, as the game draws the living.')


def proj(kind, title, purpose, group):
    j, sh = sheet_of(f'{R}/projectiles/{kind}.json'); shutil.copy(f'{R}/projectiles/{kind}.png', f'{OUT}/{kind}.png')
    return dict(id=kind, file=f'{kind}.png', type='sheet', title=title, purpose=purpose, group=group, sheet=sh)


items = [
    unit('farmer', 'Torch Farmer (your pick A): animation sheet',
         'Idle: the torch held out at the dead, its flame alive, the sickle ready behind. Walk: the flame streams back. Attack: rears back and hooks the '
         'sickle over the top and down with a step, the torch thrust forward. Death: drops both; the torch gutters out on the ground.', 'Torch Farmer'),
    unit('vguard', 'Village Guard (your pick B): animation sheet',
         'Idle and walk: at ease, the mace hanging, the buckler out. Attack: swings the mace up behind his head and brings it over the top and down. '
         'Death: drops mace and buckler and falls on his face.', 'Village Guard'),
    unit('scout', 'Archer Scout (your pick A): animation sheet',
         'Idle and walk: crouched at full draw. Attack: looses on the hit frame (the string snaps forward, the drawing hand flies back), reaches to the '
         'quiver at her hip, draws a new arrow, nocks it and draws again. Her bowstring is now an unbroken 1-pixel line (your rule from the Greywall '
         'review), in her still too. Death: drops the bow and falls.', 'Archer Scout'),
    proj('scout_arrow', 'Archer Scout: arrow', 'The arrow as its own sprite, flying left at the dead: a short ash shaft, ochre fletching, a steel '
         'head. Row 0 fly (loops), row 1 impact (splinters and bone chips, no white flash).', 'Archer Scout'),
    unit('plague', 'Plague Hunter (your pick B): animation sheet',
         'Idle and walk: the pike held up, its cage of coals burning, the flame always rising straight up. Attack: lowers the pike and drives the '
         'burning coals into the dead with a step; the fire bursts and sparks fly. Death: drops the pike, whose coals die down.', 'Plague Hunter'),
    unit('pacolyte', 'Priest Acolyte (your pick B): animation sheet, with his blessing',
         'Idle and walk: the club raised, the sun on his breast glowing. Attack: hauls the club back by his ear and brings it down over the top. '
         'Death: drops the club and falls. Heal (an extra row, he heals the living): raises his free hand; light gathers to the palm and falls around him.',
         'Priest Acolyte'),
    unit('shieldman', 'Shieldman (your pick A): animation sheet',
         'Idle and walk: behind the tall kite shield, the spear overhand above its rim. Attack: draws the spear back and drives it forward over the '
         'shield with a step, shoving the shield forward. Death: drops spear and shield.', 'Shieldman'),
    unit('mire', 'Mother Mire (mid boss, your pick A): animation sheet',
         'Drawn 1.3 times a regular. Walk: she hobbles on her crooked staff as a walking stick, planting it and passing it. Attack: rocks back and '
         'heaves the staff forward; the pot slops its glowing green brew over the dead in a fan of drops that land and sizzle. Death: drops the '
         'staff and crumples.', 'Mother Mire'),
    unit('lantern', 'The Lantern Priest (region boss, your pick B): animation sheet, with his blessing',
         'Drawn 1.45 times a regular. Idle and walk: the great lantern held up before him, swaying. Attack: raises it, its light gathers, and he '
         'thrusts it at the dead: a ball of purifying flame flies from it on the hit frame. Death: drops it, its light dying. Heal (an extra row): '
         'lifts the lantern high; its light bursts in a ring and falls around him.', 'The Lantern Priest'),
    proj('lantern_flame', 'The Lantern Priest: purifying flame', 'His projectile, flying left at the dead: a ball of holy light, bigger than the '
         "Holy Sister's, with a long streaming tail and sparkles. Row 0 fly (loops), row 1 impact (a flash, a ring, motes rising).", 'The Lantern Priest'),
]
batch = dict(schema=1, batch=NAME, title='Ashen Hamlet enemies: your eight picks, animated',
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note=f'Your picks from {BASE}, animated on the same rig and by the same rules as Frostgrave: a full swing with a short '
                  'anticipation and a smear, the follow-through held a beat, fire and holy light the only things that glow (and Mother Mire\'s '
                  'brew, which you kept), no white puffs or flashes, no stray pixels. Only the sheets and the two new projectiles, no scene check.',
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
