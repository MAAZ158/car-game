# NEXT: Map M3a (data v4.16): Ginmon from OpenStreetMap. Local work only, aim for 45 minutes

Written by the owner's map Claude, 20 Dec 2026. M3 starts here, one district at a time. This step is **only Ginmon's streets** plus three small data fixes from M2d. Like M2d:
- **no terrain import;**
- **no full rebuild;**
- **only the checks listed.**

Report how long it took. The plan and the result are at `Assets/Previews/2026-12-20_map-v416-ginmon/` (1 = real Ginza against the plan, 2 = the v4.16 data).

## The owner's decisions (20 Dec)
- **Ginmon uses OpenStreetMap:** real Ginza in Tokyo, turned 51° so its main avenue runs east–west.
- **Every real street in the crop is kept.** The side streets are **28 wide**: room for one car with space to spare, which is what the owner wants for chases.
- Ginmon Dori and Ginmon Back are the two avenues, now 64 wide. Market St and Kiri St (`ginmon_x1`) stay.
- **Ginmon Crossing** (Market St × Ginmon Dori) is a scramble crossing with signals.
- All names are made up.

## Data v4.16 (changes from v4.15 only)
- **New streets**, class `alley` (28, no rails, folder `Roads`):
  - `gm_suzu` Suzu Lane, z 1405;
  - `gm_kasumi` Kasumi Street, z 1751;
  - `gm_tsukimi` Tsukimi Street, z 1894 (over the Ginmon tunnel, which is about 28 below);
  - `gm_hoshi` Hoshi Street, z 2021;
  - `gm_hotaru` Hotaru Alley, z 2164.

  Each runs from Kiri St (x about −1505) to Midtown North 1 (x about −335), crossing Market St and Akane St at grade.
  - `gm_akane` Akane Street, x −539, runs from Suzu Lane to Ginmon Back.
- **Removed:** `ginmon_x2`, `alley_g1`, `alley_g2`.
- **Widened to 64:** `ginmon_dori`, `ginmon_back`. Their class stays `local`, so there are no rails in town.
- **`midtown_3` now starts at Ginmon Back's east end** (x −158). Its western part ran beside Ginmon Back about 40 studs away and would overlap it at 64.
- **Markers:**
  - **D07 moved** to the north side of Ginmon Back: (−1106.0, 18.5, 2248.4), facing south.
  - Car spawns 27, 29 and 30 moved: 29 is now on Suzu Lane, 30 on Midtown St 3.
  - New signal `Ginmon_Crossing` at (−950, 19.1, 1544).
- **M2d fixes, now in the data, so remove those overrides:**
  - `ic1_ramp` keeps the spur deck's height for as long as it is over the deck.
  - `ic3_n` / `ic3_s` are level with East Hwy from its edge in.
  - `u3_nw` / `u3_ne` start on Market St's centreline at (−998, 3689); signal U3_north moved with them.
- **Terrain:** `Data/terrain_patch_v416.json`: 40,125 cells in 3 boxes (IC1, Ginmon, U3), the same format as v4.15. Don't import the heightmap.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Leave `src/` untouched. Work on branch `map-v2`. **Pull first.**
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-20_M3a_before.rbxm`.

## Steps
1. **Terrain:** `ApplyTerrainPatch` with `terrain_patch_v416.json`. Then raycast-check 5 random spots per box (within 0.5).
2. **Delete** every part whose `RoadId` is `ginmon_x2`, `alley_g1` or `alley_g2`, with their props. Delete `midtown_3` too: it is rebuilt shorter in step 3.
3. **BuildRoads `ONLY`:**
   - `gm_suzu gm_kasumi gm_tsukimi gm_hoshi gm_hotaru gm_akane`
   - `ginmon_dori ginmon_back midtown_3`
   - `ic1_ramp ic3_n ic3_s u3_nw u3_ne`

   Remove the M2d overrides for the last five where the data now matches (report any you keep). Keep everything else as M2d2 left it, including LevelBanks, run after BuildJunctions.
4. **Markers and dealership:**
   - BuildMarkers for D07, car spawns 27/29/30 and the signals.
   - BuildDealerships **for D07 only:** remove its old building and garage south of Ginmon Back, and build them at the new spot.
5. **BuildJunctions, only for junctions touching the roads in step 3**, and for U3_north and IC1/IC3.
   - **Ginmon Crossing:** a scramble crossing. Zebra stripes across all four arms plus both diagonals, stop lines, and a signal pole on each corner.
   - The other Ginmon junctions are ordinary unsignalled junctions with stop lines on the 28-wide streets.
   - **Kerbs:** the 28-wide streets get kerbs and a 6-stud pavement each side, as the old Ginmon alleys had. Pavements stay clear of lanes.
6. **Checks, only on what changed:**
   - surface lips on the rebuilt roads (≤ 0.10);
   - junction paths:
     - each new street end to end, both ways;
     - Ginmon Crossing, all 4 straight-through moves and 4 turns;
     - Akane St × each cross street;
     - D07's driveway into Ginmon Back;
   - terrain above a road = 0 on the rebuilt roads;
   - the tunnel under Tsukimi Street: cover and that its roof is untouched;
   - the mini map: all six streets drawn, still 2 chunks.

   **Playtest** (same car and script, 50 studs/s):
   - Ginmon Dori through Ginmon Crossing;
   - a zig-zag chase route: Suzu Lane → Akane St → Hotaru Alley → Kiri St → Kasumi Street → Market St, at 30 and 50.

   Also report the narrowest gap between a car and any wall, kerb or prop on the 28-wide streets.
7. **Screenshots** → `Assets/Previews/2026-12-20_map-m3a/`:
   - Ginmon from above;
   - Ginmon Crossing at street level;
   - one 28-wide street at street level with a car in it;
   - D07.
8. Tell the owner to save. Add a short PROGRESS_ASSETS.md entry. Commit "Map M3a: data v4.16, Ginmon from OpenStreetMap (Ginza), scramble crossing" and push to `map-v2`.

## Report back with
- Time taken.
- Patch check.
- Parts deleted and added.
- Overrides removed or kept.
- The paths and playtest tables.
- The car-to-wall gap on the 28-wide streets.
- Part counts per folder.
