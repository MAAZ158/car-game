# G2: the whole of Ginmon. About 20 minutes

Written by the owner's map Claude, 26 Dec 2026. **Only when the owner says the phone test of G1 was good.** Rules as in `NEXT.md` (G1). Backup `2026-12-26_G2_before.rbxm`.

1. All models are in `GinKit` since G1 (importer lists none without id).
2. `BuildGinmon.luau` with `RADIUS = math.huge`. In my test: 278 buildings, 166 lamps, 55 trees, 679 plain parts, 2 fountains, 2 cafes, tallest foundation 2.6.
3. Guard rails and kerbs in the two mouths of the hotel's forecourt (x -684 and -540, z about 2,355 to 2,375) and in the car park's drive (x -1300, same z): take out only the pieces inside the mouths, list them.

## Checks (only these)
- Blocked list, as in G1.
- Hotel forecourt: in on one side, round the island, out on the other, Kaze, no hard edge. Eight cars have room to park.
- Car park: in, up to the roof, out.
- Theatre: walk up the steps to the columns; nobody falls into the building. If somebody can, close the front between the columns with an invisible wall.
- Garden: walk through, no step above 1. `Gin_Cafe` looks at the fountain; `Gin_Cafe_B` stands on the corner of Market Street and Ginmon Back Street, its glass side towards Ginmon Back Street (south). If the marble side is there instead, tell me. D07 and D08: nothing in front of the dealerships.
- Frame rate at night, level 3 and 21: Ginmon Dori, hotel forecourt.

Pictures in `Assets/Previews/2026-12-26_ginmon/`, log, commit, push, save, phone test as before.
