# NEXT: Map M5a: smooth pagoda path, then the middle of Kirigaoka. About 15 + 30 minutes

Written by the owner's map Claude, 23 Dec 2026, after M4c (`88a78df`). Your speed test (45 hits, 35 clean) was exactly what I needed. **No imports, no terrain, no full rebuild of roads, only the checks listed.**

**Part 1 can start now. Part 2 only after the owner's phone test. Ask your user: "Did the owner test the street and both temple courts on a phone, and did they run well?" If the answer isn't a clear yes, finish Part 1, push, and stop.**

## What changed (data v5.6, `BuildKiriBuildings.luau`)
- **`M011`:** the pagoda's terrace steps moved to its **west side** (`west` in `terraces`), so nothing stands in front of it. The path is now one gentle curve, tightest radius 51 studs, at least 13 studs from its middle line to a wall. The cherry bed on the west is smaller. Picture: `Assets/Previews/2026-12-23_map-M5-plan/pagoda_path.jpg`.
- Two lamps at sharp bends are gone, and no path edge lies within 17 studs of (2880, −2357).
- **Areas:** `AREAS` in the script builds whole parts of the district by position: `A` middle, `B` west, `C` east. The test street and the six middles are always built.
- **Lamps, lantern strings and vending machines** for all larger streets. None stands in front of a door, on a shortcut or on another street.
- **`SKIP`:** player homes aren't designed yet, so their 10 lots stay empty.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Backup before each part: `G:\roblox games\car-game-backups\2026-12-23_M5a_part1_before.rbxm`, `..._part2_before.rbxm`.

## Part 1: the pagoda path (now)
1. Load the data into `ServerStorage.MapV2Data` as `KiriBuildings1..n`.
2. Run `BuildKiriBuildings` with `AREAS = {}` (change it only in the run, not in the file). Expected: 72 finished buildings, 0 placeholders, 3 terraces, 2 temple courts.
3. **Checks:** drive `M011` west to east and east to west at 45 without braking in front of the pagoda: nothing hit there. Walk up the west steps. Every SurfaceAppearance has its texture pack.
4. File → Save, then ask the question above.

## Part 2: area A (only after a clear yes)
1. Write down first: parts, `workspace.StreamingEnabled`, `StreamingMinRadius`, `StreamingTargetRadius`. **Don't change them,** just report them.
2. Run `BuildKiriBuildings` as it is (`AREAS = { "A" }`). Expected: **493 finished buildings, 0 placeholders,** 4 terraces, 3 temple courts, 34 middles. If a run takes too long for one call, add a `task.wait()` every 50 buildings.
3. Texture packs: all present; copy finished surfaces over any that are missing.

**Checks (only these)**
- From above, 20 random spots: houses stand on their lots, none on a street or shortcut, no floating corner.
- 20 random lamps and 10 lantern poles: on the pavement, not in a door.
- The six lots, shortcuts and courts from before still look the same.
- `M022` (new southern court, at (2423, −947)): temple flat on its terrace, all three ways in open.
- Drive once through area A on `kg_012` or `kg_000` and through `M022` at 45.
- Parts, draw calls, triangles and work per frame at (2300, −1450) and at (2600, −1780), day and night, looking along the street. Keep the Studio window in front for the frame rate.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M5a/`: the pagoda path; area A from above; two new streets by day, one at night; `M022`.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks, drives and the numbers above.

## For later, not now
- Areas `B` (542 buildings) and `C` (298), after the owner has tried area A on a phone.
- The parking set (`PARKING_LOTS.md`), a day/night switch for the windows, real trees in the parks, player homes.
