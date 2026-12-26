# G2: the whole of Ginmon, with the flaws of the test street fixed. About 25 minutes

Written by the owner's map Claude, 26 Dec 2026. **Only when the owner says the phone test of G1 was good.** Great work on G1; your three script fixes are kept.

## Rules
As in `NEXT.md` (G1). Backup `2026-12-26_G2_before.rbxm`, and this time **also a copy of the terrain** of the box (-1520, -10, 1040) to (-330, 60, 2730) (`Terrain:CopyRegion`, kept in ServerStorage as `Ginmon_Terrain_before`), because the script now changes it: owner's plan, only inside this box.

## New in `BuildGinmon.luau` (I tested it on the height data, not in Studio)
- `RADIUS = math.huge`.
- **Shop floors** follow the ground at the front, not the highest ground under the building. Ground that rises inside is cut out (not in the first 4 studs behind the front), so no grass in the shops.
- **Pale stone pavements:** terrain Pavement becomes Concrete inside the box, and Concrete gets a pale warm colour. The colour counts for the whole map: **first check with `ReadVoxels` or a count that no terrain outside Ginmon is Concrete** (docks!). If there is some, use Limestone or another material nobody uses. The kerb and pavement parts in the box become pale too.
- Red carpets lie on a marble step. Lamps are a bit stronger, and a warm light hangs over every entrance with a carpet.

## Steps
1. Run it. In my test: 278 buildings, 166 lamps, 55 trees, 8 roof pieces, 2 fountains, 2 cafes, 802 plain parts, tallest foundation 3.0.
2. **Blue sign** at (-938, 1274): along Market Street to the nearest place where it doesn't stand in front of a window, still before the junction it is for.
3. Guard rails and kerbs: take out only the pieces inside the two mouths of the hotel's forecourt (x -684 and -540, z about 2,355 to 2,375), the car park's drive (x -1300, same z) and where the two planters were left out, (-950, 1288) and (-1025, 1275), if no drop is behind them. List them.

## Checks (only these)
- Shop fronts: at most 1 above the pavement 2 in front, all 278; list the others. No hole in the ground beside or behind a building, none into the Ginmon tunnel (z 1,940).
- Paving: pale and warm by day and by night, not white. If it looks rough or too bright, change the colour by one step.
- Blocked list, as in G1.
- Hotel forecourt: in on one side, round the island, out on the other, Kaze, no hard edge; room for eight cars.
- Car park: in, up to the roof, out.
- Theatre: walk up the steps to the columns; nobody falls into the building. If somebody can, close the front between the columns with an invisible wall.
- Garden: walk through, no step above 1. `Gin_Cafe` looks at the fountain; `Gin_Cafe_B` stands on the corner of Market Street and Ginmon Back Street, its glass side towards Ginmon Back Street (south). If the marble side is there instead, tell me.
- D07 and D08: nothing in front of the dealerships.
- Frame rate at night, level 3 and 21: Ginmon Dori, hotel forecourt.

## Finish
Pictures in `Assets/Previews/2026-12-26_ginmon/` by night: Ginmon Dori at eye level, hotel forecourt with cars, garden, theatre, one side street, from above; one by day. Log, commit, push. The owner saves; phone test as before (`TestSave` on, publish CarGame_MapV2 only, `TestSave` off, save).
