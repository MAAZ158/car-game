# NEXT: Mountain forests, part 2: the middle, all in one go. About 80 minutes

Written by the owner's map Claude, 31 Dec 2026. The west is superb, thank you; all your corrections are kept. Pictures: `Assets/Previews/2026-12-31_mountain-middle-plan/`. No stop in between, one report at the end.

**Start only when the car test (driving-16) is finished and the place is saved.**

## The owner's ten points come first (`Docs/REALISM.md`)
**The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | No new tree model: the 18 of the west again | New MeshIds: only those of house, tower, carts, boat |
| 2 | PBR materials | Bark, stone, log walls | Close-up of a cabin wall |
| 3 | Weathering | Mossy roofs, needles, fallen trunks, bare rock on the lake's wall | Cabins by day |
| 4 | Ambient occlusion | Contact shadows under the first rows | Foot of a cedar |
| 5 | Water refraction | The lake stays as it is | From the jetty down into the water |
| 6 | Caustics | `LakeLife` by itself | Bed beside the jetty; say honestly if it is too deep |
| 7 | Subsurface scattering | As in the west, now without white leaves (step 1) | Needles towards a low sun, level 21 |
| 8 | Wind | Mountain crowns move almost three times as far (`LakeLife`); boats rock | Two pictures of a near crown 2 s apart |
| 9 | Volumetric light | Shafts between the trunks, mist, chimney smoke | Lane towards the sun |
| 10 | Global illumination | Lit cabin windows, stronger camp fire, tower lamp | Cabins and the west's camp at night |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** `TestSave` off while building. Backup: `<date>_MountainM_before.rbxm` (`City` and `MountainKit`). Never delete `MountainM_Terrain_before`, `MountainM_Removed`, or those of the west.

## 1. Corrections to the west (`Tools/PolishMountain.luau`)
1. Upload two pictures from branch `props` (fetch first), same account as the other map uploads: `Assets/Props/Forest_Far/Export/Forest_Far_B.png` and `Matt.png`. Ids into the top of `PolishMountain.luau`; the first one also as `FAR_PICTURE` in `ImportMountainKit.luau`.
2. Run it. It gives kit and west the lighter far picture, matt leaves, slightly darker broadleaf crowns, a stronger camp fire, and moves two trees away that hide the shrine (to `MountainW_Removed`, not deleted).
3. **Look before you go on:** trees and cards side by side (numbers as last time: 57/86/64 against 37/59/56), and leaves towards a low sun at level 21. Is it worse with `Matt.png`? Set `MATT_ON = {}` and run again, the old pictures come back.
4. New text for `LakeLife` in `ReplicatedStorage.MapV2Client`. `FarHide`, `TreeSwap` and `ForestLight` stay as they are.

## 2. Build
1. As text into `ServerStorage.MapV2Data`: `Data/mountain_m1.json` as StringValue **`MountainM1`**, `mountain_m2.json` as **`MountainM2`**, `mountain_m3.json` as **`MountainM3`** (141,000 to 175,000 characters).
2. **First with `PLANTS = false`** in `BuildMountain.luau` (`PART = "M"` is set): roads, ground, places. Checks 1 to 3. Then `PLANTS = true` and run again.

**What it makes:** about 12,500 studs of lanes, 28 wide:
- **Lake web** below the mountain lake: five mouths (four on Kagero Pass, one on K4).
- **Pass web** above the bamboo forest: five mouths (four on Kagero Pass, one on Market St).
- **Short cuts** between the Skyline and K2: three mouths.
- **Way into the ridge circuit's bowl:** two mouths on the circuit's inner side.

**Places:** two log cabins (-776, -3420); from there a stone stair of 80 up the lake's wall to a small square with jetty and two boats (-915, -3503); fire tower over the Skyline with a stair from the road (542, -4180); paddock in the bowl (54, -3536); rest stop with tea house on the top of the pass (228, -3120). The bare patch you saw near (-1700, -3450) was the border between both parts (x -1500 to -1350): it has trees now. About 100 more stand on the meadow south of Shrine Road's end.

My dry run: 2,603 triangles of road, 70 corners on old roads (2 without: (-1447, -3216) and (-1192, -3105)), at most 0.34 off the plan, 40 rails opened, 103,000 columns moved (26 up, 19 down), 1,769 pieces of fence, 277 of stone wall, 120 steps, 118 lanterns, 3,565 of 3,597 trees (1,177 in the first rows; the data has 3,593 now, I moved a few afterwards), nothing in the way. Twice the same result. My test has no water, so **the jetty is untested**. The trees of the west on the new lanes were not in it either; they go to `MountainM_Removed`.

**Look at the report first.** More than 5 corners without a road, more than 2 off the plan, something "in the way on the lanes", anything "missing", or fewer than 3,400 trees: don't delete anything old, tell me.

## Checks (only these)
1. **Drive without trees at 40:** every lane once. Jolt below 1.5, no gap, no ground through the surface (I saw a hint of it at (-1425, -3199)). Steepest (14 to 15 %): (-1434, -3228), (-829, -3020), (-117, -3470): up from standing, down at 40.
2. **All 15 mouths and the rest stop at 30,** in and out. No old rail left in the way.
3. **Walls:** the car can't leave a lane; the edge of the paddock towards the bowl and the high bank under its eastern lane above all. Can you turn round at the cabins and in the paddock?
4. **Ridge circuit race and Kagero Pass race:** the walls open only at the mouths, nothing new stands on them, checkpoints work.
5. **Trees:** none lower than 14 over a road, none on one, no roots in the air. None left of the west on the new lanes near (-1430, -3230).
6. **On foot:** the long stair at the cabins (smooth all the way, no step under the rock at its upper end?), jetty and boats at the right height over the water, stair and climb to the top of the fire tower.
7. **Places, day and night:** cabins (roof closed, porch free, smoke), jetty, tower, paddock, rest stop. Honest words. If a house floats or stands in the ground, correct it in the script.
8. **From far away:** the slopes from the Kumo Bridge, from the fire tower and from the bamboo forest. Bare patches?
9. **Bamboo forest's north edge** (z -2690): no pines in the bamboo, no step in the ground. Mini map shows the lanes.
10. **Frame rate, Studio in front, level 21 and 3:** cabins, pass web (300, -2900), Skyline (500, -3960) to the south, and once more the west's plateau (-1900, -4300). Both parts together have about 7,100 cards. Below 45 at level 3: first `CARDS_TO` 3200 -> 2400, then `CARD_AT` 240 -> 180, in both parts.
11. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; pass web, lake web with cabins and jetty, fire tower, paddock, rest stop, the west's shrine and camp, once by day and once by night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_mountain-middle/`. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.
