# NEXT: Map M3f (data v4.21): Kirigaoka cleanup (flat junctions, smooth east entry, fewer parts). Local work, aim for 30–45 minutes

Written by the owner's map Claude, 22 Dec 2026, after M3e (`dcebeaf`). Same rules as before:
- **no terrain import;**
- **no full rebuild;**
- **only the checks listed.**

Report the time taken. The street layout does not change.

## Data v4.21 (changes from v4.20)
- **The 35 links** you skipped are gone from the data, and **the 6 fold-backs** are cut there. 104 `kg_` roads remain.
- **Kirigaoka heights solved again in one pass:** street landings are level at junctions (201 of 204 in the data), `kg_054` is 13% at most, and the `kirigaoka_e` entry is smooth. Heights moved by 11 studs at most, mostly by 1–2.
- Only one older road changed: `kirigaoka_e`.
- Lists are in `Data/rebuild_v421.json` (`changed`, `kg`, `removed`).
- **Terrain:** `Data/terrain_patch_v421.json`, about 74,000 cells (same `rows` format).
- **BuildRoads.luau (changed by me, not yet run):**
  - a flat round junction pad is now one cylinder part instead of 48 wedges;
  - `INSIDE` and `KEEP` (M3e) are emptied.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched.
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-22_M3f_before.rbxm`.
- Load `roads.json`, `markers.json` and the patch into `ServerStorage.MapV2Data` with a script, as before.

## Steps
1. **ApplyTerrainPatch** with `terrain_patch_v421.json`.
2. **BuildRoads `ONLY`:** `kirigaoka_e` and every id in `kg`. Same `GROUND_BOXES` as M3e.
   - Check one flat cylinder pad first (position, top flush with the road, mini map still fine). If it looks wrong, fix the orientation or size.
3. **LipRamps:** none should be left on the rebuilt roads. Add new ones only where a lip is over 0.3.
4. Rebuild `Town_Kerbs` for `kirigaoka_e`, then **BuildMarkers**, **BuildDealerships**, **LevelPlots**, **BuildKirigaokaPark** and the mini map data.
5. **East entry** (`kirigaoka_e` into the loop, x 3650–3760, z −2375): no dark gaps in the road, and no lumps of terrain standing above either road edge.

## Parts (important: the owner plays on phones)
M3e went from 120,328 to 159,032 parts.
- Report the total after this step, and **the 8 most common part names in `City`, with counts**.
- The aim is under 145,000. Don't start other reductions yourself: report where the parts are, and I'll plan the next step.

## Checks (only these)
- Drive-surface raycasts every 16 studs on `kg_` roads and `kirigaoka_e`: holes, lips over 0.3, anything steeper than 20%.
- No terrain through any rebuilt road.
- D32–D36 driveways still reach their roads.

## Playtest
Drive in from `kirigaoka_e`, once round the Kirigaoka Loop, and up `kg_014`.

## Finish
- Screenshots (top view, east entry, one junction close up) in `Assets/Previews/2026-12-22_map-M3f/`.
- File → Save. Add the entry to `Assets/PROGRESS_ASSETS.md`, then commit and push to `map-v2`.

**Report back with:** time taken, the part counts, the check results, and anything you changed differently from this file.
