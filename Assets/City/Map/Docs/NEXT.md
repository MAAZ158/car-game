# NEXT: Map M3b (data v4.17): Shinbaya Core from OpenStreetMap, no rails in towns, plot ground. Local work, aim for 2 hours

Written by the owner's map Claude, 21 Dec 2026. M3a (Ginmon, `69b2b09`) was signed off.

This step builds **Shinbaya Core**, the downtown inside the elevated ring, from real Shibuya. It also includes two owner decisions from the M3a review. Like M3a:
- **no terrain import;**
- **no full rebuild;**
- **only the checks listed.**

Report the time taken. The plan and the data are at `Assets/Previews/2026-12-21_map-v417-shinbaya/`.

## The owner's decisions
- **Shinbaya Core uses OpenStreetMap:** real Shibuya, north up, 3.57 studs/m, a 798 m square centred on the scramble crossing.
- **Every real street is kept**, as in Ginmon. Width by class:
  - avenues 64;
  - main streets 48;
  - side streets 28 (for chases).
- **Shinbaya Scramble** is a scramble crossing with signals at the centre, under the ring's cross deck.
- **Ring Inner Road** (new, 48) runs round the box just inside the elevated ring. It collects every street end and every gate: Kirigaoka Gate, Central Ave, U4, U5, Dockside and both beach tunnels.
- **No guard rails on roads inside a town** (owner, 20 Dec, after the Market St rail at Ginmon Crossing). Town roads get kerbs instead. Rails stay on highways, the pass, mountain roads, country roads, ramps and decks.
- Names are made up.

## Data v4.17 (changes from v4.16 only)
- **154 new ground roads.** The street data is in `Tools/data_shinbaya.json` (built by `Tools/osm_shinbaya_convert.py` from `Tools/osm_shibuya_raw.txt`).
  - `sb_000` … `sb_149` (150 streets): 13 avenues (class `local`, 64), 34 main streets (`local`, 48), 103 side streets (`alley`, 28).
  - `sb_ring`: the Ring Inner Road, a closed loop at the box edge (x 554–3404, z −317–2533), 48, with 63-stud corner radii.
  - `sb_u5` Circuit Link (U5 → ring road, z 158), `sb_u4` Frontage Link (ring frontage → ring road, z 1940), `sb_dock` Dockside Link (U6 → ring road, z 792).
  - Dual carriageways were merged into one two-way road, and gaps inside an avenue were bridged.
- **Changed:**
  - `central_ave` now runs to the ring road (x 554);
  - `circuit_rd` now joins `sb_u5`;
  - `ring_frontage` changed by one sample at a mouth;
  - kirigaoka_gate, dockside, ic2_n, ic2_s and th_2 changed by 0.1–0.8 in Y.
  - Every other road is unchanged.
- **Markers:**
  - **6 new dealership plots D26–D31** in Shinbaya. Existing ids D01–D25 and their positions are unchanged.
  - 6 new car spawns in Shinbaya (54 in all).
  - Signal `Shinbaya_Scramble` at (1979.2, 14.5, 1108.3).
  - Small Y changes: U4/U5/U6 labels and race start `core_nw` (+0.8).
