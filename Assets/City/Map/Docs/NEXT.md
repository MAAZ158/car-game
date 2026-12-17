# NEXT: Map M1f (data v4.6: last M1 data fixes, then ready for the owner's test drive)

Written by the owner's map Claude, 17 Dec 2026. M1e (`c29e0f8`) is reviewed and accepted. Ryusei Falls looks great, and thanks for MAP_WORKFLOW.md. This is a short round. Report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch.

## Data v4.6 (your M1e data items)
- `drift_spur` removed (it was a copy of `drift_access`).
- `midtown_n2_br1` shortened to 112 studs, so it spans only the Ginmon cut.
- `sakura_lane` leaves the lake loop at a right angle (the 4.23 acute split is gone in data).
- The Ryusei Bridge deck arches 8 studs: 16–18 above the river (was 8–10).
- 127 road pieces; 25 plots, 48 car spawns, 35 spawns. Junction heights unchanged.

## Steps
0. SYNC. `git pull`. MAP_BRIEF.md first line must end "(v4.6, 17 Dec 2026)" (else STOP). Replace ServerStorage.MapV2Data. Overwrite the PNG backups with the 3 PNGs from git. Update MAP_WORKFLOW.md's state line and history at the end.
1. TERRAIN. `workspace.Terrain:Clear()`. Tell me the usual import steps (Position 0,460,0 | Size 9500,1000,9500 | heightmap_16bit.png + colormap.png | Import). WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3 (|Δ| ≤ 3, else STOP).
2. BUILD once, in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall. No tool changes, except:
   - the kn_1 point 25.5 under the terrain (M1e poke-through): find the cause (the data has kn_1 only 0.8 below the terrain there) and fix it in the tool if it's a build issue; report what it was;
   - the shrine_rd_2/skyline_shrine junction (a 58° meeting in data, heights within 1 stud): report its step after the build, with a screenshot if > 0.5.
3. GATES (same as M1e): junction step (pairs > 0.5 | places | max | worst 5), rails on roads, feet worst, tunnels covered/open, edge dents %, poke %, float %, dealerships/overlaps, lot touches, mini map KB, boot log.
4. TEST DRIVE PREP: in test-drive.md, add checkpoint 20 Ryusei Falls (on the Ryusei Bridge, looking north) and 21 Hanamori grid (centre of hm_1), check that all 21 teleport positions are on a road surface after this build (raycast down; fix any that aren't), and add a short "what to look at" line for each new street area.
5. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-17_map-m1f/: sakura_lane_junction, u4_overpass, shrine_junction, map_overview (same view as M1e).
6. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Commit "Map M1f: data v4.6, final M1 fixes, test-drive prep". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

## REPLY FORMAT (nothing else)
## Terrain — Δ table
## Fixes — kn_1 cause and fix | shrine junction step
## Gates — one line each
## Test drive — checkpoints all on road (yes/no, fixed ones)
## Screenshots — paths
## Commit — hash
