# Kaiko_Bridge

Suspension bridge at the docks after Maaz's five pictures, made to replace the simple one on the map: silver leaning towers with X bracing, side trusses along the main span, thick cables, plain side spans on small piers.

- **Size, measured on the FBX:** 2,533.4 long x 124 wide x 267.4 high in studs = 709.35 x 34.72 x 74.87 m, from the seabed to the top of the beacons. The deck is 100 studs (28 m) wide; the 124 are the tower footings.
- **Triangles:** 9,632 of 15,000.

  | Part | `_S` | `_N` |
  |---|---|---|
  | Steel | 3,444 | 3,392 |
  | Road | 360 | 360 |
  | Lights | 1,041 | 995 |
  | Beacons | 20 | 20 |
- **What cars hit:** `Steel` (barriers, towers, trusses, cables, anchor blocks) with precise collision. `Lights` and `Beacons` have no collision. `Road` is solid in `studio.json`, but the owner wants it only seen (see Road below): turn its collision off.
- **From the map, exact (`KAIKO_BRIDGE_DIMENSIONS.md`, `roads.json` on `map-v2`):** length, 80 clear studs of road, road heights at 61 points, towers at 1/4 and 3/4, seabed.
- **Different from that document:** the full list is at the end of this file.
- **Spot:** middle at X 4433.3, Z 1425. The pivot is on the **seabed**, not on the water: Y **-30**. If the import puts the pivot at a part's middle, line the parts up by these edges instead.
- **Direction:** a bridge has no front. -Y in Blender is the **south** end, which is lower (road at 8.1; north end 14.2). Turned round, both ends have a step of 6 studs. South end at Z 2691.7, north end at Z 158.3.
- **Parts:** two halves, `_S` and `_N`, because Roblox allows 2,048 studs a part: `Steel` (steel and concrete, precise), `Road` (4 thick with white lines, precise), `Lights` (warm Neon), `Beacons` (red Neon). The halves meet at the middle of the bridge.
- **Road (owner, 2026-12-23):** cars drive on the map's own road slabs (80 wide, 4 thick, same heights), which stay for driving and the mini map but turn invisible. The model's `Road_S`/`Road_N` is only seen. Never show both: they fill the same space and would flicker.
- **Take away when it goes in:** the `kaiko_bridge` parts named `Tower`, `Abutment` and `DeckWall` (the model has its own barriers). `BuildRoads.luau` makes them again on every run, so it has to skip them.
- **Night:** for the day/night switch tag `Lights_*` and `Beacons_*` `StreetLight` and set the Color3 attribute `NeonColor` (255, 219, 158 and 255, 31, 20).
- **Real lights:** not in the model. **Owner, 2026-12-23: start with 38, more only after a good phone test.** The night previews show all 74: PointLight, colour 255, 209, 140, Range 60, shadows off, in small invisible parts without collision, tagged `StreetLight` without `NeonColor`.
  - 58 over the road: for n = 2, 4, 6 ... 58: Z = 2691.7 - 42.223 x n, X = 4403.3 and 4463.3, 17 studs above the road.
  - 16 at the towers: X 4433.3, 16 studs in front of and behind each tower (tower Z 2058.4 and 791.7), at Y 75, 125, 166 and 212 (north tower 78 instead of 75).
- **For phones:** test it first. If it is heavy, take out every second pair over the road, then the tower lights.
- Checked in Blender: nothing sticks into the 80 studs of road up to 30 studs high, the lowest thing above the road is 47 studs up, no holes in the road.
- Not tested in Roblox yet (scale, driving on it, collision, glow, real lights).
- **Owner's answers (2026-12-23):** use this model, towers stay 234 high; all four are in `Assets/Props/ASK_BEFORE_IMPORT.md`.

## Every difference from `KAIKO_BRIDGE_DIMENSIONS.md`

Heights are in studs above the water, as in that document. Measured on the exported FBX, or read from `build.py` where a cut does not show it.

**The same:** total length, both spans, tower positions, 80 clear studs of road, road heights, seabed, deck 100 wide and 8 deep, barriers 3 high and 1.5 thick, 8.5 studs outside each barrier, abutments 100 x 30, 42.22 studs between hangers.

| | Document | Model |
|---|---|---|
| Origin | water surface | seabed, 30 studs lower (so Y -30 in Studio) |
| Pieces | 20 deck pieces | two halves; the road bends at 61 points, not 21 |
| Deck between the tower legs | narrows to 84 | stays 100; the legs go through it, with steel plates round them |
| Tower top | 175 | 234, beacons to 237.4 |
| Tower legs | upright, centres at X ±47 | lean inwards: ±50 at the foot, ±39 at the top |
| Leg size, across x along | 9 x 14 all the way up | 10 x 18 at the foot, 7 x 11 at the top |
| Clear width between the legs at the road | 85 | 84, between the steel plates |
| Footings | two per tower, 24 x 30, top at 6 | one per tower, 124 x 40, top at 6, with a plinth to 9 under each leg |
| Lower crossbeam | top at 21, 10 high x 10 | top at 11, 3 high x 5 |
| Middle crossbeam | underside at 100, 10 high x 10 | underside at 77.8 (south) and 80.9 (north), 47 above the road, 12 high x 6 |
| Upper crossbeam | underside at 160, 10 high x 10 | underside at 217, 12 high x 6 |
| More in the towers | none | two thin crossbeams (4 high x 4.5) and X bracing, above and below the road |
| Main cable at the towers | 175 | 226 |
| Main cable at the middle | 50 (sag 125) | 62 (sag 164) |
| Main cable, thickness | 2.5 | 4 |
| Main cable, sideways | X ±47 all along | ±47 at the middle of the bridge, ±39 at the towers |
| Side cables | sag a little, end at the shore ends at 12.1 and 18.2 | straight, end in concrete anchor blocks about 36 studs in from each shore end, at 14.8 (south) and 20.7 (north) |
| Hangers | 57 per side, 114 in all | 29 per side, 58 in all; none on the side spans |
| Hanger shape | round, 0.8 | square, 1.5 |
| Hangers go down to | the deck edge | the top of the side truss |

**Extra, not in the document:** side trusses 18 studs high along the main span, two small piers in the water under each side span (105 to 285 studs from the shore ends), road lamps, bulbs on the cables, light bars on the towers, red beacons.
