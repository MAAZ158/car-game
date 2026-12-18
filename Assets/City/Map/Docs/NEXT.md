# NEXT: Map M1g (data v4.8: the owner's test drive + your test-drive results)

Written by the owner's map Claude, 18 Dec 2026. Your test-drive commit (`53eeb5f`) is reviewed: excellent work, and your BuildRoads fixes go live in this build. Report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch.

## The owner's test drive (screenshots in `Assets/Previews/2026-12-18_owner-testdrive/`)
1. `01_weird_turns.jpg`: "what are these weird turns". The mini map shows K4 coming down to Kagero Pass. In data K4 ended 62 studs short of the pass and 22 higher (fixed in v4.8). The hairpins also look faceted: the outer edge is a sawtooth of part corners.
2. `02_road_ends.jpg`: "the road literally ends and the car could fall off" (near U2 / IC3 / U6, docks).
3. `03_extra_road.jpg`: "why is there an extra weird looking road there" (city grid with a dealership).

## Data v4.8 (my side)
- **No open ends:** 55 ground-road ends were extended straight to the next road (≤ 300 studs) or trimmed back to their last crossing. The 20 that can't connect are in `markers.json` → `dead_ends`, each `turnaround` or `osm_stub` (the road continues into an OSM zone in M3; this includes the south tunnels' north portals inside the ring).
- K4 now ends on Kagero Pass. Minato Link starts on the ring's east side (it started inside the NE corner). S-curve hooks removed (ring_frontage, midtown_n1, hz_w3). circuit_rd no longer cuts through the central circuit (circuit_w + circuit_rd links). quay_rd bends into Docks Road at both ends.
- Your data items: farm_link removed (it overlapped farm_lane_s, which now runs to x 330); fm_1 stops at farm_lane_s (clear of the Ginmon UG ramp); hz_s1 stops short of the Kurogane portal; drift_spur and alley_g3 removed; v4.7 level T-approaches (shrine junction) included. torii_lane/shrine_rd_2 and kirigaoka_n/kagero_pass: v4.7 levels them; if they still step > 1, report them and don't hand-fix.
- 126 road pieces, about 218,700 studs; 25 plots, 48 car spawns, 35 spawns; 20 dead ends. Junction heights unchanged.

## Steps
0. SYNC. `git pull`. MAP_BRIEF.md first line must end "(v4.8, 18 Dec 2026)" (else STOP). Verify the counts above. Replace ServerStorage.MapV2Data. Overwrite the PNG backups.
1. LOCATE the 3 owner screenshots: for each, give the camera position (X, Z), the roads in view, and the cause in one line. Use the mini map, the junction labels and the plots.
2. TERRAIN. `workspace.Terrain:Clear()`. Tell me the import steps (Position 0,460,0 | Size 9500,1000,9500 | heightmap_16bit.png + colormap.png | Import). WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3 (|Δ| ≤ 3, else STOP).
3. BuildRoads additions (minimal diffs, show them), on top of your test-drive fixes:
   a. **Dead ends** from `markers.json` → `dead_ends` (pos, look, width, kind):
      - `turnaround`: a flush round pad at the end, diameter 2 × width, same material and top as the road, edge rails where the drop is > 6.
      - `osm_stub`: the road surface continues to the end; a row of concrete barriers across it 6 studs before the end, and a sign "Road opens soon".
      Put pads and barriers in `Expressway/` (like your JunctionPads), so the mini map string doesn't grow.
   b. **Curve joints:** on curves, fill the gap at each joint's outer side between consecutive parts (a wedge or fan piece, same top), so the road edge is continuous, with no sawtooth. Gate: max gap between consecutive parts' outer corners ≤ 0.5 studs on every road.
   c. **Open-end gate:** every road end touches another road's surface, a turnaround pad or an osm barrier. Gate: 0 open ends (list any).
4. BUILD once, in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall.
5. MINI MAP: report the MapData size before the boot test. If it is over 199,000 and the minimap-chunks change is not merged into map-v2, STOP before booting and tell me.
6. GATES (as M1f) + open ends 0 + curve-joint gap + pillars in lanes 0 + terrain on decks 0. Boot log.
7. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-18_map-m1g/: one "_after" for each owner screenshot from the same camera, k4_hairpin (curve joints), a turnaround pad, an osm barrier, map_overview.
8. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Update MAP_WORKFLOW.md. Commit "Map M1g: data v4.8, no open ends, curve joints, owner test-drive fixes". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

## REPLY FORMAT (nothing else)
## Owner screenshots — 1/2/3: position | roads | cause
## Terrain — Δ table
## BuildRoads diff — a, b, c
## Gates — one line each (incl. open ends, curve gap, mini map size)
## Screenshots — paths
## Commit — hash
