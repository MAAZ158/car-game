# NEXT: Bamboo forest: a web of narrow lanes, all in one go. About 75 minutes

Written by the owner's map Claude, 31 Dec 2026. The owner said yes to the plan: `Assets/Previews/2026-12-31_bamboo-plan/` (plan, how a lane could look, lanes on the shaped ground). His wish: the small streets of the cities, but in a bamboo forest. No stop in between, one report at the end.

The sakura polish is very good, thank you. All your corrections stay. Its iPad test can be done first or together with this one.

## The owner's ten points come first (`Docs/REALISM.md`)
**The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | 8 bamboo models for 3,164 clumps, everything else from the kits | New MeshIds: at most 24 |
| 2 | PBR materials | Bamboo stalks and leaves, stone walls, boulders | Close-up of stalks and wall |
| 3 | Weathering | Old leaves on lanes and ground, mossy walls and rocks, dry yellow clumps, mud in hollows | Lane by day |
| 4 | Ambient occlusion | Baked in the bamboo, contact shadows under the first rows | Foot of a clump |
| 5 | Water refraction | Tea-house pond, about 1.5 deep, pale bed | Bed seen through the water |
| 6 | Caustics | `LakeLife` finds the pond by itself | Moving light on the pond by day |
| 7 | Subsurface scattering | Leaves let the light through: green light under them | Look up towards the sun |
| 8 | Wind | `LakeLife` moves bamboo now, twice as far as cherry trees | Leaves near the camera after 4 s |
| 9 | Volumetric light | `ForestLight` shafts between the clumps, thin mist | Lane towards the sun |
| 10 | Global illumination | Green bounce light by day (`ForestLight`), lanterns at night | Same lane, day and night |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved after the polish; `TestSave` off while building. Backup: `<date>_Bamboo_before.rbxm` (`City`). Never delete `Bamboo_Terrain_before`, `Bamboo_Removed`.

## 1. Upload (same account as the other map uploads): 8 models, 9 pictures
Branch `props` (fetch first), `Assets/Props/Bamboo/Export`, ids into the top of `Tools/ImportBambooKit.luau`:
- `Bamboo_V3`, `V4`, `V5`, `V6`, each also `_LOD` (V1 and V2 aren't needed)
- `Bamboo_Leaves`, `_Leaves_Dry`, `_Leaves_Normal`, `_Leaves_Rough`, `Bamboo_Stalk`, `_Stalk_Dry`, `_Stalk_Normal`, `_Stalk_Rough`, `Bamboo_Litter`

## 2. Build
1. `ImportBambooKit.luau` -> `ServerStorage.BambooKit` (9 models with the dry one).
2. As text into `ServerStorage.MapV2Data`: `Data/bamboo_1.json` as StringValue **`Bamboo1`**, `bamboo_2.json` as **`Bamboo2`**, `bamboo_3.json` as **`Bamboo3`** (117,000 to 179,000 characters each).
3. **First with `PLANTS = false`** at the top of `BuildBamboo.luau`: roads, ground, places. Drive checks 1 to 3. Then `PLANTS = true` and run again.
4. New text for `LakeLife` and `ForestLight` in `ReplicatedStorage.MapV2Client`.

**What it makes:** 19 lanes, 14,500 long, 28 wide (two of them 32), between `market_st`, `bamboo_lane`, `kn_1` and Kirigaoka's `kg_000`. One surface of 2,860 triangles, 20 mouths. Every corner on an old road takes that road's real height. Where a lane is cut into the slope it has a mossy stone wall, else a low bamboo fence; an invisible wall 9 high stands everywhere. The grey rails of `bamboo_lane` become the same fence, originals of cut rails in `Bamboo_Removed`. Shrine with red gates (-20, -2592), tea house with pond (-425, -2250), hidden car meet (545, -2208), night stalls (-430, -1722), old well (1005, -1848).

My dry run: 100 corners on old roads (3 without), at most 0.18 off the plan, 57 rails opened, 134 of Bamboo Lane now fence, 135,000 columns of ground, at most 23 up and 23 down, pond 1.5 deep, 2,165 pieces of fence, 501 of stone wall, 248 steps, 177 lanterns, 170 rocks, 3,161 of 3,164 clumps (1,399 pairs), nothing in the way, nothing missing.

**Look at the report first.** More than 10 corners without a road, more than 2 off the plan, a pond "DRY", something "in the way on the lanes", or many clumps where "something stands": don't delete anything old, tell me.

## Checks (only these)
1. **Drive without bamboo, Kaze at 40:** both long lanes in the south (z about -1930 and -1800) and in the north (-2350 and -2480), then the short ones between them. Jolt below 1.5, no gap or step between triangles, no ground through the surface. **Steepest places** (up to 19 %): (-194, -2243), (960, -2080), (-611, -2028), (-87, -2129), (369, -2079): up from standing still, down at 40.
2. **All 20 mouths at 30,** in and out: jolt below 1.5, no old rail left in the way, no hole beside the edge. Kirigaoka: (1374, -1915) and (1374, -2346); no lamp of Kirigaoka stands in the mouth.
3. **Walls:** the car can't leave a lane, doesn't get stuck at a fence, stone wall or bollard, can turn round in the car meet.
4. **Bamboo:** closes over the lanes, nothing lower than 14 over a lane, no clump on a road, none through the expressway's deck (x 590 to 790) or a pillar. Feet in the ground.
5. **On foot:** all eight stairs, from road to road. No step too high; through the gates up to the shrine.
6. **Places, day and night:** hall and tea house stand level and face south, stalls face the road, lanterns lit at night. Honest words.
7. **Dealership D03** (-295, -2048): entrance and ground unchanged. **Mini map** shows the lanes.
8. **Look:** one lane by day and by night, a sunken lane with stone walls, the car meet, the shrine, the whole slope from the air and from the expressway. Is it a wall of bamboo, or do you see through it?
9. **Frame rate, Studio in front,** level 21 and 3: lane at (40, -2345), car meet, Bamboo Lane at (300, -2190), from the expressway at (680, -2200). My count: at most 0.8 million triangles of bamboo. Below 50 at level 3: first `SwapAt` 170 -> 120, then `CastShadow` of `Leaves` in `Near` off, then the inner limit 380 -> 280.
10. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; from Kirigaoka through the lanes to `market_st` and back, car meet, shrine on foot, once by night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_bamboo/`. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.
