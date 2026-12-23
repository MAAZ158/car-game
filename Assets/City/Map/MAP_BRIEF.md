# Car Game Map: Claude Code Brief (v4.23, 22 Dec 2026)

You build the new map. Before acting, read this file, `Assets/PIPELINE.md`, `Assets/City/Shibuya/NOTES.md`, `Assets/City/Map/Docs/map-streets.md` and `CLAUDE.md`. Work one stage at a time, report back after each, and log it at the top of `Assets/PROGRESS_ASSETS.md`.

## 1. Sources of truth (in this order)
1. `Assets/City/Map/Data/roads.json` and `markers.json` hold exact centrelines, widths, modes and heights, plus dealership plots, car spawn points, home spawns, junctions, race starts and the Marketplace lot. Never edit them by hand.
2. `Data/heightmap_16bit.png` (fallback `heightmap_8bit.png`) and `colormap.png` are the terrain. Roads, plots and the Marketplace lot are already carved into it.
3. Plan pages, for intent and junction shapes: Merged Map v3, Road Plan v3, City Street Plan v1, Junction Plan v1.
4. `Data/preview.png` is the top-down check.

If something isn't covered here, ask. Don't redesign, move or rename areas. Names are original placeholders: never use real brands, logos or landmark copies.

## 2. Fixed decisions (do not re-plan)
- **Coordinates:** the map is **9,500 × 9,500 studs** (changed from 12,000 on 17 Dec), centred on the origin: X and Z run from −4750 to 4750, north = −Z, Y = height. Plan (x, y) → Studio X = x·7.91667 − 4750, Z = y·7.91667 − 4750. Road widths, radii and plot sizes stay the same in studs; only distances and heights shrank.
- **Widths (studs), matched to the old map's feel:**

  | Road kind | Width |
  |---|---|
  | highway | 80 |
  | elevated deck | 70 |
  | pass, Skyline, arterial, connector, circuit | 64 |
  | local | 48 |
  | K-exits, hill climb | 36 |
  | alleys (class `alley`, built now) | 28 |

  Lanes: 4 when the road is 64 or wider, otherwise 2.
