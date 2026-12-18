# NEXT: Map M1i (data v4.10: spring + stream above Ryusei Falls, last data items from M1h)

Written by the owner's map Claude, 18 Dec 2026. M1h (`9e11c1e`) is reviewed and accepted: open ends PASS, and the terrain sweep is a great addition. The owner checked the fixes in game and is happy with them. Report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch.

## Data v4.10
- **Owner request:** Ryusei Falls should start from the top of the mountain, with a small water source. The terrain now has a small spring pool high in the western range (+462) and a narrow stream (about 16 studs) tumbling down to the falls lip (+215, a 5-stud notch in the 220 cliff top). `markers.json` → `waterfall.spring` (position) and `waterfall.stream` (31 points, bed heights, downstream order).
- **Your M1h data items:** snapped starts no longer fold back (hz_w1, hanamori_rd). A road end heading into an OSM zone is kept and gets an `osm_stub` barrier, never trimmed (dockside is back; central_ave continues past ring_frontage to a barrier under the ring at IC2). 124 road pieces, 24 dead ends; 25 plots, 48 car spawns, 35 spawns. Junction heights unchanged.

## Steps
0. SYNC. `git pull`. MAP_BRIEF.md first line must end "(v4.10, 18 Dec 2026)" (else STOP). Verify the counts. Replace ServerStorage.MapV2Data. Overwrite the PNG backups.
1. TERRAIN. `workspace.Terrain:Clear()`. Tell me the import steps (Position 0,460,0 | Size 9500,1000,9500 | heightmap_16bit.png + colormap.png | Import). WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3 (|Δ| ≤ 3, else STOP). Also check the stream: raycast at the spring and at every 5th stream point; the surface must be Water within 3 studs of the bed + 4. Report misses.
2. BuildWaterfall additions (show diff), so the stream reads as flowing water:
   a. **Spring:** a gentle bubbling ParticleEmitter at the spring (white, low rate, short lifetime) and a quiet trickle Sound (RollOffMaxDistance 120) if a free one exists; otherwise skip the sound and say so.
   b. **Cascades:** wherever the stream bed drops more than 6 studs between two points, a small falling-water sheet (like the falls, width 14, from the upper point to the lower), with a little mist at the bottom. Expect about 10–15.
   c. **Flow:** a thin, see-through, downward-scrolling water texture strip along the stream between cascades (CanCollide false), so it doesn't look like still water on a slope.
   Everything goes in `City.Markers.Waterfall`, tag `MapV2Water`. Don't touch the terrain.
3. BuildRoads build items (show diffs): the small unpaved corners 1.2–3.1 below the road (torii_lane −2434, −3080; alley_k1 −1537, −316; nishi_3 −2460, 2609; east_hwy_s 4474, 3978): pave them with the junction-pad logic, then re-measure.
4. BUILD once, in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall.
5. GATES (as M1h): open ends, junction step, curve gap, terrain over roads, pillars/decks/rails, feet, poke/float/edge dents, dealerships/lot, tunnels, mini map bytes + chunks, boot log.
6. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-18_map-m1i/: falls_from_bridge (whole falls with the stream above), stream_cascades (mid-slope), spring (close), the 4 paved corners.
7. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Update MAP_WORKFLOW.md. Commit "Map M1i: data v4.10, mountain spring and stream above Ryusei Falls". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

## REPLY FORMAT (nothing else)
## Terrain — Δ table | stream check
## BuildWaterfall diff — a, b, c (cascade count)
## BuildRoads diff — corners
## Gates — one line each
## Screenshots — paths
## Commit — hash
