# NEXT: Map M3d (data v4.19): Scramble Ring (elevated roundabout over the scramble), J3/U7 kerb wedge, small fixes. Local work, aim for 45–60 minutes

Written by the owner's map Claude, 21 Dec 2026, after reviewing M3c (`9be3bf0`). The rules are the same as M3a–M3c:
- **no terrain import;**
- **no full rebuild;**
- **only the checks listed.**

Report the time taken. The plan, the data drawing and the owner's two screenshots are in `Assets/Previews/2026-12-21_map-v419-ring/`.

## The owner's decisions (21 Dec)
1. **The expressway must not cross over the scramble** (the real one has open sky). Ring Cross now splits into an **elevated roundabout, the Scramble Ring**, around the square:
   - open sky over the whole square;
   - a **parking balcony** on the ring's inner edge, where cars park facing the square and look down on the meet.
2. **The balcony railing:** glass, high enough that **a car that rams it at any speed cannot go over or through it.** The same barrier goes on the ring's outer edge.
3. **The wedge on the kerb near the J3/U7 signs** (screenshot 4) gets fixed.

## Data v4.19 (changes from v4.18 only)
**Expressway**
- **`ring_cross`** now runs from the big ring only as far as the Scramble Ring's north side.
- **New `ring_cross_s`** runs from the ring's south side to the big ring. Both pieces are 70 wide, at deck 75, and their curve is unchanged.
- **New `scr_ring`, the "Scramble Ring":**
  - a closed loop, class elevated, **50 wide, 3 lanes, one way**, deck top **75.0** (60 above the square);
  - centreline radius 214 around (1979.2, 1108.3), so the drive band runs from r 189 to r 239;
  - travel direction matches the expressway's lane arrows (clockwise seen from above, if traffic keeps left).

**`markers.scramble_ring`**
- centre, radii, and the balcony (r 165–189, top 75.0);
- **14 `pillar_spots`**: on blocks only, never on a street or the square; the largest span between them is about 157;
- the railing spec and a note.

**Streets**
- **Removed `sb_031`**, which hugged the square's south edge and overlapped `sb_scr_s`.
- **`sb_scr_s`** now runs on south to (1973.2, 1322.3).
- **New `sb_scr_sw`** "Scramble Southwest Link" (48 wide) joins that point to `sb_029`.
- **`sb_006`, `sb_007`, `sb_037`, `sb_046`** now end at the same point (2588.8, 12.3, 1090.1) in the data, so BuildRoads no longer has to join them.
- `sb_037` starts at the square's centre.
- Resampled as a result: `sb_027`, `sb_028`, `sb_029`, `sb_035`, `sb_112`. `sb_121` and `sb_131` moved by 0.1.

**Markers**
- Car spawn 52: (2137.9, 15.9, 1139.5).
- D28 moved 2.3 studs to (3030.8, 10.6, 1089.0).

