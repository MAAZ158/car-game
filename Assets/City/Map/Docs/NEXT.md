# NEXT: Mountain trees at high speed, quick fix. About 30 minutes

Written by the owner's map Claude, 1 Jan 2027, 20:20 (Riyadh). **The owner drove after the last fix: in the mountain forest the trees still appear far too late at high speed.** His idea: first load everything, then let the player in. Your part 2 stays as it is (1024, `KeepSkyline`, `FarRoads`).

**Why, although your measurement was clean (0 late in 442):** it asked whether a tree stands within 200. But the *full* tree only came at 95 studs, that is 0.3 s before the car at 300. And `DetailCare` halves that on a slow device: full at 47, light at 120. His laptop probably runs there. Besides, each tree was copied while driving (0.3 ms, more on a laptop).

## What is new (four scripts, all in `Tools/`, for `ReplicatedStorage.MapV2Client`)
| Script | Change |
|---|---|
| `MountainTrees.client.luau` | All trees are made **before** the drive (672 light, 142 full) and only moved. Full ones from 130, light ones from 300 studs, **plus up to 60 ahead in the direction of travel**. `DetailCare` can take at most a fifth away. It now does the cards completely |
| `FarHide.client.luau` | Leaves the forest cards alone (otherwise card and tree at once). So your fix for the jump is no longer needed |
| `LakeLife.client.luau` | The wind lets go of a tree that is used again elsewhere |
| `LoadFirst.client.luau` **new** | Dark screen after joining until models, pictures, tree store and the ground are there, 25 s at most. Behind it every tree is drawn once. Attributes `On`, `Most`; `Took` says how long it was |

My simulation with your `trees_placed.json`: at 150, 300 and 450 studs/s, and at 300 with only 25 fps: **no card nearer than 230, no full tree missing within 75, none doubled, no hole.** Roblox itself can differ.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; not at the same time as a car task; no Rojo with `map-v2`. Backup `<date>_TreesFast_before.rbxm` (`MapV2Client`).

## Steps
1. Replace the three scripts, add `LoadFirst` (Script, RunContext Client). **Delete the old values of `Near` and `Far` on `MountainTrees` in the place (95, 240), or they win over the new ones.**
2. Playtest: errors in the output? `Took`? Does the player stand on the ground when the screen goes? Is the mouse or the menu blocked afterwards?
3. **Drive K1 at 300 and at the fastest car's top speed, day and night, levels 21 and 3, and once with `DetailCare` `Lock` 0.5.** Every 0.1 s: cards nearer than 230; first-row trees nearer than 75 that are not full; doubled; holes. **And look at it:** a series of pictures every 0.25 s from the driver's view. Does a tree visibly change in front of the car? If so at which distance: then `Near` 130 -> 170 or `Ahead` 60 -> 100 (the store has to grow with it: `STORE`).
4. fps in B before and after, three times alternating. Triangles too: more full trees stand now. If it costs more than 10 %: `Near` back to 110.
5. Wind under a cedar, shafts on the mountain road, trunks solid, jump from Tekko Yard into the mountains, respawn: each once.

**The owner's ten points:** only 1 (instancing: trees are used again), 4 (dark foot of the trees), 8 (wind) and 9 (shafts) can change; say for these four whether they are as before, for the others "unchanged".

## Finish
The owner's friend saves **and publishes CarGame_MapV2, then closes all old servers** (otherwise the owner drives in the old version). `TestSave` as the owner has decided. Then the owner drives on the **laptop** and the iPad. Ask him at which speed and where, if he still sees it.
Log, three pictures, one line in `MAP_WORKFLOW.md`, commit, push. Bamboo Lane comes next: I make large pieces of forest from your tree list.
