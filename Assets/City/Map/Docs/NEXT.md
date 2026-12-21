# NEXT: Map M3c (data v4.18): Shinbaya Scramble at life size for car meets, plus M3b fixes. Local work, aim for 1 hour

Written by the owner's map Claude, 21 Dec 2026, after reviewing M3b (`442f182`). The rules are the same as M3a/M3b:
- **no terrain import;**
- **no full rebuild;**
- **only the checks listed.**

Report the time taken. The plan, and the owner's reference photo for the look, are at `Assets/Previews/2026-12-21_map-v418-scramble/`.

## The owner's decision (21 Dec)
**Shinbaya Scramble at real-life size, big enough for a clean car meet.** It becomes a level, paved **200 × 200 square** (about 56 m, like the real one) at the centre of downtown:
- the zebra pattern from the photo: wide stripes across all 4 arms and both diagonals;
- traffic lights on the 4 corners **outside** the square;
- the cross deck overhead with **no pillar inside the square**.

## Data v4.18 (changes from v4.17 only)
- **`markers.scramble_plaza`:** centre (1979.2, **15.0**, 1108.3), size 200 × 200, axis-aligned. Its top is level at Y 15.0.
- **Every road inside a 150 radius of the centre is level at 15.0** (it uses the same mechanism as the roundabout platforms). This changes `sb_027`, `sb_035` and `sb_037` (resampled), and `sb_029`, `sb_031`, `sb_008` and `sb_010` by up to 0.2.
- **New `sb_scr_s` "Scramble South"** (48 wide): the square's 4th arm, from its centre south to `sb_031` at (1965, 1259). The v4.17 data made the scramble a T.
- **Removed `sb_011`** (it doubled `sb_008` and folded back) and **`sb_033`** (33 long, inside a junction). Delete their parts.
- **`sb_ring` seam:** one height at the start and end (22.6). The same seam rule moved r1_loop by 0.2; leave r1_loop as it is.
- Car spawn 52 moved to (2219.6, 13.2, 1152.4), still in Shinbaya.
- **Terrain:** `Data/terrain_patch_v418.json`: 2,744 cells in box `Scramble`. The square's ground is level at 14.5. The old v4.15/v4.16 patches are deleted from the repo; they are already applied.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- Leave `src/` untouched, **with one exception the owner approved on 21 Dec:** `src/server/Services/MapService.luau` (step 6b). No other file in `src/` changes.
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-21_M3c_before.rbxm`.

## Steps
1. **Terrain:** ApplyTerrainPatch with `terrain_patch_v418.json`. Raycast-check 5 spots inside the square (14.5 ± 0.1).
2. **Delete** the parts of `sb_011` and `sb_033`.
3. **BuildRoads `ONLY`:** `sb_027 sb_035 sb_037 sb_029 sb_031 sb_008 sb_010 sb_scr_s sb_ring`.
4. **The scramble square** (BuildJunctions, new `Scramble` folder under JunctionProps). Remove the old scramble props first.
   - **Surface:** one slab (or a few large slabs) for the whole 200 × 200, top exactly 15.0, Asphalt. Road ends meet its edges flush (lip ≤ 0.10). No kerb inside the square. Pavements end at its corners.
   - **Markings, flat white decals or 0.05-thick parts** (smooth, no bumps for cars): one zebra band on each of the 4 sides, stripes 4 wide with gaps 4, band 16 deep, as in the photo; and two diagonal zebra bands corner to corner. Stop lines on each arm, 6 outside the square.
   - **Signals:** 4 poles on the pavement corners **outside** the square, each with car heads facing its two arms and a pedestrian head. Plus 2–4 street lights per side, also outside.
   - **Pillars:** the cross deck's pillars must stand at least 6 studs outside the square. Its span over the square is then about 212, under the 220 limit. Add a pillar on each side if needed. Report the span.
   - **Nothing inside the square:** no pole, prop, pillar, kerb or sign. It is the car-meet floor.
5. **M3b leftovers:**
   - **Lips:** fix the `sb_001`/`sb_004` mouth at (2109, 1973) (0.51) and the overlapping `sb_006`/`sb_007` pads near (2588, 1091) (0.22–0.33). Target ≤ 0.10.
   - **The stuck kerb** at (1731, 1216): make every 28-wide street kerb mountable. Give it a 45° bevel on the road side (a wedge), so a car that clips it rides up and down instead of hanging. Apply this to all kerbs Town_Kerbs and the M3a/M3b streets made, then rerun the chase route that failed.
   - **D19 driveway** (36%): bring it to ≤ 15% by regrading the ground and driveway between the pad and the road. Don't move the pad. If it still can't reach 15%, report the best grade.
6. **BuildMarkers:** car spawn 52 only.

6b. **Mini map size** (owner-approved `src/` change; it is 302,525 bytes after M3b, against a limit of 200 KB and 2 chunks).
   - In `MapService.luau` only, before the road list is encoded, merge pieces of the same road that touch end to end and run on within 2° into one segment. Group them by the parent folder and `RoadId` (or the name, if there is no `RoadId`).
   - Then drop any point that lies within 1 stud of the line through its neighbours.
   - Draw widths and colours exactly as before. Keep the chunking code as it is.
   - **It must work unchanged on the old map** (no `RoadId` attributes): same output there, or smaller.
   - Commit it on `map-v2` only. **Don't sync or publish it to the live place.**
   - **Report:**
     - bytes and chunks before and after, on this place;
     - the same on a copy of the old map (`ServerStorage.OldMap`), if you can test that without touching the live place;
     - a screenshot of the mini map in Shinbaya and in Ginmon after the change.

     Target ≤ 200 KB in at most 2 chunks. If it doesn't get there, report the number and stop; don't change anything else.
7. **Checks, only on what changed:**
   - lips on the rebuilt roads and the square (≤ 0.10);
   - terrain above a road or the square = 0;
   - paths:
     - straight through the square from each of its 4 arms, both ways;
     - a left and a right turn from each arm;
     - `sb_scr_s` to `sb_031`;
     - D19's driveway;
   - headroom under the deck over the square;
   - an object scan: nothing inside the square except the slab and markings;
   - the mini map: bytes and chunks after step 6b, and that every road still draws.
8. **Playtest:**
   - park 20 cars in the square in 4 rows (script), and report that they fit with at least 4 studs between them and from the edges;
   - drive through each arm at 30 and 50;
   - rerun M3b's chase route west of the scramble at 30 and 50.
9. **Screenshots** → `Assets/Previews/2026-12-21_map-m3c/`:
   - the square from above with the 20 cars parked;
   - the same from street level at night, with the deck overhead;
   - one corner signal;
   - the mountable kerb at (1731, 1216);
   - D19's driveway.
10. Tell the owner to save. Add a PROGRESS_ASSETS.md entry. Commit "Map M3c: data v4.18, Shinbaya Scramble at life size, M3b fixes" and push to `map-v2`.

## Report back with
- Time taken.
- Patch check.
- The square: slab top, lips, span over it, object scan.
- The parking test.
- Lips fixed.
- The kerb change and the chase rerun.
- The D19 grade.
- The paths and playtest tables.
- Part counts.
- Mini map bytes and chunks, before and after.
