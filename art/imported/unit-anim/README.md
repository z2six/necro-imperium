# Undead unit animations

Every skeleton, flesh, spirit and caster design is animated: idle, walk, attack (with its hit frame), death and spawn (and for the casters a heal row), in the format of
`necro-alpha/docs/ANIMATION_SPEC.md` (one row per state, a glow map, a JSON with `cx`/`foot`, `hit` and `hold`).

| Folder | Units |
|---|---|
| `legionnaire/` | Legionnaire (skeleton warrior A): the approved pilot that set the timing and feel |
| `thrall/` | Scrapper, Shrouded, Gravedigger |
| `warrior/` | Fallen knight, Reaver (with the Legionnaire in the family previews) |
| `archer/` | Longbowman, Crossbowman, Spine bow, and `projectiles/` (soul arrow, bone bolt, burning bone shard) |
| `spearman/` | Pikeman, Halberdier, Bone lancer |
| `boneguard/` | Shield wall, Coffin bearer, Ossuary guard |
| `rotting/` | Shambler, Hanged man, Fallen soldier (flesh: slow, fall on their face) |
| `hulk/` | Butcher, Abomination, Tombstone brute (flesh: heavy, stomping) |
| `ghoul/` | Grave hound, Crawler, Leashed hunter (flesh, four-legged: fast, gallop) |
| `bileghoul/` | Bloated, Spitter, Bile bearer (flesh, four-legged: trot, bile on every strike, burst on death) |
| `wisp/` | Soul flame, Skull lantern, Lost soul (spirits: floating, ranged), and `projectiles/` (soul flame, burning skull, soul spark) |
| `wraith/` | Reaper, Banshee, Lantern bearer (spirits: floating, melee with a wide strike) |
| `acolyte/` | Novice, Censer bearer, Masked cultist (casters: robed, ranged, with an extra heal row), and `projectiles/` (soul flame, soul smoke, blood) |
| `gravepriest/` | High priest, Bone bishop, Bell keeper (casters: robed, ranged, heal row), and `projectiles/` (soul orb, burning page, bell toll) |
| `source/` | the animator, the per-unit settings (`anim_units_cfg.py`; corpses and hulks in `anim_flesh_cfg.py`; the four-legged rig `anim_quad.py` and its `anim_quad_cfg.py`; the floating rig `anim_spirit.py` and its `anim_spirit_cfg.py`; the casters' rig `anim_caster.py` and its `anim_caster_cfg.py`), the exporter and the design files they draw from |

Each family folder has a README, a folder per unit (sheet, glow map, JSON, labelled preview, per-state GIFs),
`<family>_all.gif` (every unit in every state) and `<family>_frostgrave.gif` (the three rise, march, fight and fall
in Frostgrave, with the necromancer at the crypt door).

All of it is drawn in code from the same design functions as the still sprites; no outside image tools or services.
