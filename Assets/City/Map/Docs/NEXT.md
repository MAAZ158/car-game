# NEXT: Map M4c: move two paths off the court walls. About 10–15 minutes

Written by the owner's map Claude, 23 Dec 2026, after M4b (`e59b9fa`). M4b was very good: the two wall problems were real and mine, and your two script changes stay. **No imports, no terrain, no full rebuild, only the checks listed.**

## What changed (data v5.5)
Only `terraces` and `courts` in `Data/kirigaoka_buildings.json`. All walls, beds, trees and buildings stay where they are. Pictures: `fix_M011_path.jpg` and `fix_M001_corner.jpg` in `Assets/Previews/2026-12-23_map-temple-courts/`.
- **`M011`:** the pagoda's terrace is 4 studs shorter at the front, and the path runs between its steps and the wall. No path touches a wall; at least 9.5 studs from the path's middle line to the nearest one. The court gets more lamps.
- **`M001`:** the ring's south-east corner is cut off along the wall.
- **Path edges** stop 4 studs before the street, so none runs onto it at (2880, −2357).

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Backup first: `G:\roblox games\car-game-backups\2026-12-23_M4c_before.rbxm`.

## Steps
1. Load the data into `ServerStorage.MapV2Data` as `KiriBuildings1..n`.
2. Run `BuildKiriBuildings` as it is. Expected: 72 finished buildings, 0 placeholders, 3 terraces, 2 temple courts.
3. Check that every SurfaceAppearance has its texture pack.

## Checks (only these)
- No wall or lamp on a path in `M001` and `M011`; no path edge on a street.
- The pagoda stands fully on its shorter terrace; its steps reach the ground.
- Drive at 45 on the path's middle line: `M011` west to east and back, `M001` once round. Nothing may be hit.

## Finish
Two screenshots in `Assets/Previews/2026-12-23_map-M4c/` (same views as 08 and 09). File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report the time, the three checks and the drives.

## For later, not now
- **Owner's phone test** of the test street and both courts. It decides whether the rest of the district is built this way. If it lags: first swap the court trees for their `_LOD` versions.
- The rest of the district, with `M022` and `M050`; the parking set (`PARKING_LOTS.md`); a day/night switch for the windows; `Kiri_Lantern_Temple` on one temple.
