# NEXT: Map M2d (data v4.15): small cleanup after M2c. Local work only, aim for 45 minutes

Written by the owner's map Claude, 20 Dec 2026, after reviewing M2c (`5be8c87`). M2c took about 2.5 hours. This step is deliberately small:
- **no terrain import;**
- **no full rebuild;**
- **no full gate suite or full playtest.**

Rebuild and test **only** what is listed here. If something outside this list looks wrong, write it down and don't fix it. Report how long the step took.

## Data v4.15
`roads.json` `meta.version == "v4.15"`. Only these things changed from v4.14; everything else, including spawns, plots and race starts, is identical.

- **U3 slip ramps** (`u3_nw`, `u3_ne`, `u3_sw`, `u3_se`) have new centrelines. They now leave Market St at a shallow angle instead of square; the M2c playtest brushed the rail on `u3_se`.
  - North pair starts at z 3689. South pair starts at z 4306.
  - `markers.signals` U3_north and U3_south moved with them.
- **Your M2c height fixes are now in the data**, so the tool overrides can go:
  - **ic2_n / ic2_s:** 6% (6.2 max), level at +75 for their last 210 studs before the ring; rounded crest.
  - **minato_link:** now a straight 6% fall from 75 to 48; it was held high by a terrain margin.
  - **ic3_n / ic3_s:** they continue the link's grade at the split with a vertical curve. The largest grade change is 2.5% per 16 studs, against 14.5% in v4.14. ic3_n has a gentle 7-stud crest where it crosses a street.
  - **ic1_ramp:** starts on the spur's slope and rounds into Kagero Pass.
  - **market_st (z 3780–3940) and beach_rd (z 3930–4010):** the steps are rounded now. The highway pieces no longer pin these roads where they cross at a different level.
  - sakura_coast moved by up to 1.0.
- **Race route `outer_loop`** now chains `sakura_coast > sakura_coast_br1 > sakura_coast_2`.
- **Terrain:** the heightmap PNGs are updated for future imports, but **don't import them now**. Use `Data/terrain_patch_v415.json` instead: 13,813 cells, 4×4 studs, in three small boxes (IC1, U3, U7).

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Leave `src/` untouched. Work on branch `map-v2`. **Pull first.**
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-20_M2d_before.rbxm`.
- Edit only `BuildRoads.luau` and `BuildJunctions.luau`.

## Steps
1. **Terrain patch.** Write a small `Tools/ApplyTerrainPatch.luau` and run it on `terrain_patch_v415.json`. For each cell, set the column's top to `y`:
   - above `y`, Air, up to the old top;
   - from the old top up to `y`, fill with the material already at the column's surface.

   Report how many cells it changed, and the largest difference left (5 random raycasts per box, within 0.5).
2. **Partial rebuild.** Add an `ONLY` list to BuildRoads that deletes and rebuilds just the parts whose `RoadId` is in the list, including their rails, walls, pillars and wedge strips. Leave every other part untouched.
   - Run it once with: `u3_nw u3_ne u3_sw u3_se market_st market_st_br1 market_st_2 sakura_coast beach_rd ic1_ramp ic2_n ic2_s ic3_n ic3_s minato_link`.
   - Run it with `SURFACE_ONLY = true` (the patch already did the terrain), except a local conform/fill under the 4 U3 ramps and `ic1_ramp`, if your conform pass can be limited to the `ONLY` roads.
   - **Remove your M2c height overrides** for these roads; the data now has them. Keep an override only where the data is still more than 0.3 off what the join needs, and report it.
3. **BuildJunctions, only for IC1, IC2, IC3, U3 and U7:**
   - forks, gores, merges and walls;
   - the U3 signals at their new spots;
   - remove anything left at the old U3 ramp starts.
4. **Ramp direction signs** (BuildJunctions, green like exits): one sign facing traffic at each end of each ramp.
   - `ic1_ramp`: "→ Mt Hakuren" on the spur, "↓ Shinbaya" on the pass.
   - `ic2_n`: "↑ Ring North · Kagero Pass"; `ic2_s`: "↓ Ring South · Beach"; on the ring at both merges, "Central Ave · Ginmon".
   - `ic3_n`: "↑ Mt Hakuren · Kirigaoka"; `ic3_s`: "↓ Kaiko Bridge · Yuhi Beach"; on East Hwy at both ends, "Shinbaya · Docks".
   - `u3_nw` / `u3_sw`: "← Tekko · Nagamichi"; `u3_ne` / `u3_se`: "Docks · Kaiko →"; on the highway at the ramp ends, "Market St · Ginmon / Yuhi Beach".
5. **Rails on ramps** (from M2c: 80.5%). Raise them to **≥ 85%**: rail both edges everywhere except the mouth (ramp width + 2 × 8), the fork and gore noses, and where a cut wall already stands. Rails inside a lane or across a mouth: 0.
6. **Two surface lips** (M2c gate): torii_lane/shrine_rd_2 crest (−2364, −3067) 0.153 and kita_2 (−1020, −590) 0.121.
   - Fix them locally: within ±40 studs, split the wedge strips into pieces of 4 studs or less, so each piece follows the crest.
   - No other change to those roads.
7. **Checks, only on what changed:**
   - surface lips on the rebuilt roads plus the two spots (max ≤ 0.10);
   - junction paths through IC1, IC2, IC3, U3 (all 4 ramps, both ways) and U7;
   - headroom at U3 and U7;
   - rails on ramps (%);
   - terrain above a road = 0 on the rebuilt roads;
   - mini map size.

   **Playtest** only these routes, with the same car and script at 50 studs/s:
   - the 4 U3 ramps (one way each);
   - IC2 north;
   - IC3 north and south;
   - IC1 east;
   - Market St over U3;
   - Beach Rd under U7.
8. **Screenshots** → `Assets/Previews/2026-12-20_map-m2d/`:
   - U3 from above;
   - one U3 ramp leaving Market St;
   - one ramp direction sign;
   - the IC3 fork.
9. Tell the owner to save. Add a short PROGRESS_ASSETS.md entry. Commit "Map M2d: data v4.15 cleanup (U3 ramps, ramp profiles, ramp signs and rails, two lips)" and push to `map-v2`.

## Report back with
- Time taken.
- Patch cells and the raycast check.
- Overrides removed and any kept.
- Lips at the two spots and on the rebuilt roads.
- Ramp rails %.
- The paths and playtest table, against M2c.
- Part counts per folder.
