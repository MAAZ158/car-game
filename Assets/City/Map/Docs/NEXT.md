# NEXT: Sakura S2, step 2: forest, roads, rocks and reeds of Lake Sakuya. About 45 minutes, half of it uploads

Written by the owner's map Claude, 30 Dec 2026. Step 1 is excellent: the rock bank, the river mouth and the bed all stay as you made them. You were right about the south-east: my data took the wrong ground there. So trees now stand on the ground that is really there, and none on a rock face. Covers points **1 instancing, 2 PBR, 3 weathering, 4 ambient occlusion** of `Docs/REALISM.md`. Plan: `Assets/Previews/2026-12-29_lake-plan/` (island, lawn, boats and shore path are step 3).

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the phone test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** First ask whether the place was saved after step 1, and check that `TestSave` is off. Backup: `2026-12-30_S2b_before.rbxm` (`City`). Never delete `Lake_Terrain_before`, `LakeForest_Terrain_before`, `LakeForest_Removed`.

## 1. Uploads (same account as the other map uploads)
Branch `props` (fetch first), `Assets/Props/<Name>/Export/`. Ids into `Tools/ImportForestKit.luau`.
- **3 pictures:** `Shore_Rocks`: `Shore_Rock`, `Shore_Rock_Normal`, `Shore_Rock_Rough` (as `Rock_Body...`).
- **12 models:** `Sakura_Fractal_V1`, `_V2`, `_V3`, each also `_LOD`; `Shore_Rocks_V1` to `_V3`; `Shore_Reeds_V1`, `_V2`; `Water_Lilies`.
- Not needed: bark and blossom pictures (up already, same files) and the palette pictures of reeds and lilies (plain colours in the script).

## 2. Build
1. `Tools/ImportForestKit.luau`: nothing may be left under "without id". Look at one of each: upright, foot at 0, leaves cut out, rocks with moss above and a dark foot below.
2. `Data/lake_forest.json` (159,374 characters) as text into `ServerStorage.MapV2Data` as the StringValue **`LakeForest`**.
3. `Tools/BuildLakeForest.luau` -> `City.LakeForest`. In my dry run: 2,824 of 2,827 trees, 379 near/far pairs, about 21,000 columns with petals, 146 rocks, 76 reeds, 59 lilies, 307 bushes, 97 lanterns, nothing missing; rails and road pieces will differ. It is built from your corrected `BuildForest.luau`.
4. `TagFarHide.luau` now leaves this forest alone too; no run needed. No new client script.

## Checks (only these)
1. **Look, day and night:** the lake road from (-2934, -1690) towards (-3078, -1737); the lake from the south shore; from above. Does it read as one natural wood? Report honestly what looks artificial, with a picture.
2. **Trees at the water** (`Sakura_Fractal_V2`) lean **out over the lake**. If they lean inland, add 180 to their turn in the script (kind 7) and tell me.
3. **Lanes:** nothing lower than 14; how many trees turned or stepped back. More than 60 stepped back: tell me before you go on.
4. **Circles** at (-2375, -1187) with the stone lantern and (-3998, -3072) with the pine: two rounds each at 40, jolt below 1; no black pad, no ditch at the edge.
5. **Roads:** `lake_loop`, `lake_loop_2`, `lake_link`, `torii_lane`, `hz_w1` to `hz_w3`, `hz_s1`, `hanazono_rd` have chains and the warm colour; no grey rail between chains at the mouths; where the clean look ends (other roads, edge of the region) it ends tidily. Dealership D01 at (-3172, -1269) is free and visible from the road.
6. **Shore:** rocks sit in the ground, reeds stand in the shallows, lilies float. Sand and mud now have ragged edges.
7. **Drive with Kaze** at 60: the lake road once round, `lake_link`, `hz_w3`: jolt below 2.
8. **Frame rate, Studio in front,** level 21 and 3, by day: (-3400, -1800), on the lake road, and from the south shore looking north; on the lake road also by night. Below 50 at level 3: first the inner limit (520 -> 420), then the first rows (900 -> 700), then `SwapAt`.
9. If you correct something, correct it in the script and tell me what.

## Finish
The owner or his friend saves. Then the **phone test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; drive once round the lake and look over the water: smooth, water clear or solid, trees popping up? Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/2026-12-30_lake-forest/`: lake road by day and night, south shore, trees over the water close up, rocks and reeds close up, both circles, from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.
