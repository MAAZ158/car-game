# NEXT: Map M1e (data v4.5: more streets, Ryusei Falls, junction landings, Ginmon UG crossings)

Written by the owner's map Claude, 17 Dec 2026. If you already started M1e on v4.4, finish and push it first, then pull and run this on v4.5. M1d (`cefa437`) is reviewed: good work, especially the junction yield rule and the re-run warning. This round fixes what M1d left to data, then re-measures. Report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch.

## What changed in data v4.5 (owner: "the map feels empty", "the river just starts")
- Street Plan v2: 20 more streets outside the OSM zones. 128 road pieces, about 222,900 studs; 25 plots, 48 car spawns, 35 spawns.
- Ryusei Falls: the river starts at a plunge pool with a 75-stud cliff behind it (`markers.json` → `waterfall`). The river channel is 10 deeper, so the bridges clear it.

## Also in data (from v4.4)
- Shared end nodes (hakuren_rd/kagero_pass, skyline_summit/hill_climb, skyline_shrine/skyline_w and 16 more): both roads now share one level landing at the node.
- Ginmon UG starts further west (x ≈ −2850), so nishi_1 crosses its covered part. midtown_n2 crosses the east portal cut on a short deck, `midtown_n2_br1`.

## Steps
0. SYNC. `git pull`. MAP_BRIEF.md first line must end "(v4.5, 17 Dec 2026)" (else STOP). Replace ServerStorage.MapV2Data. Overwrite the PNG backups with the 3 PNGs from git.
1. TERRAIN. `workspace.Terrain:Clear()`. Tell me: Terrain Editor > Import, heightmap_16bit.png + colormap.png from Assets/City/Map/Data, Position 0,460,0, Size 9500,1000,9500, click Import. WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3 (|Δ| ≤ 3, else STOP).
2. BuildRoads tweaks (minimal diffs, show them):
   a. **Shared end nodes:** when two or more roads end at the same node, the lower rank yields to the higher (tie: the later road in roads.json yields). No pair may be left with neither yielding.
   b. **Water-side rails:** also build rails along any ground-road edge where the terrain within 12 studs is water or drops more than 6 (quay_rd along the bay, at x ≈ 3957). Rails still skip junction mouths.
   c. **Ryusei Falls** (greybox, new `Tools/BuildWaterfall.luau`, tag `MapV2Water`, in `workspace.City.Markers.Waterfall`): from `markers.json` → `waterfall`, a falling-water sheet from `top` to `bottom`, `width` wide, facing south (2 overlapping anchored parts, CanCollide false, light blue, Transparency 0.35, Material Glass; a Texture with a vertical water pattern scrolled downward by a small server script). A ParticleEmitter mist at the bottom (white, low rate, Lifetime 2–3, Speed 4–8) and a looping waterfall Sound (RollOffMaxDistance 300) if a suitable free sound exists in the toolbox; otherwise skip the sound and say so. Don't touch the terrain.
   d. Nothing else changes. Build exactly ONCE, on the freshly imported terrain (your M1d warning).
3. REBUILD in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace.
4. GATES (same method as M1d): junction step ≤ 0.5 (report the count of pairs over 0.5, the places, the max, and the 5 worst with road ids); rails on roads 0; feet |Δ| ≤ 0.2; tunnel covered/open per tunnel; edge dents ≤ 2%; poke ≤ 0.5%; float ≤ 1%; 25 dealerships with 0 overlaps; only market_access touches the lot; mini map KB. If the junction step still fails at a few places, don't STOP: list them, and I'll fix them in data.
5. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-17_map-m1e/: ryusei_falls (from the Ryusei Bridge), map_overview (high view of the whole city, to compare with m1d), hanamori_streets, u4_overpass (midtown_n2 deck over the Ginmon cut), ginmon_west_portal, quay_rails, hc_entry, the worst remaining junction step (if any).
6. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Commit "Map M1e: data v4.5, Street Plan v2, Ryusei Falls, junction landings". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

## REPLY FORMAT (nothing else)
## Terrain — Δ table
## BuildRoads diff — a, b | BuildWaterfall — what it builds
## Gates — junction step (pairs > 0.5 | places | max | worst 5) | rails on roads | feet worst | tunnels covered/open | edge dents % | poke % | float % | dealerships/overlaps | lot touches | mini map KB
## Screenshots — paths
## Commit — hash
