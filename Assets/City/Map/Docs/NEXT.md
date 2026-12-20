# NEXT: Map M2b3 (data v4.13): no bumps on slopes, rails everywhere a car can leave the road, clean underpass walls

Written by the owner's map Claude on 20 Dec 2026, after the owner's hand drive of M2b2 (`b1eec33`). The owner's screenshots are in `Assets/Previews/2026-12-20_owner-drive-m2b2/` (1 to 4). Look at them before you start.

## The owner's findings
1. **The road and the turns into D2 are still bumpy.** M2b2 fixed the joints between slabs. What is left is in the data: at some samples a road's grade jumped in one 16-stud step. Examples: Market St into RB4 jumped 15%, K4 onto Kagero Pass 14%, Kagero Pass west of RB4 about 11%, the hill climb at HC 13%.
   - **Data v4.13 rounds every crest and dip.** On every ground road, the grade now changes by at most about 2.5% per 16 studs, so each change is spread over at least 60 to 100 studs.
   - Anything shared with another road stays exactly where it was: junction mouths, crossings, landings, T-approaches, and deck, bridge and tunnel joins.
   - The level platforms shrank to the ring or box plus 5: RB1 105, RB4 105, RB5 115, HC 66. That gives the approaches room to ease in.
   - Worst grade change per sample, v4.12 → v4.13: D2 15.0 → 2.6, A5 9.4 → 2.5, I3 10.6 → 2.6. Over the whole map, 189 → 65 samples above 4%, and the 99th percentile fell from 6.3% to 2.5%.
   - **Road heights moved by up to 13 studs:** kita_1 13.1, skyline_shrine 8.7, k2 7.1, hill_climb 6.0, hz_e2 6.0, kn_1 5.5, market_access 5.4, kagero_pass 3.9. 39 of 123 roads moved by more than 0.5. **So the terrain must be re-imported, and every tool must rerun.**
2. **Not enough guard rails.** Shots 1, 2 and 4 show it. Add rails along roads **and round every roundabout**. Three cases are missing:
   - **The outer edge at J1's hairpin (shot 1).** The rail is dropped wherever the rail line lands on a junction pad or corner patch (`onSlab` in `open()`), so wide corners have none.
   - **Rural lanes like Lake Loop at B3 (shot 4).** They are class `local`, so they got no rails. To the owner, a *street* is a road in a town street grid. A lane through countryside is a road.
   - **Roundabouts.** They only get rails where the ground falls away (only RB5, 14 pieces).
3. **The underpass entry the owner calls "J3" has uneven edges (shot 3).** The walls along the approach are stepped blocks whose tops jump up and down with the terrain.
   - There is no underpass in grid J3. From the shot (a street grid with a dealership plot nearby), it is most likely U1 Kirigaoka Gate (H5) or U6 Dockside (I6). Find it by matching the shot, and say which it was.
   - Fix every wall of that kind, not only that one.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`.
- Leave `src/` untouched. Work on branch `map-v2`.
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-20_M2b3_before.rbxm`.
- **Pull first** (`git pull` on `map-v2`). `Assets/City/Map/Data/` now holds **v4.13**: `roads.json` `meta.version == "v4.13"`.
- `meta.street_zones.boxes` is new. It lists 9 axis-aligned boxes in studs (`x0, z0, x1, z1`), the town street grids.
- You may edit `BuildRoads.luau` and `BuildJunctions.luau` for the items below. The other tools rerun unchanged. Keep everything from M2b2: wedge strips, `RoadStrip`, the lip gate, and U1/U6 as 200-stud covered underpasses.

## Steps
1. **Terrain import (owner, by hand).** Open the Terrain Editor → Import. Use `heightmap_16bit.png` and `colormap.png` from `Assets/City/Map/Data/`, with Position **(0, 460, 0)** and Size **(9500, 1000, 9500)**, then press Import.
   - Wait for the owner to say it is done.
   - Then check 5 raycast heights against `markers.json`, within 1 stud: RB3, RB5, K1, SUMMIT, X1.
2. **Rebuild everything, in order:** BuildRoads (`SURFACE_ONLY = false`: fresh terrain, so the conform/carve passes must run), BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall, BuildJunctions.
   - BuildRoads runs once.
   - Dealership plot 18 dropped 2.8 and some spawns moved; the reruns pick those changes up.
3. **Rails (BuildRoads `open()` and the RAIL rule):**
   - **a. Which roads.**
     - Every ground road gets rails on both edges, any class, **except** alleys and **samples inside a `street_zones` box** when the road is class `local`.
     - Highway, arterial, connector, circuit, pass, skyline, exit and hillclimb keep their rails inside towns too, as in M2b2.
     - Rural `local` lanes now get rails: Hanazono hz_*, Lake Loop, farm lanes, torii_lane, ridge_circuit, kita_* outside the Kita box, and the like.
   - **b. Pads and corner fill no longer remove the rail. They push it outward.** Where the rail line lands on paving (junction pad, corner patch, curve wedges, `RoadStrip`), move that station out along the edge normal until it is 1 stud past the paved edge (search up to 40 studs).
     - Open the rail only if that point is inside another road's mouth (the existing `RAIL_GAP` test) or none is found.
     - The outer side of a hairpin and of every wide corner must end up railed (J1, shot 1).
   - **c. Mouths stay open only on the side where the other road actually joins.** The far edge of a T-junction stays railed.
     - Check this at J1, RB1's arms, and the K1–K4 exits where they join Kagero Pass and the Skyline.
   - Keep the other existing gaps: plots and driveways, the Marketplace, car spawns, turnaround pads, barrier rows, and 2 short of walls, portals and abutments.
