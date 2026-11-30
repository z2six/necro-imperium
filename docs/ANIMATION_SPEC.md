# Sprite animation spec (Main Dev, 2026-11-30)

## What the game does today
Source: game/src/render/scene.ts `sprAt`. atlas.json entries are `{x,y,w,h,anim,legs,foot,cx,enemy,frames:10}`.

### Frame layout and timing
One row of 10 frames, each w x h.

| Frames | State | Timing |
|---|---|---|
| 0-1 | idle | Alternates at 1.6 fps; floaters at 2 fps. |
| 2-5 | walk | 8 fps; quadrupeds at 10 fps, floaters at 5 fps. |
| 6 | windup | Shows for the last 0.16 s before the hit. |
| 7 | strike | **Release frame.** Shows for the first 40% of the 0.25 s attack timer. |
| 8 | follow-through | Shows from 40% to 75% of the attack timer. |
| 9 | recover | Shows for the rest of the attack timer. |

### Attacks
The damage or projectile fires at the instant of the hit, and the 0.25 s attack timer starts then.

Projectiles start at these offsets from the foot:
- units: +8, -20
- enemies: -8, -22

### Death
There are no death frames. Instead:
- the whole sprite rotates 1.45 rad over 0.35 s;
- it starts to fade at 0.4 s;
- it is removed at 0.9 s.

A dimmed corpse then lies rotated 90 degrees.

### Spawn
There are no spawn frames:
- Units climb out of the ground over 0.9 s: frame 0 is revealed from the bottom up, with a wobble.
- Spirits fade in over 0.6 s instead.

### Necromancer
- He never walks.
- Idle uses frames 0-1.
- A cast holds frame 7 for 0.35 s.
- A soul bolt leaves from foot +14, -52 (the staff tip) every 1.3 s while enemies are in range.

### Anchors and scaling
- `cx` is the foot x inside the frame, and `foot` is the foot row.
- A sprite is drawn at (x - cx, y - foot).
- Sprites are depth-scaled 0.9-1.08 about the foot.
- Cast shadows (moon plus nearby fires) use the same frames as silhouettes, so clean alpha matters.

### Facing
- Undead face right and the living face left.
- Store each frame already facing its final direction: the game never flips sprites.

### Emissive
A second atlas, `atlas_e`, has the same layout. It is added as light and bloomed.

## Wanted format for new sprites
Deliver a sheet, a matching emissive sheet and a JSON file. Put one row per state in the sheet:

```
{ "w":72, "h":86, "cx":..., "foot":...,
  "states": { "idle": {"row":0,"frames":6,"fps":6,"loop":true},
              "cast": {"row":1,"frames":6,"fps":12,"loop":false,"hit":3,"emit":[dx,dy]}, ... } }
```

- `hit` is the frame on which damage or the projectile fires.
- `emit` is the projectile origin, measured from the foot.

When these files land, the loader will read per-state rows. The old 10-frame entries stay as a fallback, so the sprites can switch over one at a time.

### New necromancer
The sprite is about 72x86. He stands at x 104, foot 454, beside the crypt door.

| State | Frames | Notes |
|---|---|---|
| idle | 4-6 | Loops at about 6 fps (cloak and staff glow). |
| cast | about 6 | 12 fps. Mark the hit frame and the staff-tip `emit` offset. |
| hurt | 2 | Plays when the crypt takes a hit. |
| death | 6-8 | Holds the last frame. Plays when the crypt falls. |
| spawn | 8-10 | His own entrance, rising out of the portal. Plays at battle start and after succession. |
| walk | none | Not needed. |

### All other NPCs

| State | Frames | Notes |
|---|---|---|
| idle | 2-4 | |
| walk | 4-6 | |
| attack | 4-6 | Include `hit`. |
| death | 5-6 | Hold the last frame; the game fades it. |
| spawn | 6-8 | The undead rise out of the grave over about 0.9 s. The living can skip spawn because they walk in from the gate. |
