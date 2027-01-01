# DONE on 1 Jan 2027, kept for reference: Performance first: no lag between the houses, trees complete at high speed, one pit closed. About 110 minutes

Written by the owner's map Claude, 1 Jan 2027. **Changed at 13:40 (Riyadh): the farmland is built already, very good work, all your corrections stay. It is part of this task now: drive E and section 3b.** If you began with the version before: only these two are new.

**First of all: has the place been saved since the farmland was built?** Your log says no. Ask the owner's friend to save before anything else.

**The owner drove on his laptop and saw two things:** the map lags a bit between the houses, and at high speed the trees aren't drawn properly (pale cards between real trees). He expects it to be worse on weak phones. In the same evening a car fell into a pit beside the road and could not get out.

## What I found in our own scripts (read, not measured: step 1 measures it)
| Cause | What it does | Cure |
|---|---|---|
| `TreeSwap` went through all trees of the map in turn, 260 per frame | One round takes about a second; at 300 studs/s the car is 300 studs further on | Only squares near the limit, every frame (`MapCells`) |
| The 11,000 mountain trees are whole models that are sent while you drive. Before they arrive the card stands close to you, or card and tree at once | Pale, half see-through trees; stutter when many arrive | The device makes the near trees itself (`MountainTrees`), at most 3 per frame |
| `LakeLife`, `ForestLight`, `ForestPetals` collected and sorted every tree of the map, `LakeLife` every 0.8 s | Probably a small jerk, everywhere, also between houses | They look only at nearby squares |
| `FarHide` checked 900 parts per frame, all the time | Steady cost | Same cure |
| Lamps, signs, rails and boxes of Kirigaoka, Nishi, Shinbaya and others were drawn to the horizon, with shadows | Many draw calls in the streets | `TagSmall`: small things go at 400 to 1,500 studs, the smallest without a shadow |
| Nothing reacted to a weak device | | `DetailCare`: below 42 fps distances shrink in steps to half |

My simulation with the real tree lists (11,461 trees): no tree doubled, every tree exactly where the card's tree stood, at most 174 trees standing at once, at most 5 new ones in a frame, and at a steady 300 studs/s at most 1 tree nearer than 200 still a card (at 450 studs/s up to 27). Roblox itself can behave differently.

## The owner's ten points (`Docs/REALISM.md`): nothing may get worse. **The report answers each one.**
| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | Main thing: 11,000 trees from 18 models, made on the device | Instance count before and after |
| 2 | PBR materials | Unchanged | Close-up of a cedar before and after: same bark and needles |
| 3 | Weathering | Unchanged | Same picture |
| 4 | Ambient occlusion | Dark patch at the foot of the first-row trees is made on the device | Foot of a tree at the road |
| 5, 6 | Water refraction, caustics | Lake untouched, its script was changed | Lake shore: net of light and reeds as before? |
| 7 | Subsurface scattering | Petal glow is in `LakeLife` | Under a cherry tree towards the sun |
| 8 | Wind | Must also move the new mountain trees | Stand under a cedar for 5 s |
| 9 | Volumetric light | Shafts must still find trees | Mountain and sakura road by day |
| 10 | Global illumination | Bounce light likewise | Same places |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** `TestSave` off while building. Backup: `<date>_Performance_before.rbxm` (`City`, `ReplicatedStorage.MapV2Client`). Nothing is deleted: the tree models move to `ServerStorage`.

## 1. Measure BEFORE (the same four drives again afterwards, or the work proves nothing)
In a playtest, Studio in front, **level 3 and level 21**, each drive 40 s, second run counts (the first loads). Move the car or the camera by script on a fixed route, so that both times are equal. Write down: mean fps, **slowest 1 % of frames in ms, number of frames over 33 ms**, memory, draw calls, triangles.
- **A** Kirigaoka, between the houses: up `kg_005`/`kg_006` and through the narrow streets at 80
- **B** Mountain road K1 at night at 300 studs/s
- **C** Nishi or Shinbaya streets at 80
- **D** Bamboo Lane into Kirigaoka at 200
- **E** Farmland: standing on the hill where you measured 41, then through the corn of the big north field at 100

MicroProfiler in A: which of our scripts, and what from the engine, stands in the slowest frames? Then hide in turn in A: small things, houses, mountains, bamboo, shadows (`GlobalShadows`). What does each cost?

