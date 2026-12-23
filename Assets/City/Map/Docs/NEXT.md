# NEXT: Map M6b: Minato Docks. About 50–60 minutes

Written by the owner's map Claude, 23 Dec 2026, after M6a2 (`8f78d03`): water and bars are exactly right, thank you. This replaces `NEXT_DOCKS.md`. **No BuildRoads run. A little terrain (in the script, below). Only the checks listed.**

## What it is
Pictures: `Assets/Previews/2026-12-23_map-docks-final/`.
- **Container yard** between Docks Road and the water, Pier 2 to Pier 4: concrete 0.05 over Quay Road, 305 containers in four rows (one or two high, 14 spots three high), 20 street lamps.
- **One cargo ship** between Pier 2 and 3, scenery.
- **Two cranes** at the water, z 1600 and 1840. Cars drive between their legs.
- **Eight warehouses** on a paved strip along the other side of Docks Road: three `Dock_Warehouse_Drive` in a row at the north end, so cars race through all three in one straight line, then 86 studs of room to turn, then five closed `Dock_Warehouse`. Seven more lamps.
- **Quay wall:** the rough bank of earth in front of the yard goes (it would stick into the ship), a straight concrete wall with rubber fenders stands there instead. It also closes the air pockets you found there. The pockets at the bridge ends stay: nobody sees them.
- **No car may fall into the bay:** a low wall along the yard, an invisible one above it along the whole quay and round all four piers.

## Files
`Data/docks.json` v2 and `Tools/BuildDocks.luau`. I ran it outside Studio with a mock API; copying the models and the terrain part haven't run in Studio yet. **Run it again after every BuildRoads run.** A rerun replaces everything it made.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Ask whether M6a2 was saved, then back up, **with the terrain** as you did last time: `G:\roblox games\car-game-backups\2026-12-23_M6b_before.rbxm`. Take the models from `props` without switching branches; no FBX on `map-v2`.

## Decided
- Closed warehouse: the owner's own `Dock_Warehouse`. Drive-through: `Dock_Warehouse_Drive`, its two real lights are fine. `Dock_Warehouse_B` isn't used now; to swap, change the names in `docks.json`.
- Ship: scenery, no real lights. Containers: all four colours.

## Steps
1. **Add to `ServerStorage.MapKit`** (values: each `Export/studio.json`), scaled to studs, `WorldPivot` at the foot, front towards −Z:

   | Name in `MapKit` | Size in studs (W × D × H) | Note |
   |---|---|---|
   | `Cargo_Container_Red`, `_Blue`, `_Yellow`, `_Green` | 8.7 × 21.7 × 9.2 | one mesh, four `ColorMap`s; collision `Box` |
   | `Cargo_Ship` | 109 × 420 × 184 | body **and** containers use `Cargo_Sheet.png` |
   | `Streetlight_Single` | 1.2 × 7.5 × 28.5 | SpotLight as in its `studio.json` |
   | `Dock_Warehouse` | 130.8 × 78.4 × 50 | collision `Box` |
   | `Dock_Warehouse_Drive` | 132.1 × 82.4 × 49.2 | `Walls` precise, `Roof` **no collision** if it blocks the hall |
   | `Quay_Crane` | 31.4 × 199 × 142.3 | pivot in the middle of the four **legs**, not of the box; the long arm is the front |

   Every `Windows`, `Lights`, `HallLights`, `Lamps`, `Beacons` and the lamp's `Light` part: `StreetLight` tag and `NeonColor`, dark by day like the houses.
2. **Load `docks.json`** as text into the StringValue `ServerStorage.MapV2Data.Docks` (about 11 KB).
3. **Look first:** list every part under `workspace.City` (not terrain, not Docks Road itself) that stands in the warehouse strip, x 3600 to 3800, z 888 to 2308, between Y 3 and 60. Expected: at most rails, signs and lamps of Docks Road. If a building or wall stands there, stop and report.
4. **Run `BuildDocks.luau`** as it is. Expected: 305 containers, 8 warehouses, 2 cranes, 27 lamps, missing: nothing. Terrain it changes: air just above and 3 studs into the ground under the new paving; in front of the yard (x 3956 to 4000, z 940 to 1992) the bank becomes water up to 0 and air above.
5. Texture packs: all present, copy finished surfaces over any that are missing.

## Checks (only these)
- **Paving:** no grass, ground or asphalt through it, no flicker; step to Docks Road, Quay Road and the piers at most 0.15. The slopes at the back and the ends of the strip reach the ground.
- **Quay:** straight wall, no earth left in front of it, ship free of wall, piers and ground. No upright water.
- **Containers, cranes, warehouses:** none floating or inside another; nothing old left standing in the lanes.
- **Halls:** straight through all three from north to south and back **at top speed**, in the middle and once along each side of the opening. No invisible wall. Then turn into the 86-stud gap and back onto Docks Road.
- **Cranes:** through the legs of both, both ways, at 45.
- **Yard:** all lanes from Pier 2 to Pier 4 at 45; one zigzag through six cross gaps at 30; from Docks Road in and out; onto Pier 3 and back.
- **Falling in:** at the edge at 45 and at top speed, straight and at an angle, at three spots of the yard, once on Quay Road north of Pier 2, once south of Pier 4, and off the end and side of Pier 3. The car stays out of the water every time.
- **Night:** windows, hall lamps, crane lamps and red beacons glow; all dark by day.
- The mini map still shows the roads.
- **Frame rate,** draw calls and triangles in the middle of the yard along a lane, and inside the first hall, day and night.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M6b/`: docks from above, a lane between containers by day and night, inside the halls, a crane from below, the quay wall with the ship, Docks Road.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks and drives.

## For later, not now
- The owner's phone test of docks and bridge. After it: second ship, fish market at Pier 4, harbour office, food carts.
