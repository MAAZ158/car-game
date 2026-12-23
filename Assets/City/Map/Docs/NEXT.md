# NEXT: Map M4b: two temple courts, plus three fixes from M4a. Aim for 45–60 minutes

Written by the owner's map Claude, 23 Dec 2026, after M4a (`6878ca3`). M4a was excellent: 0 placeholders, the texture-pack catch and the `M008` report were all right. You were also right that the fronts arrive at −Z. **No terrain import, no full rebuild, only the checks listed.** Report the time taken.

## What it is
The owner approved the temple courts on 23 Dec. Pictures: `Assets/Previews/2026-12-23_map-temple-courts/` (`plan_three_courts.jpg` is the layout seen from above).

This step builds **two courts** next to the test street, so they can be tried on a phone before the rest:
- **`M001`:** the big red temple. **`M011`:** the pagoda and a white hall.
- Each temple stands on a level stone terrace with steps to the south. The terrace is as high as the highest corner of its ground, so **nothing is cut into the hill**.
- Round each court: the blue-roofed temple walls behind the houses, with **three ways in and out for cars**. Inside: flagstone paths, gravel, planted beds, a raked sand garden, a pond (`M001`), trees and red lamps.

**Fixes from M4a, already in the data and script:**
- `M008`'s shortcut now turns west through the gap near (3036, -2013) instead of running under D36. `M028` had the same fault with D32 (not built yet).
- The lantern strings on `kg_014` moved along the street, so no pole stands in front of a door.

## New files
- **`Data/kirigaoka_buildings.json`** (v5.4): new `terraces` and `courts`. All buildings, streets and parking lots are unchanged.
- **`Tools/BuildKiriBuildings.luau`:** builds both. `MIDDLES` now also lists `M001` and `M011`. I ran it outside Studio with a mock API, **with stand-in boxes only**: copying the new models hasn't run yet.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched. Never delete `ServerStorage.OldMap`. Don't publish.
- **Before anything: ask whether M4a was saved (File → Save).** Then save a backup to `G:\roblox games\car-game-backups\2026-12-23_M4b_before.rbxm`.
- Take the models from `props` without switching branches. Don't commit FBX files to `map-v2`.

## Steps
1. **Add 10 models to `ServerStorage.KiriKit`.** Extend `ImportKiriKit.luau` so it **only adds what is missing**. Don't remake the 10 finished ones: they have their texture packs. Values: each model's `Export/studio.json`.

   | Name in `KiriKit` | From | Size in studs (W × D × H) |
   |---|---|---|
   | `Kiri_GrandTemple` | same | 108.9 × 82.2 × 74.6 |
   | `Kiri_TempleHall` | same | 50.0 × 42.0 × 39.3 |
   | `Kiri_Pagoda` | same, black: `Kiri_Pagoda_Sheet.png` | 55.4 × 55.4 × 87.9 |
   | `Kiri_TempleWall_V1`, `_V2`, `_V3` | the three FBX files | 16 / 8 / 7.7 long × 6.4 / 6.4 / 7.7 × 11.8 / 11.8 / 13.8 |
   | `Kiri_Lamp_Shrine` | same, red | 5.1 × 4.4 × 10.4 |
   | `Sakura_Tree_B`, `Maple_Tree` (red), `Pine_Tree` | **`_V1` of each, not the LOD** | 25–35 wide, 23–36 high |

   - `WorldPivot` at the foot, front at −Z. **Walls: the length must lie along X,** also in the axes of `Body` itself, because the script stretches `Size.X` by up to 27 %.
   - `Kiri_TempleHall` uses the `Kirigaoka_Sheet` ids you already have: only sheet A. `Kiri_Lamp_Shrine` uses the existing lamp sheet ids.
   - Leaves: `DoubleSided` and the alpha mode from `studio.json`.
   - `StreetLight` tag and `NeonColor` go on the `Light` part, as you found.
2. **Flagstones:** make a `MaterialVariant` named `KiriFlagstone` in `MaterialService`: `BaseMaterial = Slate`, `StudsPerTile = 16`, colour, normal and roughness maps from `Kiri_TempleFloor/Export`. The script uses it when it exists, otherwise plain Slate. If a script can't make it, tell your user exactly what to click.
3. **Load the data** into `ServerStorage.MapV2Data` as `KiriBuildings1..n`, as before.
4. **Run `BuildKiriBuildings`** as it is. Expected: 75 finished buildings or temples, **0 placeholders**, 3 terraces, 2 temple courts, 73 trees. If the count of finished ones only says 72, that is fine: temples aren't counted.
5. **Texture packs:** check again that every SurfaceAppearance has one, and copy finished surfaces over the rest.

## Checks (only these)
- Temples: stand flat on their terrace, front to the south, no gap and no flicker between the two.
- Ramp behind each terrace: no gap or step over 0.3 at either end.
- Walls: no gap over 0.5 between sections or at a pillar, no daylight under the stone, nothing touching a house.
- Paths: flagstones visible everywhere, no gravel showing through, no flicker while the camera moves. Seams between path pieces are fine.
- The three ways into each court are open. Worst step from the street: 0.3. Path edges and bed edges: at most 0.5 high.
- `M008`: the shortcut is open from end to end.
- Lantern poles on `kg_014`: none in front of a door.
- Parts and triangles before and after. Studio frame rate inside `M001`, by day and at night.

## Playtest
- Into `M001` from each street, once round the red temple and out another way, at chase speed.
- Through `M011` from the west to the east.
- Through `M008` in both directions, and into lot A.
- Drive over a bed edge and through the sand garden: the car must not get stuck.
- On foot: up the terrace steps and up the red temple's own stairs. The hall's and the pagoda's own stairs aren't walkable yet; the owner hasn't decided.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M4b/`: the red temple from the front by day and by night, `M001` from above, the pagoda, a path at car height, one way in, and the new end of `M008`.
- File → Save. Add the entry to `Assets/PROGRESS_ASSETS.md`, then commit and push to `map-v2`.

**Report back with:** time taken, how the 10 imports went, parts, triangles and frame rate, the check results, and anything you changed.

## For later, not now
- **Phone test** of the test street and both courts. It decides whether the rest of the district is built this way. If it lags: first swap the court trees for their `_LOD` versions.
- The southern court `M022` and the small one `M050` come with the whole district.
- The parking set on the four lots (`PARKING_LOTS.md`), and `Kiri_Lantern_Temple` on one temple for a phone test.
- Windows glow by day too: day/night switch for them.
- `Kiri_TempleWall/placement.json` on `props` is **replaced** by `courts` in the data. Don't use it.
