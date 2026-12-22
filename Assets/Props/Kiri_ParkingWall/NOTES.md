# Kiri_ParkingWall
Low grey block wall with a wire fence on top, for the four Kirigaoka parking lots. Front and back look the same. Look approved by Maaz on 2026-12-23. This file also explains the whole parking set: `Kiri_ParkingMachine`, `Kiri_ParkingSign`, `Kiri_ParkingLamp`, `Kiri_WheelStop`.

| Variant | Studs (long x deep x high) | Triangles |
|---|---|---|
| V1 | 16 x 0.7 x 9.0 | 110 |
| V2 | 8 x 0.7 x 9.0 | 94 |

**What the set is:** step 2 of `PARKING_LOTS.md` (branch `map-v2`), the details on top of the basic lots. The asphalt, entrances and painted spaces come from `BuildKiriBuildings.luau`; they are not in these models. Nothing here is called `Kiri_ParkingLot`, because the script would put that name into every lot and leave out the painted spaces.

**`placement.json`:** every piece for the four lots in map coordinates, worked out from data v5.2.

| Lot | Middle | Spaces | Wall V1 + V2 | Machines, signs | Lamps | Wheel stops |
|---|---|---|---|---|---|---|
| A | `M008` | 46 | 27 + 3 | 2 | 19 | 46 |
| B | `M003` | 86 | 33 + 1 | 2 | 26 | 86 |
| C | `M026` | 31 | 38 + 1 | 2 | 15 | 31 |
| D | `M024` | 27 | 33 + 2 | 2 | 15 | 27 |

- `y` is the bottom of each model. The wall's lowest 1.43 studs and 0.43 studs of the machine, sign and lamp are in the ground. All of these stand upright and the wall steps down the hill; only the wheel stops tilt with the ground.
- No wall on the side of A and B that faces the shortcut, and none within 14 studs of the middle of a shortcut or entrance. Nearest wall to a house: 2.7 studs.
- **Lights:** two lamps per lot are marked `true` (real light), as the guide asks. The others are `false`: glow only, delete their SpotLight. The night previews of whole lots show ALL lamps with a real light; that needs a phone test first. Each machine's `Tube` has its own small PointLight, two per lot: delete these first if phones get slow.
- If the parking data changes, the positions have to be worked out again.

**Shared sheet:** `Kiri_Parking_Sheet.png` and its three maps are identical for all five props: upload once, reuse the ids. Source: `../_KiriParking/parking.py`.

**Not tested:** Roblox, phones.