- **Dead ends left in Shinbaya:** 2 turnarounds, at `sb_032` (1997, 1661) and `sb_135` (3032, 2190). They are real dead-end lanes.
- **Terrain:** `Data/terrain_patch_v417.json`: 363,430 cells (6 MB), in boxes `Shinbaya` and `CentralAve`. The ground in the core moved by up to about 30 where streets were cut in. **Don't import the heightmap.**

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Leave `src/` untouched. Work on branch `map-v2`. **Pull first.**
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-21_M3b_before.rbxm`.
- You may edit BuildRoads, BuildJunctions, BuildMarkers, BuildDealerships and LevelBanks for the items below.

## Steps
1. **Terrain:** ApplyTerrainPatch with `terrain_patch_v417.json`, in 512-stud tiles as before. Raycast-check 10 random spots in Shinbaya and 3 in CentralAve (within 0.5).
2. **BuildRoads `ONLY`:** every road whose id starts with `sb_`, plus `central_ave`, `circuit_rd`, `ring_frontage`, `kirigaoka_gate` and `dockside`. Terrain is written only inside the patch boxes.
   - The class rules from Ginmon apply: `alley` 28 and `local` streets in a street zone get a kerb (0.4) and a 6-wide pavement each side, and no rails. That covers all of Shinbaya.
   - **ring_cross and ring pillars:** none of their faces may stand within 4 studs of any Shinbaya street. Move them along the deck, keeping spans at most 220 (fit a bent where two streets leave no room). Report how many moved.
   - `sb_ring` is a closed loop: no seam at its start or end.
3. **No rails in towns.** Change the rail rule: **no rail on any sample inside a `meta.street_zones` box**, whatever the road's class. The exceptions are elevated decks, bridges, ramps and the highway.
   - Rebuild **only the rails** (not the surfaces) of every road that has a sample in a street zone. That includes Market St through Ginmon, Central Ave and Kirigaoka Gate.
   - Where a rail is removed, add a kerb if the road has none.
   - Report the rails removed per road, and confirm no rail is left inside a street zone.
4. **Plot ground** (from M3a: ground up to 3.4 over the pads at 19 plots). Write `LevelPlots.luau`:
   - for every dealership plot (all 31), clear terrain above the pad top inside its 110 × 120 footprint plus 4 studs;
   - fill any gap under the pad edge down to the ground;
   - pave each driveway to its road with no step over 0.3, as M3a did for D07.

   Run it after BuildDealerships. Report, per plot, the largest height left above the pad before and after (target 0).
5. **Markers and dealerships:**
   - BuildMarkers: the 6 new car spawns, the new signal, label Y changes and race start `core_nw`.
   - BuildDealerships: **only D26–D31** (new buildings and garages).
6. **BuildJunctions, only inside the Shinbaya box and at its gates:**
   - **Shinbaya Scramble:** zebra stripes on every arm plus both diagonals, stop lines, and a signal pole on each corner. Keep the poles clear of the cross deck's pillars.
   - Stop lines on every 28 and 48 street where it meets a wider road.
   - Ordinary junction pads everywhere else.
   - At each of the 7 gates, a clean junction onto `sb_ring` with no lip.
   - Then run LevelBanks.
7. **Checks, only on what changed:**
   - surface lips on the rebuilt roads (≤ 0.10);
   - terrain above a road = 0;
   - junction paths:
     - each gate into `sb_ring` and back;
     - Shinbaya Scramble, every arm straight and a left and right turn from two arms;
     - 10 random street-to-street paths inside Shinbaya, both ways;
     - each of D26–D31's driveways;
   - headroom under the cross deck at the scramble;
   - rails: 0 inside street zones;
   - plots: height above pad;
   - the mini map: all `sb_` streets drawn. **Report its size.** If it is over 200 KB or 2 chunks, say so and propose how to merge or thin before changing anything.
   - **Parts:** per folder. If Roads grows past 20,000, merge straight runs of 28-wide streets before finishing.
8. **Playtest** (same car and script):
   - Central Ave → `sb_ring` → Kirigaoka Gate, at 50;
   - a chase route through the side streets west of the scramble, at 30 and 50;
   - straight through Shinbaya Scramble from each arm, at 30.

   Report jolts, slides into kerbs, and the narrowest car-to-wall gap.
9. **Screenshots** → `Assets/Previews/2026-12-21_map-m3b/`:
   - Shinbaya from above;
   - Shinbaya Scramble at street level, with the cross deck above;
   - one 28-wide side street with a car;
   - the ring road at a gate;
   - Market St in Ginmon without rails;
   - one plot (before and after LevelPlots).
10. Tell the owner to save. Add a PROGRESS_ASSETS.md entry. Commit "Map M3b: data v4.17, Shinbaya Core from OpenStreetMap (Shibuya), no rails in towns, plot ground" and push to `map-v2`.

## Report back with
- Time taken.
- Patch check.
- Roads added.
- Pillars moved.
- Rails removed.
- The plot table.
- The paths and playtest tables.
- Mini map size.
- Part counts per folder.
- Anything not done as written, with the reason.
