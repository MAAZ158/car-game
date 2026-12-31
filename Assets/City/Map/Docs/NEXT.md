# NEXT: Mountain forests, part 3: the east, the last one. With corrections to the middle. About 110 minutes

Written by the owner's map Claude, 1 Jan 2027. The middle is lovely, thank you; your five corrections are kept in `BuildMountain`. Pictures: `Assets/Previews/2026-12-31_mountain-east-plan/`. No stop in between, one report at the end.

## The owner's ten points come first (`Docs/REALISM.md`)
**The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | No new tree model, all from the kits | New MeshIds in the city: 0 |
| 2 | PBR materials | Bark, rock, snow, rubble stone | Close-up of a pool's rim |
| 3 | Weathering | Mossy bases under tall stairs, moss on the front of the cabin roofs, snow above the car park with bare rock where it is steep | The middle's lake stair by day, the summit |
| 4 | Ambient occlusion | Contact shadows under the first rows | Foot of a cedar |
| 5 | Water refraction | Hot pools with a surface of glass | Down into a pool |
| 6 | Caustics | None here: the pools are parts, not terrain water | Say no |
| 7 | Subsurface scattering | As in the middle | Needles towards a low sun |
| 8 | Wind | As in the middle; steam and smoke drift | One picture of the steam |
| 9 | Volumetric light | Shafts, mist, steam over the pools | Pools towards a low sun |
| 10 | Global illumination | Lit pools, hut, fire, shrine at the top | Pools and summit at night |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** The place must be saved from last time; `TestSave` off while building. Backup: `<date>_MountainE_before.rbxm` (`City` and `MountainKit`). Never delete any `Mountain*_Terrain_before` or `Mountain*_Removed`.

## 1. Lighter far trees
Upload `Assets/Props/Forest_Far/Export/Forest_Far_C.png` from branch `props` (fetch first), same account as before. Its conifers are about 1.5 times as bright as in B. The id into `FAR_PICTURE` in `PolishMountain.luau` and `ImportMountainKit.luau`. Run `PolishMountain`: kit and west get it. Measure trees against cards as last time (72/92/55 and 45/61/44).

## 2. The middle once more
1. New texts in `MapV2Data`: `mountain_m1.json`, `_m2`, `_m3` over `MountainM1` to `3`.
2. `BuildMountain.luau` with `PART = "M"`. **Before the east: once the east stands, a rerun of the middle would bring back old ground at the border.**

What is new: the lane at the hairpin (-1418, -3244) climbs more evenly, paddock 14 deeper, finer edge at the rest stop against the slivers, moss on the cabin roofs, and tall stairs are now slabs on a mossy base of rubble with hand rails (it looked like a grey wall). The trees are the same as built, less five at the paddock.
Dry run: 88 corners on old roads (2 without), at most 0.34 off, 3,554 of 3,588 trees.

## 3. The east
1. Texts: `mountain_e1.json` to **`_e4.json`** as `MountainE1` to **`MountainE4`** (four this time; 72,000 to 169,000 characters).
2. `PART = "E"`.

**What it makes:** about 15,400 studs of lanes, 28 wide:
- **Plateau web** north of the Skyline: six mouths (four on the Skyline, two on the way to the summit).
- **Web between K2 and K1:** five mouths (three on K2, one on K1, one on Kagero Pass). It reaches a little into the middle's box; trees of the middle on the new lanes go to `MountainE_Removed`.
- **Slope lane** from K1's hairpin to the hill climb: two mouths.

**Places:** camp with hut, fire and three tents (2104, -4472); hot spring (3164, -3300), hut and bays above, a stair down to three pools with steam (3166, -3224); summit of Mount Hakuren (3440, -4430), 916 high, with red gate, small shrine and telescopes; from the summit car park (3420, -3946) a stair of about 180 steps goes up through the snow.

My dry run, twice the same: 3,192 triangles, 52 corners on old roads (7 without, all in bends, where my test's roads are only straight pieces), at most 0.34 off, 32 rails opened, 124,000 columns moved (24 up, 22 down), 2,239 pieces of fence, 305 of stone wall, 212 steps, 139 lanterns, 4,125 of 4,154 trees (1,488 in the first rows), nothing in the way, nothing missing. Not in my test: the clearing of the middle's trees, how the snow looks, the steam.

**Look at both reports first.** More than 10 corners without a road, more than 2 off the plan, something "in the way on the lanes", anything "missing", or fewer than 3,900 trees in the east: don't delete anything old, tell me.

## Checks (only these)
**Middle:** hairpin (-1418, -3244) at 40, jolt below 1.5? Turn round in the paddock in one loop? Rest stop without slivers? Lake stair by day, picture. The two mouths and the lane next to each of these places.

**East:**
1. **Drive at 40:** every lane once. Jolt below 1.5, no gap, no ground through the surface (a hint of it at (1622, -4096)). Steepest: 13 %, less in tight bends.
2. **All 13 mouths at 30,** in and out. No old rail left in the way.
3. **Walls:** the car can't leave a lane, above all at the hot spring's yard (steep drop to the south) and on the slope lane. Can you turn round at the camp and at the hot spring?
4. **On foot:** down to the pools, into each pool and out again; the whole way to the summit and back, no step too high, no step under rock or snow. The bollards at the car park keep cars out.
5. **Trees:** none lower than 14 over a road, none on one, no roots in the air, none on the white part of the mountain.
6. **Places, day and night:** camp, hot spring, summit, car park terrace. Honest words. If something floats or stands in the ground, correct it in the script.
7. **From far away:** Mount Hakuren from the city and from the Skyline: does the snow look natural, or like a cap with a hard edge? The seam between middle and east at x 1560: bare strip, step in the ground?
8. **Mini map** shows the lanes.
9. **What costs the frame time?** Not the cards, as you found. Same spot in the plateau web (2300, -4270), level 3, Studio in front, one after the other, each time switched off only in the playtest and back on: (a) all tree models `Near`, (b) `Far`, (c) fences and rails (`Sides`), (d) `LeafDrift`, `Litter`, `ContactShadow`, (e) all `PostLight`, (f) `LightShafts` and `ForestPetals`, (g) `Lighting.GlobalShadows`. One table. Change nothing yet, unless one thing alone gives more than 5 frames: then tell me.
10. **Frame rate** level 21 and 3: camp, hot spring, summit looking south over the map, and the west's plateau (-1900, -4300) once more.
11. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; plateau web, camp, hot spring, the whole stair to the summit, looking down from the top, then once across all three parts on the Skyline; day and night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_mountain-east/`. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.
