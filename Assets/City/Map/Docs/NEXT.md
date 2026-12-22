# NEXT: Map M3h (data v4.23): finish Kirigaoka (street corners, spikes, RB5, verge, lots, pass link). Local work, aim for 35–50 minutes

Written by the owner's map Claude, 22 Dec 2026, after M3g (`ac8b512`). M3g was good work: the streets are flat and the parts dropped to 124,136. Same rules: **no terrain import, no full rebuild, only the checks listed, no patching by hand.** Report the time taken.

## What the owner saw (`owner_1..5.jpg` in `Assets/Previews/2026-12-22_map-v423-kirigaoka/`)
| Photo | Problem | Cause | Fix |
|---|---|---|---|
| 1, 2 | Jagged corners where streets meet | Square slab ends with nothing between them | Corners are filled and rounded in the data (`corners_closeup.png`) |
| 3 | Spikes all over the grass near h2_2; crooked rails at the junction below it | Voxels under 2% full are drawn as cones | `ApplyTerrainPatch` no longer writes them and removes old ones. Rails: step 8 |
| 4 | Brown ground across RB5 | My v4.22 patch cut into the ground under half the roundabout | RB5's ground is level again, 3.3 under its slabs |
| 5 | A hole between two streets, blocky bank along the loop | Slivers between streets; stepped terrain | Slivers are paved; a flat verge now runs outside the loop |

## Data v4.23 and script changes
- **`kirigaoka.json`:** new overlay material `Street` (corner fills), `Pavement` (the ground beside the lots, and a verge 26 wide outside the loop, level with the district), and `walls`. 189 ground tiles instead of 451.
- **Lots D32–D36:** same positions. Each lot's height now matches the street in front of its garage bay, so the driveway is close to level. The ground reaches right up to the lots, with walls where the hill is higher. No more ditch around them.
- **`kgc_hakuren_link`** now meets Hakuren Road at about 50 degrees, near (3830, −2545), 8% at most. I emptied your `FOLLOW` table because the data now matches the pass itself. The code is still there.
- **Ground under the paving is 6 lower than the streets** instead of 1.4, against the pale streaks seen from far away.
- **`terrain_patch_v423.json`:** about 424,000 cells. It rewrites the whole surroundings, also where nothing changed, to clear old crumbs. It leaves out the Kurogane tunnel, U1 and strips along roads that aren't rebuilt.
- No older road changed.
- I ran BuildKirigaoka outside Studio with a mock API, except its terrain pass: 11,571 street samples, 0 holes, all within 0.05 of the plane.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched. Never delete `ServerStorage.OldMap`. Don't publish.
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-22_M3h_before.rbxm`.
- Load `roads.json`, `markers.json`, `kirigaoka.json` and the patch with a script, as before.

## Steps (the order matters)
1. **BuildKirigaoka `STEP = 1`.**
2. **ApplyTerrainPatch** with `terrain_patch_v423.json`. Report how many crumbs it removed.
3. **BuildRoads `ONLY`:** `kirigaoka_e kirigaoka_w kirigaoka_gate bamboo_lane hanamori_rd kn_1 th_1 h2_1 h2_2 hakuren_rd`. Same `GROUND_BOXES`.
4. **BuildJunctions `ONLY { "Town" }`.**
5. **BuildMarkers, BuildDealerships.**
6. **BuildKirigaoka `STEP = 2`.** Look at one corner fill, one lot wall and the verge before going on.
7. **LevelPlots, BuildKirigaokaPark**, then the mini map data (report its size).
8. **RB5:** no ground above the ring, its arms or the island. If BuildRoads cut `hakuren_rd` back into the ring, let BuildJunctions cut it again.
   **Rails at the h2_1 / h2_2 junction** (photo 3, about (3780, −620)): they should follow the road edge in one clean line, with the junction mouth open. Fix it in the script if the cause is there.

## Checks (only these)
- Streets, as in M3g: every 8 studs at the centre and both edges, largest distance from the plane.
- Corner fills: no gap over 0.5 wide between a fill and its streets, and no flicker.
- Spikes: scan the grass within 400 of the loop for single columns over 1.5 higher than all their neighbours. Expected 0.
- `kgc_hakuren_link`: largest step onto Hakuren at the centre and both edges.
- D32–D36: driveway grade and step. No street covered by a driveway (D36 / kg_027).
- RB5: 0 rays hit ground above the slabs.
- Parts before and after, by folder (I expect about 128,000).

## Playtest
- The Kirigaoka Loop at the speed that ran off the road in M3g (bends at 90): the car should be able to slide onto the verge and drive back.
- Once round RB5, down the Hakuren link into the district, and out through `h2_2`.

## Finish
- Screenshots in `Assets/Previews/2026-12-22_map-M3h/`: the five owner photos again, D32, D35, and Kirigaoka from about 1,000 studs away (streaks).
- File → Save. Add the entry to `Assets/PROGRESS_ASSETS.md`, then commit and push to `map-v2`.

**Report back with:** time taken, the part counts, the check results, and anything you changed differently from this file.
