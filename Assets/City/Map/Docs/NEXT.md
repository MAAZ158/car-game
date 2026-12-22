# NEXT: Map M3g (data v4.22): Kirigaoka rebuilt as one even hillside. Local work, aim for 45–60 minutes

Written by the owner's map Claude, 22 Dec 2026, after M3f (`a45332a`). Same rules as before: **no terrain import, no full rebuild, only the checks listed.** Report the time taken.

## Why
The owner drove it: "all the roads in the hillside are uneven, have broken parts or are lumpy" (screenshots `owner_before_*.jpg` in `Assets/Previews/2026-12-22_map-v422-kirigaoka/`). The cause is the method, not single spots: BuildRoads keeps every slab level crosswise, so on a hill neighbouring slabs never share a plane and thousands of wedges fill the gaps. **Please don't patch by hand this time.** If something looks wrong, report it, or fix it in the script.

## The new method
- **The whole district lies in one plane** (8.3% grade). Streets are flat slabs in that plane, with a round disc at each bend. They simply overlap at junctions, so there are no cuts, pads, strips or patches.
- **The ground between them is flat tiles** (parts), 0.3 below the streets. The terrain is hidden underneath.
- **Nine ribbons** (`kgc_*`, blue in `kirigaoka_top.png`) join the older roads. Each turns smoothly from the plane into the road's own slope, 15% at most.
- **New `Tools/BuildKirigaoka.luau`** builds all of this from **`Data/kirigaoka.json`**: about 3,350 parts, replacing 31,000+ `kg_` wedges. I ran it outside Studio with a mock API and measured the surfaces. It has **not** run in Studio yet.
- **BuildRoads** skips every road with `builder = "kirigaoka"`. **BuildKirigaokaPark** now only plants trees. **BuildJunctions** puts no kerbs on these roads.

## Data v4.22 (changes from v4.21)
- Every `kg_` road is on the plane; `kg_002`, `kg_003` and `kg_069` are gone.
- The loop's north-east corner moved in, clear of Hakuren Road. A new ribbon, `kgc_hakuren_link`, joins the pass further east.
- Older roads changed: `kirigaoka_e kirigaoka_w kirigaoka_gate bamboo_lane hanamori_rd kn_1 th_1 h2_1 h2_2`. All of them except `h2_1` are also shorter: they stop where their ribbon starts.
- D32–D36 keep their positions; only their heights changed. No other plot moved.
- Terrain: `Data/terrain_patch_v422.json`, about 393,000 cells, `rows` format.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched. Never delete `ServerStorage.OldMap`. Don't publish.
- Before the batch, save a backup to `G:\roblox games\car-game-backups\2026-12-22_M3g_before.rbxm`.
- Load the files into `ServerStorage.MapV2Data` with a script, as before. New: `kirigaoka.json` goes into `Kirigaoka1..n`.

## Steps (the order matters)
1. **BuildKirigaoka with `STEP = 1`:** removes the old `kg_` parts, the LipRamps and the joined older roads. Also remove the paving added by hand at the east entry in M3f, if any is left.
2. **ApplyTerrainPatch** with `terrain_patch_v422.json`.
3. **BuildRoads `ONLY`:** the nine older roads above plus `hakuren_rd` (its rail and edge must close where the loop used to touch it). Same `GROUND_BOXES` as M3e.
4. **BuildJunctions `ONLY { "Town" }`** (Town_Kerbs), so `kirigaoka_e` and `kirigaoka_gate` get kerbs for their new length.
5. **BuildMarkers, BuildDealerships.**
6. **BuildKirigaoka with `STEP = 2`.** It also opens rails and kerbs where a street or ribbon passes.
   - Look at one street, one bend disc and one tile first: tops in the same plane, no flicker, discs lying flat.
7. **LevelPlots, BuildKirigaokaPark**, then the mini map data. Ribbons have invisible slabs in `Roads` so the mini map draws them.
8. **Side walls near the Scramble Ring** (`owner_deck_no_walls.jpg`): on the deck south of the ring, the visible side walls seem to stop partway. If only the invisible crash wall is there, add the normal DeckWall on both sides of `ring_cross` and `ring_cross_s`, up to the ring.

## Checks (only these)
- **Flatness:** raycasts every 8 studs along all `kg_` roads at the centre and both edges. Report the largest distance from the plane (expected under 0.1; the streets are stacked up to 0.04 apart).
- **Joins:** along each `kgc_` ribbon from the older road onto the loop, at the centre and both edges: largest step and steepest spot (expected 15% at most).
- No terrain or grass showing through streets, ribbons or tiles.
- D32–D36: driveways reach the road. The pads are level on a sloping hill, so their back edges stand up to about 10 above or below the ground: send a screenshot of D32 and D35 from the side.
- **Parts:** total before and after, by folder.

## Playtest
Once round the Kirigaoka Loop at top speed, in through every one of the nine ribbons, and two lanes uphill. No car should leave the ground or roll.

## Finish
- Screenshots in `Assets/Previews/2026-12-22_map-M3g/`: top view, the four owner spots again (same angles), D32 and D35.
- File → Save. Add the entry to `Assets/PROGRESS_ASSETS.md`, then commit and push to `map-v2`.

**Report back with:** time taken, the part counts, the check results, and anything you changed differently from this file.
