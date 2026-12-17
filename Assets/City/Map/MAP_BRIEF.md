# Car Game Map: Claude Code Brief (v2, 17 Dec 2026)

You coordinate building the new map. Read this file, `Assets/PIPELINE.md` and `Assets/City/Shibuya/NOTES.md` fully before acting. Work one stage at a time and report back after each. Log each step in `Assets/PROGRESS_ASSETS.md`.

## 1. Sources of truth (in this order)
1. `Assets/City/Map/Data/roads.json` and `markers.json` hold exact road centrelines, widths, modes and heights, plus spawns, dealership lots, junctions and race starts.
2. `Assets/City/Map/Data/heightmap_16bit.png` (or `heightmap_8bit.png`) and `colormap.png` are the terrain. Roads are already carved into it.
3. Plan pages, for layout intent and junction shapes (ask the user for the links if needed): Merged Map v3, Road Plan v3, City Street Plan v1, Junction Plan v1.
4. `Assets/City/Map/Data/preview.png` is a top-down check image.

If something isn't covered here, ask. Don't redesign, move or rename areas. All names are original placeholders: never use real brands, logos or landmark copies.

## 2. Fixed decisions (do not re-plan)
- Map: 12,000 × 12,000 studs, centred on the origin. X and Z run from −6000 to 6000; north = −Z; Y = height.
- Plan to Studio: X = x·10 − 6000, Z = y·10 − 6000, where (x, y) are plan units.
- Widths in studs: highway, pass, Skyline, arterial and elevated = 64 (4 lanes, 14-stud lanes + 8-stud median); connector = 56; local, exit and hill climb = 30 (2 lanes); side street = 30; alley = 18–20.
- Max grades: highway 6%, pass and connector 8%, Skyline and local 10%, K-exits 12%, hill climb 14%. `roads.json` already meets them.
- Key heights (studs): coast +10; city +15 to +40; elevated ring deck +75 (about 60 above ground); Kagero Pass +160 → crest +393 → +330 at RB5; Skyline +450 to +695; summit car park +900; lake +42; mountain lake +450; sea 0.
- Roblox limits: 20k triangles per mesh; 2,048 studs max per MeshPart axis (split longer pieces); one material per MeshPart.
- Units: Blender works in metres, 1 stud = 0.28 m. Uploads via MCP `upload_asset` arrive as 1 Blender metre = 1 stud, so use `model:ScaleTo(1/0.28)` in Studio (the exact steps are in `Assets/PIPELINE.md`).
- Credits: "© OpenStreetMap contributors" must show in the game (and the Meshy credit if any Meshy model ships).
- Existing gameplay systems stay untouched. The map work is separate from car and gameplay code.

