# NEXT: Sakura S2, step 3: island, shore path, lawn, boats, pagoda of Lake Sakuya. About 45 minutes

**First finish step 2:** place saved, phone test done, `TestSave` off again, saved, not published. Was the phone test bad, stop and tell the owner.

Step 2 is excellent and all your corrections stay: voxel channels, tree feet, bridge deck, circles. `BuildLakeShore.luau` now also writes the ground only by channels. The crown sheets and the thin white streaks are a fault of my tree models; new crowns come in the polish step after this one, nothing for you to do.

Written by the owner's map Claude, 30 Dec 2026. Covers points **6 caustics, 7 subsurface scattering, 8 wind** of `Docs/REALISM.md`; the boat also 2, 3, 4. Plan: `Assets/Previews/2026-12-29_lake-plan/` (`Lake_map`, `Lake_island`); boat and light picture: `Assets/Previews/2026-12-30_lake-shore-models/`.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the phone test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved after step 2; `TestSave` is off. Backup: `<date>_S2c_before.rbxm` (`City`). Never delete `Lake_Terrain_before`, `LakeForest_Terrain_before`, `LakeForest_Removed`, `LakeShore_Terrain_before`, `LakeShore_Removed`.

## 1. Uploads (same account as the other map uploads)
Branch `props` (fetch first). Ids into `Tools/ImportLakeKit.luau`.
- **4 pictures:** `Rowing_Boat/Export`: `Rowing_Boat`, `Rowing_Boat_Normal`, `Rowing_Boat_Rough`; `Lake_Light/Export/Caustics.png`.
- **1 model:** `Rowing_Boat/Export/Rowing_Boat.fbx`.

Everything else is in the kits already (tea house, red bridge, lantern, benches, carts, pagoda).

## 2. Build
1. `Tools/ImportLakeKit.luau`.
2. `Data/lake_shore.json` (about 8,700 characters) as text into `ServerStorage.MapV2Data` as the StringValue **`LakeShore`**.
3. `Tools/BuildLakeShore.luau` -> `City.LakeShore`. My dry run: 70 steps, 12 gates, 9 benches, 43 lanterns, 26 blankets, 5 boats (4 afloat), 4 openings, nothing missing, no "NOT open", no "aground". Rails, chains and trees that move away lie in `LakeShore_Removed`; a rerun puts them back first. After a rerun of `BuildLakeForest` run this one again.
4. `Tools/LakeLife.client.luau` as a Script with RunContext Client into `ReplicatedStorage.MapV2Client`.
5. `TagFarHide.luau` leaves this folder alone too; no run needed.

## 3. Light on the lake bed: try it first
Roblox may hide see-through things that are seen through water. In a playtest stand at (-2700, -1935) by day, level 21, and look at the shallow water beside the jetty:
- A moving net of light on the ground: good, keep `CausticsOn = "Bed"`.
- Nothing: set the script's attribute `CausticsOn` to `"Water"` (it then lies just above the surface). Tell me which one it is, with a picture.
- The net breaks at the edges of its 8 x 8 tiles: set `SignU` or `SignV` to -1.
- It looks like paint, or flickers at level 3: `Caustics = false`, and tell me.

## Checks (only these)
1. **Car park:** drive in from the lake road at (-2672, -1687) at 25 and out again: jolt below 1.5, no step, no rail left in the way. A car can't get past the stone posts onto the lawn, nor through the three openings for people at (-3453, -2105), (-3511, -2121), (-2302, -2760).
2. **Walk:** car park, lawn, shore path to the jetty, red bridge, tea house; west along the path over the little brook bridge to its end; the steps with the red gates from the lake road down; the way up to the pagoda. Nowhere stuck, nothing floating or sunk in. The path ends at a bench near (-2150, -1957) on purpose, before your rock bank.
3. **Look, day and night:** from the lawn over the lake to the island; the gates from below; the pagoda from the lake road (its ground was levelled: no hard edge?). Do the paths look like trodden earth or like paint?
4. **Trees** near the pagoda, tea house and car park: feet still in the ground, none cut by a building.
5. **Boats:** four afloat, no water inside, front and back the right way round, one lies on the shore.
6. **Wind:** crowns near the camera move a little, about a third of a stud at the top; the branches don't come off the trunk; reeds and boats too. Too much or too little: the last number in `entry(...)` in `LakeLife`. Also look at the Hanamori highway: the same trees move there.
7. **Glow:** under the trees by day, look towards the sun and away from it. Pink spots on the road or on cars: halve `Brightness`.
8. **Frame rate, Studio in front,** level 21 and 3, by day: on the lawn looking north, on the jetty, on the lake road; on the lawn also by night. Each once with `Wind`, `Glow` and `Caustics` on, and once with all three off (attributes of the script), so that we know their price. Below 50 at level 3: first `TILES`, then `TREES`, then `LIGHTS`.
9. If you correct something, correct it in the script and tell me what.

## Finish
The owner or his friend saves. Then the **phone test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; park at the lake, walk to the tea house, stand under the trees: smooth? do trees and water move? Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_lake-shore/`: lawn and island by day and night, bridge and tea house close up, gates, pagoda, jetty with boats, light on the bed, car park from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.
