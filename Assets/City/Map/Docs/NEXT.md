# NEXT: N1: lanes and courtyards between the buildings of Shinbaya. About 25 minutes

**If N1 is already done and in the progress log: go on with `Docs/NEXT_N2.md`, and after that `Docs/NEXT_N3.md`.**

Written by the owner's map Claude, 25 Dec 2026. The owner approved the plan (`Assets/Previews/2026-12-25_shinbaya-lanes-plan/`). This builds the yellow lanes and paves the coloured courtyards. **Not yet:** train, parking garage, courts, store, props; their models come first.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, **pull first**; `src/` untouched; don't publish. Ask whether the last work was saved. Back up `City` without terrain: `G:\\roblox games\\car-game-backups\\2026-12-25_N1_before.rbxm`. Terrain is not changed.

## Steps
1. Put `Data/shinbaya_lanes.json` as text into `ServerStorage.MapV2Data.ShinbayaLanes` (StringValue, 24 KB).
2. **Test piece:** `Tools/BuildShinbayaLanes.luau` with `ONLY = { "L90", "Drift yard" }`. Look at both street mouths, the edges of the yard and the surface. Fix what is general (heights, flicker) in the script, then go on.
3. `ONLY = nil`. Expected: 30 lanes, 5 courtyards, about 2,300 parts, 114 manholes, about 2 street lamps taken out. In my test on the height data no courtyard needs more than 0.9 between highest and lowest ground.

The script measures the ground itself: highest point across the lane plus 0.12. It ignores everything of BuildShinbaya and whatever is more than 3 above the ground (elevated road). **If a road, pavement or wall part disturbs the measuring, exclude it by name and tell me.**

## Checks (only these)
- **Mouths:** all 60: from the street into the lane without a hard kerb. Steepest piece at most 17 %.
- **Drives** with the widest car (Kaze): 8 lanes in both directions at 45, among them L13 (between the legs of the lattice tower), L57, L81 and L14 (sharpest bends); L90 through the drift yard at 80. Nothing touched, no jolt, no gap at bends.
- No building stands in a lane, no lamp, sign or pillar either: one box query per lane piece, 20 wide, 10 high.
- No flicker where slabs overlap; lines and manholes visible, not floating.
- Edges: list every place where the lane lies more than 1.5 above the ground beside it.
- Frame rate at night, level 3 and 21, 5 s: in L57 and in the city centre courtyard (block 22).

## Finish
Screenshots in `Assets/Previews/2026-12-25_shinbaya-lanes/`: drift yard, lane between two towers by night, tower legs, one mouth, from above. File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, one line in `MAP_WORKFLOW.md`, commit, push to `map-v2`. Report.

## After this
`Docs/NEXT_N2.md` (bring in the models), then `Docs/NEXT_N3.md` (place them). One at a time: save, commit and push after each. N4 later: the railway.
