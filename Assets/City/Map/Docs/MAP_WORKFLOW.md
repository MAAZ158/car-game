# Map v2: how the map is made (workflow, data, tools, status)

A self-contained overview of the new map for the Roblox car game: what it is, how it is produced, how it is
built in Roblox Studio, how it is checked, and where it stands. State as of **22 Dec 2026, data v4.23, stage M3h**
(branch `map-v2`; not yet driven by hand).

All sizes are Roblox **studs**. Y is height, **north is −Z**. Images are in `Assets/Previews/` and are linked below
with paths relative to this file.

---

## 1. The map in one paragraph

A 9,500 × 9,500-stud island, centred on the origin (X and Z from −4750 to +4750), for a car game about owning
dealerships, stealing and chasing cars. The mountains are in the north: a touge pass, the Skyline ridge road, a hill
climb, a summit car park at +721 and a mountain lake. The city is in the middle and south, at +15 to +40: a core
district, Ginmon, Nishi, Midtown, Kirigaoka on a hillside, Hanamori, docks with 4 piers, Tekko Yard and the Marketplace.
There is a raised ring road (+75 deck), a coast highway along a beach in the south, a bay crossed by the Kaiko Bridge,
4 tunnels and a river that starts at Ryusei Falls. The data has 126 road pieces (about 218,700 studs of road), 25
dealership plots, 48 car spawn points, 35 home spawns, 36 named junctions, 7 race starts and one Marketplace lot.

![Data preview: top-down plan of the roads over the terrain](../../../Previews/2026-12-17_map-m1e/data_preview_topdown.jpg)
*Top-down plan from the data (`Data/preview.png`, downscaled): roads drawn over the terrain colour map.*

![Whole map in Studio after M1e](../../../Previews/2026-12-17_map-m1e/map_overview.jpg)
*The built map in Studio, from high above the south coast looking north (M1e). Fog was off for this shot. The coloured
arrows are Studio's editor gizmo, not part of the map.*

---

## 2. Who does what

