# NEXT: Map M1d (data v4.3 + build fixes from the owner's test drive)

Written by the owner's map Claude, 17 Dec 2026. Report in the format at the end.

Place 101347881120570 only (STOP if PlaceId == 118121598057756). src/ untouched. Branch map-v2. Backup `.rbxm` before the batch (CLAUDE.md).

## Owner's test-drive findings this answers
1. Hill climb: guard rails sit on the road at its entry and block the way in.
2. Roads feel bumpy ("klunky"), with steps where roads meet.
3. Tunnels: the road isn't really built, and a big grass hump shows the tunnel shape above ground.
4. Shrine Rd at B3 should cross the river on a raised bridge.
5. Too few roads.
6. U4 looks wrong: Ginmon UG popped up under the ring and stopped.
7. IC3: the car can't climb onto the Minato Link ramp from the highway.
8. Road edges have big dents/trenches beside them.

Data fixes in v4.3 (already in this commit): 3, 4, 5, 6, plus junction heights for 2. Build fixes below: 1, 2, 3, 7, 8.

## Steps
0. SYNC. `git pull`. Assets/City/Map/MAP_BRIEF.md first line must end "(v4.3, 17 Dec 2026)" (else STOP). Read brief §8 v4.3. Verify: 106 roads, 25 plots, 48 car spawns, 35 spawns. Replace ServerStorage.MapV2Data. Overwrite the PNG backups with the 3 PNGs from git.
1. TERRAIN. `workspace.Terrain:Clear()`. Tell me: Terrain Editor > Import, heightmap_16bit.png + colormap.png from Assets/City/Map/Data, Position 0,460,0, Size 9500,1000,9500, click Import. WAIT for "terrain done". Check RB3 20.1, RB5 261.4, K1 555.7, SUMMIT 720.3, X1 19.2 (|Δ| ≤ 3, else STOP).
2. BuildRoads changes (minimal diffs, show them):
   a. **Class `alley`** (28 wide) → `Roads/`, same as `local`.
   b. **Junction mouths:** where a road's part overlaps a higher-rank road's surface, cut the lower-rank part at the other road's edge (no part stacked on another road's deck). Measure afterwards: sample the top surface on a 4-stud grid over every junction mouth (within 80 studs of each junction in markers.json plus every road-end-meets-road point); report the max step between neighbouring samples. Gate: ≤ 0.5.
   c. **Guard rails:** never on a road surface. Place them outside the edge (offset width/2 + 1), and skip any rail within (other road width/2 + 16) of another road's centreline, so junction mouths stay open. Gate: 0 rail parts intersecting any road part (GetPartsInPart).
   d. **Ramp and bridge feet:** where an elevated/bridge piece meets a ground road, the deck top meets the road top flush (|Δ| ≤ 0.2); no end wall, kerb or abutment across the lane; side walls start ≥ 8 studs from the foot. Check every foot, including IC3 (minato_link → east_hwy_n), both Kumo ends, both Kaiko ends and the new bridge pieces.
   e. **Tunnels:** TUNNEL_CLEAR 40 → 24. Covered part: carve only the interior box; never add terrain above the original ground. Open cut (cover < 5): retaining walls, no roof, and a concrete portal face where the cover starts. Report each tunnel's covered and open lengths (expected about: kurogane 2,500 covered, ginmon_ug 1,800, south_tun_a 720, south_tun_b 750).
   f. **New bridge pieces** (`shrine_rd_br1` Ryusei Bridge, `lake_loop_br1`, `pier_1_br1`–`pier_4_br1`): deck + piers + side walls like kumo_bridge; never fill terrain in water under them. Pier decks end with a low kerb at the outer end.
   g. **Road edges:** extend the terrain conform with a skirt: fill terrain up to the road-edge height for 12 studs beyond each edge, blending to the natural ground over the next 24, and don't clear below the edge level there. Measure: every 64 studs along every ground road, sample the terrain top at edge+4 and edge+12; report the % of samples more than 4 studs below the road edge. Gate: ≤ 2%.
3. REBUILD in order: BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace. Old-map tags stay off.
4. GATES (as M1c): poke-through ≤ 0.5%, floating ≤ 1%, 25 dealerships with 0 road overlaps, only market_access touches the lot. Plus the gates in 2b, 2c, 2g. Mini map JSON size.
5. test-drive.md: add checkpoints 14 HC entry (hill climb start on hakuren_rd), 15 IC3 foot, 16 Ryusei Bridge, 17 Ginmon Dori (mid), 18 U4 (ginmon_ug east portal), 19 Pier 2. Add them to both teleport tables.
6. Screenshots (≤ 1600 px, < 1 MB) → Assets/Previews/2026-12-17_map-m1d/: hc_entry, ic3_foot, kurogane_portal, kurogane_from_above (no hump), u4, ryusei_bridge, ginmon_streets (high view), docks_piers, road_edge (close, any city street).
7. Tell me to save the place (File > Save). PROGRESS_ASSETS.md entry at the top. Commit "Map M1d: data v4.3 + build fixes (junctions, rails, feet, tunnels, edges)". Push.

DO NOT: run tools/BuildCity.luau; edit src/; delete ServerStorage.OldMap; publish; edit this file.

## REPLY FORMAT (nothing else)
## Terrain — Δ table
## BuildRoads diff — a–g, diff blocks
## Gates — junction max step | rails on roads | feet Δ (worst 3) | tunnel covered/open per tunnel | edge dents % | poke % | float % | dealerships/overlaps | lot touches | mini map KB
## Screenshots — paths
## Commit — hash
