# NEXT: Map M2a, at-grade junctions (RB1–RB7, HC, X1)

Written by the owner's map Claude, 19 Dec 2026. **M1 is signed off** (data v4.10, place as left by M1i `8f21723`). M2 is approved; it runs as M2a (this), M2b (underpasses) and M2c (interchanges). M2a needs no data change and no terrain re-import.

Read first: `MAP_BRIEF.md` §2, §4, §6 (M2), and the Junction Plan v1 cards for RB5 (#4) and Yotsukado X1 (#1). The plan page is in the brief's sources list; if you can't open it, the specs below are complete.

## Rules
- Place 101347881120570 only (STOP if PlaceId == 118121598057756). `src/` untouched. Branch `map-v2`.
- Backup `.rbxm` before the batch: `G:\roblox games\car-game-backups\2026-12-19_M2a_before.rbxm`.
- `BuildRoads`, `BuildMarkers`, `BuildDealerships`, `BuildMarketplace` and `BuildWaterfall` are NOT edited. All new work goes in a new tool `Assets/City/Map/Tools/BuildJunctions.luau`, run **after** them.
- `BuildJunctions` must be **idempotent**: tag everything it makes `MapV2Junction` and destroy the tag first. It may **edit or destroy `MapV2Road` parts only inside a junction's radius** (cut list below), and because BuildRoads rebuilds those parts every time, the order is always BuildRoads → … → BuildJunctions.
- Mini map: `MapService` draws only direct children of `City.Roads`, `.Expressway`, `.Touge`. Driveable ring and box slabs go **directly in `City.Roads`**, Name `arterial`, attribute `RoadId` = `<junction>_ring` / `<junction>_box`. Everything else (islands, kerbs, paint, signs, poles, splitters) goes in a new folder `workspace.City.JunctionProps` (not read by the mini map).

## Data (markers.json → `junctions`, and roads.json)
| Id | Y | Kind | Outer Ø | Arms (road → arm count) |
|---|---|---|---|---|
| RB1 | 71.5 | roundabout | 200 | nagamichi (through: 2), hanazono_rd (end: 1) |
| RB2 | 34.4 | roundabout | 200 | central_ave (2), farm_rd (2) |
| RB3 | 20.1 | roundabout | **280** | central_ave (2), market_st (2) |
| RB4 | 219.1 | roundabout | 200 | kagero_pass (2), market_st (1) |
| RB5 | 261.4 | roundabout | **220** | kagero_pass (1), hakuren_rd (1), plus any road ending within 120 (expect the Kirigaoka arm) |
| RB6 | 46.2 | roundabout | 200 | hanazono_rd (2), lake_link (1) |
| RB7 | 16.7 | roundabout | 200 | market_st (2), tekko_rd (1), forest_rd (1) |
| HC | 197.0 | T-junction | box 120 | hakuren_rd (2), hill_climb (1) |
| X1 | 19.3 | signal crossroads | box 160 | forest_rd (2), beach_rd (2: N and S), ring_frontage (1) |

Arms: find them yourself from roads.json: every road whose centreline passes within 1.2 × outer radius. A through road gives 2 arms, an ending road 1. Print the arm table (road, bearing, width) before building; if a junction's arm count differs from the table above, list it in the report and continue.

## Steps
0. **Sync.** `git pull`. `MAP_BRIEF.md` line 1 must contain "(v4.10, 18 Dec 2026)" (else STOP). ServerStorage.MapV2Data already matches v4.10; don't touch terrain data.
1. **Write `BuildJunctions.luau`.** Per junction, at centre `c` = marker XZ and `y` = marker Y:
   a. **Cut.** Remove road surface inside the junction: every `MapV2Road` slab, `JunctionPad`, `CornerPatch` and `CurveJoint` whose footprint lies entirely within `R_in` (the island radius, or the box half-size) is destroyed; slabs crossing `R_out − 6` are shortened along their axis so their inner end sits at `R_out − 6` (6 studs of overlap into the ring, so no gap). Never touch elevated, bridge, tunnel or Touge rail parts outside the radius. Print the cut count per junction.
   b. **Roundabout carriageway.** 2-lane circulating ring, **width 40**, outer radius `R_out` = Ø/2, inner `R_in = R_out − 40`. Build it as 36 flat slabs (THICK 2, top at `y + 0.02`) around the circle, each slab 4 studs longer than its arc chord, plus the same corner wedges BuildRoads uses, so there are no gaps; top surface flat at `y` (all RB arms meet within ±2 of the marker Y; if any arm's end is more than 2 off, ramp that arm's last 40 studs to `y` with one sloped slab and report it).
   c. **Entries.** Each arm gets a flared entry slab from the cut road end into the ring (flare from the road width to 1.25 × road width at the ring edge), and on 64- and 80-wide arms a raised **splitter island** (teardrop as 3 parts, 0.6 high, 30 long, 8 wide at the ring end, Concrete) on the centreline. Yield line: white dashes 0.05 thick across the entry lanes at the ring edge.
   d. **Island.** Grass cylinder radius `R_in − 2`, top `y + 0.8`, with a 1-high Concrete kerb ring (24 segments). **RB5:** a red greybox torii on the island (2 posts 3×22×3, kasagi 34×2.5×4 at the top, nuki 28×1.5×2 at 17; colour 200,50,40), facing the Kagero Pass arm.
   e. **HC (T-junction):** a flat box 120 × 120 at `y`, hakuren_rd straight through; hill_climb meets it with a stop line, a 3-stud painted median on hakuren_rd and a left-turn pocket (painted chevrons) for traffic turning up the hill climb. No signals.
   f. **X1 (Yotsukado):** flat box 160 × 160 at `y`, arms at their real (slightly skewed) bearings, not squared up. Stop lines and zebra crossings (white 0.05 slabs, 6×24 stripes, 4 gap) on all 4 arms, a 4-stud painted median on each 64-wide arm, and 4 greybox signal poles (pole 1×18×1, arm 12 long, black head 2×6×2 with 3 Neon discs red/amber/green, static, no script) at the box corners.
   g. **Terrain.** Only under the junction disc/box: don't FillBlock the whole disc; do it the way BuildRoads' conform pass does: within `R_out + 12`, clear terrain above `y − 0.5` (to Air) and fill Grass up to `y − 1` where it's lower, then blend over 24 more studs to the existing ground. Report the max cut/fill per junction.
   h. **Signs.** One destination sign per arm, 120 studs out from the junction centre on the right of the approach lane: post 1×14×1, board 22×7×0.5 (blue 31,79,160 for city roads, green 31,111,67 for highways and mountain roads), SurfaceGui text = the names of the other arms with an arrow (←, ↑, →) from that approach, white, bold. X1 and RB5 use the destinations in Junction Plan v1 (X1: ↑ Shinbaya Core, ← Ginmon, → Sakura Forest, ↓ Yuhi Beach; RB5: ← Kagero Pass, → East Hwy, ↑ Summit hill climb, ↓ Kirigaoka Heights). Keep signs at least 4 studs clear of any road edge.
2. **Build once, in this order:** BuildRoads, BuildMarkers, BuildDealerships, BuildMarketplace, BuildWaterfall, **BuildJunctions**. Report part counts per folder (Roads, Expressway, Touge, JunctionProps) and the MapService JSON size.
3. **Gates** (one line each, PASS/FAIL with numbers):
   - **Drive paths.** For every junction, for every ordered pair of arms (A in → B out, including U-turn round a roundabout): sample a path every 2 studs (start 150 out on A's centreline, in along A, around the ring anticlockwise seen from above (traffic drives on the left), out along B to 150 out). Raycast down at each sample: the hit must be a `MapV2Road` or `MapV2Junction` driveable part (not terrain, not a prop); height step between samples ≤ 1.2; grade over any 20 studs ≤ 8%. Print the pair count and the worst step/grade per junction.
   - **No surface overlap.** No two driveable parts' top surfaces within 0.01 of each other where they overlap (flicker check), inside each junction radius.
   - **Props clear:** no sign, pole, splitter or kerb inside a drive path's 8-stud corridor (except kerbs on the island edge, and the splitter between its two lanes).
   - **Mini map:** in a Play test, the mini map draws every roundabout as a ring and X1/HC as boxes (screenshot).
   - The M1 gates still pass: open ends 0, junction step max ≤ 1.2 (report numbers).
4. **Playtest drive** (Play, any existing car): enter and leave RB3, RB5 and X1 by two different arms each. Note anything that catches the car.
5. **Screenshots** (≤ 1600 px, < 1 MB) → `Assets/Previews/2026-12-19_map-m2a/`: top-down of each junction (RB1–RB7, HC, X1: 9 images, ~400 studs across, north up), plus `rb5_torii_drive.jpg` (driver's view entering RB5 from Kagero Pass), `x1_driver_view.jpg` (driver's view approaching X1 from the north), and `minimap.jpg`.
6. Tell the owner to save the place (File → Save). Add a dated PROGRESS_ASSETS.md entry at the top. In MAP_WORKFLOW.md add "### M2a gate results" and add BuildJunctions to the build order. Commit "Map M2a: at-grade junctions (7 roundabouts, HC, Yotsukado)" and push to `map-v2`.

DO NOT: edit BuildRoads or the other builders; run `tools/BuildCity.luau`; edit `src/`; re-import terrain; touch `ServerStorage.OldMap`; touch any underpass (U1–U7) or interchange (IC1–IC3), which are M2b/M2c; publish; edit this file.

## REPLY FORMAT (nothing else)
## Arms: table per junction (road, bearing, width), mismatches
## Build: cuts per junction, terrain max cut/fill, part counts, JSON size
## Gates: one line each
## Playtest: one line per junction driven
## Screenshots: paths
## Commit: hash
