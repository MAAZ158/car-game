# NEXT: Map M4e: warm windows and small fixes in the Shinbaya block. About 15–20 minutes

Written by the owner's map Claude, 24 Dec 2026, after M4d (`01833b9`). Excellent: the station fix and the lamps are kept. **No import, no BuildRoads. One script, a short check.**

## What changes
- **Windows warm instead of white:** three darker warm tones, mixed over the buildings (`WINDOWS` at the top of the building part of `BuildShinbaya.luau`).
- **Fewer shadows:** glowing parts, glass, signs and lines no longer cast any. That should win time on the ring and at the crossing.
- **Roofs into neighbours:** the walls never overlapped; the glass tower's and the screen building's front roofs reached round the corner. Two shops in the whole district moved up to 5 studs; none left.
- **Ground spots on the crossing's square:** the terrain under it goes 3 down.

## Rules
As before: only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, **pull first**; `src/` untouched; don't publish. **Ask whether M4d was saved**, then back up with the terrain near the crossing: `G:\roblox games\car-game-backups\2026-12-24_M4e_before.rbxm`.

## Steps
1. Load `Data/shinbaya_buildings.json` again into `Shinbaya1`, `Shinbaya2` … (same pieces under 190,000 characters).
2. Run `BuildShinbaya.luau` as it is (`RADIUS = 600`). Expected: 103 buildings, 125 signs, 29 lamps, missing: nothing.
3. **Look at the windows at night** from the crossing, in a narrow street and from the ring. They must read as warm light, cream to soft orange, not white and not as orange as the shops. If they are still white, multiply all three colours by 0.8; if they look like the shops, by 1.15 with a little more blue. Two tries at most; write the final values into the script.
4. Repair the texture packs of `ShinKit.Shin_LatticeTower` (5 surfaces), if the rate limit lets you. If not, say so.

## Checks (only these)
- Windows, as above. The glass tower at (2238, 858) and the screen building at (1834, 857): nothing pokes into a neighbour.
- The square: no ground through it, no hole at its edge; one drive across at 45.
- Station: one run at top speed each way (it was rebuilt).
- Frame rate, draw calls, triangles and processor time at level 21, night: middle of the crossing and on the ring. Before: 570 draw calls, 1,398,247 triangles; 551, 1,744,079; about 16 ms.

## Finish
- Screenshots in `Assets/Previews/2026-12-24_map-M4e/`: the same views as M4d's 01, 03, 04, 06 and 11.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report the final window colours and the before/after numbers.

## For later, not now
- The owner's phone test of docks, bridge and this block. Then the other 1,190 buildings.
- `tower-lights`: merge after this step, on its own.
