# NEXT: Map M4a: the Kirigaoka test street and four parking lots. Aim for 60–75 minutes

**Updated 22 Dec, 23:45** (data v5.2): all seven building types are finished, now with the storehouse, and there are four parking lots the owner chose. **If you already started from an older version of this file:** pull, import the extra models, load the new data and rerun the script. It replaces everything it made.

Written by the owner's map Claude, 22 Dec 2026, after the M3h fixes (`b93e53c`). Those were good: the slots, the link and the grass are all solved. Same rules as before: **no terrain import, no full rebuild, only the checks listed.** Report the time taken.

## What it is
The owner approved the Kirigaoka building layout (`layout_map.png` in `Assets/Previews/2026-12-22_map-kirigaoka-buildings/`): **buildings line every street, and the middles of the blocks are parks, yards and temple courts with drive-through shortcuts.**

This step builds **one street only**, the shopping street `kg_014`, plus **four block middles with parking lots**: `M026` (lot C, beside the street), `M008` (A), `M003` (B) and `M024` (D). See `layout_map.png`. The owner drives it and tests it on a phone before the rest is built.

- **72 buildings, all with finished models:** 21 shops, 15 row houses, 15 modern houses, 9 old houses, 5 apartments, 4 storehouses, 3 corner stores. The script should report **0 placeholders**.
- **Four parking lots,** 190 bays: flat paving in the hill's own slope, so there are no walls or steps. A and B have two entrances from their shortcut; in C and D the shortcut runs through the lot. The painted bays stay: the owner chose Maaz's parking set, which goes on top of them later. **Don't put a `Kiri_ParkingLot` into `KiriKit`.** Sizes, corners and rules: `Docs/PARKING_LOTS.md`.
- Lamps, lanterns and vending machines are Maaz's new props.

## New files
- **`Data/kirigaoka_buildings.json`** (v5.2): 1,343 buildings, garden walls, middles, shortcuts, parking lots, lamps. Positions are locked.
- **`Tools/BuildKiriBuildings.luau`**: builds it. I ran it outside Studio with a mock API, for this street and the whole district, **with placeholders only**. The part that copies real models has not run yet.
- `Docs/BUILDINGS_HANDOVER.md`, version 2: the model list for both building agents. **Maaz's agent: the back house and car park are dropped; the temple hall and player home are new.**

## Owner's answers for this step (22 Dec)
- **Vending machine:** the Japanese writing is fine. No need to ask again.

## Rules
- Work only in place 101347881120570. **STOP** if `PlaceId == 118121598057756`. Work on branch `map-v2`. **Pull first.**
- `src/` stays untouched. Never delete `ServerStorage.OldMap`. Don't publish.
- **Before anything: ask Maaz whether the M3h fixes were saved (File → Save).** Then save a backup to `G:\roblox games\car-game-backups\2026-12-22_M4a_before.rbxm`.
- Take the models from branch `props` without switching branches, e.g. `git show origin/props:<path> > <file>` or a separate worktree. Don't commit FBX files to `map-v2`.