**Terrain**
- `Data/terrain_patch_v419.json`: 20,878 cells in 5 boxes. The biggest change is 1.15.
- `terrain_patch_v417.json` is removed from the repo (already applied).

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched (the MapService exception was for M3c step 6b only).
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-21_M3d_before.rbxm`.

## Steps
1. **Terrain:** ApplyTerrainPatch with `terrain_patch_v419.json`. Raycast-check 2 spots on `sb_scr_sw` and 2 at the `sb_006`/`sb_046` junction.

2. **Delete:**
   - the parts of `sb_031`;
   - all of the old `ring_cross` deck, its rails, the pillar at about (1982, 999) and the bent at about (1976, 1218);
   - any deck, pillar or prop above the square left over from M3c.

3. **BuildRoads `ONLY`:** `ring_cross ring_cross_s scr_ring sb_006 sb_007 sb_027 sb_028 sb_029 sb_035 sb_037 sb_046 sb_112 sb_121 sb_131 sb_scr_s sb_scr_sw`.

4. **The Scramble Ring** (new `ScrambleRing` folder under Expressway):
   - **Deck:** the drive band (r 189–239) and the balcony (r 165–189) form **one flush deck at top 75.0**, with no step between them (lip ≤ 0.10). Build it from curved segments of about 10° each.
   - **Arms:** `ring_cross` and `ring_cross_s` join on the outer edge as smooth merges. The deck must be continuous, with no gap and no step. The outer railing opens only where an arm joins.
   - **Pillars only at `markers.scramble_ring.pillar_spots`:**
     - each is a round column from the ground (y in the data, or the terrain under it) to the deck underside;
     - each carries a radial cap beam spanning r 165–239;
     - nothing else touches the ground inside r 260, and nothing stands on a street or the square.
   - **Balcony markings:** a solid white line at r 189 between the lanes and the balcony. Head-in parking bays, 12 wide along the arc, with their lines running radially from r 167 to r 187, all round the ring.
   - **Lanes:** lane lines and arrows on the 3 lanes.
   - **Lights:** street lights on the outer edge every 60–80 studs, plus soft up-lights under the inner edge that light the underside at night.
   - **Railing on the inner edge (r 165) and the outer edge (r 239)** (the owner's requirement: no car may go over or through it):
     - **Kerb:** concrete, 2.5 high and 2 thick, along the deck edge.
     - **Glass:** 8 high on top of the kerb, 1 thick, Glass material, Transparency 0.5, light blue-grey tint, with a thin metal top rail and posts every 12.
     - **Crash wall:** an invisible part (Transparency 1, CanCollide true, Anchored, CastShadow false) 40 high and **6 thick**, placed right behind the glass on the outside. Build it in arc segments of at most 20, each overlapping the next by 1, so there are no gaps. The thickness is there so a fast car can't pass through it in one physics step.
     - **The camera must not snap in** when it touches the crash wall. Check this and fix it if needed (e.g. a collision group the camera ignores, or CanQuery false if the cars still collide).
   - **Over the square:** nothing at all inside r 165 above the slab: no beam, cable, sign or light.

5. **The J3/U7 kerb wedge** (owner screenshot `4-owner_screenshot_j3_u7_kerb_wedge.jpg`):
   - **Find it:** near the J3 and U7 signs, at the foot of the ramp up to the deck, there's a dark wedge in the foreground on the corner of the kerb. It's probably the M3c 45° bevel running past the end of the kerb or overlapping at a corner.
   - **Fix it:** bevels stop flush with their kerb's end and are mitred at corners, and no bevel or kerb piece sticks out into the road.
   - **Then check everywhere:** scan every kerb bevel on the map for anything overhanging its kerb's end by more than 0.5, or overlapping another bevel. Fix them all and report how many there were.

6. **Small leftovers from M3c:**
   - the 6 older lips over 0.10 (worst 0.30 at `sb_002`/`sb_021`, (954, 2448)); target ≤ 0.10;
   - the 0.92 drop behind the pavement at x 1738; fill it level with the pavement.

7. **BuildMarkers:** car spawn 52 only. **LevelPlots:** D28 only.

8. **Checks, only on what changed:**
   - **Open sky:** raycast straight up from 9 points on the square (a 3 × 3 grid): nothing may be hit.
   - **Headroom:** from the streets under the ring to the deck underside (report the minimum).
   - **Lips:** on the rebuilt roads, the ring deck, the arm merges and the balcony edge (≤ 0.10).
   - **Pillars:** each one within 1 stud of its spot; none on a street or the square.
   - **Terrain** above a road = 0.
   - **Paths:**
     - Ring Cross north → ring → `ring_cross_s`, and back;
     - north → full loop → back north (U-turn);
     - `sb_scr_s` → `sb_scr_sw` → `sb_029`;
     - the `sb_006`/`sb_007`/`sb_037`/`sb_046` junction, every way.

9. **Playtest:**
   - **Ring:** drive the ring at 50 and at top speed, all the way round, in each lane.
   - **Parking:** park 30 cars on the balcony (script), head-in facing the square. Report that they fit, and that a car can drive out of a bay into the lanes.
   - **Crash test** (the owner's requirement). Launch the fastest car at **top speed and at 1.5 × top speed** into:
     - the inner railing at 90° and at 30°;
     - the outer railing at 90°;
     - the inner railing after a jump (drive it off a temporary ramp on the deck, then delete the ramp).

     Every car must stay on the deck. Report each run. If any car gets over or through, raise the wall or thicken it, and rerun.

10. **Screenshots** → `Assets/Previews/2026-12-21_map-m3d/`:
    - the square and ring from straight above (the open sky should be obvious);
    - from the middle of the square at night, looking up at the ring;
    - the balcony with the 30 cars parked, from the deck;
    - one crash-test frame at the railing;
    - the J3/U7 kerb before and after.

11. Tell the owner to save. Add a PROGRESS_ASSETS.md entry. Commit "Map M3d: data v4.19, Scramble Ring, kerb wedge fix" and push to `map-v2`.

## Report back with
- Time taken.
- Patch check.
- The ring: deck lips, merges, pillars, headroom, open-sky raycasts.
- The parking test.
- **The crash tests (each run).**
- The J3/U7 wedge fix, and how many bevels the map-wide scan fixed.
- The lips and drop fixed.
- The path and playtest tables.
- Part counts, before and after.
