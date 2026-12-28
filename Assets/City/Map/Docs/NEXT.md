# NEXT: Kita K2, all buildings: the last district. About 90 minutes

Written by the owner's map Claude, 28 Dec 2026. K1 looks great, all your corrections stay (I tested with your version). My drawings of the result: `Assets/Previews/2026-12-28_kita-k2-test/`. The owner wants this district to look amazing: after the build, look at it as a player would and tell me what looks wrong.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish before step 7. **Never at the same time as a car task, and don't serve `map-v2` with Rojo** (older `src/`). Was K1 saved? Ask. Backup: `2026-12-28_K2_before.rbxm` (`City`). `TestSave` off at the start: check it. Never delete `ServerStorage.Kita_Terrain_before`.

## Steps
1. **Upload** from branch `props`: 13 FBX and 22 pictures, listed with their folders in `Tools/ImportKitaKit.luau` (everything with id 0). Ask your owner first whether some are uploaded already.
   - **`Kita_Sheet` once, from `Kita_Inn/Export`:** the copy in `Kita_House`, `_House_B`, `_HillHouse`, `_Bar` is older, the new one fits all.
   - `Room_Sheet` is up already (Ginmon). No `_Palette` pictures.
2. Fill in the ids, run the import. Expected sizes (W x D x H): inn 62 x 54 x 83, arcade 61 x 50 x 52, salon 34 x 28 x 22, tower 26 x 26 x 93, bath house 58 x 60 x 75, music hall 84 x 76 x 36, tea house 42 x 30 x 18, bar 18 x 21 x 22, house 26 x 32 x 26, hill house 30 x 30 x 34.
3. `Data/kita_buildings.json` as text into `ServerStorage.MapV2Data` as the StringValue **`KitaBuildings`** (30,289 characters).
4. Run **`Tools/BuildKita.luau`** -> `City.Kita.Buildings`. In my test: 242 of 242 buildings, 167 trees, nothing missing, no building on a street, step or path.
5. Run **`Tools/TagFarHide.luau`** (now also Kita's small houses and trees).
6. Checks below, then save.
7. **Phone test:** `TestSave` true in the open place only (never commit it), check in a playtest that `DataService.TestSave` is true, publish **only CarGame_MapV2**, close old servers, the owner and his friend play. If somebody sees his own money and cars: stop. Afterwards `TestSave` off, save, don't publish.

## What it builds
- **Special places** on their yards: inn above the lantern stairs, salon in its courtyard, fire tower on the lookout, arcade at the big crossing (front to `kita_3`, open left side to the south), temple hall, bath house, music hall, tea house, playground.
- **14 bars**, 9 of them along the cobbled alley, with strings of small red lanterns across it.
- **219 houses and shops.** Each floor follows the measured ground at its door; a stone wall below levels the slope; a path or steps lead from the street to 183 doors.
- Three red gates over the lantern stairs, bridge over the plum garden's pond, trees, hedges, garden walls, 14 vending machines, three food carts, 37 poles with wires.
- 45 weak lights, no shadows. Rooms carry `GinRooms`, except the music hall (its posters and lit windows are in `Rooms`).

## Checks (only these)
1. **Look, by day and at night,** from the street: every house stands on its wall, no floor in the grass, no roof inside another, no door behind a wall, no lantern post in a door. Windows amber, **not white**; the salon pink, not orange. Too bright: lower the strength in the import script.
2. **Walk in:** inn, arcade (from both open sides), salon, bath house, music hall (onto the stage), tea house and three bars. Floors at most one small step up, nothing blocks the way.
3. **Fire tower: climb it once to the top.** If the stairs are bumpy or you get stuck: `Stairs` without collision, instead one invisible ramp per flight and one flat box per landing. Its way up starts at the side: is it free?
4. **Drive with Kaze at 45:** hill road up and down past the tower, tunnel, alley at 20, `ne_2`, `temple_n`, `nw_3`, `garden_2`. Nothing may stand on or hang over a road.
5. Walk the lantern stairs through the three gates; cross the red bridge; ten steep door ways of your choice.
6. **Frame rate** at night, level 21 and 3: lookout to the west, foot of the lantern stairs, alley, big crossing at the arcade. Below 45 on level 21: tell me the triangles, don't remove anything.
7. If you correct something, correct it in the script and tell me what.

## Finish
Pictures in `Assets/Previews/2026-12-28_kita-k2/`: hill from the south-west at night, lantern stairs with gates and inn, arcade at night, alley at night, salon inside, view from the fire tower, whole district from above. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.