## 2. Scripts
Into `ReplicatedStorage.MapV2Client`: **ModuleScript** `MapCells` (from `MapCells.luau`) first. Then as Script, RunContext Client: replace `TreeSwap`, `FarHide`, `LakeLife`, `ForestLight`, `ForestPetals`; new `MountainTrees`, `DetailCare`. Keep attribute values that were changed on the old scripts in the place.

## 3. Edit mode, in this order
1. `SlimMountains.luau`. Report per part: trees moved, instances fewer, "without a card" and "without a trunk" (both should be about 0). `UNDO = true` puts everything back. **From now on: before any rerun of `BuildMountain` first UNDO, afterwards run it again.**
2. `TagSmall.luau`. Say its whole line. It may not have caught anything that belongs to the skyline or hangs on something that stays; `UNDO = true` takes it back.
3. `FixEdgePits.luau`: the pit from the owner's picture, where a bamboo lane comes out on Kirigaoka's west street, at about **(1372, -2345)**, beside the lane mouth. It also checks the rest of that road edge, with the mouth of Bamboo Lane near z -2242 and the one near z -1915. Say its whole line. **If it finds nothing at z -2370 to -2320, go there, look, and correct the script:** I know the place only from his mini map. Open drops without a rail: only tell me.

## 3b. Farmland
1. `CornField` new (your 150 studs per frame are in it). You found that it takes 22 to 27 % of the time, most of it moving pieces. Now the wind leaves corn beyond 105 studs and behind the camera still, fades out before, and only the nearest blocks move every frame; `Detail` counts here, too. In my simulation 450 pieces are moved per frame instead of 1,096. Does the wind still look whole, without an edge where it stops? If not: `CALM_AT` 105 -> 125.
2. **Tracks t18 and t21** end in factory halls of Tekko, at (-3457, 2504) and (-2729, 2482): close each about 12 studs before the wall with a piece of the wooden fence and two bales, so that it looks like the end of a farm track. Drive **t6** once more (the pole was moved), and **t4** out of the barn: if a car can't get out, push its first point to the middle of the gate.
3. **Lips of 1.3 to 2.7** along the west highway at (-4433, 2298 to 2444): fill the ground there as you did elsewhere.
4. **One try for the mountains:** you found that the fully matt picture makes leaves *glow* towards a low sun. The mountains' trees got that same picture (`Matt`). In a playtest give one cedar and one card the old roughness picture back (attribute `OldRough` on their `SurfaceAppearance`; it has to go on a new one) and look at both side by side towards the evening sun. Picture and one sentence, nothing else changed.

## 4. Checks (only these)
1. **Drives A to E again**, same table, before and after side by side. Honest also where it did not help.
2. **B slowly and fast, day and night:** pale cards near the road? A tree and a card in one place? Holes? A visible jump at 95 or 240 studs? If trees still come late: `NEW` 3 -> 5. If cards are too dark or too bright at night: attribute `Night` of `MountainTrees`.
3. **Trunks are still solid:** drive into three trees of the first row and one further back.
4. **Jump** from Tekko Yard into the mountains (teleport): how long until all is right?
5. **Streets:** do small things vanish visibly while you drive A and C? Then raise the steps in `TagSmall`. Lamp heads without a pole or signs without a wall?
6. **The pit:** drive over the filled place at 20 and 60 in both directions, and park on it. No lip over 0.5.
7. **`DetailCare`:** set its `Lock` to 0.5: does the map still look good? Then `Lock` 0. Does it stay at 1 on your PC?
8. **A weak phone:** device emulator, level 1, `Lock` 0.5, drives A, B and E: how do they look? The emulator shows the picture, not a phone's speed, so say that.
9. The table of ten points, with pictures.

**Still under 50 fps in A at level 3?** Then don't go on guessing: give me the costs from step 1, and try once `StreamingTargetRadius` 1024 instead of 2048 in an unsaved playtest (say what goes missing in the distance). Don't change it for good; that is the owner's choice.

## Finish
The owner's friend saves. Then **iPad test, and if anybody has one, a cheap or old Android phone too**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers. Drive A, B and through the cornfields for five minutes, **once with two devices in the corn** (this is the farmland's iPad test, too): lag, late trees, heat, a crash? Afterwards `TestSave` off, save, don't publish.
Pictures in `Assets/Previews/<date>_performance/` (A and B before and after from the same place). Log with both tables, one line in `MAP_WORKFLOW.md`, commit, push.
