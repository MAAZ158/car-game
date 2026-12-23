# NEXT AFTER M6a2: Map M6b: the container yard at Minato Docks. About 30–40 minutes

Written by the owner's map Claude, 23 Dec 2026. **Do this after `NEXT.md` (M6a2, bridge bars and the water at 0) is finished, saved and pushed.** The ship needs the water at 0: if its surface isn't between −2.5 and 0.5, stop and report. No terrain, no BuildRoads run, only the checks listed.

## What it is
The owner approved this on 23 Dec. Pictures: `Assets/Previews/2026-12-23_map-docks-plan/` (cranes, warehouses and cars in them are stand-ins, **not part of this step**).
- **Paved yard** between Docks Road and the water, from Pier 2 to Pier 4. Quay Road disappears under it: the concrete lies 0.05 over the road, so nothing has to be cut. Docks Road stays.
- **305 containers** in four straight rows along the water, all in the same direction, joined in blocks of up to 4 × 2. Only the heights vary: one or two high, 14 of 194 spots three high. Lanes about 16 studs, cross gaps 15 to 20, no dead ends.
- **One cargo ship** between Pier 2 and Pier 3, as scenery.
- **No car may fall into the bay:** a low concrete wall with a yellow stripe along the yard, and an invisible wall above it along the whole quay and round all four piers.
- **20 street lamps.** The empty spots at z 1600 and 1840 are for two cranes later.

## New files
- `Data/docks.json`: all positions.
- `Tools/BuildDocks.luau`: builds it. I ran it outside Studio with a mock API; copying the models hasn't run yet. **Run it again after every BuildRoads run,** because that brings Quay Road's old rails back.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Backup first: `G:\roblox games\car-game-backups\2026-12-23_M6b_before.rbxm`. Take the models from `props` without switching branches; no FBX on `map-v2`.

## Owner's answers (23 Dec)
- **Cargo ship:** one, between Pier 2 and 3, only scenery. No real lights on it for now, the glowing parts are enough.
- **Containers:** 305 as in the data, up to three high, all four colours.

## Steps
1. **Add to `ServerStorage.MapKit`** (values: each `Export/studio.json`), scaled to studs, `WorldPivot` at the foot, front towards −Z:

   | Name in `MapKit` | From | Size in studs (W × D × H) |
   |---|---|---|
   | `Cargo_Container_Red`, `_Blue`, `_Yellow`, `_Green` | `Cargo_Container`: **one mesh**, four `ColorMap`s (`_Sheet`, `_Sheet_Blue`, ...) | 8.7 × 21.7 × 9.2 |
   | `Cargo_Ship` | same, **body and containers use `Cargo_Sheet.png`** | 109 × 420 × 184 |
   | `Streetlight_Single` | same, SpotLight as in its `studio.json` | 1.2 × 7.5 × 28.5 |

   `Lights`, `Beacons` and the lamp's `Light` part: `StreetLight` tag and `NeonColor`. Container collision: `Box`.
2. **Load `docks.json`** as text into a StringValue `ServerStorage.MapV2Data.Docks` (about 10 KB, one value is enough).
3. **Run `BuildDocks.luau`** as it is. Expected: 305 containers, 20 lamps, missing: nothing. It also takes away the old rails in the yard and Pier 3's walls as far as they stand on land, and moves the car spawn at (3912, 1298) to (3816, 1456).
4. Texture packs: all present, copy finished surfaces over any that are missing.

## Checks (only these)
- Paving: no asphalt or grass showing through, no flicker, step to Docks Road, Quay Road and the piers at most 0.1.
- Containers: none floating, none inside another; nothing left standing in the lanes (old rails, walls, signs).
- **Falling in:** drive at the edge at 45 and at the fastest car's top speed, straight and at an angle, at three spots of the yard, once on Quay Road north of Pier 2, once south of Pier 4, and off the end and the side of Pier 3. The car must stay out of the water every time.
- **Drives:** through all three lanes between the rows from Pier 2 to Pier 4 at 45; one zigzag through at least six cross gaps at 30; from Docks Road into the yard and out again; onto Pier 3 and back.
- Ship: a band of red shows above the water, nothing of it in the quay or a pier.
- The mini map still shows the roads.
- Frame rate, draw calls and triangles in the middle of the yard, day and night, looking along a lane.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M6b/`: the yard from above, a lane at car height by day and at night, the ship from Pier 3, the edge wall.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks and drives.

## For later, not now
- Warehouses west of Docks Road and two quay cranes: **the owner makes both models himself** (`DOCKS_DIMENSIONS.md`). Don't build stand-ins.
- Fish market at Pier 4, harbour office, second ship: after the owner's phone test.
