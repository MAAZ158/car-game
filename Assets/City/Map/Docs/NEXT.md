# NEXT: Map M4f: the whole of Shinbaya. About 30–40 minutes

Written by the owner's map Claude, 24 Dec 2026, after M4e and the tower lights. **The owner tested on his phone: it ran smoothly. He released the rest of the district.** No import, no BuildRoads, no new data: the same script in two steps, with a look at the frame rate in between.

## What gets built
| `RADIUS` | Buildings | Signs | Lamps |
|---|---|---|---|
| 600 (stands now) | 103 | 125 | 29 |
| **1200, step 1** | 653 | 967 | 128 |
| **`math.huge`, step 2** | 1,293 | 2,036 | 329, and `Shin_LatticeTower` at (1692, 2300) |

New in the script: window colours halfway between M4e's values and the darker ones before, because some were still nearly white close up; the lattice tower's windows use them too. Leave the colours as they are this time.

## Rules
As before: only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; Rojo with `servePlaceIds`; branch `map-v2`, **pull first**; `src/` untouched; don't publish. A rerun of `BuildShinbaya` replaces only what it made itself. **Ask whether the tower lights were saved**, then back up: `G:\roblox games\car-game-backups\2026-12-24_M4f_before.rbxm`.

## Steps
1. **Look first**, all 1,293 footprints and the lattice tower's 150 × 150 plot against what stands there (roads, tunnel walls, ramps, pillars, rails, spawn points), without the present `Shinbaya` folder. One box query each, in batches with `task.wait()`, no dense ray grids. Pavement edges about 1 high are fine. If something real stands in a footprint: list it with its position. Up to 20 cases, leave those buildings out (a small skip list at the top of the script) and go on. More than 20: stop and report.
2. Run with `RADIUS = 1200`. Compare with the table; missing must be nothing.
3. **Measure** (playtest, night, Studio in front, 5 s each, level 3 and level 21): middle of the crossing, on the ring, a street in the new part. **Go on only if level 3 stays at 55 fps or more and level 21 at 45 or more.** Otherwise stop here, keep this step, save, and report the numbers: I make the buildings lighter then.
4. Set `RADIUS = math.huge`, run again, measure the same three views and one from the elevated road looking over the district.
   Expected "ground not as planned": about 11 buildings at the north edge, 1.6 to 2.1 off. The script puts them on the real ground; nothing to do.

## Checks (only these)
- **Standing right:** 40 random new buildings: base reaches the ground, no floating, door side not buried by more than 1.5. The three steepest: offices at (3139, −252) and (3135, −188), slim shops at (2901, −264).
- **Drives at 45:** four new streets, one in each direction from the crossing, and once between the legs of the lattice tower. Also one wide street at 150. Nothing touched.
- **Lights:** one nightfall. New windows, shops, signs and lamps go on; the lattice tower shows a colour set of `TowerLights` and changes once.
- **Screens on the towers:** pictures, not plain grey (as in M4e's first playtest).
- Texture packs: all loaded; retry once if the rate limit stops it, else say so.

## Finish
- Screenshots in `Assets/Previews/2026-12-24_map-M4f/`: crossing, ring, a new wide street, a new narrow street, the lattice tower from the road, from high above, all at night; the one from above by day too.
- File → Save (ask the owner). Entry in `Assets/PROGRESS_ASSETS.md`, one line in `MAP_WORKFLOW.md`, commit, push to `map-v2`. Report the numbers before and after, parts in all, and anything left out.

## For later, not now
- The owner's second phone test, with the whole district.
- Roads between the buildings (68 entrances are kept free), street furniture, light and sky for the whole map.