## Steps
1. **Import 10 models** into a new folder `ServerStorage.KiriKit`, the way the cars were imported, and apply each one's `Export/studio.json`:

   | Name in `KiriKit` | From | Size in studs (W × D × H) |
   |---|---|---|
   | `Kiri_Shop` | `Kiri_Shop` | 20.7 × 36.8 × 25.0 |
   | `Kiri_RowHouse` | `Kiri_RowHouse` | 20.7 × 36.9 × 23.9 |
   | `Kiri_CornerStore` | `Kiri_CornerStore` | 28.6 × 30.4 × 22.1 |
   | `Kiri_OldHouse` | `Kiri_OldHouse` | 30.6 × 32.1 × 22.0 |
   | `Kiri_ModernHouse` | `Kiri_ModernHouse` | 24.7 × 30.2 × 26.0 |
   | `Kiri_Apartment` | `Kiri_Apartment` | 46.6 × 33.1 × 33.0 |
   | `Kiri_Storehouse` | `Kiri_Storehouse` | 18.7 × 28.6 × 22.1 |
   | `Kiri_Lamp_DoubleArm` | `Kiri_Lamp_DoubleArm` | 4.6 × 1.4 × 17.1 |
   | `Kiri_Lantern_Chochin` | version 1 (tall) | 1.8 × 1.8 × 3.4 |
   | `Kiri_VendingMachine` | any one colour | 4.5 × 2.6 × 7.8 |

   - Each is a `Model` whose **WorldPivot is at the foot**: the middle of the walls at ground level, not the middle of the bounding box. The shop's awning sticks out 6 at the front, so for the shop these differ. **The front must face −Z.** In the FBX files the front is at **+Z**, so expect every model to arrive turned round: fix it with the pivot (turned 180°), not by editing the mesh. I measured all seven buildings: walls at ground level match their lots exactly.
   - **`Kiri_Storehouse` needs its own collider.** Its door roof stretches the box collision of `Body` 3.3 studs forward, down to the ground and up to the street edge, so cars would hit thin air. In the `KiriKit` model, set `Body.CanCollide = false` and add one invisible, anchored part `Collider`: 18 wide × 22 high × 24 deep, centred on the pivot, bottom at the pivot, `CanCollide = true`, `CanTouch = false`, `CastShadow = false`, `Transparency = 1`. The other six don't need this.
   - The `Body` of each of the seven **buildings** holds three SurfaceAppearances named `SheetA`, `SheetB`, `SheetC` (the three sheets, same normal and roughness maps). The script keeps one per building.
   - All seven buildings use the same `Kirigaoka_Sheet` files. Upload each shared texture **once** and reuse its id.
   - If an import or upload needs a click in Studio, tell Maaz exactly what to click, and wait.
2. **Check one shop** next to a car before going on: size, front side, texture, glow, awning colour. Same for one lamp and one lantern. This is the first import of these props, so report anything that arrived differently.
3. **Load the data** into `ServerStorage.MapV2Data` as `KiriBuildings1..n`, with a script, as before.
4. **Run `BuildKiriBuildings`** as it is (`STREETS = { "kg_014" }`, `MIDDLES = { "M026", "M008", "M003", "M024" }`).
5. **Mini map:** the buildings don't belong on it yet. Check that it still looks the same.

## Checks (only these)
- No building, wall, pole or lamp stands on a street or in the shortcut.
- Shops: doors at ground level, and no gap under the foundation on the low side.
- The four shortcuts: both ends reach the street with no step over 0.3, and nothing blocks them. Lot entrances: no step over 0.2.
- Parking lots: no ground, grass or tree showing through, and no flicker between a lot and the paving around it.
- Lantern strings: at least 15 clear above the street.
- Parts before and after. Frame rate in Studio on the street, at day and at night.

## Playtest
- Up and down `kg_014` at normal speed and at top speed.
- Through the `M026` shortcut and lot C in both directions at chase speed. Into lot A from its shortcut, park in a bay, and out again.
- Drive close along the front of a storehouse: the car must only stop at the wall itself, not in front of the door roof.
- Hit a lamp, a garden wall and a vending machine: does the car get stuck? They're solid for now. The owner hasn't decided yet whether they should break.

## Finish
- Screenshots in `Assets/Previews/2026-12-22_map-M4a/`: the street by day and by night at car height, one shop close up, the shortcut with lot C, lot A, and the street from above.
- File → Save. Add the entry to `Assets/PROGRESS_ASSETS.md`, then commit and push to `map-v2`.

**Report back with:** time taken, how the 10 imports went (size, front, textures, glow), the part counts and frame rate, the check results, and anything you changed differently from this file.

## For later, not now
- **Maaz's parking lot set** (`Kiri_ParkingWall`, machine, sign, lamp, wheel stops on `props`): checked against the map, it fits. It goes on top of the painted lots after this step, The owner said yes on 22 Dec; cars drive through the wheel stops.
- The level terrace for `Kiri_GrandTemple` (map Claude, next step), then the temples, walls and pagoda.
- `Sakura_Tree` has about 15,000 triangles. The district has about 790 trees in its middles, so the script uses simple trees. `Sakura_Tree_B` and the other new trees are lighter; the owner still has to choose (`ASK_BEFORE_IMPORT.md` on `props`).
- The 10 player home spots need their spawn points moved in front of the houses when the whole district is built.
