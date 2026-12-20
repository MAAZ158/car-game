# NEXT: Map M2c (data v4.14): interchanges IC1–IC3 and coast underpasses U3 and U7

Written by the owner's map Claude, 20 Dec 2026. The owner signed off M2b3 (`9711bfd`/`4c5df65`): the hand drive is fine and the phone test (published privately) runs well. This finishes M2: after M2c every junction in Junction Plan v1 is built.

A top-down check of all five junctions from the data is at `Assets/Previews/2026-12-20_map-v414-data/m2c_junctions_topdown.jpg`.

## What changed in the data (v4.14)
`roads.json` `meta.version == "v4.14"`. The full description of each grade separation is in `meta.grade_separations`; the junctions with traffic lights are in `markers.json` `signals` (3).

- **New road class `ramp`:** 36 wide, 2 lanes, max grade 6% (IC1's 8%). It has 9 roads:
  - `ic1_ramp` (ground);
  - `ic2_n`, `ic2_s`, `ic3_n`, `ic3_s` (elevated);
  - `u3_nw`, `u3_ne`, `u3_sw`, `u3_se` (ground).
- **IC1, Kagero Pass × spur.** The spur still meets the pass as before; that link is the westbound connection.
  - **`ic1_ramp`** leaves the **spur deck's east side** at (766, 256, −2738) and joins Kagero Pass eastbound at (967, 264, −2809), at about 21°.
  - The plan's loop isn't needed: the spur ends at the pass, so there is nothing to loop under. The owner has been told.
- **IC2, the Ring West diamond.**
  - Central Avenue now runs on **under the ring** to x 538; its OSM-stub barrier moves to the new end.
  - `ic2_n` and `ic2_s` start together on Central Ave at **x 441** (a 4-way signal junction, `signals` IC2_foot). They run beside the ring's **inner (east) side**, with an 8-stud gap to the deck edge, and climb at 6% for 1,180 studs.
  - They merge onto the ring deck centreline at z −63 (north) and z 2280 (south), at +75.
- **IC3, Minato.**
  - `minato_link` now **ends at a split** at (4037, 48, −177). Its old T-junction on East Hwy is gone.
  - `ic3_n` and `ic3_s` start side by side at the split, ±18 from the link's centreline, and descend at 6%:
    - north onto East Hwy at (4460, 47, −418);
    - south at (4450, 21, 47), 110 studs north of Kaiko Bridge.
  - Both land at about 60°.
- **U3, Coast Underpass.**
  - **The Sakura Coast Highway dips 16** (bottom −4.4, flat for ±70 around x −950, 6% each side).
  - **Market St rises 5 and crosses it on a short bridge** (`market_st_br1`, 144 long, deck top about 16–17). It then continues south as `market_st_2` to the beach and ends there in a turnaround.
  - Four at-grade **slip ramps** link Market St (signals `U3_north` z 3800, `U3_south` z 4259) to the highway: they join it at x −1655 (nw), −1393 (sw) and −538 (ne and se).
- **U7.**
  - **Beach Rd dips 22** (bottom −8) **under the highway**, which crosses on a short deck (`sakura_coast_br1`, x 174–302, +14).
  - The highway is now **three pieces**: `sakura_coast`, `sakura_coast_br1`, `sakura_coast_2`. Check that anything using the id `sakura_coast` (the race route `outer_loop`, checkpoints, `MapService`) still works with the pieces.
  - **Sakura Forest Drive (`sf_1`) now leaves the highway at x 475**, 240 east of U7. The old at-grade 4-way at U7 is gone.
- **Other changes:**
  - Dealership plot **D15 moved** north on Beach Rd to (146.5, 18.9, 3390.4); its old spot was in the U7 dip.
  - Car spawn 33 moved to (1329.7, 9.5, 4360.5) on Sakura Forest Drive.
  - Beach Rd heights changed by up to 22, and bamboo_lane and kn_1 by up to 1.3. Everything else matches v4.13 within 0.1.
  - Plots never sit beside a dip or hump.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Leave `src/` untouched (only report what it needs). Work on branch `map-v2`. **Pull first.**
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-20_M2c_before.rbxm`.
- You may edit `BuildRoads.luau`, `BuildJunctions.luau` and `BuildMarkers.luau` for the items below. Keep everything from M2b2/M2b3:
  - wedge strips;
  - the lip gate;
  - rails with pad push-out;
  - rim rails;
  - smooth wall tops;
  - U1/U6 covered underpasses;
  - grass-under-road fix.

## Steps
1. **Terrain import (owner, by hand).** Open the Terrain Editor → Import. Use `heightmap_16bit.png` and `colormap.png`, with Position **(0, 460, 0)** and Size **(9500, 1000, 9500)**, then press Import.
   - Wait for the owner to say it is done.
   - Then check 5 raycast heights against `markers.json`, within 1 stud: RB3, RB5, K1, SUMMIT, X1.
2. **Class `ramp` in the tools.** Treat it like `exit`, with these settings:
   - `RANK` 3;
   - folder `Expressway` (not Touge), so `MapService` shows it on the mini map;
   - rails on both edges;
   - green signs (BuildJunctions `GREEN`).
   Ground ramps are ordinary ground roads. Elevated ramps are decks like the ring: 36 wide, 4 thick, deck walls, pillars. A pillar's face must be at least 4 studs from any ground road; a pillar under a ramp may be at most 220 apart.
3. **Rebuild everything, in order:** BuildRoads (`SURFACE_ONLY = false` once, then set it back to `true` and commit it as `true`), BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall, BuildJunctions.
4. **Joins that are new to the tools.** Each must be flush, with no lips, so that the M2b2 lip gate passes on it.
   - **a. IC1: a ground road leaving a deck's side.** Open the spur's east deck wall across `ic1_ramp`'s mouth: the ramp width + 2 × 8, with flares. The ramp surface meets the deck top flush. Fill terrain under the ramp's first 60 studs; there must be no gap under the deck edge.
   - **b. IC2: ramp decks merging onto the ring deck.**
     - Over the last 200 studs of each ramp, its deck runs beside the ring and then onto it. Pave the gore between them flush at deck height.
     - Remove the ring's inner deck wall along the merge. Join the ramp's outer wall to the ring's wall with no gap.
     - The ring's pillars stay. Add a pillar under the gore if any deck span there is over 220.
   - **c. IC3: a deck fork.** At the split, the link's end and the two ramp decks overlap. Pave it as one flush deck, with walls on the outside only: no wall between the two ramps for their first 60 studs, then a 2-wide concrete gore nose.
   - **d. U3 and U7: road-over-road bridges** (`market_st_br1`, `sakura_coast_br1`).
     - Concrete deck 4 thick with deck walls, and an abutment wall under each end down to the lower road's cut.
     - At each portal, a portal face with the "16 studs" board and a name: "Market St" at U3, "Beach Road" at U7.
     - Headroom over every lane ≥ 16.
   - **e. U3 and U7: cuts.** Where the highway (U3) or Beach Rd (U7) runs below the terrain or road beside it by more than 3, build retaining walls to the M2b3 wall rules: smooth wedge tops, one plane per side, tapered ends, ground filled behind. Along U3 that includes the strip between the highway and the slip ramps. Rails on top of the walls where a car on the upper level could fall off.
   - **f. Signals** (`markers.signals`, visual only): a traffic-light pole with a red/amber/green head on the left kerb of each approach (traffic drives on the left), plus a white stop line 6 before the junction. They have no script.
   - **g. Old junctions that no longer exist.** Remove any pad, sign or prop left at these places:
     - the old minato_link/East Hwy T;
     - the old U7 4-way on the highway;
     - the old Market St T on the highway;
     - the old sf_1 start.
5. **Leftover from M2b3:** put the Kurogane wall dip fix at (−1899, −1155) into the tool, so it comes back after an import.
6. **Gates.** Fail = fix and rerun. Report every number.
   - **Every M2b3 gate, unchanged:**
     - surface lips ≤ 0.10;
     - junction paths;
     - open ends;
     - curve joints;
     - terrain above a road = 0;
     - headroom;
     - pillars;
     - rails coverage per class (ramps included);
     - wall numbers;
     - mini map size and chunks;
     - the smooth ride at D2/A5/I3/J3.
   - **New junction paths**, both ways, each with 0 off-road samples and no step over 1.2:
     - spur → ic1_ramp → Kagero Pass east;
     - Central Ave → ic2_n → ring north, and → ic2_s → ring south;
     - minato_link → ic3_n → East Hwy north, and → ic3_s → East Hwy south;
     - Market St → each of the 4 slip ramps → the highway;
     - the highway straight through U3 and through U7;
     - Beach Rd under U7;
     - Market St over U3.
   - **Headroom:** U3 and U7, the lowest part over a lane (≥ 16).
   - **Mini map:** all 9 ramps drawn; still 2 chunks.
   - **Race route `outer_loop`:** it still resolves and drives over the U7 deck.
7. **Playtest** (the M2b3 script and car, 50 studs/s, largest jolt / 99th percentile), with all routes arriving upright:
   - each new junction path above;
   - the full Sakura Coast Highway west → east;
   - the M2b3 routes.
8. **Screenshots** → `Assets/Previews/2026-12-20_map-m2c/`:
   - each of IC1, IC2, IC3, U3, U7 from above;
   - IC2's merge onto the ring from the ramp;
   - IC3's fork from the deck;
   - U3 from the highway in the cut, looking at the Market St bridge;
   - U7 from Beach Rd under the highway;
   - one signal junction.
9. Tell the owner to save (File → Save). Add a PROGRESS_ASSETS.md entry and a "### M2c gate results" section in MAP_WORKFLOW.md. Commit "Map M2c: data v4.14, interchanges IC1–IC3, coast underpasses U3/U7, signals" and push to `map-v2`.

## Report back with
- The terrain check.
- Per junction: parts added, the paths table, and headroom.
- Rails on ramps.
- The smooth-ride table.
- The playtest table.
- Part counts per folder, against M2b3's 52,000.
- Anything not done as written, with the reason.
- What, if anything, in `src/` relies on the id `sakura_coast` or on the old junctions. Report only; don't change it.