- **Curves:** mountain hairpins have a centreline radius of at least about 68 studs (the old touge's tightest is 64).
- **Max grades:** highway 6%, pass and connector 8%, Skyline and local 10%, K-exits 12%, hill climb 14%. `roads.json` already meets them. New ramps: 6–8% (the old ramps' 11% is too steep).
- **Key heights (studs):**

  | Place | Height |
  |---|---|
  | coast | +10 |
  | city | +15 to +40 |
  | ring deck | +75 |
  | Kagero Pass | +136, crest +319, +261 at RB5 |
  | Skyline | +361 to +557 |
  | summit car park | +721 |
  | mountain lake | +365 |
  | Marketplace lot | +39.5 |
  | sea | 0 |

- **Roblox limits:** 20k triangles per mesh; 2,048 studs max per MeshPart axis; one material per MeshPart.
- **Imported models:** Blender works in metres; Open Cloud uploads arrive as 1 m = 1 stud, so use `model:ScaleTo(1/0.28)` (see `Assets/PIPELINE.md`).
- **Credits:** "© OpenStreetMap contributors" must show in the game, plus the Meshy credit if any Meshy model ships.
- **Code:** game code in `src/` stays untouched. `tools/` may get only the minimal patches named in M1.
- **Python:** `Assets/City/Map/Tools/*.py` is run by Claude (chat) to regenerate the data. Never run it on this PC.

## 3. Tools (installed; don't reinstall; see `Assets/PIPELINE.md`)

| Tool | Use for |
|---|---|
| Roblox Studio MCP | Building, terrain import, scripts, tests |
| Blender 5.3 + BlenderMCP | Buildings, bridge, tunnel and junction meshes; export |
| BlenderGIS 2.2.14 (patched) | OSM import, M3. Overpass gives 502 when busy: download once, keep queries small |
| 21 skills in `.claude/skills/` | Map work: environment-artist, procedural-modeling, geometry-nodes, archviz, set-dressing, scene-assembly, vegetation-artist, asset-optimization, lod-pipeline, collision-proxy, export-pipeline, qa-review. Our NOTES.md files win over any skill |
| Three.js 0.187 (`Assets/City/Generator/`) | Optional 3D check of `roads.json` |
| Sculta (user's laptop) | Props as `.glb`, from Claude's prompts |

## 4. Repo and Studio layout
- **Branch:** `map-v2` holds all map work. **Place:** `CarGame_MapV2` only; the live place is never edited.
- **Repo:** `Assets/City/Map/{Data, Tools, Docs}`. The PNGs are git-ignored, so keep them local and back them up to `G:\roblox games\car-game-backups\map\`.
- **Studio:** `MapService` (mini map) reads only the **direct children** of `workspace.City.Roads`, `.Expressway` and `.Touge`. So:
  - **Old map:** move `workspace.City`, `workspace.Dealerships` and `workspace.Marketplace` to `ServerStorage.OldMap`. Keep them; never delete.
  - **New `workspace.City`** has these folders:

    | Folder | Contents | Part names |
    |---|---|---|
    | `Roads/` | Every ground and tunnel road part, directly inside | `highway` (highway class), `arterial`, `connector`, `local`, `circuit`, `tunnel`, `ParkingLot` (Marketplace lot); attribute `RoadId` on each part |
    | `Expressway/` | Elevated roads and bridges | Flat deck `Deck`, sloped deck `Ramp`; pillars, walls and towers get other names (the mini map ignores them) |
    | `Touge/` | Pass, Skyline, exits, hill climb | Road `TougeRoad`, rails `GuardRail` |
    | `Plots/` | Dealership plots | `DealershipPlot` |
    | `SpawnPoints/` | Car spawns | `CarSpawnPoint` |
    | `Markers/` | Placeholders | `HomeSpawns/`, `Junctions/`, `RaceStarts/` |

## 5. Chunks (4 × 4, each 2,375 studs; used from M3 on for meshes and streaming)
Columns A–D run west→east (X −4750, −2375, 0, 2375). Rows 1–4 run north→south (Z −4750, −2375, 0, 2375).

| | A | B | C | D |
|---|---|---|---|---|
| 1 | West range, falls, shrine, Skyline W | Mountain lake, Kumo Bridge, pass W, K4 | Ridge circuit, K2, IC1, bamboo | Mt Hakuren, hill climb, K1, RB5 |
| 2 | Hanazono, lake, R1, R4 | Kita, R7, Marketplace, central circuit | Kirigaoka W, ring NW, core N | Kirigaoka E, Hanamori II, IC3 |
| 3 | Farmland, RB2 | Ginmon, Nishi, drift car parks, RB3 | Core, crossing, Midtown E, IC2 | Core E, docks, bay, Kaiko Bridge |
| 4 | Tekko Yard, beach W, ocean | RB7, beach E, R5, U3 | Yotsukado X1, south tunnel A | R6, south tunnel B, forest E |

## 6. Stages M0–M6 (separate from game Phases 10/12; visual polish waits for game Phase 12)

**M0 – Prep and survey.** Done 17 Dec (`Docs/m0-report.md`, `Docs/map-streets.md`).

**M1 – Greybox.** Acceptance: every road and route drives end to end, and the mini map, dealerships and Marketplace work.
1. **Move the old map** to `ServerStorage.OldMap`, as in section 4.
2. **Terrain:** Terrain Editor → Import, using `heightmap_16bit.png` (fallback 8-bit) and `colormap.png`, both 2,375 px (1 px = 4 studs). Region: Position (0, 460, 0), Size (9500, 1000, 9500), so black = Y −40 and white = Y +960.
   - Check the 5 junctions RB3, RB5, K1, SUMMIT and X1 by raycast: each must be within ±3 studs of `markers.json`. If they're off, adjust Position Y.
3. **Road builder:** write it as `Assets/City/Map/Tools/BuildRoads.luau` (Luau, run in edit mode) and run it.
   - **Segments:** consecutive points become anchored Asphalt slabs. The slab top sits at point Y. Slabs are 2 thick and 4 longer than their step, so bends have no gaps. Merge runs where the heading changes by less than 1°. `closed=true` joins the last point to the first.
   - **elevated:** Concrete deck 4 thick, 6×6 pillars down to the terrain every ~150 studs, and 1×3 deck walls.
   - **bridge:** deck plus walls. Kaiko gets 2 towers, at ¼ and ¾ of its length.
   - **tunnel:** road plus 2 walls plus a roof (24 clear). Carve the terrain to Air inside only; never add terrain above the original ground. Where the terrain cover is under 5 studs, build an open cut with retaining walls (no roof) and a portal face where the cover starts.
   - **Touge:** 0.8×3 Metal `GuardRail` on both edges wherever the road sits more than 6 above the terrain beside it.
   - **Junction tops:** the road whose class is higher (highway > pass/Skyline > arterial > connector > local) sits 0.02 higher, so the surfaces don't flicker.
   - **Report:** part count per folder, plus the length of `MapService`'s JSON (target under 200 KB). If it's over, merge more.
4. **Markers** (make them the same way as `tools/BuildCity.luau`; read its `marker()` and plot code first):
   - **`dealership_plots`** (25) → `DealershipPlot`, 110×1×120, attributes `PlotId` and `District`, tag `DealershipPlot`, `CFrame.lookAt(pos, pos + look)`. Plot ground = `pos.Y`; use the same marker height offset above the ground as BuildCity. The 11 `dealership_plots_after_osm` come in M3.
   - **`car_spawn_points`** (48) → `CarSpawnPoint`, 8×1×16, attributes `District` and `RoadKind`, tag `CarSpawnPoint`, `CFrame.lookAt(pos, pos + look)`.
   - **`spawns`** (35) → `HomeSpawn` markers with attributes `Area` and `Home`. Don't change spawn code; list what moving player spawns from dealerships to homes would need.
   - **Junctions:** BillboardGui labels. **Race starts:** chequered pads.
5. **Tool patches (minimal, `tools/` only):**
   - `BuildDealerships.luau`: the constant `GROUND` becomes per-marker (plot ground = marker Y minus BuildCity's marker offset). Nothing else changes. Run it.
   - `BuildMarketplace.luau`:
     - Set `CENTER` and `LOT_TOP` from `markers.json` `marketplace`, and make every absolute Y an offset from `LOT_TOP`.
     - The builder must create the `ParkingLot` part (600×1×400, top = `LOT_TOP`; size from markers.json) in `City.Roads` first.
     - Delete the Driveway/RoadSign lines: entry is by `market_access` on the west edge.
     - Keep `Spots`/`MarketSpot1..24` as they are. Run it.
6. **Test drive** with an existing car. Check:
   - widths;
   - grades;
   - hairpins (K1, K2, K4, hill climb, both Skyline descents);
   - ring ramps;
   - Kaiko and Kumo bridge clearance;
   - mini map;
   - one dealership and the Marketplace.

   Log the results in `Docs/test-drive.md` and take 4 top-down screenshots for `Assets/Previews/`.

**M2 – Junction pass.** Build these from Junction Plan v1. Acceptance: every junction works in every direction.
*M1 signed off by the owner 19 Dec 2026 (data v4.10). B3/B4 bridge decks were done in M1. M2 runs in three steps:* **M2a** at-grade junctions (RB1–RB7, HC, X1; no data change), **M2b** underpasses U1–U7 (data: highway cut at U3/U7), **M2c** interchanges IC1–IC3 (data: ramp centrelines).
- IC1 trumpet, IC2 diamond, IC3 directional.
- U1–U7 underpasses. U3 and U7 are at grade in the data, so lower the highway about 20 there.
- X1 Yotsukado.
- RB1–RB7 roundabouts, 200 studs across (RB3 280).
- HC on Hakuren Rd.

**M3 – OSM districts + prototype street.**
- BlenderGIS: import Shinbaya Core (~1 km) and Kirigaoka. Scale 3.57; tiles of 2,048 studs or less; buildings as boxes first; remove real names and brands.
- Join the imported streets to the ring frontage road and the gates (U1, U4–U6, Kirigaoka links).
- Add the 11 remaining plots, plus the core and Kirigaoka car spawns, and move R2/R3 onto real streets.
- Ginmon uses the Street Plan layout (OSM optional).
- Build the prototype street Ginmon Dori: road, kerbs, sidewalks, 2–3 buildings, sakura, lights, signals, signs, markings, and a day/night test. The owner approves it before anything scales up.

**M4 – Buildings and district streets** (Street Plan v1). Modular buildings with variations; detail by region (core highest).

**M5 – Vegetation and street furniture.** Sculta props in 3 tiers (hero, standard, distant), each mesh reused, scattered by zone.

**M6 – Lighting, atmosphere, optimisation** (game Phase 12). Optimisation checks run at every stage.

## 7. Rules
- Inspect before changing. Never overwrite game systems or assets.
- Build in small steps. End each stage with a summary and screenshots, then wait for approval.
- Nothing is "Roblox-ready" until it's tested in Studio.
- Document scale, pivots, export settings and naming in `Assets/City/Map/Docs/`.

## 8. Data notes
- **v4.12 (M2a review, 19 Dec):** level platforms where roads climb through a junction: every road sample within the platform radius is set to the junction height (RB1 71.5 within 140, RB4 219.1 within 150, RB5 261.4 within 160, HC 197.0 within 120) and the roads are re-graded outside it, so BuildJunctions can build them flat (`LEVEL = true`). The hill climb starts level on the HC platform. The `hakuren_hillclimb` race start moved off RB5's island onto the hill climb, 160 studs from HC. No car spawn inside an at-grade junction (the one in HC's mouth moved). `r1_access` starts 220 studs east of RB6 (was on its rim). Same 124 roads, 24 dead ends, 48 car spawns. (v4.11, the waterfall rebuild, was dropped.)
- **v4.13 (owner hand drive of M2b2, 20 Dec):** final vertical-curve pass on every ground road (LP solve): grade changes by at most about 2.5% per 16 studs. Shared samples (mouths, crossings, landings, T-approaches, deck/bridge/tunnel joins) are held fixed. Platforms shrunk to ring/box + 5 (RB1 105, RB4 105, RB5 115, HC 66). Heights moved up to 13 (kita_1); 39 of 123 roads by more than 0.5, so the terrain is re-imported. New `meta.street_zones` (9 town-grid boxes): rural `local` lanes get guard rails, town streets do not. Same roads, spawns, plots and markers (some Y values changed: J1 −2.5, plot 18 −2.8).
- **v4.14 (M2c, 20 Dec):** every planned junction is in the data (see `meta.grade_separations`). New class `ramp` (36 wide, 6%): ic1_ramp (spur side → Kagero Pass east; no loop needed), ic2_n/ic2_s (Central Ave, extended under the ring, up to the deck on its inner side), ic3_n/ic3_s (minato_link now ends at a split at +48), u3_nw/ne/sw/se (slip ramps). U3: highway dips 16, Market St +5 on a short bridge, continues to the beach. U7: Beach Rd dips 22 under a short highway deck; sf_1 leaves the highway 240 east. `markers.signals` (3 signal junctions). D15 moved north on Beach Rd; plots never sit beside a dip. sakura_coast is now 3 pieces.
- **v4.15 (M2d cleanup, 20 Dec):** U3 slip ramps leave Market St at a shallow angle (signals moved). Ramp profiles fixed in data (IC2 level 210 before the ring, Minato Link straight 6% to the split, IC3 and IC1 continue their parent deck's grade with vertical curves). Grade-separated crossings no longer pin each other in the ease pass. outer_loop chains the highway pieces. Terrain changes are local (IC1, U3, U7): `Data/terrain_patch_v415.json`, no import needed.
- **v4.16 (M3a, 20 Dec): Ginmon from OpenStreetMap** (owner: real Ginza, Tokyo, turned 51 deg; every real street in the crop kept, side streets 28 wide for chases; names made up). New alleys gm_suzu, gm_kasumi, gm_tsukimi, gm_hoshi, gm_hotaru (E-W) and gm_akane (N-S); ginmon_x2, alley_g1, alley_g2 removed; ginmon_dori and ginmon_back 64 wide; midtown_3 shortened; D07 moved; signal Ginmon_Crossing (scramble). Also the three M2d data fixes (ic1/ic3 heights, U3 north ramp starts). Terrain: `Data/terrain_patch_v416.json`.
- **v4.17 (M3b, 21 Dec): Shinbaya Core from OpenStreetMap** (owner: real Shibuya, north up, 798 m square on the scramble crossing; every street kept, avenues 64 / main 48 / side 28; Route 3 expressway not copied: ring_cross covers it). 150 streets sb_000-sb_149 (data in Tools/data_shinbaya.json), the Ring Inner Road sb_ring (48, closed) collecting every street end and the 7 gates, links sb_u5 / sb_u4 / sb_dock. Plots D26-D31 (existing ids unchanged), 6 car spawns, signal Shinbaya_Scramble. **No rails on roads inside street zones** (owner, 20 Dec). Terrain: Data/terrain_patch_v417.json.
- **v4.18 (M3c, 21 Dec): Shinbaya Scramble at life size** (owner: big enough for a clean car meet): markers.scramble_plaza, 200 x 200 level at +15.0, every road within 150 of it level; zebra on all arms and both diagonals; signals and lights outside; no pillar or prop inside. New south arm sb_scr_s; sb_011 and sb_033 removed; closed-loop seams tied (sb_ring). Terrain: Data/terrain_patch_v418.json.
- **v4.19 (M3d, 21 Dec): Scramble Ring** (owner: no expressway over the scramble; an elevated roundabout with open sky over the square and a parking balcony): Ring Cross split into `ring_cross` (north) and `ring_cross_s`; new closed `scr_ring` (50 wide, one way, deck 75) on r 189–239 around the square; balcony r 165–189 at 75; nothing above the square inside r 165; pillars only at markers.scramble_ring.pillar_spots; glass railing plus an invisible 40-high crash wall on both ring edges. sb_031 removed, south arm sb_scr_s runs on to new sb_scr_sw; sb_006/007/037/046 ends joined in the data. Terrain: Data/terrain_patch_v419.json.
- **v4.10 (owner, 18 Dec):** Ryusei Falls now has a source: a small spring pool high in the western range (+462) and a narrow stream (about 16 studs) tumbling down the mountainside to the falls lip (+215, a 5-stud notch in the 220 cliff top). `markers.json` → `waterfall.spring` and `waterfall.stream` (31 points, bed heights, downstream). Road fixes from M1h: a snapped road start no longer folds back (hz_w1, hanamori_rd); a road end heading into an OSM zone is kept and gets a barrier, never trimmed (dockside is back, central_ave runs on past ring_frontage to a barrier under the ring). 24 dead ends.
- **v4.9 (M1g items):** a road end now snaps onto the centreline of the road it meets (no 6-stud gaps, no overshoot); a raised deck or tunnel overhead no longer counts as a connection (only its own end does). So central_ave and circuit_rd reach ring_frontage, midtown_1 reaches market_st, docks_rd starts at the quay junction, and dockside and both kirigaoka_gate ends are `osm_stub`. midtown_2 starts where Ginmon Dori ends (no more running beside it); torii_lane now leaves the lake loop's NE side and meets Shrine Rd at an angle (no side-by-side join); r7_access starts on market_st; hz_e3 and kirigaoka_n removed. 124 road pieces, 21 dead ends.
- **v4.8 (owner test drive, 18 Dec):** no open road ends. Every ground road end now touches another road: 55 ends were extended straight to the next road (≤ 300 studs) or trimmed back to their last crossing. The 20 that can't connect are in `markers.json` → `dead_ends`: `turnaround` (cul-de-sac pad) or `osm_stub` (barrier; the road continues into an OSM zone in M3, incl. the south tunnels' north portals). Fixes: K4 now ends ON Kagero Pass (was 62 studs short and 22 higher); Minato Link starts on the ring's east side (was inside the corner); S-curve hooks removed (ring_frontage, midtown_n1, hz_w3); circuit_rd no longer cuts through the central circuit (circuit_w + circuit_rd links); quay_rd bends into Docks Road at both ends; drift_spur, farm_link, alley_g3 removed; fm_1 stops at farm_lane_s (clear of the Ginmon UG ramp); hz_s1 stops short of the Kurogane portal. 126 road pieces, about 218,700 studs.
- **v4.7:** level approaches at T-junctions: a road ending on another is pinned to that road's surface out to (other half width + 0.75 × own width), at most a few points (fixes the 2.79 raised corner at shrine_rd_2/skyline_shrine and similar steep or acute approaches; 88 approaches).
- **v4.6:** fixes from M1e: `drift_spur` removed (a copy of `drift_access`); `midtown_n2_br1` shortened to 112 studs (only the Ginmon cut); `sakura_lane` now leaves the lake loop at a right angle (no acute split). The Ryusei Bridge deck arches 8 studs (16–18 above the river, was 8–10). 127 road pieces.
- **v4.5:** Street Plan v2: 20 more streets outside the OSM zones (Hanazono around the lake, Kita North, Tunnel Hill, Hanamori residential grid, Sakura Forest Drive and Kaiko View Road south of the coast highway, Hanamori II, farmland): 128 road pieces, about 222,900 studs. The river now starts at Ryusei Falls (`markers.json` → `waterfall`): a plunge pool with a 75-stud cliff behind it, north of the Ryusei Bridge. The river channel is 10 studs deeper so the bridges clear it (Ryusei 8–10, Lake Inlet 14–18).
- **v4.4:** where two roads end at the same point, both now share one level landing (no step). Ginmon UG starts at x −2850 (was −2336), so Nishi St crosses over the covered part; Midtown Avenue East crosses the east portal cut on a short deck (`midtown_n2_br1`). 108 road pieces.
- **v4.3:** City Street Plan v1 streets added (Kita, Midtown, Ginmon, Nishi, drift car parks, Docks quay + 4 piers, Tekko Yard): 106 roads, about 190,600 studs. New class `alley` (28 wide, 12%). Water crossings split into bridge pieces: `shrine_rd_br1` (Ryusei Bridge, B3), `lake_loop_br1` (Lake Inlet Bridge, B4), `pier_1_br1`–`pier_4_br1` (flat pier decks). Tunnels: 24 clear, road at ground −34 (8 cover), 8% portal ramps; the v4.2 terrain raise over tunnels is gone (no berms). `ginmon_ug` now ends at the ring frontage road (U4). Junction mouths are pinned flush: a road meeting another takes that road's height across its whole width.
- **v4.2:** the ridge circuit now follows the ground (+455 at the `ridge_link` junction down to about +340 on the far side, max 10%) instead of sitting flat on a raised plinth. The Marketplace lot is 600×400, centre moved 80 studs south, so the Kurogane tunnel no longer runs along its edge. Terrain over every tunnel has at least 9 studs of cover, except under the city roads that cross them (M2).
- **v4.1:** the ridge circuit moved about 135 studs south, off the Skyline. It's flat at +455 and joined to the Skyline by `ridge_link`. `torii_lane` now meets Shrine Rd at a right angle. There are 62 roads, and no ground roads run side by side at different heights.
- **K3 dropped:** no safe room between the ridge circuit and the pass. The hill climb starts at HC on Hakuren Rd. RB5 has 3 arms.
- **Kirigaoka** sits on a hillside, about +30 to +270.
- **Bridge ends:** these are expected where roads meet water: Kaiko south abutment, B3 Ryusei (Shrine Rd), B4 lake inlet (lake loop). B3 and B4 need short bridge decks in M2.
- **Shinbaya Core and Kirigaoka** have no plots or car spawns until M3.
- **v4.20:** Kirigaoka is built from OpenStreetMap (Yanaka): 139 streets `kg_*`, park and temple grounds, dealership plots D32–D36, homes R2/R3 on real streets. The hillside is reshaped to about 11% at most; 11 older roads moved with it. `Tools/data_kirigaoka.json` holds the street layout. This replaces the earlier notes that Kirigaoka has no plots or spawns.
- **v4.21:** Kirigaoka cleanup: 35 redundant links dropped, 6 fold-backs cut (104 `kg_` roads), street heights solved in one pass with level junction landings.
- **v4.22:** Kirigaoka lies in one plane (8.3%). Streets, ground tiles and the ribbons that join older roads are built by `BuildKirigaoka.luau` from `Data/kirigaoka.json`; BuildRoads skips them.
- **v4.23:** Kirigaoka finished: street corners rounded and filled, verge outside the loop, lot walls, new Hakuren link, RB5's ground level again, terrain crumbs (spikes) removed.
- **M4a (22 Dec):** Kirigaoka building layout approved. Positions in `Data/kirigaoka_buildings.json`, built by `BuildKiriBuildings.luau` from models in `ServerStorage.KiriKit`. Layout made by `Tools/kirigaoka_layout.py` (run in chat, paths there are the chat workspace's).
- **M4a, data v5.2 (22 Dec, late):** four parking lots (owner): A in M008, B in M003, C in M026, D in M024, in the hill's plane.
- **M4b, data v5.4 (23 Dec, approved):** temple terraces (level with their highest corner, nothing cut), three enclosed temple courts (walls, flagstone paths, gravel, beds, sand gardens, ponds, lamps), pagoda in M011 at (2668, -2303). M008's and M028's shortcuts moved off the pads of D36 and D32; lantern strings on kg_014 moved off the doors. Made with `kirigaoka_temples.py`, then `kirigaoka_courts.py`. **v5.5:** paths kept clear of the court walls (`kirigaoka_courts_fix.py`).
- **M5, data v5.6 (23 Dec):** the district is built in areas A (middle), B (west), C (east), chosen with `AREAS`. Lamps, lantern strings and vending machines for all larger streets, smooth path in front of the pagoda with its steps on the west (`kirigaoka_district.py`). Player-home lots stay empty. **v5.7:** lamps, lantern poles and vending machines checked against the real asphalt (round corners included) and the real doors (`kirigaoka_lamps.py`). **v5.8:** wooden fence line behind all houses, open at shortcuts (`kirigaoka_fences.py`).
- **M6a, data v5.9 (23 Dec):** Kaiko Bridge model (`BuildKaikoBridge.luau`; BuildRoads skips its towers, abutments and side walls), house windows glow only at night, five small fixes (`kirigaoka_fix_v59.py`).
- **M6a2 (23 Dec):** 52 bars between the shore cables and the deck (`BuildKaikoBridge.luau`); bay and sea raised from −32.5 to 0 (`RaiseSea.luau`, run again after every terrain import).
- **M6b, `docks.json` v2 (23 Dec):** paved container yard from Pier 2 to Pier 4 (305 containers, rows approved by the owner), one ship, two `Quay_Crane`, eight warehouses west of Docks Road (three drive-through ones in a row), straight quay wall, closed edge (`BuildDocks.luau`; layout by `docks_layout.py` and `docks_warehouses.py`). Task: `Docs/NEXT.md`.
- **M4 Shinbaya, `shinbaya_buildings.json` v1 (23 Dec, layout approved):** 1,296 buildings from 11 models (`Docs/SHINBAYA_BUILDINGS.md`), made by `shinbaya_layout.py`. Not built yet. Owner: soft shop light instead of white; roads between the buildings come after the buildings (68 entrances are kept free).
- **M6c, `docks.json` v3 (23 Dec):** the whole waterfront, z 206 to 2724, on sloping paving: two more yards, seven more warehouses, second ship, two more cranes, petrol station in the open beside the containers at Pier 2; owner: no trees at the docks (`docks_ends.py`, run after `docks_warehouses.py`). Task: `Docs/NEXT.md`.
- **Rule (owner, 23 Dec):** every petrol station stands on a really clean, paved forecourt in one piece (`forecourts` in `docks.json`).
- **M4d, `shinbaya_buildings.json` v2 (23 Dec):** neon colours, 2,036 small signs, 329 lamps, station pad, plot for the lattice tower at (1692, 2300) (`shinbaya_block.py`, run after `shinbaya_layout.py`'s v1). Test block of 103 buildings round the crossing with `BuildShinbaya.luau`. Task: `Docs/NEXT.md`.
