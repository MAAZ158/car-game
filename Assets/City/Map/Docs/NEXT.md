# NEXT: Map M6c: the rest of Minato Docks. About 50–60 minutes

Written by the owner's map Claude, 23 Dec 2026, after M6b (`47b82ec`). Excellent work on the docks, and your three changes to `BuildDocks.luau` are kept. **No BuildRoads run. One new model. Only the checks listed.**

## Why
The owner saw that the docks stand empty north of Pier 2, on both sides of Docks Road. My plan had left that out, and the ground south of Pier 4 too. He wants the whole waterfront finished in the same design.

## What it is
Pictures, rendered from the script's own output: `Assets/Previews/2026-12-23_map-docks-complete/`.
- **North, Pier 1 to Pier 2 (z 382 to 892):** a second container yard, a second cargo ship at z 640, and the **petrol station** at (3870, 828): in the open beside the containers, across from the road into the city, front to Docks Road. It stands on its own clean forecourt: one smooth dark grey slab, 118 × 104 studs, with a white line round it.
- **North of Pier 1 (z 70 to 338):** paved, a few containers, room for car meets.
- **South, Pier 4 to z 2664:** container yard, cranes at z 2160 and 2420.
- **West side of Docks Road:** seven more closed warehouses.
- **No cherry trees and no other trees at the docks** (owner, 23 Dec: they look wrong here). If you pulled an earlier version of this task with trees and the station between the warehouses, pull again; a rerun of the script replaces everything.
- **Quay wall, fenders, low yellow wall and the invisible one** along the whole quay, z 206 to 2692.
- **Your two tight spots:** three containers beside the crane at z 1600 are gone, the lamp at z 1872 stands at the edge of Docks Road.

**The ground slopes here**, from 25 down to 8. So the new paving is made of tilted plates that follow it, containers lean with the ground (6 % at most), and warehouses stand on level concrete bases like loading docks, up to 6 high at the lower end.

## Files
`Data/docks.json` **v3** (35 KB, new part `more`) and `Tools/BuildDocks.luau`. The script ran in my mock: 474 containers, 15 warehouses, 4 cranes, 49 lamps, 776 own parts, nothing missing. The terrain part and the tilted plates haven't run in Studio yet.

## Rules
Only place 101347881120570; **STOP** if `PlaceId == 118121598057756`. Branch `map-v2`, **pull first**. `src/` untouched, never delete `ServerStorage.OldMap`, don't publish. Ask whether M6b was saved, then back up **with the terrain**: `G:\roblox games\car-game-backups\2026-12-23_M6c_before.rbxm`.

## Steps
1. **Add `Petrol_Station` to `ServerStorage.MapKit`** from branch `props` (values: its `Export/studio.json` and `NOTES.md`): scaled to studs, 71.4 × 92.9 × 24.3, `WorldPivot` at the foot, front −Z. Three neon parts with the `StreetLight` tag and `NeonColor`; the lights from the table in its notes.
2. **Look first:** list every part under `workspace.City` (not terrain, roads or our `Docks` folder) between Y 3 and 60 in: x 3620 to 3775, z 90 to 745 and 840 to 912; x 3620 to 3805, z 2284 to 2730; x 3800 to 3956, z 70 to 892 and 2046 to 2692. Expected: rails, kerbs, signs, lamps, car spawn points. If a building or wall stands there, stop and report.
3. **Load `docks.json`** into `ServerStorage.MapV2Data.Docks`, then run `BuildDocks.luau` as it is. Expected: the counts above plus 2 ships and 1 petrol station; missing: nothing.

## Checks (only these)
- **Paving:** no ground, grass or Quay Road through it, no flicker, no gap between plates wider than 0.2. Steps: at most 0.2 to Quay Road and 0.5 to Docks Road; at Pier 1 up to 1.0 is expected, because the pier road is level and the hill isn't.
- **Petrol station ground (important to the owner):** under and around the pumps it must look really clean and paved: no grass, no concrete plates showing through, no flicker, no gap under the station, step at the edge at most 0.4. Take one screenshot at car height between the pumps.
- **Back edge of the west strips:** no ditch, no step over 1.
- **Quay:** wall straight along its whole length, no earth in front, no upright water, both ships free of wall and piers.
- **Standing right:** no container floating or sunk more than 0.3; warehouse bases reach into the ground all round; petrol station flat on its forecourt, all four sides reachable by car.
- **Drive at 45:** the north yard's lanes from Pier 1 to Pier 2 and back; the south yard's; through both new cranes; the paved place north of Pier 1; from Docks Road into the petrol station, past the pumps on all four lanes and out; the lane at the crane at z 1600.
- **Falling in:** top speed at an angle at four spots: north of Pier 1, north yard, south yard, southern end. The car stays dry.
- **Night:** new windows, lamps and the petrol station glow; dark by day.
- **Car spawn point** at (3909, 2502) stands free on the paving.
- **Frame rate,** draw calls and triangles: north yard and south yard, day and night, and one look along the whole dock from Pier 1.

## Finish
- Screenshots in `Assets/Previews/2026-12-23_map-M6c/`: from above the north end (the owner's view from Pier 1), from above the south end, both new yards, the petrol station by night, a warehouse base, the quay wall in the north.
- File → Save. Entry in `Assets/PROGRESS_ASSETS.md`, commit, push to `map-v2`. Report time, counts, checks and drives.

## For later, not now
- The strip of grass under the elevated ring stays as it is.
- The owner's phone test of docks and bridge, then the Shinbaya test block.