4. **Roundabout and box rails (BuildJunctions).**
   - **RB1–RB7:** a continuous `GuardRail` round the **outer rim**, 1 stud outside the paved ring.
     - Open only at each arm mouth: the arm's width + 2 × 8, measured on the rim.
     - Each opening's ends join the arm's own rails without overlapping, curving with the flare as today. Merge into chords of 60 studs or less that stay within 0.2 of the circle.
     - No rail on the central island. The island keeps its kerb.
   - **HC and X1:** the same round each box's outer edges, open at the arms.
   - This replaces the "only where the ground falls away" rule for these 9 junctions. Leave the RB5 drop rail logic in place only if it would add something the rim rail does not already give.
5. **Underpass and cut walls: no stepped tops.** This covers every wall a car drives between: U1 and U6 approach walls and walls, tunnel open-cut retaining walls, and any `TunnelWall` / `PortalFace` / `DeckWall` that runs along a road.
   - **Tops follow one smooth line.** Each wall's top is a line sampled every 4 studs at max(terrain + 1, road + 3), smoothed so it changes by no more than 1 stud per 4 studs. Build it from wedge-topped pieces (or `RoadStrip`-style wedges), not stacked blocks. No top may jump more than 0.3 between neighbouring pieces.
   - **Wall faces are one straight plane per side** along a straight road (no sawtooth in plan). The inner face sits exactly at road width / 2 + 3 for its whole length.
   - **Entry ends** taper down to the terrain with a sloped wedge over the last 12 studs. Their outer corner is flush with the ground: no gaps, and no floating or buried ends.
   - Terrain behind each wall fills up to its top. No hole between the wall and the ground.
6. **Gates.** Fail = fix and rerun. Report every number.
   - **Smooth ride (data):** sample each ground road's built top surface every 4 studs on the centreline. The worst grade change over 16 studs must stay ≤ 3% at D2, A5, I3 and J3 (Market St / Kagero Pass / K4 at RB4, Nagamichi at RB1, RB5 west, HC and the foot of the hill climb), and ≤ 4% everywhere else outside junction pads. List the 10 worst.
   - **M2b2 gates still pass:** surface lips (max ≤ 0.10, 1-stud sampling, 3 lateral offsets), junction paths (97 pairs), open ends, curve joints, terrain above a road = 0, headroom, no pillar within 4 of a ground road, mini map size and chunks. Also fix M2b2's two pinholes (alley_k1 (−1546, −323), tekko_cross (−3703, 2665)).
   - **Rail coverage:** on every railed road edge, the share of length with rail must be ≥ 85%.
     - List every unrailed stretch longer than 40 studs with its reason (mouth / plot / spawn / wall / pad not found).
     - Report the J1 hairpin, Lake Loop (B3) and RB4's rim specifically.
     - 0 rails inside a drive corridor, at a car spawn, or across a plot front.
   - **Roundabouts:** rim rail coverage per junction (target ≥ 70% of the circumference; the rest is mouths), and the mouth widths.
   - **Walls:** largest top jump between neighbouring wall pieces (≤ 0.3), largest plan offset of an inner face from road width / 2 + 3 (≤ 0.2), and terrain gaps behind walls (0).
   - **Playtest:** use the M2b2 script and car at 50 studs/s, recording the largest vertical jolt and the 99th percentile. Routes:
     - the M2b2 routes;
     - Market St north into RB4;
     - K4 down onto Kagero Pass;
     - Kagero Pass west of RB4 (D2) both ways;
     - Lake Loop through B3;
     - through the underpass from shot 3.
     Compare with M2b2. The hill climb (2.81) and Hakuren Rd through HC (1.90) must come down.
7. **Screenshots** → `Assets/Previews/2026-12-20_map-m2b3/`:
   - the same 4 views as the owner's shots 1–4, after the fix;
   - a low shot of the D2 slope into RB4;
   - one roundabout from above showing the rim rail and its openings.
8. Tell the owner to save (File → Save). Add a PROGRESS_ASSETS.md entry and a "### M2b3 gate results" section in MAP_WORKFLOW.md. Commit "Map M2b3: data v4.13 (eased grades), rails on rural roads and roundabouts, smooth underpass walls" and push to `map-v2`.

## Report back with
- Which underpass shot 3 was.
- The terrain check (5 heights).
- The smooth-ride table: the 10 worst points, and D2/A5/I3/J3.
- Rails: count, length per class, coverage per road class, stretches over 40 unrailed, J1 / B3 / RB4 rim.
- Roundabout rim coverage per junction.
- Wall numbers.
- The playtest table against M2b2.
- Any gate failures, and anything not done as written, with the reason.
- Part counts per folder (and the new count of rail parts).
