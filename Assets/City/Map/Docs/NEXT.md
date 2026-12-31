# NEXT: Mountain forests, part 1: the west, all in one go. About 80 minutes

Written by the owner's map Claude, 31 Dec 2026. The owner loves the bamboo lanes and wants the same web of narrow lanes in the mountains. Pictures: `Assets/Previews/2026-12-31_mountain-west-plan/` (lanes and trees of the west, the far trees, all three parts). Middle and east follow with the same script. No stop in between, one report at the end.

The bamboo forest is superb, thank you. All five corrections are in `BuildMountain.luau`, too (the one for Kirigaoka's edge isn't needed here).

## The owner's ten points come first (`Docs/REALISM.md`)
**The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | 18 tree models for 3,719 trees | New MeshIds: at most 42 |
| 2 | PBR materials | Bark, needles, stone walls, boulders | Close-up of a cedar trunk and a wall |
| 3 | Weathering | Fallen mossy trunks, needles on lanes and ground, moss, mud, bare rock where it is steep | Lane by day |
| 4 | Ambient occlusion | Contact shadows under the first rows | Foot of a cedar |
| 5 | Water refraction | Ryusei Falls' pool and brook stay as they are | Pool from the new platform |
| 6 | Caustics | `LakeLife` finds the pool by itself | Moving light on the pool by day |
| 7 | Subsurface scattering | Needles and leaves let light through (alpha crowns, green light under them) | Look up towards the sun |
| 8 | Wind | `LakeLife` moves needles now, too | Crowns near the camera after 4 s |
| 9 | Volumetric light | `ForestLight` shafts between the trunks, mist beside the lanes | Lane towards the sun |
| 10 | Global illumination | Green bounce light by day; camp fire and lanterns at night | Camp, day and night |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved after the bamboo test; `TestSave` off while building. Backup: `<date>_MountainW_before.rbxm` (`City`). Never delete `MountainW_Terrain_before`, `MountainW_Removed`.

## 1. Upload (same account as the other map uploads): 16 models, 1 picture
Branch `props` (fetch first), ids into the top of `Tools/ImportMountainKit.luau`:
- `Assets/Props/Cedar_Tree/Export`: `Cedar_Tree_V1`, `Cedar_Tree_V1_LOD`, `Cedar_Tree_V2` (its LOD is up already)
- `Assets/Props/Mountain_Pine/Export`: `V1`, `V1_LOD`, `V2`, `V2_LOD` (new, no pictures needed)
- `Assets/Props/Zelkova_Tree/Export`: `Zelkova_Tree_V1` (its LOD is up already)
- `Assets/Props/Maple_Tree/Export`: `Maple_Tree_V1`, `Maple_Tree_V1_LOD`
- `Assets/Props/Forest_Far/Export`: six `Far_...fbx` and the picture `Forest_Far.png`

## 2. Build
1. `ImportMountainKit.luau` -> `ServerStorage.MountainKit` (18 models). Look at one cedar, one pine and their cards side by side: same size, same foot.
2. As text into `ServerStorage.MapV2Data`: `Data/mountain_w1.json` as StringValue **`MountainW1`**, `mountain_w2.json` as **`MountainW2`**, `mountain_w3.json` as **`MountainW3`** (129,000 to 150,000 characters each).
3. New text for `FarHide`, `TreeSwap`, `LakeLife`, `ForestLight` in `ReplicatedStorage.MapV2Client`. **Before the trees**, else trees and cards stand in each other.
4. **First with `PLANTS = false`** at the top of `BuildMountain.luau` (`PART = "W"`): roads, ground, places. Drive checks 1 to 3. Then `PLANTS = true` and run again.

**What it makes:** two webs, about 8,800 long, 28 wide. **Valley** north of Shrine Road (two mouths, a middle and an upper lane, a hairpin). **Plateau** north of the Skyline (five mouths). Lookout beside the Skyline (-2150, -3916), shrine with a long stair of red gates from Shrine Road (-3362, -3537), camp with fire (-2100, -4268), platform at Ryusei Falls (-4262, -3506). The ground moves only beside the lanes and terraces; everywhere else only grass turns into forest floor, and rock where it is steep. Brook, pool and lake aren't touched.

**Trees in three steps:** full detail to 95 (first rows only), light model to 240, then a card of 6 triangles up to 3,200. The cards lie in one **persistent** model `FarTrees`, so that the slopes look full from the Skyline and from the city.

My dry run: 1,798 triangles of road, 42 corners on old roads (0 without), at most 0.15 off the plan, 24 rails opened, 105,000 columns moved (20 up, 23 down), 333,000 with a new floor, about 1,220 pieces of fence, 330 of stone wall, 100 steps, 83 lanterns, 330 rocks, 59 fallen trunks, 634 bushes, 3,716 of 3,719 trees (1,080 in the first rows), nothing in the way, nothing missing.

**Look at the report first.** More than 5 corners without a road, more than 2 off the plan, something "in the way on the lanes", or fewer than 3,500 trees: don't delete anything old, tell me.

## Checks (only these)
1. **Drive without trees, Kaze at 40:** every lane of both webs once. Jolt below 1.5, no gap or step, no ground through the surface. Steepest places (about 16 %, up to 28 % on the inside of bends): (-2770, -3308) and (-1855, -4510): up from standing still, down at 40.
2. **All 7 mouths and the lookout at 30,** in and out: jolt below 1.5, no old rail left in the way. No opening in a rail except there and at the three stairs.
3. **Walls:** the car can't leave a lane anywhere, **above all on the outside of the hairpin and at the lookout's south edge**; can turn round in the camp.
4. **Trees:** nothing lower than 14 over a lane or an old road, none on a road, none through the bridge `kumo_bridge`. Feet in the ground on steep slopes, no roots in the air.
5. **From light model to card and back:** drive 300 along Shrine Road and look at one slope. Does a tree vanish for a moment, stand there twice, or change its colour? A picture of both. If the cards are clearly lighter or darker than the trees, tell me by how much (or set `Color` of their `SurfaceAppearance` in the kit).
6. **From far away:** the slopes from the Skyline lookout, from Shrine Road and from the west highway. Full forest, or bare patches?
7. **On foot:** stair of gates from Shrine Road to the shrine, the short way from shrine to lane, the stair to the falls.
8. **Places, day and night:** shrine, falls, camp (fire, tents, stall), lookout. View from the lookout free? Honest words.
9. **Race on Kagero Pass and the drive on the Skyline:** nothing new stands on them. Mini map shows the lanes. **The brook above the falls still flows.**
10. **Frame rate, Studio in front,** level 21 and 3: plateau lane (-1900, -4300), valley lane (-3000, -3440), lookout to the south, Shrine Road at (-3000, -3230). My count: at most 0.32 million triangles of trees. Below 50 at level 3: first `CARDS_TO` 3200 -> 2000, then `CARD_AT` 240 -> 180 (in the script; it goes to trees and cards alike).
11. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; Shrine Road, valley lanes, Skyline with lookout, plateau lanes, camp, once by day and once by night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_mountain-west/`. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.
