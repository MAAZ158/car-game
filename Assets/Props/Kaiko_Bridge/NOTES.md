# Kaiko_Bridge

Suspension bridge at the docks after Maaz's five pictures, made to replace the simple one on the map: silver leaning towers with X bracing, side trusses along the main span, thick cables, plain side spans on small piers.

- **Size:** 2,533.4 long x 124 wide (deck 100, tower footings 124) x 267 high in studs, seabed to beacons. **Triangles:** 9,632 of 15,000.
- **From the map, exact (`KAIKO_BRIDGE_DIMENSIONS.md`, `roads.json` on `map-v2`):** length, 80 clear studs of road, road heights at 61 points, towers at 1/4 and 3/4, seabed.
- **Different from that document's suggestions, to match the pictures:** tower tops 234 studs above the water (suggested 175), cables 62 at the middle (suggested 50), side cables straight and without hangers, two small piers under each side span, side trusses 18 high.
- **Spot:** middle at X 4433.3, Z 1425. The pivot is on the **seabed**, not on the water: Y **-30**. If the import puts the pivot at a part's middle, line the parts up by these edges instead.
- **Direction:** -Y in Blender is the **south** end, which is lower (road at 8.1; north end 14.2). Turned round, both ends have a step of 6 studs. South end at Z 2691.7, north end at Z 158.3.
- **Parts:** two halves, `_S` and `_N`, because Roblox allows 2,048 studs a part: `Steel` (steel and concrete, precise), `Road` (4 thick with white lines, precise), `Lights` (warm Neon), `Beacons` (red Neon). The halves meet at the middle of the bridge.
- **Road:** use either `Road_S`/`Road_N` or the map's own road slabs (80 wide, 4 thick, same heights), never both: they fill the same space and would flicker. The map's slabs are the safe choice for driving; the model's road has the lines.
- **Take away when it goes in:** the `kaiko_bridge` parts named `Tower`, `Abutment` and `DeckWall` (the model has its own barriers). `BuildRoads.luau` makes them again on every run, so it has to skip them.
- **Night:** for the day/night switch tag `Lights_*` and `Beacons_*` `StreetLight` and set the Color3 attribute `NeonColor` (255, 219, 158 and 255, 31, 20).
- **Real lights:** not in the model. The night previews show all 74: PointLight, colour 255, 209, 140, Range 60, shadows off, in small invisible parts without collision, tagged `StreetLight` without `NeonColor`.
  - 58 over the road: for n = 2, 4, 6 ... 58: Z = 2691.7 - 42.223 x n, X = 4403.3 and 4463.3, 17 studs above the road.
  - 16 at the towers: X 4433.3, 16 studs in front of and behind each tower (tower Z 2058.4 and 791.7), at Y 75, 125, 166 and 212 (north tower 78 instead of 75).
- **For phones:** test it first. If it is heavy, take out every second pair over the road, then the tower lights.
- Checked in Blender: nothing sticks into the 80 studs of road up to 30 studs high, the lowest thing above the road is 47 studs up, no holes in the road.
- Not tested in Roblox yet (scale, driving on it, collision, glow, real lights).
- **Before importing:** ask the open questions in `Assets/Props/ASK_BEFORE_IMPORT.md`.
