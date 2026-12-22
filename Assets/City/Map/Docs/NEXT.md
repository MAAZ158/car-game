# NEXT: Map M3e (data v4.20): build Kirigaoka (roads, park, temple grounds, 5 dealerships). Local work, aim for 60–90 minutes

Written by the owner's map Claude, 22 Dec 2026, after M3d (`d25a083`). Same rules as before:
- **no terrain import;**
- **no full rebuild;**
- **only the checks listed.**

Report the time taken. Plan view: `Assets/Previews/2026-12-22_map-v420-kirigaoka/kirigaoka_top.png`.

**Houses are not part of this step.** They come with the building stage.

## What it is
Kirigaoka is a hillside old town based on Yanaka (Tokyo): narrow twisting lanes for chases, with a park and temple grounds. All names are our own.

## Data v4.20 (changes from v4.19)
- **139 new ground roads `kg_000`–`kg_138`** (about 45,000 studs). `kg_000` is the "Kirigaoka Loop" round the district. Widths are 28, 36 or 48; classes are `alley` and `local`.
- **11 older roads changed**, mostly in height, because the hill was reshaped: `hakuren_rd kirigaoka_e kirigaoka_w kirigaoka_gate kurogane bamboo_lane hanamori_rd kn_1 th_1 h2_1 h2_2`.
- Both lists are in `Data/rebuild_v420.json`.
- **Terrain:** `Data/terrain_patch_v420.json`, about 380,000 cells. The hill is now at most about 11% steep. The file uses a new compact `rows` format, and `Tools/ApplyTerrainPatch.luau` already reads it.
- **Markers:**
  - new dealership plots **D32–D36** (existing ids unchanged);
  - homes R2 and R3 moved onto real streets;
  - 59 car spawns;
  - new `kirigaoka.park` and `kirigaoka.temples` polygons;
  - no `osm_stub` dead ends are left.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched.
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-22_M3e_before.rbxm`.
- Load the new `roads.json` and `markers.json` into `ServerStorage.MapV2Data` (Part and Markers values), and the patch into the Patch values. Do this with a script from the files; don't read the file contents into the chat.
- Never delete `ServerStorage.OldMap`. Don't publish.

## Steps
1. **Test one corner first.** Check that the patch loads and that ApplyTerrainPatch reports the worst check under 1.0. Then run it in full.
2. **Delete** the `OsmBarrier` and `OsmSign` parts left at the old Kirigaoka stubs.
3. **BuildRoads `ONLY`:** every id in `rebuild_v420.json` (both lists), with `GROUND_BOXES = { { 500, 4500, -2800, -400 } }`.
   - If 150 roads is too much for one run, do it in batches of about 40, with the older roads first.
   - No guard rails inside the district (the street zone already covers it).
4. **Tunnel `kurogane`** is now lower, and more of it is open cut near its Kirigaoka end. Check that it is clear to drive through, with no terrain inside it and no thin ground over the roof.
5. **BuildJunctions `ONLY { "U1" }`.** Then rebuild `Town_Kerbs` for the changed older roads, so no old kerb blocks the mouth of a new street.
6. **Park and temple grounds** (`markers.kirigaoka`): terrain material only, no parts except trees.
   - Park: Grass, with some simple trees (at most 150, anchored, CanCollide on the trunk only, at least 8 from any road edge).
   - Temple grounds: a different ground material (e.g. Cobblestone), no buildings yet.
7. **BuildMarkers**, then **BuildDealerships**, then **LevelPlots**, as in M3b. Then update the road data the mini map uses, the same way as before.
8. **Three old lips** still over 0.10: `sb_021`/`sb_002` at (954, 2448), `sb_002`/`sb_004` at (1955, 2034), and the 0.12 one at (2057, 2007). Fix them by hand.

## Checks (only these)
- Drive-surface raycasts every 16 studs along all `kg_` roads: report the worst step and any spot steeper than 20%. A 4-stud segment at the `kg_003`/`kirigaoka_e` join reads steep in the data; say what it looks like in the place.
- No terrain poking through any `kg_` road.
- D32–D36: the driveway reaches the road and no road crosses the pad.
- Part count (all folders) before and after.

## Playtest
Drive the Kirigaoka Loop once, two lanes crossing the district uphill, and into the district from `kirigaoka_w` and `kirigaoka_e`. Drive through the `kurogane` tunnel.

## Finish
- Screenshots (top view, two street level, one dealership) in `Assets/Previews/2026-12-22_map-M3e/`.
- File → Save. Add the entry to `Assets/PROGRESS_ASSETS.md`, then commit and push to `map-v2`.

**Report back with:** time taken, part count, the check results, and anything you changed differently from this file.
