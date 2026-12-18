# NEXT: Map M1h (data v4.9: the last open ends and joins from M1g)

Written by the owner's map Claude, 18 Dec 2026. M1g (`f1654b3`) and the mini map chunks (main `869ca8c`) are reviewed and accepted. Great work locating the owner's screenshots and fixing the NaN slab. Report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch.

## Data v4.9 (your M1g items)
- Road ends now snap onto the centreline of the road they meet; a raised deck or tunnel overhead no longer counts as a connection (only its own end does). So: central_ave and circuit_rd reach ring_frontage; midtown_1 reaches market_st; docks_rd now starts at the quay junction; dockside and both kirigaoka_gate ends are `osm_stub` (barriers).
- midtown_2 starts where Ginmon Dori ends (no more sliver beside it). torii_lane now leaves the lake loop's NE side and meets Shrine Rd at an angle. r7_access starts on market_st (no overshoot). hz_e3 and kirigaoka_n removed.
- 124 road pieces; 25 plots, 48 car spawns, 35 spawns; 21 dead ends. Junction heights unchanged.
- New: `Tools/mapguide.py` (the owner's navigation map, run by me) and `Previews/2026-12-18_map-m1g/navigation_map_v4.9.jpg`.

## Steps
0. SYNC. `git pull`. MAP_BRIEF.md first line must end "(v4.9, 18 Dec 2026)" (else STOP). Verify the counts. Replace ServerStorage.MapV2Data. Overwrite the PNG backups.
1. TERRAIN. `workspace.Terrain:Clear()`. Tell me the import steps (Position 0,460,0 | Size 9500,1000,9500 | heightmap_16bit.png + colormap.png | Import). WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3 (|Δ| ≤ 3, else STOP).
2. BuildRoads, small fixes only (show diffs): terrain over the 7 curve wedges (up to 0.65) and the lane-edge lumps at hanamori_rd (4441, −1213) and kurogane (−2001, −1216) cleared by the build, not by hand. Then run the final tool once from start to finish (your M1g note).
3. BUILD once, in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall.
4. GATES (as M1g): open ends (expect 0 except the 4 pier ends with kerbs), junction step, curve gap, pillars in lanes, terrain on decks, rails on roads, feet, poke/float/edge dents, dealerships/lot, tunnels, mini map bytes + chunks, boot log. Ride check torii_lane/shrine_rd_2 and spur/kagero_pass.
5. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-18_map-m1h/: 03_extra_road_after2 (same camera as 03_extra_road_after), torii_join, central_ave_ring_frontage, docks_rd_north, map_overview.
6. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Update MAP_WORKFLOW.md. Commit "Map M1h: data v4.9, last open ends and joins". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

## REPLY FORMAT (nothing else)
## Terrain — Δ table
## BuildRoads diff
## Gates — one line each
## Screenshots — paths
## Commit — hash
