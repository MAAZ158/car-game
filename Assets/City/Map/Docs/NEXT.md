# NEXT: Map M5b: lamps and back fences, then the west and east of Kirigaoka. About 15 + 30 minutes

Written by the owner's map Claude, 23 Dec 2026, after M5a (`d7e5b62`). Checking all 163 lamps instead of 20 was the right call. **No imports, no terrain, no road rebuild, only the checks listed.**

**Updated 23 Dec, 14:00 (data v5.8): the owner wants a fence behind all houses.** If you already did Part 1 with v5.7: pull, load the new data and run Part 1 again.

**Part 1 can start now. Part 2 only after the owner tried area A on a phone. Ask your user: "Did the owner drive area A on a phone, by day and at night, and did it run well?" If the answer isn't a clear yes, finish Part 1, push, and stop.**

## What changed (data v5.8)
In `Data/kirigaoka_buildings.json`: `lamps`, `lanterns`, `vending`, `fences` (new) and 13 trees in `middles`.
- **Back fences (approved by the owner):** dark boards on a low stone foot, about 8 studs high, one line about 2 studs behind each row of houses. Open at every shortcut and parking entrance (28 studs). Pictures: `Assets/Previews/2026-12-23_map-fences/`. None round the three temple courts, whose own walls do that job.
- **13 trees** stood in the fence line and moved 4 to 8 studs further in. None were removed.
- **Lamps:** checked against the real asphalt (streets, `StreetCorner`, `BendDisc`, street ends, ribbons) and your door positions. The new check found all 31 and all 10 of yours. 172 of 473 moved, 1 dropped, in all three areas.
- **Lantern strings:** 8 of 55 moved. **Vending machines:** the two in front of shop windows are gone.
- **`BuildKiriBuildings.luau`:** builds the fences by area, and `AREAS` now lists all three areas. It ran outside Studio with a mock API.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Backup before each part: `G:\roblox games\car-game-backups\2026-12-23_M5b_part1_before.rbxm`, `..._part2_before.rbxm`.

## Part 1: lamps and fences in area A (now)
1. Load the data into `ServerStorage.MapV2Data` as `KiriBuildings1..n`.
2. Run `BuildKiriBuildings` with `AREAS = { "A" }` (change it only in the run, not in the file). Expected: 493 finished buildings, 0 placeholders, about 503 fence pieces.
3. **Checks, by script, all lamps, lantern poles and vending machines of area A:** none on asphalt, none before a door or gate, none on a shortcut or temple path. Texture packs all present.
   **Fences of area A, by script:** none inside a house, on asphalt, on a parking bay or in a shortcut; no gap over 0.5 under the stone foot; no tree or lamp standing in one. Drive `M016`'s and `M026`'s shortcuts once each at 45: nothing touched at the openings.
4. File → Save, then ask the question above.

## Part 2: areas B and C (only after a clear yes)
1. Run `BuildKiriBuildings` as it is. Expected: **1,333 finished buildings, 0 placeholders,** 5 terraces, 3 temple courts, 122 middles, about 1,540 fence pieces. The 10 player-home lots stay empty.
2. Texture packs: all present; copy finished surfaces over any that are missing.

**Checks (only these), by script for everything new**
- Houses: none on a street, shortcut or dealership pad, none inside another, no floating corner.
- Lamps, lantern poles, vending machines and fences: same checks as in Part 1.
- `M050` (the small temple court in the east, hall at (3341, −2375)): flat on its terrace, one way in open.
- `M028`'s shortcut near D32: open from end to end.
- Drive at 45 in the right-hand lane: once round `kg_000`, and along `kg_012`.
- Parts, draw calls, triangles and work per frame, day and night, at (1812, −1763), (3097, −2207) and again at (2300, −1450). Keep the Studio window in front for the frame rate.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M5b/`: the whole district from above; one new street in the west and one in the east by day; one at night; `M050`; a fence seen from a park and from a parking lot.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks, drives and the numbers above.

## For later, not now
- The parking set on the four lots (`PARKING_LOTS.md`): the map Claude first checks its walls against the new fences. Then a day/night switch for the windows, real trees in the parks, player homes.
- The Kaiko Suspension Bridge: the owner is modelling it (`KAIKO_BRIDGE_DIMENSIONS.md`).
