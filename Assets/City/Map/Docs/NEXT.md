# NEXT: Hanamori II: sakura hillside with a hairpin road, all in one go. About 60 minutes

Written by the owner's map Claude, 30 Dec 2026. The owner said yes to the plan: `Assets/Previews/2026-12-30_hanamori-2-build-plan/`. No stop in between, one report at the end.

The Hanamori streets are excellent, thank you. All your corrections stay and are in this builder too (mounds fade at the edge, grey ground, `ForestLight` with three soft beams). What you found artificial (flat sheets, violet at night, even lawns, square lanterns, weak contact shadows and bounce) comes in the sakura polish right after this one, nothing for you to do now.

## The owner's ten points come first (`Docs/REALISM.md`)
**The report answers each one with yes or no, a number or a picture.**

| # | Point | Here | How you check it |
|---|---|---|---|
| 1 | Instancing | Only models that are in the kits | No new MeshId |
| 2 | PBR materials | Trees, rocks, reeds; slate walls and steps | Close-up at a basin |
| 3 | Weathering | Mossy rocks, stony wet bed, trodden trails, uneven steps | Same picture |
| 4 | Ambient occlusion | Baked in crowns and rocks, contact shadows | Trunk on the slope |
| 5 | Water refraction | Eight basins with a real bed, 2 to 3 deep | Bed seen through the water at level 21 |
| 6 | Caustics | `LakeLife` finds the shallow water by itself | Moving light in a basin by day |
| 7 | Subsurface scattering | `LakeLife`, petal glow | Towards the sun from the lookout |
| 8 | Wind | `LakeLife`: trees, reeds | Crowns near the camera |
| 9 | Volumetric light | `ForestLight`; a little spray at the falls | Shafts between the bends |
| 10 | Global illumination | `ForestLight` bounce, warm lantern strings | Lookout at night |

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the iPad test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved; `TestSave` is off. Backup: `<date>_Hanamori2_before.rbxm` (`City`). Never delete `Hanamori2_Terrain_before`, `Hanamori2_Removed`.

## 1. Upload (same account as the other map uploads)
Branch `props` (fetch first): **one picture**, `Assets/Props/Lake_Light/Export/Waterfall.png`. Its id into `WATERFALL` at the top of `Tools/BuildHanamori2.luau`.

## 2. Build
1. `Data/hanamori_2.json` (about 140,000 characters) as text into `ServerStorage.MapV2Data` as the StringValue **`Hanamori2`**.
2. `Tools/BuildHanamori2.luau` -> `City.Hanamori2`.

**New: a road.** `hanazaka`, 2,240 long, 44 wide, five hairpins, at most 8 % steep, from `h2_1` at (3995, -2198) down and back to it at (3990, -1401). One surface of triangles that meet exactly; at both mouths it takes the height and slope of `h2_1`'s edge. Its rails are invisible walls with the tag `MapV2Road`, so the clean look finds them. Invisible strips named `local` in `City.Roads` (tag `Hanamori2Map`) only feed the mini map. The rails of `h2_1` are cut at the two mouths; originals in `Hanamori2_Removed`.

My dry run: 185 rows, 82,000 columns shaped, basins at 168.4 / 163.6 / 145.1 / 140.2 / 124.0 / 119.8 / 107.7 / 104.2, lookout at 176.3, 197 steps, 1,752 of 1,756 trees, 110 pairs, 178 rocks, 120 bushes, 61 lanterns, nothing missing. Ground: at most 16 higher (outer side of the first bend) and 8 lower, nothing changed under other roads.

**Look at the report first.** A basin "DRY", a lookout more than 2 off, many trees "left out", or an assert about `h2_1`: don't delete anything, tell me.

## Checks (only these)
1. **The road, Kaze down and up again** at 40 in the bends and 60 on the straights: jolt below 1.0; both mouths below 1.5, from both directions. No ground or grass through the surface, no gap between triangles, no hole beside the edge.
2. **Bends:** by keyboard, two bends as fast as they go. The car can't leave the road, and doesn't get stuck at a wall or at the posts of the stairs.
3. **Banks:** outer side of the bends at (4390, -2110) and (4368, -1770): the bank ends before the highway, no trees or ground on it.
4. **Lookout** at (4170, -2139): in and out at 25, jolt below 1.5; the car can't fall off; the view goes down over the blossom, nothing stands in it (if trees do, tell me which).
5. **Stairs:** walk from the lookout down to the last lane, across every lane. No step too high, no gap at the road; a car can't get through the openings.
6. **Stream:** all eight basins hold their water, no wall of water at a rim, the falls run **down** and look like water from the front and the side. `Beam`s lie flat or the wrong way: turn the attachments, tell me. Water that ends in the air: move the end to the surface.
7. **Trees:** feet in the ground on the slope, none lower than 14 over a lane, white above and pink below when seen from the highway.
8. **Dealership D19** (4235, -1306): entrance free. **Mini map** shows the new road.
9. **Look, day and night:** lookout, one bend, stream close up, stairs, glade at (4185, -870), whole slope from the air. Honest words.
10. **Frame rate, Studio in front,** level 21 and 3: lowest bend at (4200, -1400) by day, lookout by day and night, highway at (4445, -1700). Below 50 at level 3: first spray and falls, then the inner limit of the trees 460 -> 380, then `SwapAt`.
11. If you correct something, correct it in the script and tell me what.

## Finish
The owner's friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; the hairpins down and up, the lookout at night, the stairs and the stream on foot. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_hanamori-2/`. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report with the table of the ten points.
