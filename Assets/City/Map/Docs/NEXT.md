# NEXT: Map M6a2: bars on both shore stretches of the bridge, and the water up to height 0. About 20–25 minutes

Written by the owner's map Claude, 23 Dec 2026, after M6a (`aeba0f2`). Good report: finding the low water before the docks saved a rebuild. **Two scripts, no model import, no BuildRoads run, only the checks listed. Do this before `NEXT_DOCKS.md`.**

## What it is (owner said yes to both, 23 Dec)
1. **Bars:** the model has hanging bars only between the towers. `BuildKaikoBridge.luau` now adds 52 matching ones between the shore cables and the deck, 13 per cable. Picture: `Assets/Previews/2026-12-23_map-bridge-bars/`. The Blender model stays as it is.
2. **Water:** everything on the map was planned for water at Y 0, but the terrain import left the surface at −32.5. `RaiseSea.luau` fills the bay and the sea in the south-west up to 0. It only turns air above the existing water into water; no ground changes. On the height map the water stays inside both basins, even at +3. Lakes and the river stay as they are.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Ask whether M6a was saved, then back up: `G:\roblox games\car-game-backups\2026-12-23_M6a2_before.rbxm`.

## Steps
1. **Run `RaiseSea.luau`** (new; tested outside Studio with a mock terrain, never on the real one). It checks everything before it writes. If it prints `STOP`, nothing was changed: report the place it names and go on with step 3.
   Expected: about 125,000 columns in the bay and 71,000 or more in the sea, both surfaces between −2.5 and 0.5.
   It keeps the old terrain in `ServerStorage.SeaBackup`. If the result is wrong, set `UNDO = true` at the top of the pasted copy and run it once.
2. If the surface isn't between −2.5 and 0.5, use `UNDO`, report the number and stop with the water. Don't try other heights.
3. **Run `BuildKaikoBridge.luau`** as it is. Expected: 0 old parts removed, 90 deck parts hidden, **52 side bars**, 38 lights.
4. When the checks pass, put `SeaBackup` into the backup folder as `2026-12-23_SeaBackup.rbxm` and remove it from `ServerStorage`, so it doesn't make the place bigger.

## Checks (only these)
- **Shore:** no water on any road or street. Look at Sakura Coast near (−995, 3998), Beach Road near (237, 4001) (both roads dip below 0 there and must stay dry), Quay Road, and both ends of the bridge.
- **No wall of water:** no upright water surface along the beach, the quay or under the piers.
- **Bridge feet:** all towers and piers stand in the water, no gap under them.
- **Bars:** every bar meets the cable and the deck on both sides; none over the road.
- **Drive** once over the bridge at top speed in the right-hand lane: nothing touched.
- Frame rate on the middle of the bridge by day, looking along it.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M6a2/`: the bridge from the shore, driving under the new bars, a tower foot in the water, the quay with the piers, the beach.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts and checks.

## For later, not now
- **The docks:** `Docs/NEXT_DOCKS.md`, after this is saved and pushed. Its numbers already fit water at 0.
- The far half of the bridge missing at low graphics levels: wait for the owner's phone test.