| Role | Works in | Produces |
|---|---|---|
| **Owner** (game developer) | Roblox Studio, GitHub | Decisions, approvals, terrain import (a manual Studio dialog), test drives, File > Save |
| **Map Claude** (chat) | Python in chat (`Tools/gen.py`, `Tools/preview.py`) | The data: `roads.json`, `markers.json`, heightmap and colour PNGs, `MAP_BRIEF.md`, the next task in `Docs/NEXT.md` |
| **Claude Code** (on the owner's PC) | Roblox Studio through the Studio MCP, git | Luau build tools, the built place, the gate measurements, screenshots, `PROGRESS_ASSETS.md` entries, commits |

The map Claude never touches Studio, and Claude Code never edits the data or runs the Python. They talk through the
repo: the map Claude pushes data plus a task (`NEXT.md`) to `map-v2`; Claude Code pulls, builds, measures and pushes
a report (commit + progress entry + previews). The map Claude reviews it and writes the next task.

---

## 3. The loop, step by step

```
 map Claude (chat)                     Claude Code + Studio (owner's PC)                 owner
 ─────────────────                     ─────────────────────────────────                 ─────
 gen.py → roads.json, markers.json,
 heightmap_16bit.png, colormap.png
 + MAP_BRIEF.md + Docs/NEXT.md
        │ push to map-v2
        ▼
                                       0. git pull; check the brief's version line;
                                          back up the place (.rbxm); load the JSON
                                          into ServerStorage.MapV2Data
                                       1. Terrain:Clear() ─────────────────────────►  Terrain Editor > Import
                                                                                      (PNG, Position 0,460,0,
                                          raycast check of 5 junction heights ◄────    Size 9500,1000,9500)
                                          (|Δ| ≤ 3 or STOP)                           "terrain done"
                                       2. change the build tools (minimal diffs)
                                       3. build ONCE: BuildRoads → BuildMarkers →
                                          BuildDealerships → BuildMarketplace
                                          (→ BuildWaterfall → BuildJunctions)
                                       4. gates (measured by raycasts, see §7)
                                       5. screenshots → Assets/Previews/<date>_map-<stage>/
                                       6. PROGRESS_ASSETS.md entry, commit, push ──────►  File > Save in Studio
        ◄────────────── review the report; fix data problems; next NEXT.md
```

Rules that shape the loop:
- **One place only.** Map work happens in the copy place `CarGame_MapV2` (id 101347881120570), never in the live game.
  The old map is kept in `ServerStorage.OldMap` and is never deleted.
- **Backup before every batch** of edits: an `.rbxm` export in `G:\roblox games\car-game-backups\`.
- **Fresh terrain, single build.** BuildRoads carves and fills terrain (tunnel cuts, skirts beside roads). Running it
  twice on the same terrain erodes tunnel cover and hides the drops that decide where rails go. So every stage clears
  the terrain, the owner re-imports it, and the builders run exactly once.
- **Game code (`src/`) is never edited** by map work. `tools/` (the old game's builders) get only small, named patches.
- Every step leaves a dated entry at the top of `Assets/PROGRESS_ASSETS.md`, preview images, and a pushed commit.

---

## 4. Files

```
Assets/City/Map/
  MAP_BRIEF.md            the brief: fixed decisions, widths, grades, heights, stages M0–M6, data version notes
  Data/
    roads.json            every road: centreline points, class, mode, width          (committed)
    markers.json          plots, spawns, junctions, race starts, Marketplace, waterfall (committed)
    heightmap_16bit.png   terrain heights, 2,375 px (1 px = 4 studs)                   (committed)
    heightmap_8bit.png    fallback                                                     (committed)
    colormap.png          terrain materials/colours                                    (committed)
    preview.png           top-down check image                                         (local only)
  Tools/
    gen.py, preview.py    data generator and preview (run only by the map Claude, in chat)
    BuildRoads.luau       roads, decks, tunnels, rails, terrain conform
    BuildMarkers.luau     plots, car spawns, home spawns, junction labels, race starts
    BuildWaterfall.luau   Ryusei Falls (greybox)
    BuildJunctions.luau   M2a/M2b: roundabouts RB1–RB7, HC, X1, underpass dressing, signals, ramp signs;
                          M3a: the scramble crossing and Ginmon's kerbs, pavements and stop lines;
                          M3b: the same for Shinbaya (Shinbaya_Streets), Town_Kerbs where rails were removed
    BuildScrambleRing.luau  M3d: the Scramble Ring over Shinbaya Scramble (deck, balcony bays, glass railings, invisible
                          crash walls and lids, pillars, lights); BuildRoads skips scr_ring when the markers have scramble_ring
    BuildKirigaoka.luau      M3g/M3h: Kirigaoka's streets, corner fills, ribbons, ground tiles, verge and lot walls, all in
                          one sloping plane; ends with a sweep of nearly empty terrain voxels
    BuildKirigaokaPark.luau  M3e: paints Kirigaoka's park and temple grounds, plants the park trees
    ImportKiriKit.luau    M4a/M4b: adds the missing models to ServerStorage.KiriKit (20 finished models) and makes the KiriFlagstone
                          material; run before BuildKiriBuildings
    BuildKiriBuildings.luau  M4a/M4b: Kirigaoka's buildings, garden walls, lamps, middles, shortcuts, parking lots, temple courts; STREETS and
                          MIDDLES choose which (now only kg_014 and six middles)
    RaiseSea.luau         M6a2: fills the bay and the sea up to Y 0; run after every terrain import
    BuildKaikoBridge.luau  M6a: the Kaiko Bridge model from ServerStorage.MapKit, its lights, the map's deck hidden; run after every BuildRoads run
    BuildDocks.luau       M6b: Minato Docks (yard, containers, warehouses, cranes, ship, quay wall) from Data/docks.json and ServerStorage.MapKit;
                          clears the bank at the quay, so run it after RaiseSea and after every BuildRoads run
    ImportShinKit.luau    M4d: adds the missing models to ServerStorage.ShinKit (Shinbaya's 13 buildings and 13 signs); run before BuildShinbaya
    BuildShinbaya.luau    M4d: Shinbaya's neon buildings, signs and lamps from MapV2Data.Shinbaya1, 2; RADIUS = math.huge builds the whole district, 600 only the test block
                          round the crossing. A rerun replaces City.Shinbaya
    LevelPlots.luau       M3b: run after BuildDealerships; clears ground over each plot pad, skirts under its edges,
                          paves a driveway to the road (tagged MapV2Plot, replaced on a rerun)
    ApplyTerrainPatch.luau  M2d: writes a small terrain change from the data, without a new import (in 512-stud tiles)
                          (BuildRoads and BuildJunctions have an ONLY list for a partial rebuild; empty = the whole map.
                          BuildRoads also has RAILS_OF (rebuild only those roads' rails) and PILLARS_OF (only their pillars
                          inside GROUND_BOXES). No guard rails on samples inside meta.street_zones, except ramps and highways.)
    LevelBanks.luau       M2d2: levels the ground behind open tunnel and underpass walls; run it last
  Docs/
    NEXT.md               the current task, written by the map Claude
    test-drive.md         checkpoints for the owner's drive, with teleport snippets
    m0-report.md, map-streets.md   survey of the old map (M0)
    MAP_WORKFLOW.md       this file
tools/BuildDealerships.luau, tools/BuildMarketplace.luau   old game builders, patched to read map v2 markers
Assets/Previews/2026-12-17_map-m1a … m1e/                    screenshots per stage
Assets/PROGRESS_ASSETS.md                                    the log, newest first
```

---

## 5. The data

### Coordinates and terrain
- Map 9,500 × 9,500, centre (0, 0). Plan coordinates convert as `X = x·7.91667 − 4750`, `Z = y·7.91667 − 4750`.
- Terrain import region: Position (0, 460, 0), Size (9500, 1000, 9500). Black = Y −40, white = Y +960. Sea level 0.
- Roads, plots and the Marketplace lot are already carved into the heightmap, so the terrain fits the road heights.

### `roads.json` → `roads[]`
| Field | Meaning |
|---|---|
| `id`, `name` | e.g. `kagero_pass`, "Kagero Pass" (names are original placeholders) |
| `cls` | `highway` 80, `elevated` 70, `pass` / `skyline` / `arterial` / `connector` / `circuit` 64, `local` 48, `exit` / `hillclimb` 36, `alley` 28 |
| `mode` | `ground` (90+), `bridge`, `tunnel`, `elevated` |
| `width`, `lanes` | studs; 4 lanes at width ≥ 64, otherwise 2 |
| `max_grade`, `achieved_grade` | grade limit for the class and the real maximum (highway 6%, pass 8%, Skyline/local 10%, exits 12%, hill climb 14%) |
| `closed` | the last point joins the first (loops) |
| `points` | `[x, y, z]` road-surface centreline, a point every ~16 studs |

A road is split into pieces where its mode changes, e.g. `shrine_rd` (ground) → `shrine_rd_br1` (bridge, the Ryusei
Bridge) → `shrine_rd_2` (ground). Pieces that continue each other share an end point.

### `markers.json`
`spawns` (35 home spawns), `dealership_plots` (25; 11 more come in M3), `car_spawn_points` (48), `junctions`
(36 named points such as RB1–RB7 roundabouts, IC1–IC3 interchanges, U4, X1, K1, HC, SUMMIT), `race_starts` (7),
`race_routes`, `marketplace` (lot centre, top height, 600 × 400), `waterfall` (top, bottom, width, `spring`, `stream` points), `dead_ends` (24 road
ends that connect to nothing: `turnaround` or `osm_stub`).

---

## 6. The build in Studio

The JSON is loaded into `ServerStorage.MapV2Data` as StringValues (`Part1..n` for roads, `Markers1..n` for markers).
Each builder is a Luau ModuleScript run once in edit mode. It removes only what it built before, using tags.

### Output layout (the mini map reads the first three folders)
| Folder in `workspace.City` | Contents |
|---|---|
| `Roads/` | ground and tunnel road slabs (part name = road class), the Marketplace `ParkingLot`; attribute `RoadId` |
| `Expressway/` | bridge and elevated decks (`Deck`, `Ramp`), piers, deck walls, towers; also junction pads, curve wedges, turnaround pads and barriers, which the mini map doesn't draw |
| `Touge/` | mountain roads (`TougeRoad`), `GuardRail` |
| `Plots/`, `SpawnPoints/`, `Markers/` | dealership plots, car spawns, home spawns, junction labels, race starts, the waterfall |

### BuildRoads: what it does
1. **Slabs:** consecutive points become anchored Asphalt slabs, 2 thick, with the top at the point height. Points on a
   straight run are merged (heading within 1°), so the 124 road pieces become about 10,500 parts.
2. **Junction mouths:** where two roads at the same level overlap, one yields. A road that ends inside another (a T)
   yields to it; at a crossing the lower class yields. Since M1e, where roads *end* at the same point, the lower
   class yields and a straight-through pair wins over a branch. The yielding road is cut at the other road's edge,
   takes its height there, and blends the height change over 40 studs with banking. The result is one flush surface.
3. **Decks:** concrete decks with side walls, piers about every 200 studs (Kaiko Bridge has two towers instead),
   kerbs at the outer ends of the pier decks. Where a deck meets the ground (a "foot") it is flush, and the walls
   stop 8 studs before it.
4. **Tunnels:** 24 clear. Where the ground above has at least 5 studs of cover it gets walls and a roof and only the
   inside is carved. Where it doesn't, it's an open cut with retaining walls and a concrete portal face where the cover starts.
5. **Rails (M2b3):** metal guard rails 1 stud outside the paving on both edges of every ground road, except alleys and `local` streets inside
   a town grid (`meta.street_zones`). At wide corners the rail moves out with the paving. They stay open at junction mouths (only on the side where
   the other road joins), dealership plots, the Marketplace, car spawns, turnaround pads and barriers. BuildJunctions adds a rim rail round
   RB1–RB7, HC and X1, open at each arm. Rails go in `Expressway/`, because the mini map draws every part in `Roads/`.
6. **Terrain conform:** fill under roads that float, clear terrain that pokes through, and a 12-stud skirt at road
   height beside ground roads, then a 24-stud slope down to the natural ground. A skirt block is skipped
   where another road lies inside its column, so a higher road never buries a lower one.
7. **Curves and ends (M1g):** wedges fill the outer side of each bend, so the road edge has no sawtooth. Where roads end at
   one node, a junction pad fills the corner (round, or square at a right-angle turn since M1h). A dead end gets a turnaround pad (2 × the road's width) or, where a
   street will continue later, a row of barriers with a "Road opens soon" sign.
8. **Terrain sweep (M1h):** last of all, the terrain over every road surface is measured and cleared again until nothing shows
   (at most 5 passes), because one clear leaves partly filled voxels at the edges.
9. **Corner patches (M1i):** where a road joins another at a shallow angle, its strip carries on under the other road's edge,
   so no part of the lane stays unpaved.
10. **Smooth joints (M2b2):** where two slabs can't meet flush (a bend on a slope, a banked mouth), that stretch is a strip of
   wedges (`RoadStrip`) sharing its neighbours' end edges, so the surface is continuous. Its slab stays just below for the mini map.
   `SURFACE_ONLY = true` rebuilds all this without touching the terrain.

The other builders: **BuildMarkers** (plots 110×120, car spawns, home spawns, labels), **BuildDealerships** (25 dealership
buildings on the plots), **BuildMarketplace** (hall plus 24 car spots on the lot), **BuildWaterfall** (two textured
water sheets, mist and a looping sound; since M1i also the mountain spring and stream above the falls: cascades where the
bed drops more than 6, see-through flow strips between them).

---

## 7. How each stage is checked (the gates)

Every number comes from raycasts and overlap queries in the built place, not from the data.

| Gate | Method | Target |
|---|---|---|
| Terrain height | ray down at RB3, RB5, K1, SUMMIT, X1 vs `markers.json` | \|Δ\| ≤ 3 |
| Junction step | 4-stud grid within 80 studs of every junction and road-end mouth; top faces of ground slabs only; height step between neighbours with the grade removed | ≤ 0.5 |
| Surface lips (M2b2) | every road, every stud, at the centre and 4 studs inside both edges; height change that neither surface's slope explains | ≤ 0.10 |
| Rails on roads | every `GuardRail` tested for overlap with road slabs | 0 |
| Feet | deck top vs ground-road top where they meet | \|Δ\| ≤ 0.2 |
| Tunnel cover | covered vs open-cut length per tunnel | reported |
| Edge dents | ground 4 and 12 studs outside each road edge, every 64 studs; dent = more than 4 below the edge | ≤ 2% |
| Poke-through | terrain above a road point | ≤ 0.5% |
| Floating | road point more than 2 above the terrain (tunnels and overpasses excluded) | ≤ 1% |
| Dealerships | collidable dealership parts overlapping road parts | 25 built, 0 overlaps |
| Marketplace lot | parts touching the lot | only `market_access` |
| Open ends | every road end touches another road at its level, a turnaround pad or a barrier row (BuildRoads report) | 0, except the 4 pier ends (kerbs) |
| Curve joints | widest gap along the outer edge between consecutive slabs | ≤ 0.5 |
| Pillars / terrain on decks | deck pillars overlapping a ground road; terrain above a deck | 0 / 0 |
| Mini map | size and chunk count of `MapService`'s map JSON at server boot (playtest) | reported; no limit since it is split into chunks (18 Dec) |

---

## 8. Stage history

| Stage | Data | What happened | Key results |
|---|---|---|---|
| M0 | — | Survey of the old map; the copy place set up | `Docs/m0-report.md`, `Docs/map-streets.md` |
| M1a | v4.0 | Old map stored, terrain imported, first road build; then terrain conform, bridge piers | `f544a07`, `43c6a02` |
| M1b | v4.0 | Markers, 25 dealerships, Marketplace, boot test with the mini map | `cf3f7ce` |
| M1c | v4.2 | Ridge circuit follows the ground; Marketplace moved clear of the Kurogane tunnel | `2924ae7` |
| M1d | v4.3 | City streets, water bridges, alleys; junction mouths, rails outside the edge, flush feet, tunnels 24 clear, edge skirts | junction step FAIL: 149 pairs > 0.5 at 26 places, max 4.23; all other gates pass. `cefa437` |
| M1e | v4.5 | Street Plan v2 (+20 streets), Ryusei Falls, shared-node landings, water-side rails | junction step FAIL but better: 80 pairs (0.05%) at 23 places, max 4.23; all other gates pass. `c29e0f8` |
| M1f | v4.6 | drift_spur removed, shorter U4 deck, sakura_lane at a right angle, Ryusei Bridge arched; skirts no longer bury a lower road (kn_1); city rails out of `Roads/` (mini map limit); test-drive checkpoints 20–21 | junction step FAIL: 66 pairs (0.04%) at 21 places, max 2.79 (shrine junction); all other gates pass; mini map 199,775 of 200,000 |
| M1g | v4.8 | Owner's test-drive fixes: curve wedges, junction pads, turnaround pads, barriers; 55 loose road ends joined or trimmed in the data; mini map split into chunks | open ends FAIL: 12 (8 in the data, 4 pier ends with kerbs); junction step FAIL: 44 pairs (0.02%) at 14 places, max 1.08; all other gates pass; mini map 196,453 in 2 chunks |
| M1h | v4.9 | Road ends snap to centrelines, midtown_2 / torii_lane / r7_access fixed in the data; terrain sweep, square pads at right-angle turns | open ends PASS; junction step FAIL: 43 pairs (0.02%) at 16 places, max 1.08; all other gates pass; mini map 193,983 in 2 chunks |
| M1i | v4.10 | Mountain spring and stream above Ryusei Falls; fold-backs fixed and OSM-bound stubs kept in the data; corner patches | junction step FAIL: 48 pairs (0.02%) at 16 places, max 1.08; stream surface 4–14 below the expected height; all other gates pass; mini map 194,720 in 2 chunks |
| N1 | `shinbaya_lanes.json` | 30 lanes and 5 paved courtyards between the buildings of Shinbaya, ramps at all 60 mouths | mouths at most 13%, all drives pass; two glass towers narrow a lane |
| N2, N3 | `shinbaya_places.json` | 39 models imported (`ServerStorage.CityKit`); garage, courts, store, night market, drift yard, garden, car park, wall and roof pieces placed | all checks pass; store moved clear of the elevated road, two towers moved off the lanes, 146 kerbs (`FixShinbayaLaneSides.luau`, run between lanes and places) |
| N4 | `shinbaya_rail.json` | Elevated railway (3,764 long) with one station and a train that runs on every player's device (`RailTrain.client.luau`); four corner buildings out | all checks pass; two pillars touch a building a little |
| G1 to G3 | `ginmon.json` | Ginmon: 276 premium buildings (`ServerStorage.GinKit`), hotel, theatre, car park, garden, glass roof, gold wall panels, pale paving; the script pastes `Ginmon_Terrain_before` back first; rooms hidden far away (`GinRooms.client.luau`) | roundabout and drives pass; 15 shop fronts more than 1 above the pavement; phone test of G1 good, of G2 and G3 open |
| Ring ramps | none | Two spiral glass ramps at the Scramble Ring, one up, one down (`BuildRingRamps.luau`; run it after `BuildScrambleRing`) | drive at 30 and 45, mouths, streets, camera and night pass; phone test good |
| Midtown M1 | `midtown.json` | City centre: square with fountains, boulevard, 13 glass towers (`ImportMidKit.luau`, then `BuildMidtown.luau`; kit in `ServerStorage.MidKit`) | boulevard, square, towers, footbridge pass; phone test good |
| Midtown M2 | `midtown_district.json` | Rest of the district: 81 buildings, gate tower, car park, 6 lanes (`BuildMidtownDistrict.luau`, always after `BuildMidtown`); real metro stairs, warmer stone | lanes, car park, metro, lobbies, lights pass; 46 fps on the boulevard at level 21; phone test good |
| Tekko Yard T1 | `tekko.json` | Steelworks you can drive through, furnace, chimneys, steel yard, freight train (`ImportTekkoKit.luau`, then `BuildTekko.luau` with `PARTS = { 1 }`; kit in `ServerStorage.TekkoKit`) | hall, crossing, smoke, lamps pass; 60 fps at level 3 and 21; phone test good |
| Tekko Yard T2 | `tekko.json` | Refinery, oil tanks, truck depot with workshop, lorry park with fuel stop, pipelines over the main street (`BuildTekko.luau` with `PARTS = { 1, 2 }`) | main street, lanes, workshop, lorries, lamps pass; 60 fps at level 3 and 21; tight between the eastern tanks; phone test good |
| Tekko Yard T3 | `tekko.json` | Scrapyard on one smooth slab with six openings, power station with cooling towers, west works and coast tanks (`BuildTekko.luau` with `PARTS = { 3 }`); one oil tank less in part 2 | lanes, openings, towers, lamps pass; 60 fps at level 3 and 21; `Tekko_ScrapCrane` still missing; phone test good |
| Tekko Yard T4 | `tekko.json` | North row, gas works, drift pad on a smooth slab, east side; pale strips gone (`BuildTekko.luau` with `PARTS = { 3, 4 }`). District complete except `Tekko_ScrapCrane` and `Tekko_Diner` | drift pad, scrapyard, lanes, lamps pass; 45 fps at level 21 on the main street looking east; phone test good |
| Hidden in the distance | `TagFarHide.luau`, `FarHide.client.luau` | Ginmon beyond 2,500 and trees beyond 900 aren't drawn. **Run `TagFarHide.luau` again after every rebuild of Ginmon, Midtown or Tekko** | main street looking east 45 to 56 fps at level 21; phone test good |
| Tekko Yard complete | `AddTekkoLast.luau` | Scrap crane and diner on the feet that were there already; no rebuild | crane at 30 and 45, diner on foot, rooms, lamps pass; 60 fps at level 21; phone test good |
| Nishi N1 | `nishi_ground.json` | Streets, river with ramps, park, lots, drag strip (`BuildNishiGround.luau`). **After a new run of `BuildTekko` part 4, run `BuildNishiGround` again**, the areas touch; then `TagFarHide` | streets and lanes at 45, river both ways, tunnel, night lights pass; phone test good; 56 to 60 fps at level 21 with the buildings |
| Nishi N2 | `nishi_buildings.json` | 172 buildings, yards, poles, shrine, ramp to the parking roof (`ImportNishiKit.luau`, then `BuildNishi.luau`; kit in `ServerStorage.NishiKit`). **`BuildNishiGround` removes the buildings: always run `BuildNishi` after it, then `TagFarHide`** | lanes at 45, garages, car wash, roof ramp, lamps pass; 56 to 59 fps at level 21; phone test good |
| Kita K1 | `kita_ground.json`, `kita_heights.txt` | Hill, 16 streets, stairs, tunnel, lookout (`ImportKitaKit.luau`, then `BuildKitaGround.luau`; untouched terrain in `ServerStorage.Kita_Terrain_before`, never delete). **It removes `City.Kita.Buildings`: run `BuildKita` after it, then `TagFarHide`** | lanes at 45, hill, tunnel, stairs on foot, lamps pass; 60 fps at level 21; phone test comes with the houses |
| Kita K2 | `kita_buildings.json` | 242 buildings, trees, poles, gates, lantern strings, red bridge (`ImportKitaKit.luau`, then `BuildKita.luau`; kit in `ServerStorage.KitaKit`). **`BuildKitaGround` removes the buildings: always run `BuildKita` after it, then `TagFarHide`** | walk in, fire tower, hill, lanes, alley pass; 60 fps at level 21 and 3; phone test good |
| Kita K3 | `kita_streets.json` | Pavements, lines, crossings, 77 lamps on the main streets (`FinishKitaStreets.luau` after `BuildKita`, then `TagFarHide`; terrain before in `ServerStorage.Kita_K3_Terrain_before`) | both streets at 60, kerb at 45, doors on foot, lamps pass; 60 fps at level 21 and 3 |
| Sakura S1 | `hanamori_forest.json` | Cherry forest, cherry highway, circle with the old tree, chains instead of rails (`ImportForestKit.luau`, then `BuildForest.luau`; kit in `ServerStorage.ForestKit`; ground before in `HanamoriForest_Terrain_before`, never delete). **After `BuildRoads` run `BuildForest` again; client scripts `ForestPetals`, `TreeSwap`, `FarHide`** | roads at 60, circle, highway at 120, branches, chains pass; phone test good, frame rate not measured |
| Sakura S1b | `hanamori_forest.json` (unchanged) | Wider crowns, petals that thin out, warm beige road, broader old tree, weaker lanterns (`BuildForest.luau`) | all drives PASS, 58–60 fps at levels 21 and 3; 41 highway trees stepped back; phone test good |
| Sakura S2, step 1 | `lake_ground_1.json`, `lake_ground_2.json` | Natural shore, bed, islets, brooks and river mouth of Lake Sakuya (`BuildLakeGround.luau`) | drive PASS, 60 fps at levels 21 and 3; bank by the south-east road and river mouth corrected in the script; no phone test yet |
| Sakura S2, step 2 | `lake_forest.json` | Forest, clean roads, two circles, rocks, reeds and lilies of Lake Sakuya (`BuildLakeForest.luau`) | all drives PASS, 60 fps at levels 21 and 3; 60 trees stepped back; phone test good |
| Sakura S2, step 3 | `lake_shore.json` | Island with tea house, shore path, lawn, car park, boats, red gates, pagoda (`BuildLakeShore.luau`); wind, glow and light on the water (`LakeLife.client.luau`) | all paths walked, car park PASS, 53–60 fps at level 21, 60 at 3; phone test good |
| Drift track | `drift_track.json` | One lap on one tilted plane between Kita and Nishi, start area, second way, tyre walls, floodlights, wood (`ImportDriftKit.luau`, then `BuildDriftTrack.luau`; ground before in `ServerStorage.Drift_Terrain_before`, never delete); `LightShafts.client.luau` | laps, kerbs, tyre walls pass; 46–51 fps at level 21, 60 at 3; drifting to be repeated with the new driving; iPad test good |
| New crowns, grass | (none) | Round blossom clusters for all cherry trees (`ImportCrowns.luau`, `SwapCrowns.luau`); paving round the drift track is grass (`FixDriftGround.luau`) | 6,126 trees exchanged, drives PASS, 51–60 fps at level 21, 55–60 at 3; iPad test good |
| Hanamori streets | `hanamori_streets.json` | Loose sakura groups on soft mounds between Hanamori Forest Road and the coast highway, moon pond, old tree, car meet, trails (`BuildHanamoriStreets.luau`); sun shafts and bounced light in all sakura regions (`ForestLight.client.luau`) | all streets PASS, car meet PASS, 47–60 fps at level 21, 58–60 at 3; iPad test good |
| Hanamori II | `hanamori_2.json` | Sakura hillside with the hairpin road `hanazaka`, lookout, stepped stream with eight basins, stone stairs, picnic glade (`BuildHanamori2.luau`; ground before in `ServerStorage.Hanamori2_Terrain_before`, moved rails in `Hanamori2_Removed`, never delete) | road, mouths, bends, lookout, stairs PASS; 40–49 fps at level 21, 60 at 3; trees close the lookout's view; iPad test good |
| Sakura polish | (`hanamori_2.json`) | All four sakura regions: new cherry trees in place, free lookout, clear basins, lawns, round lanterns, blossom by night (`ImportCrowns2.luau` → `SwapCrowns2.luau` → `SakuraPolish.luau`, `BlossomNight.client.luau`; run `SakuraPolish` again after `BuildHanamori2` or `BuildHanamoriStreets`; never delete `ForestKit_Old2`, `SakuraPolish_Removed`, `SakuraPolish_Terrain_before`) | crowns, night, basins, lookout, lanes, trails PASS; 34–47 fps at level 21, 55–60 at 3; iPad test good |
| Bamboo forest | `bamboo_1.json` to `bamboo_3.json` | 19 narrow lanes through bamboo between Kirigaoka and the west, stone walls, shrine with red gates, tea house, car meet, night stalls, eight stairs (`ImportBambooKit.luau` → `BuildBamboo.luau`, `PLANTS = false` for a quick run without bamboo; never delete `Bamboo_Terrain_before`, `Bamboo_Removed`) | lanes, mouths, walls, stairs, bamboo, places PASS; 60 fps at level 3, level 21 not reliably measured; iPad test good |
| Mountain forests west | `mountain_w1.json` to `mountain_w3.json` | Two webs of forest lanes, valley and plateau, lookout, shrine with a stair of red gates, camp, platform at Ryusei Falls (`ImportMountainKit.luau` → `BuildMountain.luau`; never delete `MountainW_Terrain_before`, `MountainW_Removed`) | lanes, mouths, walls, stairs, trees, places day and night good; iPad test good; frame rate after the faster `TreeSwap`/`FarHide` not measured |
| Mountain forests middle | `mountain_m1.json` to `mountain_m3.json` | Lake web, pass web, short cuts, way into the ridge circuit's bowl; log cabins, stair and jetty, fire tower, paddock, rest stop (`PolishMountain.luau` once, then `BuildMountain.luau` with `PART = "M"`; never delete `MountainM_Terrain_before`, `MountainM_Removed`) | lanes, mouths, walls, trees, places day and night good; one hairpin with a jolt, cards too dark; iPad test good |
| Mountain forests east | `mountain_e1.json` to `mountain_e4.json` | Plateau web, web between K2 and K1, slope lane; camp, hot spring, summit of Mount Hakuren with a long stair (`BuildMountain.luau` with `PART = "E"`, always after the middle; never delete `MountainE_Terrain_before`, `MountainE_Removed`) | lanes, mouths, walls, stairs, places day and night good; iPad test good |
| Farmland | `farmland_1.json` to `farmland_3.json` | Hills, 22 dirt tracks, farms, corn that cars press flat (`ImportFarmKit`, `BuildFarmland`, client scripts `CornField`, `FarmMood`; **after `BuildFarmland` always `FinishFarmland`**; never delete `Farmland_Terrain_before`, `Farmland_Removed`) | track, two players, light, tracks good; hill 41 fps at level 21; iPad test open |
| Performance | none | Mountain trees are made on the player's device (`SlimMountains.luau`, `MountainTrees`), small things go early (`TagSmall.luau`), pits beside Kirigaoka's west street closed (`FixEdgePits.luau`), less detail on slow devices (`DetailCare`); shared `MapCells`. **Before any rerun of `BuildMountain` run `SlimMountains` with `UNDO = true`, afterwards run it again; `TagSmall` after `TagFarHide`.** Never delete `ServerStorage.MountainW_Trees` / `M` / `E` | trees complete at 300 by day and night, trunks solid, pit closed; A 37 fps at level 21, 58 at level 3; iPad and phone test open |
| Loading distance | none | `StreamingTargetRadius` 1024 in the place, towers higher than 110, the Kaiko bridge and copies of the large roads stay loaded (`KeepSkyline.luau`; **run it again after a rebuild of the roads, the bridge, Shinbaya, Midtown or Docks**). `SetSlim.luau` is not used: slower in Studio |
| Mountain trees, far and fast | none | Trees are made once at the start and only moved (`MountainTrees`), far trees are one sheet that faces the player (`FaceForest.luau`; **run it after every `BuildMountain` + `SlimMountains`**), loading screen after joining (`LoadFirst`) |
| Yuhi Beach, part 1 | `Data/beach_1.json` to `_4` | `ImportCoastKit.luau`, `BuildBeach.luau`, `BeachLife`, `BeachMood`. **Nothing a car drives on may have the material Sand, Sandstone or Limestone:** the cars' tyre script slows them to about 20 studs/s there |
| Real sand on the beach | `Data/beach_5.json`, `_6` | Order: `BuildBeach`, `FinishBeach`, `SandBeach`; scripts `BeachSand`, `BeachLife`. Base materials `Ice`, `CrackedLava`, `Glacier` are now the beach's sand **on the whole map: use them nowhere else** |
| Edge in the sea for cars | line in the script | `FinishBeach.luau`, **after every `BuildBeach`**. Invisible, 20 high, collision group `CarDoor`: stops cars, people swim through |
| Leaves towards the sun | none | `CalmLeaves.luau`: a grey roughness picture (`Matt_75`) instead of the fully matt one; **run it after every `PolishMountain` or `SlimMountains`**. Ids in a `SurfaceAppearance` are those of the images, not of the decals an upload returns |

### M4b results
Data v5.4: two temple courts (`M001`, `M011`) on level terraces, and `M008`'s shortcut now clear of D36's pad. 131,706 parts. The court wall stood
on the paths at two places; M4c (data v5.5) moved the paths. M5a part 1 (data v5.6) made the path in front of the pagoda one smooth curve; a car now takes it at 45 both ways without touching anything. Part 2 built area A (493 buildings in all); M5b part 1 (data v5.8) moved the lamps off the corners and doors and put fences behind the houses; part 2 built the west and east: all 1,333 buildings stand. Open: one fence end reaches 2 studs onto `M011`'s western way in, one lantern pole on a corner's edge, one lamp on a dealership driveway, a 2 to 4 stud gap to `M050`'s front steps. M6a (data v5.9) removed the first three, made the house windows glow only at night and put in the Kaiko Bridge model. M6a2 raised the bay and the sea to Y 0 and added 52 bars to the bridge's shore stretches. M6b built Minato Docks, M6c both ends of them and the petrol station. Open: Docks Road's kerbs stand about 0.5 high along the docks, Quay Road up to 0.4 over the paving at the north end, and air pockets under the ground at both bridge ends (along the quay not measured again), seen only by a diver. M4d put up Shinbaya's test block: 103 neon buildings round the crossing, 157,819 parts. M4e made its windows warm, moved two shops clear of their neighbours and cleaned the ground under the crossing. M4f built the whole district: 1,291 buildings and the lattice tower, 173,232 parts; two buildings and a lamp are left out (`SKIP` in `BuildShinbaya.luau`). Full numbers are in `Assets/PROGRESS_ASSETS.md`.
- **Checks from above:** start rays higher than the walls (over 14 studs). A ray that starts inside a part doesn't see it.
- **Frame rate:** Studio drops to 15 fps when its window isn't in front. Nobody is asked to keep it there and no test waits for it (owner, 2 Jan 2027; rule in `CLAUDE.md`, Map v2).

### M4a results
Data v5.2: the test street `kg_014` with 72 finished buildings, and four block middles with parking lots. 129,651 parts. Open: `M008`'s shortcut
runs into dealership D36's pad. Full numbers are in `Assets/PROGRESS_ASSETS.md`.
- **Texture packs:** new SurfaceAppearances can hit Roblox's upload limit ("Failed to upload TexturePack" in the log). They look right in Studio but
  may be untextured in the live game. Copy a finished surface instead of making new ones.

### M3h results
Data v4.23: filled street corners, a verge outside the loop, walls round the lots, a new Hakuren link. 127,952 parts. Full numbers and what is
left are in `Assets/PROGRESS_ASSETS.md`.
- **BuildJunctions:** after a partial BuildRoads run it also lowers ground that shows over the junction's own slabs (RB5).
- **BuildRoads:** a T's far edge keeps one straight rail.
- **BuildKirigaoka:** strips close the slot the data leaves beside every ribbon; `MEET` brings a ribbon to the older road's real slab height;
  grass close under its parts is painted to earth, so no blades grow through.

### M3g results
Data v4.22: Kirigaoka is one plane with an 8.3% grade. Streets are flat slabs in that plane with a round disc at each bend, and ribbons of
wedges join the nine older roads. Parts went from 159,507 to 124,136. Full numbers and what is left are in `Assets/PROGRESS_ASSETS.md`.

### M3f results
Data v4.21: Kirigaoka cleanup. Full numbers and the lips that are left are in `Assets/PROGRESS_ASSETS.md`.
- **Parts:** 159,507 (aim 145,000 not met). No junction in the data is level enough for a one-part cylinder pad.
- **BuildRoads:** the terrain sweep reads cylinder pads as flat; a pad over 3 studs off its own plane is skipped.
- **Only in the place:** the paved corners at the east entry and more `LipRamp` ramps. A hand ramp also needs the attribute
  `Strip = 0`, or BuildJunctions stops with "table index is nil".
- **Results:** 0 terrain through roads, 0 holes, worst grade 24% (kg_068); all drives arrived, one of them on its side.

### M3e results
Data v4.20: Kirigaoka's streets, park and temple grounds, dealerships D32–D36. No houses yet. Full numbers are in
`Assets/PROGRESS_ASSETS.md`.
- **BuildRoads:** `INSIDE` skips 35 links that lie inside other streets; `KEEP` cuts 6 roads that run back over themselves.
  Empty both when the data drops them.
- **Only in the place:** ramps with the attribute `LipRamp` (kg_003 / kirigaoka_e, kg_058 and small lips). A rerun of
  those roads removes them.
- **Results:** 6 of 6 drives arrived; 0 terrain through roads; worst grade 23% (kg_054); 159,032 parts.

### M3d results
Data v4.19: the Scramble Ring, an elevated roundabout over Shinbaya Scramble (deck top 75.0, open sky over the square),
with a parking balcony on its inner side; sb_031 removed, sb_scr_sw added; sb_006/007/037/046 joined in the data.
- **Ring:** 36 flush deck segments (named `Deck`, directly in Expressway so the mini map draws them); balcony r 165–189 with
  92 head-in bay lines; 3 lanes r 189–239 with dashed lines and 24 arrows; glass railing (kerb, glass 0.5 transparent,
  posts every 12, top rail) on both edges, open only at the two arms; 14 round pillars with radial cap beams; 19 street
  lights, 24 up-lights. Everything else is in `Expressway.ScrambleRing` (2,202 parts).
- **Crash walls:** invisible, 100 high (NEXT asked for 40), friction 0.3, no bounce, pieces ≤ 20 overlapping by 1, plus
  invisible lids 40 above the deck (inner r 165–195, outer r 209–245) and arm walls out to r 330. The 40-high wall let a
  car that hit a jump at 1.5× top speed bounce over it. The inner wall stands on the deck (r 165–171), so the bays are 18 deep.
- **BuildJunctions:** the scramble signal poles move clear of a road that runs past a corner; a map-wide KerbBevel
  mitre pass trims bevels that overlap at an angle.

| Check | Result |
|---|---|
| Terrain patch | 18,091 columns; spot checks within 0.26 (voxel rounding) |
| Open sky over the square | 0 of 9 rays hit |
| Headroom under the ring | min 51.8 (sb_scr_sw under a pillar cap) |
| Deck flatness | 75.000–75.080; max step 0.08 at the south arm |
| Pillars | 14 on their spots; none on a street or the square; no arm pillar inside r 260 |
| Terrain over roads | 0 (2 spots cleared by hand) |
| Lips > 0.10 | 3 old ones left (max 0.30 at sb_021/sb_002 (954, 2448)) |
| Paths | 17 of 17 pass, worst step 0.10 |
| Ring drive at 50 | all 3 lanes arrived upright |
| Ring drive at top speed | lane 3 arrived; lanes 1–2 roll (the car can't hold that radius at 158 studs/s) |
| Parking | 30 cars head-in on the balcony; one drove out without touching another |
| Crash tests (AurexZenith, 208 and 312 studs/s) | inner 90°, inner 30°, outer 90°, inner after a jump: car stayed on the deck in all; one 312 jump shed 9 loose parts, 5 reruns shed none |
| Camera at the wall | no snap (Popper ignores the invisible walls) |
| J3/U7 kerb wedge | not found from the markers; bevel scan: 10,854 bevels, 0 overhanging, 858 angled overlaps trimmed, 564 contacts left |

### M3c results
Data v4.18: Shinbaya Scramble at life size (200 × 200 square, top 15.0) for car meets, plus M3b fixes. Tool changes:
- **BuildRoads:**
  - `WELD` boxes join road ends the data leaves apart (sb_006/007/037/046);
  - the mouth "held" rule only counts roads within 17;
  - a pillar or bent is placed 9.5 outside the square where an elevated road crosses it.
- **BuildJunctions:**
  - a `Scramble` block: slab, zebra bands, diagonals, stop lines, 4 corner signals, street lights;
  - every street kerb gets a 45° `KerbBevel` wedge on its road side.
- **LevelPlots:** `SLIDE` plots (D19) search the driveway's position along the pad front.
- **MapService (mini map):** pieces of the same road are merged when they touch end to end and run on within 2°.

| Gate | Result |
|---|---|
| Terrain patch (2,744 cells) | 5 spots all 14.00. The 4-stud voxels can't hit 14.5 ± 0.1; the slab covers it |
| Square | PASS: slab top 15.00, 135 markings, 4 signal poles, 14 lights; only the slab and markings inside |
| Span over the square | about 219 (limit 220): a pillar at (1982, 999) north; a bent at (1976, 1218) south, legs 149 apart |
| Surface lips ≤ 0.10 | M3b targets fixed (sb_001/004 mouth, sb_006/007 pads). 6 older spots remain, max 0.30 (sb_002/sb_021) |
| Terrain above a road / the square | PASS: 0 (2 of 146,207 cleared by hand) |
| Paths (18) | PASS: square straight and turns from every arm, sb_scr_s ↔ sb_031; worst step 0.09; headroom 55.9 |
| D19 driveway | 13% (LevelPlots), steepest 4-stud piece 14%; was 36% |
| Parking | PASS: 20 cars in 4 rows, ≥ 27 between cars, ≥ 16 from the edges |
| Mini map | PASS: 302,139 → 83,749 bytes, 2 → 1 chunk; OldMap 10,564 → 6,968; every road still drawn |
| Playtest | PASS: square arms at 30 and 50. FAIL: chase (bot leaves the sb_108 S-bend line by 30–45 and stops) |
| Parts | Roads 13,312, Expressway 68,490, Touge 2,910, JunctionProps 32,803 (+10k from kerb bevels) |

Details: `Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-21_map-m3c/`.

### M3b results
Data v4.17: Shinbaya Core from OpenStreetMap (real Shibuya). 154 sb_ streets built (152 have parts: sb_011 is a duplicate of
sb_008 that folds back on itself, sb_033 is 33 long inside a junction), plus central_ave, circuit_rd, ring_frontage,
kirigaoka_gate, dockside and the two south tunnels. Plots D26–D31 added. Rails removed inside town street zones (422).

| Gate | Result |
|---|---|
| Terrain patch (343,031 columns) | Shinbaya: 10 spots within 0.32; CentralAve: 3 spots, worst 0.50 (narrow box) |
| Pillars of ring / ring_cross | PASS: nearest face 6.0 from a Shinbaya street; 9 moved, 1 added; longest span 209 |
| Rails inside street zones | PASS: 0 (one farm_lane_x end 0.02 inside); 422 removed, kerbs added (19,573 studs) |
| Surface lips ≤ 0.10 | FAIL: 19 of 110k+ samples over 0.10, max 0.51 (sb_001/sb_004 mouth); sb_ring seam 0.20 (data) |
| Terrain above a road | PASS: 0 of 694,536 |
| Paths (78) | PASS: gates, scramble, 20 street pairs, D26–D31 driveways; worst step 0.25 |
| Scramble headroom (ring_cross) | PASS: 55.8 |
| Plots (31) | PASS: ground above every pad 0.00 (was up to 3.35); driveway seams ≤ 0.15 except D19 0.38 (36% grade) |
| Mini map | FAIL: 302,525 bytes, 2 chunks (limit 200 KB); fix proposed, not made |
| Playtest | PASS: ring route at 50, scramble from each arm at 30, winding sb_066 at 30/50; FAIL: the chase with a jink at 30/50 (kerb at 1731,1216) |
| Parts | Roads 11,092, Expressway 66,867, Touge 2,910, JunctionProps 22,024 |

Details: `Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-21_map-m3b/`.

### M3a results
Data v4.16: Ginmon from OpenStreetMap (real Ginza, turned 51°). A partial rebuild of 20 roads: the six new 28-wide streets, the
two 64-wide avenues, midtown_3, the five ramps the data fixed, and the roads that meet them (market_st, ginmon_x1, midtown_n1,
midtown_2, nishi_2, alley_m2). ginmon_x2, alley_g1 and alley_g2 were deleted (302 parts).

| Gate | Result |
|---|---|
| Terrain patch (40,125 cells) | PASS: 15 random spots within 0.34 |
| Surface lips ≤ 0.10 | PASS: largest 0.070 (79,804 samples on the rebuilt roads) |
| Junction paths (43, both ways where a street has two) | PASS: 0 off-road, largest step 0.26 (IC1, as in M2d); the Ginmon paths at most 0.06 |
| Terrain above a road | PASS: 0 of 267,868 |
| Ground over a pavement | PASS: 0 (BuildJunctions clears it) |
| Ginmon tunnel under Tsukimi Street | PASS: roof parts unchanged (TunnelShell 2,034); no hole seen from above |
| Ground behind tunnel walls (LevelBanks) | 138 of 4,213 spots outside +0.3 / −1.5 (134 after M2d2), none at U3 or Ginmon |
| Mini map | PASS: 216,007 bytes, 2 chunks; all six streets drawn |
| Playtest | PASS at 30 and on Ginmon Dori at 50; at 50 the chase route slides wide on its 90° corners (see below) |
| Parts | Roads 7,187, Expressway 41,877, Touge 2,928, JunctionProps 2,594, TunnelShell 2,034 |

Override kept in BuildRoads: ic3_s, which v4.16 still has about 1 stud above East Hwy at that road's edge. Details:
`Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-20_map-m3a/`.

### M2d results
Data v4.15, a partial rebuild (the IC1–IC3, U3 and U7 roads, plus the two lip spots). Only the rebuilt roads were checked again; the
M2c table below still stands for the rest, except the lips, the ramp rails and the part counts.

| Gate | Result |
|---|---|
| Surface lips ≤ 0.10 | PASS: largest 0.070 (73,733 samples). torii_lane and kita_2, the two spots that failed in M2c, are fixed |
| New junction paths (13, both ways) | PASS: 0 off-road, largest step 0.26 |
| Headroom ≥ 16 | PASS: U3 17.0 / 16.4, U7 16.9 |
| Terrain above a road | PASS: 0 of 189,480 |
| Rail coverage on ramps ≥ 85% | PASS: 85.6% (80.5% in M2c) |
| Ground behind the U3 and U7 walls | At most 1.8 under the wall top, over the 1.5 limit at 27 of 510 spots (after M2d2) |
| Mini map | PASS: 211,714 bytes, 2 chunks |
| Playtest | PASS: 10 routes arrived, upright ≥ 0.99, largest jolt 0.77 (IC3 north, at East Hwy) |
| Parts (after M2d2) | Roads 6,982, Expressway 41,864, Touge 2,928, JunctionProps 1,397, TunnelShell 2,034 |

BuildRoads still changes the heights of v4.15 at ic1_ramp and at the East Hwy end of ic3_n / ic3_s, and moves the start of u3_nw /
u3_ne onto Market St's centreline. Details: `Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-20_map-m2d/`.

### M2c gate results
Data v4.14, terrain re-imported, everything rebuilt. New: interchanges IC1–IC3, underpasses U3 and U7, signals at IC2, U3 north and U3 south.

| Gate | Result |
|---|---|
| Surface lips ≤ 0.10 | FAIL at two spots: 0.153 at torii_lane/shrine_rd_2 (−2364, −3067), as before; 0.121 at kita_2 (−1020, −590), new; 692,815 samples |
| Smooth ride | FAIL: D2 3.16% (limit 3), as before; A5 2.41, I3 2.63, J3 2.61 pass. Elsewhere 239 of 49,592 samples over 4%, worst 15.2 (ridge_link) |
| New junction paths (13, both ways) | PASS: 0 off-road, largest step 0.26 (limit 1.2) |
| Old junction paths (97 arm pairs) | PASS: 0 off-road, 0 props |
| Headroom ≥ 16 | PASS: U3 17.0 / 16.4, U7 16.9 / 16.8, U1 23.7. U6 7.0, signed as a low barrier |
| Open ends, curve joints, terrain above a road | PASS: 4 pier ends only; widest gap 0.02; 0 of 169,139 |
| Rail coverage ≥ 85% | Overall 89.7%, 7,681 parts, 273,075 studs. FAIL for ramps: 80.5%. Every other class passes, lowest arterial 85.1% |
| Walls (tunnels and the two cuts) | PASS: top jump 0.04, offset 0.17, gaps behind 0 |
| Pillars | PASS: 134, nearest 6.3 from a ground road |
| Mini map | PASS: 210,395 bytes, 2 chunks, all 9 ramps drawn |
| Playtest | PASS: 31 routes arrived, upright ≥ 0.98; Sakura Coast end to end 0.36 / 0.17 |
| Parts | Roads 6,976, Expressway 41,203, Touge 2,928, JunctionProps 1,368, TunnelShell 1,925 |

BuildRoads changes some heights of v4.14 where its grade breaks (ic1_ramp, ic2_n/s, ic3_n/s, market_st, beach_rd); the list and the
playtest table are in `Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-20_map-m2c/`.

### M2b3 gate results
Data v4.13, terrain re-imported, everything rebuilt.

| Gate | Result |
|---|---|
| Smooth ride | FAIL: D2 3.16% (limit 3); A5 2.41, I3 2.63, J3 2.61 pass. Elsewhere 241 of 48,154 samples over 4%, worst 15.2 (ridge_link); the breaks are in the data |
| Surface lips ≤ 0.10 | FAIL at one spot: 0.153 at torii_lane/shrine_rd_2 (−2364, −3067); 674,864 samples |
| Junction paths (97 arm pairs) | PASS: 0 off-road, 0 props |
| Open ends, curve joints, terrain above a road | PASS: 4 pier ends with kerbs only; widest gap 0.02; 0 of 166,640 |
| Rail coverage ≥ 85% | PASS: 90.6%, lowest class arterial 85.1%; 7,511 parts, 270,028 studs; 0 in a lane, at a spawn or across a plot. Open stretches: `m2b3-unrailed.md` |
| Rim rail ≥ 70% | FAIL except RB5 (76%): 46–63%, because the arm openings use the rest; complete outside the openings |
| Tunnel walls | PASS: top jump 0.04, offset 0.17, gaps behind 0 |
| Underpasses, pillars | PASS: U1 23.7 clear; 0 pillars within 4 of a ground road |
| Mini map | PASS: 202,911 bytes, 2 chunks |
| Parts | Roads 6,958, Expressway 38,155, Touge 2,927, JunctionProps 1,272, TunnelShell 1,728 |

Playtest jolts before and after are in `Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-20_map-m2b3/`.

### M2b2 gate results
Data v4.12, terrain not touched. Road surfaces, rails and the U1/U6 underpasses rebuilt.

| Gate | Result |
|---|---|
| Surface lips ≤ 0.10 | PASS: largest 0.10 in 674,772 samples (before: 1,536 over, worst 2.56) |
| Junction paths (97 arm pairs) | PASS: 0 off-road, 0 props; largest change over 2 studs 0.39 (hill climb's own slope) |
| Open ends | PASS: 4 pier ends with kerbs only |
| Curve joints | widest gap 0.02; terrain above a road 0 of 166,643 |
| Rails | 4,475 parts, 174,725 studs; 0 in a drive corridor, at a car spawn or across a plot's front |
| Underpasses | U1 and U6 200 long; roof 32.7 / 59.6 above the road, lamps 23.7; terrain inside 0 |
| Terrain | identical at 34,225 grid points and the 5 check points |
| Mini map | PASS: 200,210 bytes, 2 chunks |
| Parts | Roads 6,845, Expressway 27,078 (was 1,982), Touge 2,836, JunctionProps 928 |

Playtest jolts before and after are in `Assets/PROGRESS_ASSETS.md`. Previews: `Assets/Previews/2026-12-19_map-m2b2/`.

### M2b gate results
Data v4.12. Every ring and box is now level, at the mean height of its arms. If an arm is more than 1 off, that junction falls back to a fitted plane (none does).

| Gate | Result |
|---|---|
| Terrain Δ | RB3 −0.08, RB5 −0.60, K1 −0.19, SUMMIT +0.01, X1 −0.32, RB1 −0.73, RB4 −0.61, HC −0.53 |
| Drive paths (97 arm pairs) | Surface PASS, 0 off-road. Step PASS, max 0.57. Props PASS, 0 |
| Level (cross-slope ≤ 1%) | PASS: height spread ≤ 0.04 at all nine |
| Grade ≤ the road's own limit | **FAIL**: nagamichi 6.9% (6), kagero_pass 9.2% (8), market_st at RB4 9.6% (8), hakuren_rd 11.9% at HC and 10.7% at RB5 (8), hill climb 15.2% (14) |
| Surface overlap < 0.01 | **FAIL**: 1 of about 68,000 samples (RB6) |
| Open ends | PASS: 4 pier ends with kerbs only |
| Junction step ≤ 1.2 | PASS: max 1.08 (shrine_rd_2/skyline_shrine) |
| Curve joints | widest open gap 0.1; terrain on wedges 0 |
| Tunnels covered/open | ginmon_ug 2357/783, kurogane 2518/744, south_tun_a 725/708, south_tun_b 725/708 |
| Pillars within 4 of a ground road | 0 of 116; one gap over 220 (241, ring_cross above kirigaoka_gate) |
| Headroom | U1 31.2 (board), 37.2 (deck); U6 61.6 (deck). U2, U4, U5: no road passes under a deck |
| Steepest bank | RB4 39.5°, HC 39.7°, RB5 46.6° at the outer rim (99% under 40°) |
| Mini map | PASS: 199,554 bytes, 2 chunks |

Previews: `Assets/Previews/2026-12-19_map-m2b/`.

### M2a gate results
Tool: `BuildJunctions.luau`, always last. It cuts the M1 road parts inside each junction, so after a BuildRoads run it must run again. It can be rerun alone.
Each ring or box is a plane fitted through its arms' heights at the edge (RB4 tilts 8.1%, HC 7.8%, RB1 3.0%, others under 1%); `LEVEL = true` builds them flat.

| Gate | Result |
|---|---|
| Drive paths (97 arm pairs) | Surface: PASS, 0 off-road. Step: PASS, max 0.73. Grade ≤ 8%: FAIL at RB4 10.5%, RB5 8.8%, HC 20.5% (the roads themselves are that steep); the other six are 1.2–4.6% |
| Surface overlap < 0.01 | FAIL: about 37 of 70,000 samples on new surfaces, at short joints |
| Props in drive paths | PASS: 0 |
| Mini map | PASS: 7 rings, 2 boxes; 197,739 bytes, 2 chunks |
| M1: open ends | PASS: 0 new |
| M1: junction step ≤ 1.2 | FAIL: 1.59 at the side of the hill climb's mouth (HC), not in a lane; then 1.08 (old) |

| | RB1 | RB2 | RB3 | RB4 | RB5 | RB6 | RB7 | HC | X1 |
|---|---|---|---|---|---|---|---|---|---|
| Centre Y − marker Y | +0.9 | +0.9 | +0.8 | −0.7 | −5.6 | +0.7 | +0.7 | +1.3 | +0.7 |
| Terrain cut / fill | 4.7 / 5.0 | 1.2 / 3.5 | 2.7 / 4.3 | 25.6 / 4.6 | 30.1 / 14.6 | 2.8 / 2.8 | 1.0 / 4.1 | 16.9 / 4.9 | 3.1 / 3.6 |

Previews: `Assets/Previews/2026-12-19_map-m2a/`.

### M1i gate results
| Gate | Result |
|---|---|
| Terrain Δ | RB3 −0.08, RB5 −0.32, K1 −0.19, SUMMIT +0.01, X1 −0.32 |
| Stream | Water at the spring and all 31 points; surface 4.2–14.1 below "bed + 4" |
| Open ends | 4 pier ends with kerbs only |
| Junction step | **FAIL**: 48 of 220,692 pairs > 0.5, 16 places. Worst: 1.08 shrine_rd_2/skyline_shrine, 0.98 tekko_loop, 0.90 docks_rd/quay_rd |
| Curve joints | widest open gap 0.1; terrain on wedges 0 |
| Pillars in lanes / terrain on decks / rails on roads | 0 / 0 / 0 |
| Feet | worst measured +0.15 |
| Tunnels covered/open | ginmon_ug 2357/783, kurogane 2518/744, south_tun_a 725/708, south_tun_b 725/708 |
| Edge dents / poke / float | 0.05% / 0.01% / 0.27% |
| Dealerships / lot | 25, 0 overlaps / only market_access and its turnaround pad |
| Mini map | 194,720 bytes, 2 chunks |

### M1h gate results
| Gate | Result |
|---|---|
| Terrain Δ | RB3 −0.08, RB5 −0.32, K1 −0.19, SUMMIT +0.01, X1 −0.32 |
| Open ends | 4 pier ends with kerbs only |
| Junction step | **FAIL**: 43 of 221,741 pairs > 0.5, 16 places. Worst: 1.08 shrine_rd_2/skyline_shrine, 0.98 tekko_loop, 0.88 nishi_3/tekko_loop |
| Curve joints | widest open gap 0.1; terrain on wedges 0 |
| Pillars in lanes / terrain on decks / rails on roads | 0 / 0 / 0 |
| Feet | worst measured +0.15 |
| Tunnels covered/open | ginmon_ug 2357/783, kurogane 2518/744, south_tun_a 725/708, south_tun_b 725/708 |
| Edge dents / poke / float | 0.05% / 0.01% / 0.27% |
| Dealerships / lot | 25, 0 overlaps / only market_access and its turnaround pad |
| Mini map | 193,983 bytes, 2 chunks |

### M1g gate results
| Gate | Result |
|---|---|
| Terrain Δ | RB3 −0.08, RB5 −0.32, K1 −0.19, SUMMIT +0.01, X1 −0.32 |
| Open ends | **FAIL**: 12 (fixed in M1h) |
| Junction step | **FAIL**: 44 of 224,327 pairs > 0.5, 14 places. Worst: 1.08 shrine_rd_2/skyline_shrine, 0.98 tekko_loop, 0.88 nishi_3/tekko_loop |
| Curve joints | 0.0 measured (builder leaves ≤ 0.25) |
| Pillars in lanes / terrain on decks / rails on roads | 0 / 0 / 0 |
| Feet | worst measured +0.15 |
| Tunnels covered/open | ginmon_ug 2357/783, kurogane 2518/744, south_tun_a 725/708, south_tun_b 725/708 |
| Edge dents / poke / float | 0.07% / 0.02% / 0.28% |
| Dealerships / lot | 25, 0 overlaps / only market_access and its turnaround pad |
| Mini map | 196,453 bytes, 2 chunks |

### M1f gate results
| Gate | Result |
|---|---|
| Terrain Δ | RB3 −0.1, RB5 −0.3, K1 −0.2, SUMMIT 0.0, X1 −0.3 |
| Junction step | **FAIL**: 66 of 158,718 pairs > 0.5, 21 places. Worst: 2.79 shrine_rd_2/skyline_shrine (−3616, −3368); 1.74 hz_e2/lake_loop_2; 1.32 hanazono_rd/hz_s1; 1.17 shrine_rd_2/skyline_shrine; 0.90 k1/kagero_pass. The lake split is down to 0.70 |
| Rails on roads | 0 (39 rails, 34 on quay_rd) |
| Feet | 17, worst +0.15 |
| Tunnels covered/open | ginmon_ug 2357/783, kurogane 2486/776, south_tun_a 725/708, south_tun_b 725/708 |
| Edge dents / poke / float | 0.15% / 0.02% / 0.24% |
| Dealerships / lot | 25, 0 overlaps / only market_access |
| Mini map | 199,775 bytes: only 225 under the hard limit |

### Open issues
- **torii_lane / shrine_rd_2** still meet with a 1.9-stud step (was 5.5); **spur / kagero_pass** 1.7.
- **Stream water** is a column more than 50 studs deep (the import fills it), with its surface 4–14 below the expected height.
- **U4 marker** (380, 18.7, 1939.6) sits on terrain 55 studs east of ring_frontage's edge.
- **r7_access / market_st** run about 47 studs above kn_1 and only 55 studs to the side: a real cliff between roads.
- **quay_rd** has 30-stud drops at the quay edge (railed).
- Visual note: city street edges show about 1.5 studs of slab side.

### What comes next (from the brief)
M2 junction pass (interchanges, underpasses, roundabouts) → M3 real-street districts and a prototype street → M4
buildings → M5 vegetation and street furniture → M6 lighting and optimisation.

---

## 9. Screenshots

All greybox: flat colours, no buildings yet except the dealerships and the Marketplace. Some shots show Studio's
editor gizmo (coloured arrows or balls); ignore them.

### M3h (data v4.23, Kirigaoka finished)
![Kirigaoka from about 1,000 studs](../../../Previews/2026-12-22_map-M3h/08_from_1000_studs.jpg)
![Street corner](../../../Previews/2026-12-22_map-M3h/01_owner_1_corner.jpg)
![RB5](../../../Previews/2026-12-22_map-M3h/04_owner_4_RB5.jpg)
![Loop, west side](../../../Previews/2026-12-22_map-M3h/05_owner_5_loop_west.jpg)
![h2_2 mouth](../../../Previews/2026-12-22_map-M3h/10_h2_2_mouth_fixed.jpg)
![Hakuren link](../../../Previews/2026-12-22_map-M3h/12_link_meets_hakuren.jpg)
*The Hakuren link where it meets Hakuren Road.*

### M3g (data v4.22, Kirigaoka as one hillside)
![Kirigaoka from above](../../../Previews/2026-12-22_map-M3g/01_top_view.jpg)
The pale streaks are Roblox's low-detail distant terrain; they are not there up close.

![West side of the loop](../../../Previews/2026-12-22_map-M3g/04_owner_spot_3.jpg)
![North side of the loop](../../../Previews/2026-12-22_map-M3g/05_owner_spot_4.jpg)
![D32](../../../Previews/2026-12-22_map-M3g/06_D32_side.jpg)

### M3f (data v4.21, Kirigaoka cleanup)
![Kirigaoka from above](../../../Previews/2026-12-22_map-M3f/1-kirigaoka_from_above.jpg)
*Kirigaoka from straight above. Pale patches over roads are Studio's low-detail distant terrain.*

![East entry](../../../Previews/2026-12-22_map-M3f/2-east_entry.jpg)
*The east entry, looking into the district.*

![Junction](../../../Previews/2026-12-22_map-M3f/3-junction_kg_093.jpg)
*The kg_082 / kg_093 / kg_108 junction close up.*

### M3e (data v4.20, Kirigaoka)
![Kirigaoka from above](../../../Previews/2026-12-22_map-M3e/1-kirigaoka_from_above.jpg)
*Kirigaoka from straight above. Pale patches over roads are Studio's low-detail distant terrain.*

![Uphill street](../../../Previews/2026-12-22_map-M3e/2-street_uphill_kg_014.jpg)
*Looking uphill on kg_014.*

![East entry ramp](../../../Previews/2026-12-22_map-M3e/3-street_kirigaoka_e_ramp.jpg)
*The ramp from kirigaoka_e into the district.*

![Dealership D34](../../../Previews/2026-12-22_map-M3e/4-dealership_D34.jpg)
*Dealership D34, with the park behind it.*

### M3d (data v4.19, Scramble Ring)
![Ring from above](../../../Previews/2026-12-21_map-m3d/1-square_and_ring_from_above.jpg)
*The Scramble Ring and the square from straight above.*

![Looking up at night](../../../Previews/2026-12-21_map-m3d/2-square_night_looking_up_at_ring.jpg)
*From the middle of the square at night, looking up: open sky inside the ring.*

![Balcony with 30 cars](../../../Previews/2026-12-21_map-m3d/3-balcony_30_cars_parked.jpg)
*The parking balcony with 30 cars parked head-in.*

![Crash frame](../../../Previews/2026-12-21_map-m3d/4-crash_test_frame_inner_wall.jpg)
*After an inner 90° crash at top speed: the car stopped at the inner railing.*

### M3c (data v4.18, Shinbaya Scramble)
![Square from above](../../../Previews/2026-12-21_map-m3c/1-square_from_above_20_cars.jpg)
*The 200 × 200 square from above, with 20 cars parked in 4 rows.*

![Square at night](../../../Previews/2026-12-21_map-m3c/2-square_street_level_night_with_deck.jpg)
*The square at street level at night, with the ring_cross deck overhead.*

![Corner signal](../../../Previews/2026-12-21_map-m3c/3-corner_signal.jpg)
*One corner signal pole: car heads for its two arms and a pedestrian head.*

![Mountable kerb](../../../Previews/2026-12-21_map-m3c/4-mountable_kerb_1731_1216.jpg)
*The bevelled (mountable) kerb at (1731, 1216).*

![D19 driveway](../../../Previews/2026-12-21_map-m3c/5-D19_driveway.jpg)
*D19's driveway, now 13%.*

![Mini map Shinbaya](../../../Previews/2026-12-21_map-m3c/6-minimap_shinbaya.jpg)
*The merged mini map in Shinbaya (bottom left).*

![Mini map Ginmon](../../../Previews/2026-12-21_map-m3c/7-minimap_ginmon.jpg)
*The merged mini map in Ginmon.*

### M3b (data v4.17, Shinbaya)
![Shinbaya from above](../../../Previews/2026-12-21_map-m3b/1-shinbaya_from_above.jpg)
*Shinbaya from above, with ring_cross running north–south over it.*

![Shinbaya Scramble](../../../Previews/2026-12-21_map-m3b/2-scramble_street_level_with_deck.jpg)
*Shinbaya Scramble at street level: zebra, signals and the ring_cross deck above.*

![Side street](../../../Previews/2026-12-21_map-m3b/3-side_street_28_wide_with_car.jpg)
*A 28-wide Shinbaya street with a car, in the playtest (night).*

![Ring at the gate](../../../Previews/2026-12-21_map-m3b/4-ring_road_at_central_ave_gate.jpg)
*The ring road at the Central Ave gate.*

![Market St](../../../Previews/2026-12-21_map-m3b/5-market_st_ginmon_no_rails.jpg)
*Market St at Ginmon Crossing, kerbs and no guard rails.*

![D04](../../../Previews/2026-12-21_map-m3b/6-plot_D04_after_levelplots.jpg)
*Plot D04 after LevelPlots: no ground over the pad, a paved driveway to th_2.*

### M3a (data v4.16, Ginmon)
![Ginmon from above](../../../Previews/2026-12-20_map-m3a/1-ginmon_from_above.jpg)
*Ginmon from the south: the five new east–west streets, Akane Street, the two 64-wide avenues and Ginmon Crossing (top).*

![Ginmon Crossing](../../../Previews/2026-12-20_map-m3a/2-ginmon_crossing.jpg)
*Ginmon Crossing: zebra stripes on all four arms and both diagonals, stop lines behind them, a signal on each corner.*

![Suzu Lane](../../../Previews/2026-12-20_map-m3a/3-suzu_lane_28_wide_with_car.jpg)
*Suzu Lane, 28 wide, with kerbs and pavements, in the playtest.*

![D07](../../../Previews/2026-12-20_map-m3a/4-d07.jpg)
*D07 on its new plot north of Ginmon Back, with a paved driveway.*

### M1i (data v4.10)
![Ryusei Falls and the stream](../../../Previews/2026-12-18_map-m1i/falls_from_bridge.jpg)
*Ryusei Falls from the Ryusei Bridge, with the mountain stream above it.*

![Cascades](../../../Previews/2026-12-18_map-m1i/stream_cascades.jpg)
*The cascades halfway up the slope.*

![Spring](../../../Previews/2026-12-18_map-m1i/spring.jpg)
*The spring pool at the top.*

![torii_lane](../../../Previews/2026-12-18_map-m1i/corner_torii_lane.jpg)
*Paved corner: torii_lane. The others: [alley_k1](../../../Previews/2026-12-18_map-m1i/corner_alley_k1.jpg), [nishi_3](../../../Previews/2026-12-18_map-m1i/corner_nishi_3.jpg), [east_hwy_s](../../../Previews/2026-12-18_map-m1i/corner_east_hwy_s.jpg).*

### M1h (data v4.9)
![Whole map](../../../Previews/2026-12-18_map-m1h/map_overview.jpg)
*The whole map from above (north up).*

![Ginmon](../../../Previews/2026-12-18_map-m1h/03_extra_road_after2.jpg)
*Ginmon from the owner's camera: midtown_2 no longer runs beside ginmon_dori.*

![Torii join](../../../Previews/2026-12-18_map-m1h/torii_join.jpg)
*torii_lane meeting Shrine Rd at an angle.*

![Central Ave](../../../Previews/2026-12-18_map-m1h/central_ave_ring_frontage.jpg)
*central_ave reaching ring_frontage.*

![Docks Rd](../../../Previews/2026-12-18_map-m1h/docks_rd_north.jpg)
*The north end of docks_rd at the quay junction.*

### M1g (data v4.8)
![Whole map](../../../Previews/2026-12-18_map-m1g/map_overview.jpg)
*The whole map from above (north up).*

![Skyline corner](../../../Previews/2026-12-18_map-m1g/01_weird_turns_after.jpg)
*The skyline_w / skyline_shrine corner from the owner's camera: junction pad and filled curve edge.*

![Minato Link](../../../Previews/2026-12-18_map-m1g/02_road_ends_after.jpg)
*Minato Link now starts at the ring's edge, with no loose end.*

![Ginmon](../../../Previews/2026-12-18_map-m1g/03_extra_road_after.jpg)
*Ginmon: the stub beside the dealership is gone; midtown_2 still runs beside ginmon_dori.*

![K4 hairpin](../../../Previews/2026-12-18_map-m1g/k4_hairpin.jpg)
*K4 hairpin with filled curve joints.*

![Turnaround pad](../../../Previews/2026-12-18_map-m1g/turnaround_pad.jpg)
*A turnaround pad (r6_access).*

![Barrier row](../../../Previews/2026-12-18_map-m1g/osm_barrier.jpg)
*A street that will continue later (kirigaoka_w).*

### M1e (data v4.5)
![Ryusei Falls from the Ryusei Bridge](../../../Previews/2026-12-17_map-m1e/ryusei_falls.jpg)
*Ryusei Falls, the river source: two textured water sheets over a 75-stud cliff into a plunge pool, seen from the
Ryusei Bridge deck.*

![Hanamori streets](../../../Previews/2026-12-17_map-m1e/hanamori_streets.jpg)
*Hanamori residential grid (Street Plan v2), with one dealership on its plot.*

![U4 overpass](../../../Previews/2026-12-17_map-m1e/u4_overpass.jpg)
*U4: Midtown Avenue East (`midtown_n2_br1`) crossing the Ginmon underground's open cut on a short deck. The walls
standing on the street are an open issue.*

![Ginmon west portal](../../../Previews/2026-12-17_map-m1e/ginmon_west_portal.jpg)
*Ginmon UG west portal (x ≈ −2850): the approach road crosses a street and drops into the open cut.*

![Quay rails](../../../Previews/2026-12-17_map-m1e/quay_rails.jpg)
*Docks: quay_rd along the bay with the new water-side rails; pier decks on the left.*

![HC entry](../../../Previews/2026-12-17_map-m1e/hc_entry.jpg)
*HC: the hill climb leaving Hakuren Rd.*

![Worst junction step](../../../Previews/2026-12-17_map-m1e/worst_step_lake_loop_2_sakura_lane.jpg)
*The worst remaining junction step: lake_loop_2/sakura_lane by the mountain lake, where slab edges show.*

### M1d (data v4.3)
![Kurogane portal](../../../Previews/2026-12-17_map-m1d/kurogane_portal.jpg)
*Kurogane tunnel portal: retaining walls, portal face, roof where the cover starts.*

![Kurogane from above](../../../Previews/2026-12-17_map-m1d/kurogane_from_above.jpg)
*Kurogane tunnel from above: covered part and open cut.*

![Ryusei Bridge](../../../Previews/2026-12-17_map-m1d/ryusei_bridge.jpg)
*Ryusei Bridge (Shrine Rd over the river).*

![Docks and piers](../../../Previews/2026-12-17_map-m1d/docks_piers.jpg)
*Docks with the 4 flat pier decks at Y 8.*

![Ginmon streets](../../../Previews/2026-12-17_map-m1d/ginmon_streets.jpg)
*Ginmon district streets (City Street Plan v1).*

![IC3 foot](../../../Previews/2026-12-17_map-m1d/ic3_foot.jpg)
*IC3: the Minato ramp from the ring deck landing flush on the east highway.*

![U4](../../../Previews/2026-12-17_map-m1d/u4.jpg)
*U4 before data v4.4 (the Ginmon UG east end).*

![Road edge](../../../Previews/2026-12-17_map-m1d/road_edge.jpg)
*A city street edge: the terrain skirt beside the slab (about 1.5 studs of slab side still shows).*

![HC entry M1d](../../../Previews/2026-12-17_map-m1d/hc_entry.jpg)
*HC entry in M1d, for comparison with M1e.*

### M1b / M1c (markers, dealerships, Marketplace)
![Dealership D02](../../../Previews/2026-12-17_map-m1c/dealership_D02.jpg)
*A dealership built on plot D02.*

![Marketplace](../../../Previews/2026-12-17_map-m1c/marketplace.jpg)
*The Marketplace hall and its 600 × 400 lot, reached by market_access from the west.*

![Ridge circuit](../../../Previews/2026-12-17_map-m1c/ridge_circuit.jpg)
*The ridge circuit following the ground (data v4.2).*

![Mini map in play](../../../Previews/2026-12-17_map-m1b/minimap_play.jpg)
*The in-game mini map drawing the new roads (M1b playtest).*

### M1a (first build, quadrants and bridges)
![North-west](../../../Previews/2026-12-17_map-m1a/nw.jpg)
![North-east](../../../Previews/2026-12-17_map-m1a/ne.jpg)
![South-west](../../../Previews/2026-12-17_map-m1a/sw.jpg)
![South-east](../../../Previews/2026-12-17_map-m1a/se.jpg)
*The four quadrants from above after the first build (data v4.0, before the city streets were added).*

![Kumo Bridge](../../../Previews/2026-12-17_map-m1a/kumo_bridge.jpg)
*Kumo Bridge over the mountain lake (Skyline).*

![Kaiko Bridge](../../../Previews/2026-12-17_map-m1a/kaiko_bridge.jpg)
*Kaiko Bridge over the bay, with its two towers.*

![Hill climb hairpin](../../../Previews/2026-12-17_map-m1a/hillclimb_hairpin.jpg)
*A hill climb hairpin (36 wide, up to 14%).*
