# NEXT: G3, the last corrections for Ginmon, then the phone test. About 20 minutes

Written by the owner's map Claude, 26 Dec 2026. The district looks great; leaving the roundabout free was right. This answers your points. All your script changes are kept.

## Before anything else: the cars
The car import (`tasks/NEXT.md` on `main`, branch `cars-in-game`) uses the same place. **Never run both at once:** ask the owner whether the car task is finished and saved. **Do not serve `map-v2` with Rojo:** its `src/` is older and would take the new cars out of the place. This task needs no script sync. Keep Rojo off, or serving `cars-in-game`, and set `TestSave` there (local file, never committed). At the end check that `CarCatalog` in the place still has `KuroRyu`, if it had it at the start.

## Rules
Only place 101347881120570, **STOP** if `PlaceId == 118121598057756`; branch `map-v2`, pull first; `src/` untouched; don't publish. Ask whether G2 is saved. Back up `City` without terrain: `2026-12-26_G3_before.rbxm`. **Keep `ServerStorage.Ginmon_Terrain_before`: the script pastes it back first.** Terrain changes only inside its box.

## New in `BuildGinmon.luau` and `Data/ginmon.json` (tested on the height data, not in Studio)
1. **Roundabout:** three of the four buildings are gone from the layout for good; new are a flagship (-827.5, 1244.0) and a panel tower (-792.3, 1188.4), turned towards the ring and at least 14 off its road. 276 buildings.
2. **Old earth on the ring:** cut away above the road parts with `Drive` within 150 of (-950, 1108).
3. **Shop floors:** the middle value of nine points 5 in front; a level strip of pale stone (`Threshold`, 6 deep) lies before every shop, bumps above it are cut.
4. **Blank side walls to a street** (54) get a gold panel in a bronze frame: the `Panels` face of `Gin_PanelTower`, made smaller.
5. **Lawn:** the ground under it goes, so nothing shows through from far away.

## Steps
Put the new `ginmon.json` into `MapV2Data.Ginmon`, run `BuildGinmon.luau`. My test: 276 buildings, 159 lamps, 52 trees, 54 wall panels, 1,283 plain parts, tallest foundation 2.9.

## Checks (only these)
- **Wall panels:** they face outwards, lie on the wall without a gap or flicker, the pattern is not stretched badly (three close pictures). If the face is turned wrongly, correct `turn`.
- Shop fronts: list what is still more than 1 above the pavement; look at five of them. No trench between the strip and the pavement.
- Roundabout: Kaze all the way round at 40, no bump, no hole; both new buildings clear of the road.
- Garden's east edge: if the step is still above 1, one more marble step there.
- Your hand changes are still there: blue sign, three guard rails.
- Frame rate at night, level 3 and 21: Ginmon Dori.

## Phone test
As before: the owner saves; `TestSave = true` in the open place only, **check in a playtest that `DataService.TestSave` is true**; he publishes **CarGame_MapV2** and closes the old servers; afterwards `TestSave` off, save, don't publish. If the owner says he had his own money and cars in the last phone test, find out why before he publishes again.

## Finish
Pictures in `Assets/Previews/2026-12-26_ginmon-g3/`: a corner with a wall panel by night, the roundabout from above, one shop front. Log, one line in `MAP_WORKFLOW.md`, commit, push. Report.