## 3. Tools (already installed on this PC; don't reinstall, see `Assets/PIPELINE.md`)
| Tool | Use for |
|---|---|
| Roblox Studio MCP | All building, terrain import, scripts, testing |
| Blender 5.3 + BlenderMCP (`blender` MCP server) | Buildings, bridge, tunnel and junction meshes, cleanup, export |
| BlenderGIS 2.2.14 (patched: HTTPS, User-Agent, Overpass server) | OSM import of Shinbaya Core and Kirigaoka (M3). Overpass often returns 502: download once, keep small queries |
| 21 Blender skills in `.claude/skills/` | Map work uses environment-artist, procedural-modeling, geometry-nodes, archviz, set-dressing, scene-assembly, vegetation-artist, asset-optimization, lod-pipeline, collision-proxy, export-pipeline, qa-review. Our NOTES.md files win over a skill |
| Three.js 0.187 (`Assets/City/Generator/`) | Optional: load `roads.json` + `markers.json` into the existing preview page for a quick 3D layout check before Studio |
| Sculta (user's laptop, prompts from Claude) | Props (trees, lamps, signs, barriers) as `.glb`; rules in the project doc "Sculta → Roblox" |

## 4. Repo layout (branch `map-v2`, created from `asset-pipeline`)
```
Assets/City/Map/
  Data/   roads.json, markers.json (committed) + heightmap_*.png, colormap.png, preview.png (git-ignored: keep local, back up outside the repo)
  Tools/  gen.py, preview.py   (regenerate data if the plan changes)
  Docs/   map-streets.md, test-drive.md, export-settings.md
```
Blender files and exports follow the existing rules (`Assets/City/Shibuya/Blender`, `Export`, git-ignored).
Studio hierarchy: `Workspace.Map` contains `Roads/<chunk>/<road_id>`, `Markers/{HomeSpawns,Junctions,RaceStarts}`, `Plots` (DealershipPlot), `SpawnPoints` (CarSpawnPoint) and `Chunks/<chunk>/...`. Don't run `tools/BuildCity.luau`: it builds the old city.

## 5. Chunks (4 × 4, each 3,000 × 3,000 studs)
Columns A–D run west→east (X −6000, −3000, 0, 3000). Rows 1–4 run north→south (Z −6000, −3000, 0, 3000).
| | A | B | C | D |
|---|---|---|---|---|
| 1 | West range, falls, shrine, Skyline west | Mountain lake, Kumo Bridge, pass west, K4 | Ridge circuit, K2, IC1, bamboo | Mt Hakuren, hill climb, K1, RB5, Hakuren Rd |
| 2 | Hanazono, lake, R1, R4 | Kita, R7, central circuit, Kurogane W | Kirigaoka W, ring NW, core N | Kirigaoka E, Hanamori II, IC3 |
| 3 | Farmland, RB2 | Ginmon, Nishi, drift car parks, RB3 | Shinbaya Core, crossing, Midtown E, IC2 | Core E, docks, bay, Kaiko Bridge |
| 4 | Tekko Yard, beach W, ocean | RB7, beach E, R5, U3 | Yotsukado X1, south tunnel A | R6, south tunnel B, forest E, East Hwy S |
A road belongs to the chunk that holds its first point. Use `StreamingEnabled = true`.

## 6. Stages (map stages M0–M6; separate from game Phases 10/12)
Visual polish (lighting, decoration) belongs to game Phase 12. M0–M3 are structure.

**M0 – Prep (no building).** Branch `map-v2`. Work only in place copy `CarGame_MapV2` (the user saves it via File → Save As). Copy this pack into `Assets/City/Map/`. Export the current map's street style to `Assets/City/Map/Docs/map-streets.md`: widths, turn radii, junction types and sizes, ramp angles, kerb and sidewalk sizes. Confirm the tools in section 3 still work (no installs).

**M1 – Greybox terrain + roads + markers.** Acceptance: drive every road and route end to end.
1. Terrain: Terrain Editor → Create → Import. Use `heightmap_16bit.png` (fall back to `heightmap_8bit.png` if it's rejected) with `colormap.png`. Region: Position (0, 560, 0), Size (12000, 1200, 12000); this maps black = Y −40 and white = Y +1160. Check it: compare terrain height at 5 junctions (`markers.json`) with the file; they should be within ±3 studs. Adjust Position Y if they're off.
2. Roads: write a builder (a Studio plugin script or a command-bar module) that reads `roads.json`.
   - **ground:** anchored Asphalt parts between consecutive points; top surface at point Y; thickness 2; overlap by 2 studs so bends have no gaps; closed loops (`closed=true`) join last to first.
   - **elevated:** concrete deck, thickness 4, with pillars every ~120 studs down to the terrain, plus side barriers 3 studs high.
   - **bridge:** deck plus barriers; Kaiko gets 2 towers at 1/4 and 3/4 of its length.
   - **tunnel:** road plus walls plus a roof box 40 studs high; carve the terrain to Air inside; open trench where the terrain cover is thin (near the portals).
   - Group by chunk and id. Keep the part count sane: merge straight runs where the heading changes by less than 1°.
3. Markers, made exactly like `tools/BuildCity.luau` makes them so the game code keeps working:
   - `dealership_plots` → `DealershipPlot` part 110×1×120, attributes `PlotId` and `District`, tag `DealershipPlot`, `CFrame.lookAt(pos, pos + look)` (plot-local −Z faces the road). The ground under each plot is already flat. Nothing may stand in the plot box below 62 studs. The other 11 plots (`dealership_plots_after_osm`) go in after M3.
   - `car_spawn_points` → `CarSpawnPoint` part 8×1×16, attributes `District` and `RoadKind`, tag `CarSpawnPoint`.
   - `spawns` (35 homes) → `HomeSpawn` markers (attributes `Area`, `Home`). Moving player spawns from dealerships to homes is a gameplay change: don't touch game code; list what would need changing.
   - Junction IDs as BillboardGui labels; race starts as chequered pads.
4. Test drive with an existing car. Check widths, grades, hairpins (K1, K2, K4, hill climb, Skyline descents), ring ramps and bridge clearance. Log problems in `Assets/City/Map/Docs/test-drive.md`.

**M2 – Junction pass.** Build the grade separations and ramps from Junction Plan v1:
- IC1 trumpet, IC2 diamond, IC3 directional
- U1–U7 underpasses (U3 and U7 are at-grade in the data for now: lower the highway about 20 studs there)
- Yotsukado X1, roundabouts RB1–RB7 (about 200 studs across; RB3 280)
- the hill climb junction HC on Hakuren Rd

Acceptance: every junction works in every direction.

**M3 – OSM districts + prototype street.**
- BlenderGIS: import a ~1 km area for Shinbaya Core and the area for Kirigaoka (R2/R3 spawns move onto real streets afterwards).
- Scale 3.57; tiles ≤ 2,048 studs; buildings as simple boxes first. Remove real names and brands.
- Join the imported streets to the ring frontage road and the gates (U1, U4–U6, Kirigaoka links).
- Ginmon: user to decide between OSM and the Street Plan layout.
- Add the core and Kirigaoka dealership plots and car spawn points on the imported streets.
- Build one prototype street (Ginmon Dori): road, kerbs, sidewalks, 2–3 buildings, sakura trees, street lights, traffic signals, signs, markings, plus a day/night test. The user approves it before scaling up.

**M4 – Buildings and district streets** (Street Plan v1 for Ginmon, Midtown, Kita, Nishi, docks, Tekko Yard, R1/R4–R7). Use modular buildings with variations; detail levels by region: core highest, residential medium, mountains mostly terrain and trees.

**M5 – Vegetation and street furniture.** Sculta props in 3 detail tiers (hero, standard, distant); one mesh per prop, reused; scattered by script per zone (sakura in Hanazono, Hanamori and Hanamori II; bamboo; evergreen; pines on the mountains).

**M6 – Lighting, atmosphere, optimisation** (in game Phase 12; optimisation checks run at every stage).

## 7. Rules
- Inspect before changing. Never overwrite existing systems, scripts or assets.
- Build and test in small chunks. Show a screenshot or summary at the end of each stage and wait for approval.
- Don't call anything "Roblox-ready" until it has been imported and tested in Studio.
- Document scale, pivots, export settings and naming in `Assets/City/Map/Docs/`.
- Keep reports short and beginner-friendly.

## 8. Known data notes
- K3 was dropped: there was no room for a safe descent between the ridge circuit and the pass. The ridge circuit joins the Skyline directly.
- The hill climb now starts at junction HC on Hakuren Road and goes up the east face of Mt Hakuren. RB5 has 3 arms.
- Kirigaoka sits on a hillside from about +30 to +330 (higher than the first proposal).
- Tunnel cover is thin near the portals by design, so build those parts as open trenches.
- Shinbaya Core and Kirigaoka have no plots or car spawns yet, because their streets come from OSM in M3.
- To change the plan: edit `Assets/City/Map/Tools/gen.py` (it holds the road paths in plan units), run it, then rebuild the affected chunks.
