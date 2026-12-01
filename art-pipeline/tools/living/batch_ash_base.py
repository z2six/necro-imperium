"""Builds the review batch of Ashen Hamlet's base designs: two options for each of the 6 human enemies and 2 bosses.
Only the designs: no scene or line-up image (the owner asked for none).
usage: batch_ash_base.py <batch name> <design dir> <out dir>"""
import sys, os, json, shutil
from PIL import Image

NAME, D, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)
U = dict(
    farmer=('Torch Farmer', 'swarming farmer of the burning hamlet; melee, carries fire (Ashen Hamlet regular)',
            dict(A='straw hat, torch thrust at the dead, sickle raised behind', B='charging with a hayfork, a burning sheaf of straw on its tines')),
    vguard=('Village Guard', "the reeve's stubborn militia, mace and buckler (Ashen Hamlet regular)",
            dict(A='russet gambeson and nasal helm, buckler punched forward, mace raised', B='older, barrel-chested, mail coif and leather cap, buckler out, mace hanging easy')),
    scout=('Archer Scout', 'swift archer: quick bows, quicker legs (Ashen Hamlet regular)',
           dict(A='crouched and loosing on the run, canted short bow, feathered cap, flying russet cape', B='scarf over her mouth against the smoke, nocking an arrow from the three held at the grip')),
    plague=('Plague Hunter', 'fire lance at short range; burns corpses before the necromancer can raise them (Ashen Hamlet regular)',
            dict(A='broad hat, goggled herb mask, keg of pitch on his back, a fire lance whose brass pot spits fire', B='hooded tarred coat, face wrapped, a pike with a cage of burning coals below its point')),
    pacolyte=('Priest Acolyte', 'warded churchman with club and catechism; heals the living (Ashen Hamlet regular)',
              dict(A='tonsured, white surplice over a brown habit, glowing catechism held up, club in hand', B='stout and hooded, raising an iron-banded club, catechism chained to his girdle')),
    shieldman=('Shieldman', 'armored; his kite shield turns arrows aside (Ashen Hamlet regular)',
               dict(A="tall russet kite shield with the reeve's sheaf, nasal helm, spear overhand", B='hauberk and bascinet, kite shield bristling with spent arrows, falchion raised')),
    mire=('Mother Mire, Queen of Carrion', 'mid boss: the bog witch who brews the plague that taints your corpses; drawn at 1.3x like Brann',
          dict(A='a bent crone under moss and rags, a pot of glowing green brew hanging from her crooked staff', B='standing tall in a cloak of crow feathers, a crown of reeds and bones, a crow on her fist, a ladle raised; no glow')),
    lantern=('The Lantern Priest, Keeper of the Flame', 'region boss: his lantern purifies, stand far from it; drawn at 1.45x like Aldren',
             dict(A='tall and gaunt in white and gold and a mitre, a great lantern hanging from his crook', B='hooded, holding the great lantern up before him so its light falls on the dead')),
)
items = []
for u, (name, purpose, opts) in U.items():
    for v in 'AB':
        f = f'{u}_{v}.png'; shutil.copy(f'{D}/{f}', f'{OUT}/{f}'); w, h = Image.open(f'{OUT}/{f}').size
        items.append(dict(id=f'{u}_{v}', file=f, type='pixel', title=f'{name}, option {v}: {opts[v]}', purpose=purpose, group=u,
                          game_size=dict(width=w, height=h, scale=2)))
batch = dict(schema=1, batch=NAME, title="Ashen Hamlet enemies: base designs, 2 options each",
             created=f'{NAME[0:4]}-{NAME[4:6]}-{NAME[6:8]}T{NAME[9:11]}:{NAME[11:13]}:00Z',
             note="Base designs for the Ashen Hamlet's six human enemies and two bosses, two options each, so you can star a favourite per "
                  "group. Same house style as Frostgrave and the same rules from your reviews. The hamlet's own colours: the reeve's russet "
                  "and ochre with a wheat sheaf, soot on everything, and ember fire. The bosses are the same kit drawn larger: Mother Mire "
                  "1.3x like Brann, the Lantern Priest 1.45x like Aldren. They face left, as in battle. The War Hound is a beast and isn't "
                  "in this batch. After you pick, I animate the favourites the way Frostgrave's were done.",
             questions=["Mother Mire's option A has a glowing green brew, the only glow on the living that isn't fire or holy gold. Keep it, or keep her brew murky as in option B?",
                        "Are russet and ochre with a wheat sheaf right for the hamlet's livery, against Frostgrave's frost blue and gold?"],
             items=items)
json.dump(batch, open(f'{OUT}/batch.json', 'w'), indent=1, ensure_ascii=False)
print(len(items), 'items')
