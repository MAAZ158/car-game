# NEXT: Map M2b, data v4.12 (level mountain junctions) + the ring underpasses

Written by the owner's map Claude, 19 Dec 2026. M2a (`53800eb`) is reviewed: good work, and the plane-fit, the clockwise check and not rerunning BuildRoads were all right calls. Its open points are fixed here: data v4.12 gives RB1, RB4, RB5 and HC **level platforms** in the road data itself, so the junctions can be built flat. U3, U7 and the interchanges IC1–IC3 are **M2c** (they need new ramp data); don't touch them.

## Rules
Same as M2a: place 101347881120570 only (STOP if PlaceId == 118121598057756); `src/` untouched; branch `map-v2`; backup `G:\roblox games\car-game-backups\2026-12-19_M2b_before.rbxm` before the batch. The only tools you may edit are `BuildJunctions.luau` (anything) and `BuildRoads.luau` (**only** the pillar placement, step 3).

## Data v4.12 (what changed)
- Road samples within the platform radius are at exactly the junction height: **RB1 71.5 (140), RB4 219.1 (150), RB5 261.4 (160), HC 197.0 (120)**; the roads are re-graded outside. The hill climb starts level on HC.
- `race_starts.hakuren_hillclimb` is now on the hill climb (off RB5's island). The car spawn in HC's mouth moved. `r1_access` starts 220 studs east of RB6 (off its rim).
- Unchanged: 124 roads, 24 dead ends, 25 plots, 48 car spawns, 35 spawns; RB3 20.1, K1 556.8, SUMMIT 720.3, X1 19.3.

## Steps
0. **Sync.** `git pull`. `MAP_BRIEF.md` line 1 must contain "(v4.12, 19 Dec 2026)" (else STOP). Replace ServerStorage.MapV2Data from `Data/`. Copy the 3 PNGs to `G:\roblox games\car-game-backups\map\`.
1. **Terrain.** `workspace.Terrain:Clear()`. Tell me the import steps (Position 0,460,0 | Size 9500,1000,9500 | heightmap_16bit.png + colormap.png | **Import**). WAIT for "terrain done". Raycast checks (|Δ| ≤ 3, else STOP): RB3 20.1, RB5 261.4, K1 556.8, SUMMIT 720.3, X1 19.3, and the platforms RB1 71.5, RB4 219.1, HC 197.0.
2. **BuildJunctions patches:**
   a. `LEVEL = true` by default. Each ring/box is flat at the height of its arms at the edge (they now agree within 0.5; if any arm is more than 1 off, report it and use the plane fit for that junction only).
   b. **Guard rails** round RB1, RB4, RB5 and HC: the Touge `GuardRail` (0.8×3, Metal) along the ring's/box's outer edge wherever the terrain 6 studs outside is more than 4 below the road, broken at every arm mouth. In `JunctionProps`.
   c. **Banks:** where the cut behind a junction is more than 10, blend over 60 studs (not 24) so the bank is no steeper than about 40°. Report the new max bank slope at RB4 and RB5.
   d. **Overlap:** wherever a junction surface overlaps a road slab, the junction surface is 0.03 above it (gate: 0 samples within 0.01 on junction surfaces).
   e. **HC mouth:** the 1.59 step at the side of the hill climb's mouth: extend the box corner (wedge) so the mouth's full width meets the box; step ≤ 1.2.
   f. **RB5 sign:** drop "Kirigaoka Heights" (no road there until M3). Signs list only arms that exist.
3. **Ring underpasses U1, U4, U5, U6, and U2** (U2: find where `minato_link` crosses over `docks_rd`; the U2 marker is about 200 studs off it). For each, where an elevated deck crosses a ground road:
   - **Headroom:** road top to deck underside ≥ 16 across the ground road's full width. Report the minimum per underpass.
   - **Pillars:** no pillar within (road width / 2 + 4) of the ground road's centreline. **BuildRoads patch (pillars only):** when a pillar would land there, shift it along the deck to the nearest clear spot; if the gap is then more than 220, add a pillar on each side of the road instead. Nothing else in BuildRoads changes.
   - **Greybox dressing** (in `JunctionProps`, tag `MapV2Junction`, built by BuildJunctions): a Concrete abutment wall 2 thick along each side of the ground road under the deck (height = headroom, length = deck width + 10, set back road width/2 + 3 from the centreline), and a yellow-black clearance board ("16 studs") on the deck's edge facing each approach.
4. **Build once, in order:** BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall, BuildJunctions. (Fresh terrain, so BuildRoads is safe to run.)
5. **Gates** (one line each, numbers): all M2a gates again, but grade is judged against each arm's own road `max_grade` (hill climb 0.14, pass 0.08, …) instead of a flat 8%, and every ring/box must be level (cross-slope ≤ 1%); open ends 0; junction step ≤ 1.2 (max and place); curve joints and tunnel cover as M1i; underpass headroom and pillar clearance per underpass; mini map draws the 7 rings and 2 boxes; JSON size.
6. **Playtest drive:** RB4 and RB5 (both through arms), HC (hakuren_rd both ways, then up the hill climb from the box), RB1, RB6 (in from r1_access), and under U1, U4, U5 and U6. One line each.
7. **Screenshots** (≤ 1600 px, < 1 MB) → `Assets/Previews/2026-12-19_map-m2b/`: top-down RB4, RB5, HC, RB1, RB6; driver's view entering RB5 from Kagero Pass; driver's view under U1 and under U6; `hillclimb_start.jpg` (race-start pad on the hill climb).
8. Tell the owner to save (File → Save). PROGRESS_ASSETS.md entry at the top; "### M2b gate results" in MAP_WORKFLOW.md. Commit "Map M2b: data v4.12, level mountain junctions, ring underpasses" and push to `map-v2`.

DO NOT: touch U3, U7, IC1, IC2, IC3 (M2c); edit `src/`; run `tools/BuildCity.luau`; touch `ServerStorage.OldMap`; publish; edit this file.

## REPLY FORMAT (nothing else)
## Terrain: Δ table (8 points)
## Junctions: level result per junction, rails, banks, overlap, HC step
## Underpasses: headroom / pillars moved / dressing, per underpass
## Gates: one line each
## Playtest: one line each
## Screenshots: paths
## Commit: hash
