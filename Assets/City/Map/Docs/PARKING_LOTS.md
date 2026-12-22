# Kirigaoka parking lots: guide for Maaz

Written by the owner's map Claude, 22 Dec 2026. The owner chose all four lots. Exact data: `parking` in `Data/kirigaoka_buildings.json` (v5.2). Picture: `layout_map.png` in `Assets/Previews/2026-12-22_map-kirigaoka-buildings/`.

## The four lots
Positions are studs in CarGame_MapV2 (X, Y, Z). North is −Z.

| Lot | Where | Block | Width × length | Middle (X, Y, Z) | Bays now | Way in |
|---|---|---|---|---|---|---|
| **A** | behind dealership D36 | `M008` | 86 × 282 studs (24.1 × 79.0 m) | 3162.4, 151.7, -1851.1 | 46 | 2 entrances from the shortcut |
| **B** | south-east park block | `M003` | 134 × 268 studs (37.5 × 75.0 m) | 3006.5, 71.9, -901.5 | 86 | 2 entrances from the shortcut |
| **C** | centre, beside the shopping street `kg_014` | `M026` | 170 × 180 studs (47.6 × 50.4 m) | 2456.2, 117.7, -1559.2 | 31 | the shortcut runs through it |
| **D** | behind dealership D34 | `M024` | 146 × 160 studs (40.9 × 44.8 m) | 3222.9, 114.1, -1380.5 | 27 | the shortcut runs through it |

**Corners** (X, Y, Z), on the finished surface:

| Lot | Corner 1 | Corner 2 | Corner 3 | Corner 4 | Height difference |
|---|---|---|---|---|---|
| **A** | 3119, 162.5, -1992 | 3205, 163.8, -1992 | 3205, 140.8, -1710 | 3119, 139.5, -1710 | 24.2 |
| **B** | 2939, 81.9, -1035 | 3073, 83.8, -1035 | 3073, 62.0, -767 | 2939, 60.0, -767 | 23.8 |
| **C** | 2371, 123.8, -1649 | 2541, 126.2, -1649 | 2541, 111.5, -1469 | 2371, 109.1, -1469 | 17.1 |
| **D** | 3317, 111.1, -1327 | 3178, 105.4, -1282 | 3129, 117.1, -1434 | 3268, 122.8, -1479 | 17.4 |

**Entrances** (X, Z):

- **A, entrance 1:** from the lot at (3122, -1936) to the shortcut at (3107, -1936), 24 wide
- **A, entrance 2:** from the lot at (3122, -1766) to the shortcut at (3102, -1766), 24 wide
- **B, entrance 1:** from the lot at (3070, -982) to the shortcut at (3092, -982), 24 wide
- **B, entrance 2:** from the lot at (3070, -821) to the shortcut at (3092, -821), 24 wide
- **C and D:** keep a clear lane at least 28 wide where the shortcut crosses the lot.

## How to build them
1. **The basic lots come with the current task** (`Docs/NEXT.md`). `BuildKiriBuildings.luau` makes the asphalt, the entrances and the painted bays. Don't build them by hand.
2. **Details go on top** once those lots are in and checked: wheel stops, a ticket machine, lamps, signs, a low wall or fence, vending machines.

## Rules
- **Keep the size and position.** Houses stand as close as 3 studs, and lots A and D are about 6 from the dealership pads.
- **The lots tilt with the hill,** 8.3% down towards the south. A flat, open lot stays tilted, so it needs no walls or steps.
- **Bays:** 10 wide × 20 long. A car is about 7.2 × 16.5. Leave at least 26 between rows.
- **Entrances and lanes stay open:** nothing solid in them, and no step over 0.2.
- **These are chase and hiding spots.** Low things a car can clip without getting stuck are fine. Avoid narrow dead ends.
- **Names:** no real parking brands or logos.
- **Phones:** reuse the same few props, and give only one or two lamps per lot a real light.

## The owner's own model
The owner made a parking lot in Blender. **It isn't on GitHub yet, and its size isn't known.** Ask him for the file before making a full parking lot model yourself, so the work isn't done twice.
- Export it as `Kiri_ParkingLot` on the `props` branch, in metres (1 stud = 0.28 m), front towards −Y, with the pivot at ground level in the middle.
- In Studio it goes into `ServerStorage.KiriKit` as `Kiri_ParkingLot`. On the next run the script puts a copy in the middle of **each** lot and leaves out the painted bays.
- **The script doesn't resize it.** The lots have different sizes, so check the fit first. A lot 86 × 160 studs (24 × 44.8 m) or smaller fits in all four, but it must also leave the lanes in C and D open.
- **With several floors, it can't tilt.** It needs level ground in one lot. Tell the map Claude, who will make the terrace.
