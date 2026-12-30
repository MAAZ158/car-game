# WAITING: drift track between Kita and Nishi. About 30 minutes

**Do not start this before the lake island (`NEXT.md`) is built, checked and saved.** Then the map Claude makes this the new `NEXT.md`.

Written by the owner's map Claude, 30 Dec 2026. Only the track, no fun park. Covers points **1 instancing, 3 weathering, 9 volumetric light** of `Docs/REALISM.md`. Plan: `Assets/Previews/2026-12-30_drift-track-build/`.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before the phone test. **Never at the same time as a car task, and don't serve `map-v2` with Rojo.** Ask whether the place was saved after the lake; `TestSave` is off. Backup: `<date>_Drift_before.rbxm` (`City`). Never delete `Drift_Terrain_before`, `Drift_Removed`.

## 1. Uploads (same account as the other map uploads)
Branch `props` (fetch first). Ids into `Tools/ImportDriftKit.luau`.
- **2 pictures:** `Track_Marks/Export`: `Track_Skids_Bend`, `Track_Skids_Straight`.
- **1 model:** `Maple_Tree/Export/Maple_Tree_V1_LOD.fbx` (its pictures are up already).

## 2. Build
1. `Tools/ImportDriftKit.luau`.
2. `Data/drift_track.json` (about 26,000 characters) as text into `ServerStorage.MapV2Data` as the StringValue **`DriftTrack`**.
3. `Tools/BuildDriftTrack.luau` -> `City.DriftTrack`. The whole lap lies on one tilted plane, made of 548 triangles that meet exactly, so there is no step. My dry run: plane 0.60 over the plan, 105 tyre walls, 411 kerbs, 59 skid mark plates, 11 masts, 396 trees, 65 bushes; missing, not reached, stands on the track: nothing. The old turning pad at the end of `drift_access` and its rails go to `Drift_Removed`; the rail of `drift_lane` is opened 40 wide at x -1788.
4. `Tools/LightShafts.client.luau` as a Script with RunContext Client into `ReplicatedStorage.MapV2Client`.

**Look at the report first.** Something under "stands on the track", or a plane more than 1 from the plan: don't delete anything, tell me.

## Checks (only these)
1. **Surface:** no grass or earth through the tar, no gap or shimmer between the triangles, no hole beside the kerbs.
2. **Skid marks** run along the track, in bends bent the way of the bend. Across: `TURN = 90`. Bent the wrong way: tell me.
3. **Kaze, a lap each way** at 60: jolt below 1.0 on the tar and below 1.5 over the kerbs. In at `drift_access`, out by the second way to `drift_lane`, and back in: jolt below 2.
4. **Drifting:** three bends by keyboard if you can. Tyre walls stop the car and it doesn't climb them; it doesn't get stuck between wall and gravel.
5. **Gantry:** readable from both sides, 18 clear above the track; start lights beside it face the cars that come to the line.
6. **Night:** floodlights light the bends; the shafts of light are faint, not a white cone. Too strong: 0.86 -> 0.93 in the builder.
7. **Trees:** one natural wood in the east and south, nothing on roads or at Dealership D05 (-1384, 1021).
8. **Frame rate, Studio in front,** level 21 and 3: on the start line, day and night, and in the west bend at (-2050, 650). Below 50 at level 3: first trees (1100 -> 800), then tyre walls (800 -> 500).
9. If you correct something, correct it in the script and tell me what.

## Finish
The owner or his friend saves. Then the **iPad test**: `TestSave = true` in the open place only, check `DataService.TestSave` in a playtest, publish only CarGame_MapV2, close old servers; two laps, one at night. Afterwards `TestSave` off, save, don't publish. If somebody sees his own money or cars: stop.
Pictures in `Assets/Previews/<date>_drift-track/`: from above, start line by day and night, west bend, kerb and skid marks close up, second way. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.
